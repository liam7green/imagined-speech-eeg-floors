"""Ingest Chisco (OpenNeuro ds005170, Zhang et al. 2024, Sci Data 11:1265) into std format.

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run datasets/chisco/app.py::probe_main                 # 3-run timing probe
    PYTHONPATH=. .venv/bin/modal run --detach datasets/chisco/app.py::main               # full ingestion
    PYTHONPATH=. .venv/bin/modal run datasets/chisco/app.py::finalize_main               # redo finalize only
    PYTHONPATH=. .venv/bin/modal run datasets/chisco/app.py::cleanup_main                # delete raw EDFs

Sources (all raw, never pickles):
- sub-XX/ses-YY/eeg/sub-XX_ses-YY_task-imagine_run-NN_eeg.edf  (EDF+C, 1000 Hz, 134 signals:
  122 named EEG + 6 unnamed/unpositioned ("10","11","84","85","110","111") + VEO HEO EKG EMG +
  Trigger + EDF Annotations). Events are in the *Trigger* signal (value 65380 on a 65280
  baseline); the EDF Annotations channel carries only record time-stamps.
- textdataset/split_data_N.xlsx: the N-th block's sentence list in presentation order (columns
  句子 = sentence, 标签 = category name).  Run number N in the EDF name is the global block index
  and selects the xlsx (same order for every subject).  json/classnumber.json maps id -> name.
- The authors' derivatives/preprocessed_pkl are NEVER read.  derivatives/preprocessed_fif is not used.

Timing: the authors' PsychoPy file (github zhangzihan-is-good/Chisco stimuli.psyexp) sends the
parallel-port value 100 at the *start of the recall routine*, i.e. at text offset; the paper says
the marker "marks the start of a trial" and epochs reading = 0..5 s, imagery = 5..8.3 s.  The probe
measures which is true (saccades in HEO, VEPs, blinks) before windows are fixed.

Std layout written to /vol/std/chisco: time zero = Trigger 65380 onset, epoch TMIN..TMAX at 125 Hz,
all 122 EEG + 6 unnamed + VEO HEO EMG EKG.  Extra per-trial features at the native rate are stored
in /vol/std/chisco/aux (high-frequency log power per window/channel), because 125 Hz cannot carry
the >55 Hz EMG band.  Downloads are untrusted data and are read only with MNE/numpy/zipfile.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import modal
import numpy as np

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-ingest-chisco", tags=app_tags("p0_step4"))

S3 = "https://s3.amazonaws.com/openneuro.org"
DS = "ds005170"
STD_ID = "chisco"
VERSION = "1.1.2"
RAW_ROOT = Path(VOL) / "raw" / "chisco"
STD_DIR = Path(VOL) / "std" / STD_ID
STAGE = STD_DIR / "_staging"
AUX = STD_DIR / "aux"
PAPER_SUBJECTS = ["sub-01", "sub-02", "sub-03"]
UNNAMED = ["10", "11", "84", "85", "110", "111"]
EXT = ["VEO", "HEO", "EMG", "EKG"]
SF = 125.0
# Epoch: time zero = Trigger 65380 onset = TEXT OFFSET / recall onset (established by the probe:
# VEPs at -5.0, 0, +3.3, +5.08 s; none at +8.3 s).  1750 samples = -5.5 .. +8.492 s at 125 Hz.
TMIN, NT = -5.5, 1750
# Windows relative to time zero (s).  IEI = 10.077 s: text(5.0) + recall(3.3) + fixation(~1.78).
WINDOWS = {
    "reading": [-5.0, 0.0],          # sentence on screen (true reading phase)
    "imagery": [0.0, 3.3],           # blank screen, imagine speaking (true recall phase)
    "imagery_s05": [0.5, 3.3],       # control (i): skip text-offset VEP / reading carry-over
    "imagery_s10": [1.0, 3.3],
    "post": [3.3, 5.0],              # fixation cross / rest interval (post-imagery)
    "auth_read": [0.0, 5.0],         # authors' "reading" segment (0-5 s after marker)
    "auth_imagery": [5.0, 8.3],      # authors' "imagery" segment (5-8.3 s): ~0.08 s fixation + NEXT sentence on screen
}
HF_BANDS = [(30.0, 45.0), (55.0, 95.0), (105.0, 145.0)]

CPU_ING = dict(cpu=1.0, memory=7168, timeout=1800)


# ----------------------------------------------------------------------------- helpers
def _s3_list(prefix: str) -> list[tuple[str, int]]:
    import requests

    out, tok = [], None
    while True:
        params = {"list-type": "2", "prefix": prefix}
        if tok:
            params["continuation-token"] = tok
        s = requests.get(S3, params=params, timeout=60).text
        out += [(k, int(z)) for k, z in re.findall(r"<Key>(.*?)</Key>.*?<Size>(\d+)</Size>", s)]
        m = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", s)
        if not m:
            return out
        tok = m.group(1)


def _download(key: str, size: int, dest: Path) -> str:
    import requests

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == size:
        return "cached"
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(4):
        try:
            with requests.get(f"{S3}/{key}", stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 22):
                        f.write(chunk)
            if tmp.stat().st_size != size:
                raise IOError(f"size {tmp.stat().st_size} != {size}")
            tmp.rename(dest)
            return "downloaded"
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                raise
            print("retry", key, e)
            time.sleep(5)
    return "?"


def read_xlsx(path: Path) -> list[list[str]]:
    """Minimal static xlsx reader (zip + XML only; no macros, no code execution)."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        r = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in r.findall("m:si", ns):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    rows = []
    for s in sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet")):
        r = ET.fromstring(z.read(s))
        for row in r.iter("{%s}row" % ns["m"]):
            vals = []
            for c in row.findall("m:c", ns):
                v = c.find("m:v", ns)
                if v is None:
                    isv = c.find("m:is", ns)
                    vals.append("".join(x.text or "" for x in isv.iter("{%s}t" % ns["m"])) if isv is not None else "")
                    continue
                vals.append(ss[int(v.text)] if c.get("t") == "s" else v.text)
            rows.append(vals)
    return rows


