"""Probe sources for FEIS / KaraOne / BCI2020-T3 (download FEIS zip, list contents, check sites).

PYTHONPATH=. .venv/bin/modal run datasets/feis/probe.py
"""

import modal

from cloud.common import CPU_S, VOL, app_tags, image, vol

app = modal.App("sd-ingest-probe", tags=app_tags("ingest-feis-karaone"))

ZENODO_API = "https://zenodo.org/api/records/3554128"


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def feis_probe() -> dict:
    import hashlib
    import zipfile
    from pathlib import Path

    import requests

    out: dict = {}
    rec = requests.get(ZENODO_API, timeout=60).json()
    out["metadata"] = {k: rec.get("metadata", {}).get(k) for k in
                       ("title", "doi", "version", "license", "publication_date", "creators", "description")}
    files = rec.get("files", [])
    out["files"] = [{"key": f.get("key"), "size": f.get("size"), "checksum": f.get("checksum"),
                     "link": f.get("links", {}).get("self")} for f in files]
    raw = Path(VOL) / "raw" / "feis"
    raw.mkdir(parents=True, exist_ok=True)
    f = [f for f in files if f["key"].endswith(".zip")][0]
    dst = raw / Path(f["key"]).name
    want_md5 = f["checksum"].split(":", 1)[1]
    if not dst.exists() or dst.stat().st_size != f["size"]:
        h = hashlib.md5()
        with requests.get(f["links"]["self"], stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(dst, "wb") as fh:
                for chunk in r.iter_content(1 << 22):
                    fh.write(chunk)
                    h.update(chunk)
        out["md5_ok"] = h.hexdigest() == want_md5
        vol.commit()
    else:
        h = hashlib.md5()
        with open(dst, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        out["md5_ok"] = h.hexdigest() == want_md5
    out["zip_path"] = str(dst)
    with zipfile.ZipFile(dst) as z:
        infos = z.infolist()
        out["entries"] = [(i.filename, i.file_size) for i in infos]
        texts = {}
        heads = {}
        for i in infos:
            n = i.filename
            low = n.lower()
            if i.is_dir():
                continue
            if any(low.endswith(e) for e in (".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".cff")) or "readme" in low or "licen" in low:
                if i.file_size < 200_000:
                    texts[n] = z.read(n).decode("utf-8", "replace")
            elif low.endswith(".csv") and ("/01/" in n or "chinese-1" in n or i.file_size < 50_000):
                with z.open(n) as fh:
                    heads[n] = fh.read(3000).decode("utf-8", "replace")
        out["texts"] = texts
        out["csv_heads"] = heads
    return out


@app.function(image=image, **CPU_S)
def site_probe() -> dict:
    import re

    import requests

    out: dict = {}
    hdr = {"User-Agent": "Mozilla/5.0 (research data client)"}
    for name, url in {
        "karaone_page": "http://www.cs.toronto.edu/~complingweb/data/karaOne/karaOne.html",
        "osf_pq7vb": "https://api.osf.io/v2/nodes/pq7vb/",
        "osf_pq7vb_files": "https://api.osf.io/v2/nodes/pq7vb/files/osfstorage/",
        "osf_pq7vb_children": "https://api.osf.io/v2/nodes/pq7vb/children/",
    }.items():
        try:
            r = requests.get(url, timeout=60, headers=hdr)
            out[name] = {"status": r.status_code, "len": len(r.content), "text": r.text[:20000]}
            if name == "karaone_page" and r.ok:
                links = re.findall(r'href=["\']([^"\']+)["\']', r.text, flags=re.I)
                out["karaone_links"] = links
                sizes = {}
                base = url.rsplit("/", 1)[0] + "/"
                for link in links:
                    if any(link.lower().endswith(e) for e in (".zip", ".tar", ".gz", ".bz2", ".tgz", ".mat", ".cnt", ".txt", ".pdf", ".7z")):
                        full = link if link.startswith("http") else base + link
                        try:
                            h = requests.head(full, timeout=30, allow_redirects=True, headers=hdr)
                            sizes[full] = [h.status_code, h.headers.get("Content-Length"), h.headers.get("Accept-Ranges")]
                        except Exception as e:  # noqa: BLE001
                            sizes[full] = repr(e)
                out["karaone_sizes"] = sizes
        except Exception as e:  # noqa: BLE001
            out[name] = repr(e)
    return out


@app.local_entrypoint()
def main(out: str = "probe.json"):
    import json

    c1 = feis_probe.spawn()
    c2 = site_probe.spawn()
    res = {"feis": c1.get(), "sites": c2.get()}
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print("feis md5_ok", res["feis"].get("md5_ok"), "entries", len(res["feis"].get("entries", [])))
    print("karaone", res["sites"].get("karaone_page", {}).get("status") if isinstance(res["sites"].get("karaone_page"), dict) else res["sites"].get("karaone_page"))


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def feis_probe2() -> dict:
    """Read the timeline script, prep code, nested participant zips and stimulus audio envelopes."""
    import io
    import zipfile
    from pathlib import Path

    import numpy as np
    from scipy.io import wavfile

    root = "scottwellington-FEIS-7e726fd/"
    out: dict = {"texts": {}, "inner": {}, "wav": {}}
    with zipfile.ZipFile(Path(VOL) / "raw" / "feis" / "FEIS-v1.1.zip") as z:
        for n in ["experiment-timeline.lua"] + [f"B059691/code/{c}" for c in (
                "merge_trial_csvs.py", "experiment_randomiser_(for_trials).py", "csv2wav.py",
                "batch_kara_data.py", "make_soundfiles_(for_trials).py", "average_trials.py",
                "outlier_removal.py", "wav2csv.py")]:
            out["texts"][n] = z.read(root + n).decode("utf-8", "replace")
        mxs = z.read(root + "experiment_scenario.mxs").decode("utf-8", "replace")
        out["texts"]["mxs_head"] = mxs[:6000]
        for p in ["01", "12", "chinese-1"]:
            for stage in ["full_eeg", "stimuli", "articulators", "thinking", "speaking", "resting"]:
                name = f"{root}experiments/{p}/{stage}.zip"
                try:
                    inner = zipfile.ZipFile(io.BytesIO(z.read(name)))
                except KeyError:
                    continue
                info = []
                for i in inner.infolist():
                    with inner.open(i) as fh:
                        head = fh.read(2500).decode("utf-8", "replace")
                    info.append({"name": i.filename, "size": i.file_size, "head": head})
                # line count + tail of the first member
                if inner.infolist():
                    data = inner.read(inner.infolist()[0]).decode("utf-8", "replace")
                    lines = data.splitlines()
                    info.append({"n_lines": len(lines), "tail": lines[-3:]})
                out["inner"][f"{p}/{stage}"] = info
        for w in ["wavs/01/combined_wavs/f.wav", "wavs/01/combined_wavs/fleece.wav", "wavs/01/wavs/f.wav",
                  "wavs/chinese-1/ma1.wav", "wavs/02/combined_wavs/p.wav"]:
            try:
                sr, a = wavfile.read(io.BytesIO(z.read(root + w)))
            except KeyError:
                continue
            a = a.astype(np.float64)
            if a.ndim > 1:
                a = a.mean(axis=1)
            env = np.abs(a)
            win = int(sr * 0.05)
            env = np.convolve(env, np.ones(win) / win, mode="same")
            thr = 0.1 * env.max()
            active = env > thr
            edges = np.flatnonzero(np.diff(active.astype(int)))
            out["wav"][w] = {"sr": int(sr), "dur_s": len(a) / sr, "edges_s": (edges / sr).round(3).tolist()[:40]}
    return out


@app.local_entrypoint()
def probe2(out: str = "probe2.json"):
    import json

    res = feis_probe2.remote()
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print("ok", list(res["inner"].keys()))
