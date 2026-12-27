"""Download KaraOne archives into /vol/raw/karaone/ (untouched) and extract them safely.

PYTHONPATH=. .venv/bin/modal run --detach datasets/karaone/fetch.py
Each subject runs in its own small container; results land in
/vol/raw/karaone/<subj>.tar.bz2 (+ .sha256) and /vol/raw/karaone/<subj>/ (extracted, filter='data'),
with an inventory at /vol/raw/karaone/<subj>/_inventory.json.
"""

import modal

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-ingest-karaone-fetch", tags=app_tags("ingest-feis-karaone"))

BASE = "http://www.cs.toronto.edu/~complingweb/data/karaOne"
SUBJECTS = ["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18",
            "MM19", "MM20", "MM21", "P02"]


@app.function(image=image, volumes={VOL: vol}, cpu=0.5, memory=2048, timeout=4 * 3600, retries=2)
def fetch(subj: str) -> dict:
    import hashlib
    import json
    import tarfile
    import time
    from pathlib import Path

    import requests

    raw = Path(VOL) / "raw" / "karaone"
    raw.mkdir(parents=True, exist_ok=True)
    url = f"{BASE}/{subj}.tar.bz2"
    dst = raw / f"{subj}.tar.bz2"
    part = raw / f"{subj}.tar.bz2.part"
    vol.reload()
    size = int(requests.head(url, timeout=60).headers["Content-Length"])
    t0 = time.time()
    if not (dst.exists() and dst.stat().st_size == size):
        have = part.stat().st_size if part.exists() else 0
        hdr = {"Range": f"bytes={have}-"} if have else {}
        with requests.get(url, stream=True, timeout=120, headers=hdr) as r:
            r.raise_for_status()
            if have and r.status_code != 206:
                have = 0  # server ignored the range; restart
            mode = "ab" if have else "wb"
            done, last = have, have
            with open(part, mode) as fh:
                for chunk in r.iter_content(1 << 22):
                    fh.write(chunk)
                    done += len(chunk)
                    if done - last > 500 * (1 << 20):
                        last = done
                        print(f"{subj}: {done / 1e9:.2f}/{size / 1e9:.2f} GB "
                              f"({(done - have) / 1e6 / (time.time() - t0):.1f} MB/s)", flush=True)
                        vol.commit()
        if part.stat().st_size != size:
            raise RuntimeError(f"{subj}: size {part.stat().st_size} != {size}")
        part.rename(dst)
        vol.commit()
    dl_s = time.time() - t0
    h = hashlib.sha256()
    with open(dst, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    (raw / f"{subj}.tar.bz2.sha256").write_text(h.hexdigest() + "\n")

    out_dir = raw / subj
    inv = []
    with tarfile.open(dst, "r:bz2") as tf:
        for m in tf:
            inv.append({"name": m.name, "size": m.size, "type": "file" if m.isfile() else
                        "dir" if m.isdir() else "other", "mtime": m.mtime})
            if m.isfile():
                tf.extract(m, out_dir, filter="data")  # blocks absolute paths, '..', links outside
    (out_dir / "_inventory.json").write_text(json.dumps(
        {"url": url, "size": size, "sha256": h.hexdigest(), "download_s": dl_s, "members": inv}, indent=1))
    vol.commit()
    print(f"{subj}: done, {len(inv)} members, {sum(m['size'] for m in inv) / 1e9:.2f} GB extracted", flush=True)
    return {"subj": subj, "n_members": len(inv), "bytes": sum(m["size"] for m in inv), "download_s": dl_s}


@app.local_entrypoint()
def main(subjects: str = ",".join(SUBJECTS)):
    calls = [fetch.spawn(s) for s in subjects.split(",")]
    print("spawned", [c.object_id for c in calls], flush=True)
    for c in calls:
        try:
            print(c.get(), flush=True)
        except Exception as e:  # noqa: BLE001
            print("FAILED", c.object_id, repr(e), flush=True)