def text_tables() -> dict:
    """Download (to the volume) and parse the 45 block lists + class names."""
    out = {}
    for f in ["json/classnumber.json", "json/textmaps.json"]:
        key = f"{DS}/{f}"
        size = dict(_s3_list(key))[key]
        _download(key, size, RAW_ROOT / f)
    cn = json.loads((RAW_ROOT / "json/classnumber.json").read_text())
    name2id = {v: int(k) for k, v in cn.items()}
    lists = {}
    for n in range(1, 46):
        key = f"{DS}/textdataset/split_data_{n}.xlsx"
        p = RAW_ROOT / "textdataset" / f"split_data_{n}.xlsx"
        if not p.exists():
            import requests

            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(requests.get(f"{S3}/{key}", timeout=60).content)
        rows = read_xlsx(p)
        assert rows[0][:2] == ["句子", "标签"], rows[0]
        lists[n] = [(r[0].strip(), name2id[r[1].strip()]) for r in rows[1:] if r and r[0].strip()]
    out["classes"] = [cn[str(i)] for i in range(len(cn))]
    out["lists"] = lists
    return out


def n_chars(s: str) -> int:
    return len(re.sub(r"[，。？！、；：,.?!;:\s\"“”'‘’（）()…—-]", "", s))


def load_raw(path: Path):
    import mne

    raw = mne.io.read_raw_edf(str(path), preload=True, verbose="ERROR")
    return raw


def find_markers(raw) -> tuple[np.ndarray, dict]:
    """Rising edges of Trigger to 65380 (samples at raw sfreq) + diagnostics."""
    trig = raw.get_data(picks=["Trigger"])[0]
    vals, counts = np.unique(np.round(trig), return_counts=True)
    hi = np.round(trig) >= 65379.5
    on = np.flatnonzero(hi[1:] & ~hi[:-1]) + 1
    off = np.flatnonzero(~hi[1:] & hi[:-1]) + 1
    dur = (off[: len(on)] - on[: len(off)]) / raw.info["sfreq"] if len(off) else np.array([])
    diag = {
        "trigger_values": {str(v): int(c) for v, c in zip(vals[:10], counts[:10])},
        "n_markers": int(len(on)),
        "pulse_dur_s_median": float(np.median(dur)) if len(dur) else None,
    }
    return on, diag


# ----------------------------------------------------------------------------- probe
@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=1800)
def probe_run(subject: str, session: str, run: str) -> dict:
    import mne
    from scipy.signal import butter, sosfiltfilt

    key = f"{DS}/{subject}/{session}/eeg/{subject}_{session}_task-imagine_run-{run}_eeg.edf"
    size = dict(_s3_list(key))[key]
    dest = RAW_ROOT / subject / session / Path(key).name
    st = _download(key, size, dest)
    vol.commit()
    raw = load_raw(dest)
    sf0 = raw.info["sfreq"]
    on, diag = find_markers(raw)
    iei = np.diff(on) / sf0
    txt = text_tables()
    nrun = int(run)
    n_list = len(txt["lists"][nrun])
    # diagnostics at 100 Hz
    raw.resample(100.0, verbose="ERROR")
    sf = raw.info["sfreq"]
    on100 = np.round(on * sf / sf0).astype(int)
    names = raw.ch_names
    X = raw.get_data() * 1e6  # uV (MNE gives V for uV-dimension EDF channels)
    sos = butter(4, [0.5, 15], btype="band", fs=sf, output="sos")
    sos_e = butter(4, [1, 20], btype="band", fs=sf, output="sos")
    pre, post = int(6 * sf), int(11 * sf)

    def ep(sig):
        rows = [sig[o - pre : o + post] for o in on100 if o - pre >= 0 and o + post <= len(sig)]
        return np.array(rows)

    heo = sosfiltfilt(sos, X[names.index("HEO")])
    veo = sosfiltfilt(sos, X[names.index("VEO")])
    heo_vel = np.abs(np.gradient(heo)) * sf  # uV/s
    veo_f = veo
    occ = [c for c in ["Oz", "O1", "O2", "POz", "POOz", "PO3", "PO4"] if c in names]
    occ_sig = sosfiltfilt(sos_e, X[[names.index(c) for c in occ]].mean(0))
    eeg_idx = [i for i, n in enumerate(names) if n not in UNNAMED + EXT + ["Trigger"]]
    eeg_f = sosfiltfilt(sos_e, X[eeg_idx], axis=-1)
    eeg_f = eeg_f - eeg_f.mean(0, keepdims=True)
    gfp = eeg_f.std(0)
    sos_hf = butter(4, [30, 45], btype="band", fs=sf, output="sos")
    emg = np.abs(sosfiltfilt(sos_hf, X[names.index("EMG")]))
    t = np.arange(-pre, post) / sf

    def binned(a, w=0.1):
        m = a.mean(0)
        k = int(w * sf)
        nb = len(m) // k
        return [round(float(v), 3) for v in m[: nb * k].reshape(nb, k).mean(1)]

    E_heo, E_veo, E_occ, E_gfp, E_emg = ep(heo_vel), ep(veo_f), ep(occ_sig), ep(gfp), ep(emg)
    # blink proxy: VEO excursion > 100 uV peak in 100-ms bins
    blink = (np.abs(E_veo - np.median(E_veo, axis=1, keepdims=True)) > 100).astype(float)
    # unnamed / external channel identity
    raw_f = sosfiltfilt(sos_e, X, axis=-1)
    sd = {n: round(float(raw_f[i].std()), 2) for i, n in enumerate(names) if n != "Trigger"}
    corr = {}
    pos_chs = [n for n in ["T9", "T10", "P9", "P10", "TP7", "TP8", "FT9", "FT10", "Iz", "FP1", "Fp2", "AF7", "AF8", "F7", "F8"] if n in names]
    for u in UNNAMED + EXT:
        if u in names:
            r = [(c, float(np.corrcoef(raw_f[names.index(u)], raw_f[names.index(c)])[0, 1])) for c in pos_chs]
            corr[u] = sorted([(c, round(v, 2)) for c, v in r], key=lambda z: -abs(z[1]))[:4]
    res = dict(
        subject=subject, session=session, run=run, download=st, n_list=n_list, **diag,
        iei_s=dict(median=float(np.median(iei)), min=float(iei.min()), max=float(iei.max()),
                   n_gt_11=int((iei > 11).sum())),
        first_marker_s=float(on[0] / sf0), last_marker_s=float(on[-1] / sf0), dur_s=float(raw.times[-1]),
        ch_names=names, edf_units=[raw._orig_units.get(n, "?") for n in names] if hasattr(raw, "_orig_units") else None,
        bin_t0=float(t[0]), bin_w=0.1,
        heo_vel=binned(E_heo), blink=binned(blink), occ_erp=binned(E_occ, 0.02), gfp=binned(E_gfp, 0.02),
        emg30_45=binned(E_emg), sd_1_20=sd, corr=corr,
    )
    out = Path(VOL) / "results" / "p0_step4" / "probe"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{subject}_run-{run}.json").write_text(json.dumps(res))
    vol.commit()
    return res


# ----------------------------------------------------------------------------- ingestion
def channel_table() -> dict:
    """Channel names/types/positions in the EDF order (EEG + unnamed + externals; Trigger dropped)."""
    import csv

    here = Path(__file__).parent / "montage_authors.csv"
    pos = {}
    with open(here) as f:
        for row in csv.DictReader(f):
            xyz = [float(row["x"]), float(row["y"]), float(row["z"])]
            pos[row["label"]] = xyz if any(abs(v) > 1e-9 for v in xyz) else None
    return pos


@app.function(image=image.add_local_file(str(Path(__file__).parent / "montage_authors.csv"),
                                         "/root/montage_authors.csv"),
              volumes={VOL: vol}, cpu=1.0, memory=9216, timeout=2400, retries=1)
def ingest_run(subject: str, session: str, run: str, key: str, size: int, lists: dict) -> dict:
    import pandas as pd
    from scipy.signal import welch, iirnotch, filtfilt

    t_start = time.time()
    dest = RAW_ROOT / subject / session / Path(key).name
    st = _download(key, size, dest)
    sha = hashlib.sha256()
    with open(dest, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            sha.update(chunk)
    vol.commit()
    raw = load_raw(dest)
    sf0 = raw.info["sfreq"]
    assert abs(sf0 - 1000.0) < 1e-6, sf0
    on, diag = find_markers(raw)
    nrun = int(run)
    lst = lists[str(nrun)] if str(nrun) in lists else lists[nrun]
    n_list = len(lst)
    notes = []
    if len(on) == n_list:
        use = on
    elif len(on) > n_list:
        # keep the last n_list markers only if a restart gap separates them
        gaps = np.diff(on) / sf0
        notes.append(f"{len(on)} markers > {n_list} sentences; gaps>11s at {np.flatnonzero(gaps > 11).tolist()}")
        use = on[-n_list:]
        if not (gaps[len(on) - n_list - 1] > 11):
            notes.append("NO restart gap before the last n_list markers: run excluded")
            use = on[:0]
    else:
        notes.append(f"{len(on)} markers < {n_list} sentences: aligned from the start (authors' rule); flagged")
        use = on
    names = [c for c in raw.ch_names if c not in ("Trigger", "EDF Annotations")]
    pos = channel_table()
    eeg_names = [c for c in names if c not in UNNAMED + EXT]
    data = raw.get_data(picks=names)  # EEG in V (EDF unit uV), externals in raw physical units
    units = dict(getattr(raw, "_orig_units", {}))
    dur_s = float(raw.times[-1])
    del raw
    import gc

    gc.collect()
    scale = np.array([1e6 if units.get(c, "") in ("µV", "uV") else 1.0 for c in names])[:, None]
    data *= scale
    # --- high-frequency log power at the native 1000 Hz (Welch, 0.5-s segments)
    hf = np.full((len(use), len(WINDOWS), len(names), len(HF_BANDS)), np.nan, dtype=np.float32)
    nsamp = data.shape[1]
    for wi, (wn, (a, b)) in enumerate(WINDOWS.items()):
        ia, ib = int(round(a * sf0)), int(round(b * sf0))
        for ti, o in enumerate(use):
            s0, s1 = o + ia, o + ib
            if s0 < 0 or s1 > nsamp:
                continue
            f, P = welch(data[:, s0:s1], fs=sf0, nperseg=500, noverlap=250, axis=-1)
            for bi, (lo, hi) in enumerate(HF_BANDS):
                m = (f >= lo) & (f <= hi) & (np.abs(f - 50) > 2.5) & (np.abs(f - 100) > 2.5) & (np.abs(f - 150) > 2.5)
                hf[ti, wi, :, bi] = np.log10(P[:, m].mean(-1) + 1e-20)
    # --- downsample to 125 Hz (polyphase anti-alias), 50 Hz notch at 125 Hz
    from scipy.signal import resample_poly

    x125 = resample_poly(data, 1, 8, axis=-1)
    bn, an = iirnotch(50.0, 30.0, fs=SF)
    x125 = filtfilt(bn, an, x125, axis=-1)
    del data
    m125 = np.round(use / 8.0).astype(int)
    i0 = int(round(TMIN * SF))
    X = np.zeros((len(use), len(names), NT), dtype=np.float32)
    edge = np.zeros(len(use), bool)
    for ti, m in enumerate(m125):
        s0, s1 = m + i0, m + i0 + NT
        a0, a1 = max(s0, 0), min(s1, x125.shape[1])
        X[ti, :, a0 - s0 : a0 - s0 + (a1 - a0)] = x125[:, a0:a1]
        edge[ti] = (a0 != s0) or (a1 != s1)
    # --- timing verification: evoked GFP after candidate visual events
    eeg_i = [names.index(c) for c in eeg_names if c != "Cz"]
    t = TMIN + np.arange(NT) / SF
    from scipy.signal import butter, sosfiltfilt

    sos = butter(4, [1, 20], btype="band", fs=SF, output="sos")
    Xe = sosfiltfilt(sos, X[~edge][:, eeg_i].astype(np.float64), axis=-1)
    Xe -= Xe.mean(1, keepdims=True)
    evk = Xe.mean(0)
    gfp = evk.std(0)
    base = gfp[(t >= -2.0) & (t < -1.0)].mean()

    def peak(ev):
        m = (t >= ev + 0.05) & (t <= ev + 0.30)
        return float(gfp[m].max() / base)

    verif = {f"gfp_ratio_{ev:+.2f}": peak(ev) for ev in (-5.0, 0.0, 3.3, 5.08, 8.3)}
    heo_i, veo_i = names.index("HEO"), names.index("VEO")
    rms = lambda k, a, b: float(np.sqrt(((X[~edge][:, k, (t >= a) & (t < b)] - X[~edge][:, k, (t >= a) & (t < b)].mean(-1, keepdims=True)) ** 2).mean()))
    verif.update({f"heo_rms_{w}": rms(heo_i, *WINDOWS[w]) for w in ("reading", "imagery", "post")})
    verif.update({f"veo_rms_{w}": rms(veo_i, *WINDOWS[w]) for w in ("reading", "imagery", "post")})
    # --- per-trial QC (flag only): EEG median peak-to-peak over -5..8.3 s
    w = (t >= -5.0) & (t < 8.3)
    ptp = np.median(np.ptp(X[:, [names.index(c) for c in eeg_names if c != "Cz"]][:, :, w], axis=-1), axis=1)
    bad = (ptp > 400) | (ptp < 1) | edge
    # --- trial table
    rows = []
    for ti in range(len(use)):
        sent, lab = lst[ti]
        nxt = lst[ti + 1] if ti + 1 < len(lst) else (None, -1)
        prv = lst[ti - 1] if ti > 0 else (None, -1)
        rows.append(dict(
            session=session, run=f"run-{run}", trial_in_run=ti, onset_s=float(use[ti] / sf0),
            condition="read_imagine", label=f"c{lab:02d}", cue=f"text:{sent}", bad=bool(bad[ti]),
            day=int(session.split("-")[1]), run_idx=nrun, sentence=sent, n_chars=n_chars(sent),
            label_id=int(lab), label_next_id=int(nxt[1]), label_prev_id=int(prv[1]),
            n_chars_next=n_chars(nxt[0]) if nxt[0] else -1, edge_pad=bool(edge[ti]), ptp_med_uV=float(ptp[ti]),
            iei_prev_s=float((use[ti] - use[ti - 1]) / sf0) if ti > 0 else float("nan"),
        ))
    STAGE.mkdir(parents=True, exist_ok=True)
    stem = f"{subject}_{session}_run-{run}"
    np.save(STAGE / f"{stem}_X.npy", X)
    np.save(STAGE / f"{stem}_hf.npy", hf)
    pd.DataFrame(rows).to_parquet(STAGE / f"{stem}_trials.parquet", index=False)
    info = dict(subject=subject, session=session, run=run, n_markers=int(len(on)), n_list=n_list, n_used=int(len(use)),
                notes=notes, download=st, sha256=sha.hexdigest(), size=size, dur_s=dur_s,
                n_bad=int(bad.sum()), n_edge=int(edge.sum()), ch_names=names,
                units={c: units.get(c, "?") for c in names}, verif=verif, diag=diag, secs=time.time() - t_start)
    (STAGE / f"{stem}_info.json").write_text(json.dumps(info))
    vol.commit()
    return {k: v for k, v in info.items() if k != "ch_names"}


def edf_jobs(subjects) -> list[tuple]:
    out = []
    for subj in subjects:
        for k, z in _s3_list(f"{DS}/{subj}/"):
            m = re.match(rf"{DS}/(sub-\d+)/(ses-\d+)/eeg/.*_run-(\d+)_eeg\.edf$", k)
            if m:
                out.append((m.group(1), m.group(2), m.group(3), k, z))
    return sorted(out, key=lambda j: (j[0], int(j[2])))


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=6 * 3600)
def run_all(subjects: list[str]) -> list[dict]:
    txt = text_tables()
    vol.commit()
    lists = {str(k): v for k, v in txt["lists"].items()}
    jobs = edf_jobs(subjects)
    print(len(jobs), "runs")
    infos = []
    for r in ingest_run.starmap([(*j, lists) for j in jobs], return_exceptions=True, order_outputs=False):
        if isinstance(r, Exception):
            print("FAILED", repr(r)[:300])
            infos.append({"error": repr(r)[:500]})
        else:
            print(r["subject"], r["session"], r["run"], r["n_markers"], r["n_list"], r["notes"], round(r["secs"]))
            infos.append(r)
    (STD_DIR).mkdir(parents=True, exist_ok=True)
    (STD_DIR / "ingest_infos.json").write_text(json.dumps(infos, default=str))
    vol.commit()
    summ = finalize.remote(subjects, txt["classes"])
    return [summ]


@app.function(image=image.add_local_file(str(Path(__file__).parent / "montage_authors.csv"),
                                         "/root/montage_authors.csv"),
              volumes={VOL: vol}, cpu=2.0, memory=24576, timeout=3 * 3600)
def finalize(subjects: list[str], classes: list[str]) -> dict:
    import pandas as pd
    from numpy.lib.format import open_memmap
    from sdx import schema
    from sdx.montage import nearest_std_labels

    vol.reload()
    if not classes:
        classes = text_tables()["classes"]
    infos = sorted((json.loads(p.read_text()) for p in STAGE.glob("*_info.json")), key=lambda i: (i['subject'], int(i['run'])))
    infos = [i for i in infos if i["subject"] in subjects and i["n_used"] > 0]
    names = infos[0]["ch_names"]
    assert all(i["ch_names"] == names for i in infos), "channel lists differ across runs"
    pos = channel_table()
    ch_types = []
    for c in names:
        ch_types.append("eog" if c in ("VEO", "HEO") else "emg" if c == "EMG" else "ecg" if c == "EKG"
                        else "misc" if c in UNNAMED else "eeg")
    ch_pos = [pos.get(c) if t == "eeg" else None for c, t in zip(names, ch_types)]
    ch_std = nearest_std_labels(ch_pos)
    AUX.mkdir(parents=True, exist_ok=True)
    (STD_DIR / "X").mkdir(parents=True, exist_ok=True)
    all_trials = []
    for subj in subjects:
        si = sorted([i for i in infos if i["subject"] == subj], key=lambda i: int(i["run"]))
        stems = [f"{i['subject']}_{i['session']}_run-{i['run']}" for i in si]
        tabs = [pd.read_parquet(STAGE / f"{s}_trials.parquet") for s in stems]
        n = sum(len(t) for t in tabs)
        Xm = open_memmap(STD_DIR / "X" / f"{subj}.npy", mode="w+", dtype=np.float32, shape=(n, len(names), NT))
        hfs = []
        r0 = 0
        for s, tb in zip(stems, tabs):
            x = np.load(STAGE / f"{s}_X.npy", mmap_mode="r")
            Xm[r0 : r0 + len(x)] = x
            r0 += len(x)
            hfs.append(np.load(STAGE / f"{s}_hf.npy"))
        Xm.flush()
        del Xm
        np.save(AUX / f"hf_{subj}.npy", np.concatenate(hfs))
        df = pd.concat(tabs, ignore_index=True)
        df["subject"] = subj
        df["order_in_session"] = df.groupby("session").cumcount()
        df["trial_uid"] = [schema.make_trial_uid(STD_ID, subj, a, b, c) for a, b, c in
                           zip(df["session"], df["run"], df["trial_in_run"])]
        df["file"] = f"X/{subj}.npy"
        df["row"] = np.arange(len(df))
        all_trials.append(df)
    trials = pd.concat(all_trials, ignore_index=True)
    trials.to_parquet(STD_DIR / "trials.parquet", index=False)
    meta = dict(
        dataset_id=STD_ID, title="Chisco: Chinese Imagined Speech Corpus (read sentence, then imagine speaking it)",
        source=dict(url=f"https://openneuro.org/datasets/{DS}", doi="10.18112/openneuro.ds005170.v1.1.2",
                    version=VERSION, license="CC0", citation="Zhang et al. 2024, Sci Data 11:1265, doi:10.1038/s41597-024-04114-1"),
        sfreq=SF, tmin=TMIN, n_times=NT,
        time_zero="Trigger 65380 rising edge = parallel-port pulse at the START of the recall routine = sentence OFFSET "
                  "(PsychoPy file; confirmed by VEPs at -5.0/0/+3.3/+5.08 s). NOT trial start as the paper states.",
        windows=WINDOWS, ch_names=names, ch_types=ch_types, ch_std=ch_std, ch_pos=ch_pos, units="uV",
        reference="recording reference near Cz (Cz is ~flat: SD 0.3-3 uV); no re-referencing applied",
        filters_applied=["SynAmps2 AC acquisition", "polyphase resample 1000->125 Hz (scipy resample_poly, Kaiser anti-alias)",
                         "IIR notch 50 Hz Q=30 (zero-phase) at 125 Hz"],
        conditions=["read_imagine"],
        design=dict(label_order="fixed sequential order identical for all subjects (PsychoPy loopType=sequential); "
                    "categories temporally clustered (consecutive same-category 0.199 vs 0.067 shuffled)",
                    condition_blocking="every trial = read 5 s -> recall 3.3 s -> fixation 1.8 s",
                    cue_modality="visual text (Mandarin, 4-16 characters)", sessions_per_subject=5,
                    blocks="run = block; global block index 1..45 selects textdataset/split_data_<run>.xlsx",
                    classes=classes),
        notes=[
            "Externals VEO/HEO/EKG/EMG have EDF unit 'n/a'; stored in raw physical units (scale unverified).",
            "Unnamed channels 10,11,84,85,110,111 have no positions; by correlation 10~T9/P9 (left mastoid-like), "
            "110/111~P10/T10 (right mastoid-like), 84/85~Fp2/AF8 (periocular-like), 11 = disconnected.",
            "Trials whose epoch extends past the recording are zero-padded and flagged bad (edge_pad).",
            "bad = median EEG peak-to-peak over -5..8.3 s > 400 uV or < 1 uV, or edge_pad (flag only).",
            "hf features in aux/hf_<subject>.npy: [trial, window(order of meta.windows), channel, band(30-45,55-95,105-145)] "
            "log10 Welch power at 1000 Hz.",
        ],
        provenance=dict(script="datasets/chisco/app.py", raw_files=[dict(subject=i["subject"], session=i["session"], run=i["run"],
                        sha256=i["sha256"], size=i["size"], notes=i["notes"]) for i in infos],
                        packages={}),
    )
    (STD_DIR / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
    vol.commit()
    summary = schema.validate_std(STD_DIR, check_all_values=False)
    summary["trials_by_condition_label"] = {"|".join(map(str, k)) if isinstance(k, tuple) else str(k): v
                                            for k, v in summary.get("trials_by_condition_label", {}).items()}
    verif = {i["subject"] + "/" + i["run"]: i["verif"] for i in infos}
    out = dict(summary=summary, verif=verif, n_runs=len(infos),
               notes=[(i["subject"], i["run"], i["notes"]) for i in infos if i["notes"]])
    (STD_DIR / "summary.json").write_text(json.dumps(out, indent=2, default=str))
    vol.commit()
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=3600)
def cleanup(confirm: str) -> dict:
    import shutil

    assert confirm == "delete-raw"
    vol.reload()
    sz = sum(p.stat().st_size for p in RAW_ROOT.rglob("*.edf"))
    for d in RAW_ROOT.glob("sub-*"):
        shutil.rmtree(d)
    if STAGE.exists():
        shutil.rmtree(STAGE)
    vol.commit()
    return {"deleted_gb": sz / 1e9}


@app.local_entrypoint()
def main(subjects: str = ",".join(PAPER_SUBJECTS)):
    res = run_all.remote(subjects.split(","))
    Path("datasets/chisco/summary.json").write_text(json.dumps(res[0], indent=2, default=str))
    print(json.dumps(res[0]["summary"], indent=1, default=str)[:3000])


@app.local_entrypoint()
def finalize_main(subjects: str = ",".join(PAPER_SUBJECTS)):
    txt_classes = None
    res = finalize.remote(subjects.split(","), txt_classes or [])
    Path("datasets/chisco/summary.json").write_text(json.dumps(res, indent=2, default=str))


@app.local_entrypoint()
def cleanup_main():
    print(cleanup.remote("delete-raw"))


@app.local_entrypoint()
def probe_main():
    jobs = [("sub-01", "ses-01", "02"), ("sub-02", "ses-01", "02"), ("sub-03", "ses-03", "020")]
    outdir = Path("experiments/p0_step4_chisco/probe")
    outdir.mkdir(parents=True, exist_ok=True)
    for r in probe_run.starmap(jobs):
        (outdir / f"{r['subject']}_run-{r['run']}.json").write_text(json.dumps(r))
        print(r["subject"], r["run"], "markers", r["n_markers"], "list", r["n_list"], "iei", r["iei_s"],
              "pulse", r["pulse_dur_s_median"], r["trigger_values"])


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=3600)
def test_one(subject: str, run: str) -> dict:
    txt = text_tables()
    vol.commit()
    lists = {str(k): v for k, v in txt["lists"].items()}
    j = [j for j in edf_jobs([subject]) if j[2] == run][0]
    return ingest_run.remote(*j, lists)


@app.local_entrypoint()
def test_main(subject: str = "sub-01", run: str = "01"):
    r = test_one.remote(subject, run)
    print(json.dumps(r, indent=1, default=str)[:4000])


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=1800)
def fix_labels() -> dict:
    """Re-assign sentences by time slot (round((onset - first onset) / 10.077 s)).

    The authors' rule pairs the i-th marker with row i; a marker dropped mid-block (sub-02 block 23,
    trial 63: IEI 20.15 s) then shifts every later label by one.  Slot-based assignment fixes it.
    """
    import pandas as pd
    from sdx import schema

    vol.reload()
    txt = text_tables()
    t = pd.read_parquet(STD_DIR / "trials.parquet")
    changed = []
    t["slot"] = -1
    for (s, r), g in t.groupby(["subject", "run_idx"]):
        on = g["onset_s"].to_numpy()
        slot = np.round((on - on[0]) / 10.077).astype(int)
        lst = txt["lists"][int(r)]
        assert slot.max() < len(lst) and len(np.unique(slot)) == len(slot), (s, r)
        t.loc[g.index, "slot"] = slot
        if (slot != np.arange(len(g))).any():
            for i, sl in zip(g.index, slot):
                sent, lab = lst[sl]
                nxt = lst[sl + 1] if sl + 1 < len(lst) else (None, -1)
                prv = lst[sl - 1] if sl > 0 else (None, -1)
                t.loc[i, ["sentence", "cue", "label", "label_id", "n_chars", "label_next_id", "label_prev_id", "n_chars_next"]] = [
                    sent, f"text:{sent}", f"c{lab:02d}", lab, n_chars(sent), nxt[1], prv[1], n_chars(nxt[0]) if nxt[0] else -1]
            changed.append(dict(subject=s, run=int(r), n_shifted=int((slot != np.arange(len(g))).sum())))
    for c in ["label_id", "n_chars", "label_next_id", "label_prev_id", "n_chars_next", "slot"]:
        t[c] = t[c].astype(int)
    t.to_parquet(STD_DIR / "trials.parquet", index=False)
    meta = json.loads((STD_DIR / "meta.json").read_text())
    meta["notes"].append("Labels assigned by time slot (fix_labels): sub-02 block 23 lost the marker of trial 63; "
                         "the authors' index-based pairing shifts the labels of the remaining trials by one.")
    (STD_DIR / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
    vol.commit()
    schema.validate_std(STD_DIR, check_all_values=False)
    return {"changed": changed}


@app.local_entrypoint()
def fix_main():
    print(fix_labels.remote())
