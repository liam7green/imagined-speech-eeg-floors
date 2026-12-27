"""Ingest OpenNeuro ds003626 ("Thinking out loud", Nieto et al. 2022, Sci Data 9:52) into std format.

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run --detach datasets/ds003626/app.py::main        # full ingestion (~5 min)
    PYTHONPATH=. .venv/bin/modal run datasets/ds003626/app.py::main --subjects sub-03   # partial test
    PYTHONPATH=. .venv/bin/modal run datasets/ds003626/app.py::finalize_main       # redo finalize only
    PYTHONPATH=. .venv/bin/modal run datasets/ds003626/app.py::probe_main          # one-session pilot
The orchestration runs remotely (run_all), so a detached run completes even if the laptop disconnects;
summary.json / verification.json are then on the volume (copy them with `modal volume get`).

What it does (all inside Modal, per subject in parallel):
1. Downloads the authors' derivatives (eeg/exg/baseline -epo.fif + events.dat) into
   /vol/raw/ds003626/derivatives/... (size-checked, sha256 recorded). report.pkl is ignored.
2. Downloads each raw BDF to ephemeral container disk (/tmp, not persisted) to (a) read the
   real trigger stream (run structure, per-trial event times, attention questions), (b) re-run
   the authors' pipeline and verify that it reproduces the published EXG/baseline exactly, and
   (c) recover the authors' per-session ICA back-projection (an exact affine map) so that the
   15-s resting baseline can be given the same ICA cleaning as the task EEG.
3. Writes /vol/std/ds003626 with sdx.schema.StdWriter: one row per task trial (5640) plus
   resting-baseline pseudo-trials (condition "rest"), 128 EEG + 8 EXG + 3 derived bipolar
   channels, microvolts, float32, 256 Hz, -0.5..4.0 s around visual-cue onset.
4. Physiological / design verification (VEP, lip EMG, blinks, label order), saved to
   /vol/std/ds003626/verification.json and datasets/ds003626/verification.json.

Downloads are untrusted data: *_events.dat / *_report.pkl are pickles. events.dat is parsed
statically with pickletools (never unpickled); report.pkl is never read.
"""

from __future__ import annotations

import hashlib
import json
import math
import pickletools
import re
import time
from pathlib import Path

import modal
import numpy as np

from cloud.common import CPU_M, VOL, app_tags, image, vol

app = modal.App("sd-ingest-ds003626", tags=app_tags("ingest-ds003626"))

S3 = "https://s3.amazonaws.com/openneuro.org"
DS = "ds003626"
VERSION = "2.1.2"
RAW_ROOT = Path(VOL) / "raw" / DS  # persistent copy of the downloaded derivatives
TMP_ROOT = Path("/tmp") / DS  # ephemeral copy of raw BDFs (verification / ICA recovery only)
STD_DIR = Path(VOL) / "std" / DS
STAGE = STD_DIR / "_staging"
AUX = STD_DIR / "aux"
SUBJECTS = [f"sub-{i:02d}" for i in range(1, 11)]
SESSIONS = ["ses-01", "ses-02", "ses-03"]
EEG_NAMES = [f"{b}{i}" for b in "ABCD" for i in range(1, 33)]
EXG = [f"EXG{i}" for i in range(1, 9)]
DERIVED = ["HEOG", "VEOG", "EMG_lip"]
CH_NAMES = EEG_NAMES + EXG + DERIVED
TAG_ID = dict(Arriba=31, Abajo=32, Derecha=33, Izquierda=34)
LABELS = ["arriba", "abajo", "derecha", "izquierda"]  # class 0..3 (paper Table 5)
GLOSS = ["up", "down", "right", "left"]
COND_NATIVE = ["pronounced", "inner", "visualized"]  # condition 0..2 (paper Table 5)
CANON = {"pronounced": "overt", "inner": "imagined", "visualized": "visual_imagery", "baseline": "rest"}
CONDITIONS = ["overt", "imagined", "visual_imagery", "rest"]
SF = 256.0
TMIN = -0.5
NT = 1153  # -0.5 .. 4.0 s inclusive at 256 Hz (the paper's "1154" is off by one)
# Baselines the authors flagged as "highly contaminated" by visual inspection (paper, Data Records)
AUTHOR_BAD_BASELINES = {("sub-03", "ses-03"), ("sub-08", "ses-02")}
# Paper Table 2 (EMG-control tagged trials per subject x session) and Table 7 (questions, wrong)
PAPER_EMG_TAGGED = {1: (6, 6, 1), 2: (38, 0, 4), 3: (0, 1, 0), 4: (0, 0, 1), 5: (0, 0, 1),
                    6: (11, 0, 11), 7: (0, 0, 0), 8: (0, 0, 0), 9: (8, 4, 15), 10: (7, 0, 1)}
PAPER_QUESTIONS = {1: ((45, 2), (12, 2), (4, 0)), 2: ((11, 0), (16, 1), (16, 1)),
                   3: ((12, 1), (10, 1), (8, 0)), 4: ((12, 1), (14, 0), (14, 1)),
                   5: ((12, 0), (10, 0), (13, 1)), 6: ((12, 1), (12, 0), (9, 0)),
                   7: ((12, 0), (11, 0), (16, 1)), 8: ((12, 0), (11, 0), (8, 1)),
                   9: ((12, 0), (10, 0), (13, 0)), 10: ((11, 1), (11, 0), (10, 0))}
PARTICIPANTS = {  # paper Table 1 (self-declared gender, age); all right-handed native Spanish speakers
    "sub-01": ("F", 56), "sub-02": ("M", 50), "sub-03": ("M", 34), "sub-04": ("F", 24),
    "sub-05": ("F", 30), "sub-06": ("M", 29), "sub-07": ("M", 26), "sub-08": ("F", 28),
    "sub-09": ("M", 35), "sub-10": ("M", 31)}
WORKER = dict(CPU_M, memory=16384, timeout=3600)


def idx(t: float) -> int:
    """Sample index of time t (s, relative to cue onset) in a std epoch."""
    return int(round((t - TMIN) * SF))


def _py(o):
    """Recursively convert numpy scalars/arrays (and NaN) into plain JSON-able Python."""
    if isinstance(o, dict):
        return {str(k): _py(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_py(v) for v in o]
    if isinstance(o, np.ndarray):
        return _py(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        f = float(o)
        return None if math.isnan(f) or math.isinf(f) else f
    return o


# ----------------------------------------------------------------------------- download / parse
def list_s3(prefix: str = f"{DS}/") -> dict[str, int]:
    """Anonymous S3 listing -> {key relative to ds003626/: size in bytes}."""
    import requests

    out: dict[str, int] = {}
    token = None
    while True:
        params = {"list-type": "2", "prefix": prefix}
        if token:
            params["continuation-token"] = token
        r = requests.get(S3, params=params, timeout=60)
        r.raise_for_status()
        t = r.text
        for blk in re.findall(r"<Contents>(.*?)</Contents>", t, re.S):
            k = re.search(r"<Key>(.*?)</Key>", blk).group(1)
            s = int(re.search(r"<Size>(\d+)</Size>", blk).group(1))
            out[k[len(DS) + 1 :]] = s
        if re.search(r"<IsTruncated>(.*?)</IsTruncated>", t).group(1) != "true":
            break
        token = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", t).group(1)
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(rel: str, size: int, root: Path = RAW_ROOT, retries: int = 4) -> dict:
    """Stream s3://openneuro.org/ds003626/<rel> to <root>/<rel>; verify size; return sha256."""
    import requests

    dest = root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == size:
        return {"file": rel, "size": size, "sha256": sha256_file(dest)}
    part = dest.with_name(dest.name + ".partial")
    last_err = None
    for attempt in range(retries):
        try:
            h = hashlib.sha256()
            n = 0
            with requests.get(f"{S3}/{DS}/{rel}", stream=True, timeout=120) as r:
                r.raise_for_status()
                with part.open("wb") as f:
                    for chunk in r.iter_content(chunk_size=1 << 22):
                        f.write(chunk)
                        h.update(chunk)
                        n += len(chunk)
            if n != size:
                raise IOError(f"{rel}: got {n} bytes, expected {size}")
            part.replace(dest)
            return {"file": rel, "size": size, "sha256": h.hexdigest()}
        except Exception as e:  # noqa: BLE001
            last_err = e
            time.sleep(2 + 3 * attempt)
    raise RuntimeError(f"download failed for {rel}: {last_err!r}")


def parse_events_dat(path: Path) -> np.ndarray:
    """Static parse of the authors' *_events.dat (protocol-2 pickled int64 NumPy array).

    Columns (paper Table 5): sample (raw 1024 Hz sample index, 0 = start of recording),
    class (0 arriba, 1 abajo, 2 derecha, 3 izquierda), condition (0 pronounced, 1 inner,
    2 visualized), session (1..3). No pickle opcode is executed: the largest BINUNICODE
    payload is the array buffer (latin-1 encoded by NumPy's protocol-2 reducer) and is
    reinterpreted as little-endian int64 (same approach as research/audit.py).
    """
    raw = path.read_bytes()
    ops = list(pickletools.genops(raw))
    if not any(isinstance(a, str) and "numpy" in a for _, a, _ in ops):
        raise ValueError(f"{path.name}: does not reference numpy")
    strings = [a for op, a, _ in ops if op.name == "BINUNICODE"]
    payload = max(strings, key=len).encode("latin1")
    if len(payload) % 32:
        raise ValueError(f"{path.name}: payload {len(payload)} bytes is not n x 4 int64")
    return np.frombuffer(payload, "<i8").reshape(-1, 4).copy()


def bdf_header(path: Path) -> dict:
    """Parse the plain-text BDF header (labels, transducers, prefilters, rates)."""
    with path.open("rb") as f:
        head = f.read(256)
        ns = int(head[252:256].decode("ascii").strip())
        sig = f.read(256 * ns)

    def field(offset: int, width: int) -> list[str]:
        start = offset * ns
        return [sig[start + i * width : start + (i + 1) * width].decode("latin1").strip() for i in range(ns)]

    n_rec = int(head[236:244].decode("ascii").strip())
    rec_dur = float(head[244:252].decode("ascii").strip())
    return {"n_records": n_rec, "record_duration_s": rec_dur, "n_signals": ns,
            "duration_s": n_rec * rec_dur, "labels": field(0, 16), "transducer": field(16, 80),
            "physical_dim": field(96, 8), "prefilter": field(136, 80),
            "samples_per_record": field(216, 8)}


def raw_events(raw, subject: str, session: str) -> np.ndarray:
    """Trigger events exactly as the authors extracted them (lib/data_extractions.py)."""
    import mne

    kw = dict(initial_event=True, consecutive=True, verbose="ERROR")
    if subject == "sub-10" and session == "ses-01":  # authors: spurious trigger in this file
        kw["min_duration"] = 0.002
    ev = mne.find_events(raw, **kw)
    return ev[ev[:, 2] != 65536]  # authors drop the spurious 65536 status code


# ----------------------------------------------------------------------------- channel positions
def chmap() -> dict:
    """Nearest 10-05 label for each BioSemi-128 electrode, computed on the spherical template.

    MNE's biosemi128 and easycap-M1 templates are both spherical (theta/phi) and share one
    frame: the canonical BioSemi equivalents (A1=Cz, A19=Pz, A23=Oz, C21=Fz, D19=C3, B22=C4,
    D23=T7, B26=T8, ...) coincide exactly with easycap-M1's 10-10 positions. MNE's
    standard_1005 is a realistic head, so its directions are first aligned to that sphere
    (centre + rotation fitted on the 10-10 labels shared with easycap-M1) and then warped with
    a thin-plate spline so that those shared labels land exactly on their spherical positions;
    the 10-05 half positions are interpolated smoothly. Each BioSemi electrode gets the 10-05
    label at the smallest angle. Ear/mastoid labels (A1, A2, M1, M2) are excluded as targets.
    """
    import mne
    from scipy.interpolate import RBFInterpolator
    from scipy.optimize import minimize
    from scipy.spatial.transform import Rotation

    import warnings

    used = {}

    def head_pos(name):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)  # MNE 1.13: standard_1005 -> colin27_1005
            try:
                mont = mne.channels.make_standard_montage(name)
                used[name] = name
            except ValueError:
                alt = {"standard_1005": "colin27_1005"}[name]  # same template, renamed in MNE >= 1.13
                mont = mne.channels.make_standard_montage(alt)
                used[name] = alt
        info = mne.create_info(mont.ch_names, 256.0, "eeg")
        info.set_montage(mont)
        return list(mont.ch_names), np.array([ch["loc"][:3] for ch in info["chs"]])

    def sphere(pos):
        A = np.c_[2 * pos, np.ones(len(pos))]
        sol = np.linalg.lstsq(A, (pos**2).sum(1), rcond=None)[0]
        c = sol[:3]
        return c, float(np.sqrt(sol[3] + c @ c))

    def unit(v):
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    bn, bp = head_pos("biosemi128")
    en, ep = head_pos("easycap-M1")
    sn, sp = head_pos("standard_1005")
    cb, rb = sphere(bp)
    ce, _ = sphere(ep)
    ub, ue = unit(bp - cb), unit(ep - ce)
    keep = [i for i, n in enumerate(sn) if n not in {"A1", "A2", "M1", "M2"}]
    sn, sp = [sn[i] for i in keep], sp[keep]
    common = [n for n in en if n in sn]
    ia, ie = [sn.index(n) for n in common], [en.index(n) for n in common]

    def rot(c):
        return Rotation.align_vectors(ue[ie], unit(sp[ia] - c))[0]

    def cost(c):
        return float(np.sum((rot(c).apply(unit(sp[ia] - c)) - ue[ie]) ** 2))

    c0, _ = sphere(sp)
    c = minimize(cost, c0, method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-12, maxiter=6000)).x
    v = rot(c).apply(unit(sp - c))
    rbf = RBFInterpolator(v[ia], ue[ie] - v[ia], kernel="thin_plate_spline", smoothing=0.0)
    w = unit(v + rbf(v))
    ang = np.degrees(np.arccos(np.clip(ub @ w.T, -1, 1)))  # [128, n_1005]
    j = ang.argmin(1)
    order = [bn.index(n) for n in EEG_NAMES]
    out = {
        "map": {bn[i]: sn[j[i]] for i in order},
        "angle_deg": {bn[i]: float(ang[i, j[i]]) for i in order},
        "pos": {bn[i]: [float(x) for x in bp[i]] for i in order},
        "sphere_radius_m": rb,
        "sphere_center_head_m": [float(x) for x in cb],
        "n_anchor_labels": len(common),
        "templates": {"biosemi": "biosemi128", "spherical_1010_anchor": "easycap-M1", "realistic_1005": used["standard_1005"]},
    }
    inv = {}
    for t in ["Cz", "C3", "C4", "FC5", "FC6", "FC3", "FC4", "Fz", "FCz", "Pz", "POz", "Oz", "O1", "O2",
              "PO7", "PO8", "T7", "T8", "Fpz", "Fp1", "Fp2", "CP5", "CP6", "Iz"]:
        col = sn.index(t)
        i = int(ang[:, col].argmin())
        inv[t] = {"biosemi": bn[i], "angle_deg": round(float(ang[i, col]), 2),
                  "approx_mm": round(float(np.radians(ang[i, col]) * rb * 1000), 1)}
    out["nearest_biosemi"] = inv
    out["inv_extra"] = {t: bn[int(ang[:, sn.index(t)].argmin())] for t in ("F7", "F8")}
    return out


# ----------------------------------------------------------------------------- events / design
def segment_runs(evr: np.ndarray, ev: np.ndarray) -> tuple[np.ndarray, np.ndarray, dict]:
    """Run number (1-based) and instructed condition (0/1/2) per trial from raw block codes.

    Every run starts with code 15 followed by the condition code 21/22/23 that the protocol
    announced on screen; a trial belongs to the last condition code before its cue trigger.
    Fallback (if block codes are unusable): equal-size runs and the authors' condition column.
    """
    c, s = evr[:, 2], evr[:, 0]
    blocks = evr[np.isin(c, [21, 22, 23])]
    info = {"n_run_start_15": int((c == 15).sum()), "n_run_end_16": int((c == 16).sum()),
            "block_codes": blocks[:, 2].tolist(), "block_onset_s": (blocks[:, 0] / 1024.0).round(2).tolist()}
    run = np.searchsorted(blocks[:, 0], ev[:, 0], side="right")
    if len(blocks) >= 1 and run.min() >= 1:
        info["method"] = "raw_block_codes"
        return run, blocks[run - 1, 2] - 21, info
    n = len(ev)
    if n % 5:
        raise ValueError(f"cannot segment {n} trials into runs")
    info["method"] = "equal_split_fallback"
    return np.arange(n) // (n // 5) + 1, ev[:, 2].copy(), info


TRIAL_STOP = (42, 31, 32, 33, 34, 12, 14, 15, 16, 21, 22, 23, 51)  # codes that end a trial's event span
CUE_IMPUTE_OFFSET = 563  # authors' event_correction: a lost cue tag is inserted 563 samples after mark 42


def trial_events(evr: np.ndarray, ev: np.ndarray, sf: float) -> list[dict]:
    """Per-trial event times relative to the published cue sample, plus attention-question info.

    A trial's span runs from its raw cue tag (31-34) to the next trial-start / run-boundary code. Where
    the raw cue tag is missing (the authors' events_analysis.event_correction then inserted it 563
    samples after the fixation mark 42), the span starts at that 42 mark. A question is detected by its
    trigger 17 or, when that trigger was lost, by an answer trigger (61-64) inside the span; a question
    without an answer trigger keeps answer_correct = NaN."""
    s, c = evr[:, 0], evr[:, 2]
    tag_idx = np.where(np.isin(c, [31, 32, 33, 34]))[0]
    by_sample = {int(s[i]): i for i in tag_idx}
    out = []
    for samp, cls in zip(ev[:, 0], ev[:, 1]):
        r = {"t_fix_s": np.nan, "t_action_s": np.nan, "t_relax_s": np.nan, "t_rest_s": np.nan,
             "question_after": False, "question_trigger": False, "answer_correct": np.nan,
             "raw_tag_found": False}
        i = by_sample.get(int(samp))
        if i is not None:
            r["raw_tag_found"] = True
            if i > 0 and c[i - 1] == 42:
                r["t_fix_s"] = float((s[i - 1] - samp) / sf)
        else:
            j = np.where((c == 42) & (s <= samp) & (s >= samp - 2 * CUE_IMPUTE_OFFSET))[0]
            if not len(j):
                out.append(r)
                continue
            i = int(j[-1])
            r["t_fix_s"] = float((s[i] - samp) / sf)
        stop = next((m for m in range(i + 1, len(c)) if c[m] in TRIAL_STOP), len(c))
        for m in range(i + 1, stop):
            key = {44: "t_action_s", 45: "t_relax_s", 46: "t_rest_s"}.get(int(c[m]))
            if key and np.isnan(r[key]):
                r[key] = float((s[m] - samp) / sf)
        span = c[i + 1 : stop]
        ans = [int(x) for x in span if 61 <= x <= 64]
        r["question_trigger"] = bool((span == 17).any())
        r["question_after"] = bool(r["question_trigger"] or ans)
        if ans:
            r["answer_correct"] = float(ans[0] - 61 == int(cls))
        out.append(r)
    return out


def power_windowed(x: np.ndarray, fc: int, wlen: float, wstep: float, tmin: float, tmax: float):
    """Exact re-implementation of the authors' lib/data_processing.calculate_power_windowed."""
    initial, last = round(tmin * fc), round(tmax * fc)
    L, S = round(fc * wlen), round(fc * wstep)
    power, final = [], 0
    while final <= last:
        final = initial + L
        cut = x[initial:final]
        power.append(np.sum(cut**2) / cut.size)
        initial += S
    return float(np.mean(power)), float(np.std(power))


def nieto_emg_flags(trial78: np.ndarray, base78: np.ndarray) -> tuple[np.ndarray, dict]:
    """Authors' single-threshold EMG control (paper 'Electromyography control', EMG_Control.py).

    EXG7/EXG8 band-passed 1-20 Hz (MNE FIR, as Epochs.filter), rectified; mean power of 0.5-s
    windows (0.05-s step) in the action interval (1.0-3.5 s from epoch start) compared with
    mean + 3 SD of the same windowed power over the 15-s session baseline; a trial is tagged
    if EXG7 or EXG8 exceeds its threshold. (Authors tagged only non-pronounced trials.)
    """
    import mne

    tb = mne.filter.filter_data(base78.astype(np.float64), SF, 1.0, 20.0, pad="edge", verbose="ERROR")
    tt = mne.filter.filter_data(trial78.astype(np.float64), SF, 1.0, 20.0, pad="edge", verbose="ERROR")
    thr = []
    for ch in range(2):
        m, sd = power_windowed(np.abs(tb[ch]), 256, 0.5, 0.05, 0, 15)
        thr.append(m + 3 * sd)
    pw = np.array([[power_windowed(np.abs(tt[i, ch]), 256, 0.5, 0.05, 1, 3.5)[0] for ch in range(2)]
                   for i in range(len(tt))])
    return (pw[:, 0] > thr[0]) | (pw[:, 1] > thr[1]), {"threshold_uV2": thr}


def band_logpow(x: np.ndarray, i0: int, i1: int, f0: float, f1: float) -> np.ndarray:
    """log10 mean power spectral density (uV^2/Hz) in [f0, f1] Hz over samples i0:i1 (Hann)."""
    seg = np.asarray(x[..., i0:i1], dtype=np.float64)
    seg = seg - seg.mean(-1, keepdims=True)
    w = np.hanning(seg.shape[-1])
    F = np.fft.rfft(seg * w, axis=-1)
    f = np.fft.rfftfreq(seg.shape[-1], 1 / SF)
    m = (f >= f0) & (f <= f1)
    return np.log10((np.abs(F[..., m]) ** 2).mean(-1) * 2 / (SF * (w**2).sum()) + 1e-30)


def blink_detect(veog: np.ndarray) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Blink-like VEOG deflections: 15-Hz low-pass, positive peaks with prominence >= 75 uV and
    half-prominence width 40-600 ms. Returns per row (peak sample idx, prominence uV, width s)."""
    from scipy import signal

    sos = signal.butter(4, 15, "low", fs=SF, output="sos")
    y = signal.sosfiltfilt(sos, np.asarray(veog, dtype=np.float64), axis=-1)
    out = []
    for row in y:
        pk, pr = signal.find_peaks(row, prominence=75, width=(0.04 * SF, 0.6 * SF), rel_height=0.5)
        out.append((pk, pr["prominences"], pr["widths"] / SF))
    return out


def cohen_d(a: np.ndarray, b: np.ndarray) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3:
        return float("nan")
    sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return float((a.mean() - b.mean()) / sp) if sp > 0 else float("nan")


def eog_polarity(eeg: np.ndarray, exg: np.ndarray, chm: dict) -> dict:
    """Data-driven check of which EXG electrode sits where (EEG must be non-ICA).

    Vertical: r(Fpz, EXG6 - EXG5) > 0 means EXG6 behaves as the supraorbital electrode
    (blinks/upward gaze are positive at Fpz and above the eye, negative below it); also the
    mean EXG5/EXG6 deflection at Fpz-detected blinks. Horizontal: partial correlation of
    (F7 - F8) with (EXG3 - EXG4) after regressing out the vertical signals (VEOG, Fpz);
    > 0 means EXG3 is the left-temple electrode. Signals band-passed 0.5-15 Hz per epoch.
    eeg: [n, 128, T] in EEG_NAMES order; exg: [n, 8, T] (EXG1..EXG8).
    """
    from scipy import signal

    sos = signal.butter(4, [0.5, 15], "band", fs=SF, output="sos")

    def g(x):
        return signal.sosfiltfilt(sos, np.asarray(x, dtype=np.float64), axis=-1)

    nb = chm["nearest_biosemi"]
    fpz = g(eeg[:, EEG_NAMES.index(nb["Fpz"]["biosemi"])])
    f7 = g(eeg[:, EEG_NAMES.index(chm["inv_extra"]["F7"])])
    f8 = g(eeg[:, EEG_NAMES.index(chm["inv_extra"]["F8"])])
    e = g(exg[:, 2:6])  # EXG3..EXG6
    v = e[:, 3] - e[:, 2]  # EXG6 - EXG5
    h = e[:, 0] - e[:, 1]  # EXG3 - EXG4
    r_v = float(np.corrcoef(fpz.ravel(), v.ravel())[0, 1])
    Z = np.c_[v.ravel(), fpz.ravel(), np.ones(v.size)]

    def resid(y):
        return y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]

    r_h = float(np.corrcoef(resid((f7 - f8).ravel()), resid(h.ravel()))[0, 1])
    amps = []
    for i in range(len(fpz)):
        pk, _ = signal.find_peaks(fpz[i], prominence=80, width=(0.04 * SF, 0.6 * SF))
        for p in pk[(pk > 80) & (pk < fpz.shape[1] - 5)]:
            amps.append([fpz[i, p] - fpz[i, p - 77 : p - 51].mean()]
                        + [e[i, k, p] - e[i, k, p - 77 : p - 51].mean() for k in (2, 3)])
    amps = np.array(amps) if amps else np.zeros((0, 3))
    return {"r_fpz_vs_EXG6_minus_EXG5": r_v, "partial_r_F7mF8_vs_EXG3_minus_EXG4": r_h,
            "n_fpz_blinks": int(len(amps)),
            "blink_locked_uV": {"Fpz": float(amps[:, 0].mean()), "EXG5": float(amps[:, 1].mean()),
                                "EXG6": float(amps[:, 2].mean())} if len(amps) else None}


def decide_signs(task_ev: dict, base_ev: dict, thr: float = 0.3) -> dict:
    """Signs s_v, s_h so that VEOG = s_v*(EXG6-EXG5) is supra-minus-infraorbital and
    HEOG = s_h*(EXG3-EXG4) is left-minus-right temple. Task epochs (~15 min of data) decide
    when |r| >= thr, else the 15-s baseline, else the default (+1: EXG6 above, EXG3 left)."""
    out = {}
    for key, name in (("r_fpz_vs_EXG6_minus_EXG5", "veog"), ("partial_r_F7mF8_vs_EXG3_minus_EXG4", "heog")):
        rt, rb = task_ev[key], base_ev[key]
        if abs(rt) >= thr:
            s, src = (1 if rt > 0 else -1), "task_epochs"
        elif abs(rb) >= thr:
            s, src = (1 if rb > 0 else -1), "baseline"
        else:
            s, src = 1, "ambiguous_default"
        out[name] = {"sign": s, "source": src, "r_task": rt, "r_baseline": rb}
    out["veog_def"] = "EXG6-EXG5" if out["veog"]["sign"] > 0 else "EXG5-EXG6"
    out["heog_def"] = "EXG3-EXG4" if out["heog"]["sign"] > 0 else "EXG4-EXG3"
    return out


# ----------------------------------------------------------------------------- per session
def process_session(subject: str, session: str, listing: dict[str, int], chm: dict) -> dict:
    """Convert one session: task epochs + resting pseudo-trials, rows, QC and verification."""
    import mne

    mne.set_log_level("ERROR")
    stem = f"{subject}_{session}"
    rel_dir = f"derivatives/{subject}/{session}"
    files = []
    for suf in ["eeg-epo.fif", "exg-epo.fif", "baseline-epo.fif", "events.dat"]:
        rel = f"{rel_dir}/{stem}_{suf}"
        files.append(dict(fetch(rel, listing[rel]), persisted=True))
    vol.commit()
    d = RAW_ROOT / rel_dir
    ev = parse_events_dat(d / f"{stem}_events.dat")
    eeg = mne.read_epochs(d / f"{stem}_eeg-epo.fif", preload=True)
    exg = mne.read_epochs(d / f"{stem}_exg-epo.fif", preload=True)
    base = mne.read_epochs(d / f"{stem}_baseline-epo.fif", preload=True)
    for ep in (eeg, exg):
        assert ep.info["sfreq"] == SF and abs(ep.tmin - TMIN) < 1e-9 and len(ep.times) == NT
        assert np.array_equal(ep.events[:, [0, 2]], ev[:, [0, 1]] + [0, 31]), "fif events != events.dat"
    assert sorted(eeg.ch_names) == sorted(EEG_NAMES) and exg.ch_names == EXG
    assert base.info["sfreq"] == SF and len(base) == 1 and base.tmin == 0
    assert set(ev[:, 3]) == {int(session[-1])}
    n = len(ev)
    Xe = eeg.get_data(picks=EEG_NAMES) * 1e6  # authors' ICA-cleaned EEG
    Xx = exg.get_data(picks=EXG) * 1e6
    Xb = base.get_data()[0] * 1e6  # [137, n_base] incl. Status (ignored)
    bi = [base.ch_names.index(c) for c in EEG_NAMES]
    bx = [base.ch_names.index(c) for c in EXG]
    base_sample = int(base.events[0, 0])
    del eeg, exg

    # ---- raw BDF: triggers, pipeline reproduction, ICA back-projection
    bdf_rel = f"{subject}/{session}/eeg/{stem}_task-innerspeech_eeg.bdf"
    fb = fetch(bdf_rel, listing[bdf_rel], root=TMP_ROOT)
    files.append(dict(fb, persisted=False))
    path = TMP_ROOT / bdf_rel
    hdr = bdf_header(path)
    raw = mne.io.read_raw_bdf(path, preload=True, verbose="ERROR")
    sfr = float(raw.info["sfreq"])
    evr = raw_events(raw, subject, session)
    AUX.joinpath("raw_events").mkdir(parents=True, exist_ok=True)
    np.savetxt(AUX / "raw_events" / f"{stem}_raw_events.tsv", np.c_[evr[:, 0], evr[:, 0] / sfr, evr[:, 2]],
               fmt=["%d", "%.6f", "%d"], delimiter="\t", header="sample_1024hz\ttime_s\tcode", comments="")
    codes, counts = np.unique(evr[:, 2], return_counts=True)
    tags = evr[np.isin(evr[:, 2], [31, 32, 33, 34])]
    run, instr, run_info = segment_runs(evr, ev)
    tev = trial_events(evr, ev, sfr)
    # reproduce InnerSpeech_preprocessing.py (verified exact in the probe) on the raw file
    raw.set_eeg_reference(ref_channels=["EXG1", "EXG2"], verbose="ERROR")
    raw.notch_filter(freqs=50, verbose="ERROR")
    raw.filter(0.5, 100, verbose="ERROR")
    ev_mne = np.c_[ev[:, 0], np.zeros(n, int), ev[:, 1] + 31]
    kw = dict(event_id=TAG_ID, tmin=-0.5, tmax=4, preload=True, detrend=0, decim=4,
              on_missing="warn", verbose="ERROR")
    my_x = mne.Epochs(raw, ev_mne, picks=EXG, **kw).get_data() * 1e6
    my_e = mne.Epochs(raw, ev_mne, picks=EEG_NAMES, baseline=None, **kw).get_data() * 1e6
    my_b = mne.Epochs(raw, base.events, event_id=dict(Baseline=13), tmin=0, tmax=float(base.tmax),
                      picks="all", preload=True, detrend=0, decim=4, baseline=None,
                      verbose="ERROR").get_data()[0] * 1e6
    del raw
    path.unlink()

    def rel(a, b):
        return float(np.linalg.norm(a - b) / np.linalg.norm(b))

    repro = {"exg_rel_err": rel(my_x, Xx), "baseline_eeg_rel_err": rel(my_b[bi], Xb[bi]),
             "baseline_exg_rel_err": rel(my_b[bx], Xb[bx]), "eeg_noica_vs_published_rel_diff": rel(my_e, Xe)}
    A = my_e.transpose(0, 2, 1).reshape(-1, 128)
    B = Xe.transpose(0, 2, 1).reshape(-1, 128)
    A1 = np.c_[A, np.ones(len(A))]
    W, *_ = np.linalg.lstsq(A1, B, rcond=None)
    P, bvec = W[:-1].T, W[-1]  # published = P @ non-ICA + b
    resid = float(np.linalg.norm(B - A1 @ W) / np.linalg.norm(B))
    sv = np.linalg.svd(np.eye(128) - P, compute_uv=False)
    n_removed = int((sv > 1e-3).sum())
    pol_task = eog_polarity(my_e, Xx, chm)
    pol_base = eog_polarity(Xb[bi][None], Xb[bx][None], chm)
    signs = decide_signs(pol_task, pol_base)
    s_v, s_h = signs["veog"]["sign"], signs["heog"]["sign"]
    del A, B, A1, my_e
    AUX.joinpath("ica_projection").mkdir(parents=True, exist_ok=True)
    np.savez(AUX / "ica_projection" / f"{stem}_ica_projection.npz", P=P, b=bvec, ch_names=np.array(EEG_NAMES),
             rel_residual=resid, n_removed=n_removed)

    # ---- task rows
    rows = []
    soa = np.r_[np.nan, np.diff(ev[:, 0]) / 1024.0]
    run_pos = np.zeros(n, int)
    for r in np.unique(run):
        run_pos[run == r] = np.arange(1, (run == r).sum() + 1)
    n_base = Xb.shape[1]
    n_seg = n_base // NT
    off0 = (n_base - n_seg * NT) // 2  # centre the segments in the 15-s baseline
    q_prev = np.r_[False, np.array([t["question_after"] for t in tev])[:-1]] & np.r_[False, run[1:] == run[:-1]]
    for i in range(n):
        cls, cond_auth = int(ev[i, 1]), int(ev[i, 2])
        ci = int(instr[i])
        mismatch = ci != cond_auth
        rows.append({
            "subject": subject, "session": session, "run": str(int(run[i])), "trial_in_run": int(run_pos[i]),
            "order_in_session": n_seg + i, "onset_s": float(ev[i, 0] / 1024.0),
            "condition": CANON[COND_NATIVE[ci]], "label": LABELS[cls], "cue": f"triangle_{GLOSS[cls]}",
            "bad": bool(mismatch),
            "bad_reason": ("condition_relabeled_by_authors: participant reported performing the visualized "
                           "task in this run announced as inner speech" if mismatch else ""),
            "gloss": GLOSS[cls], "condition_native": COND_NATIVE[ci],
            "condition_authors": CANON[COND_NATIVE[cond_auth]], "task_trial_index": i,
            "raw_sample": int(ev[i, 0]), "run_source": run_info["method"],
            "t_fix_s": tev[i]["t_fix_s"], "t_action_s": tev[i]["t_action_s"],
            "t_relax_s": tev[i]["t_relax_s"], "t_rest_s": tev[i]["t_rest_s"],
            "soa_prev_s": float(soa[i]), "question_after": bool(tev[i]["question_after"]),
            "after_question": bool(q_prev[i]), "answer_correct": tev[i]["answer_correct"],
            "eeg_ica": "authors", "heog_def": signs["heog_def"], "veog_def": signs["veog_def"],
            "cue_trigger_missing": not tev[i]["raw_tag_found"],
        })
    flags, emg_info = nieto_emg_flags(Xx[:, 6:8], Xb[bx][6:8])
    for i in range(n):
        rows[i]["emg_flag_nieto"] = bool(flags[i])

    # ---- resting-baseline pseudo-trials (ICA back-projection applied, EXG baseline-corrected)
    rest_e, rest_x, rest_rows, rest_noica = [], [], [], []
    for k in range(n_seg):
        o = off0 + k * NT
        seg = Xb[bi, o : o + NT]
        seg = seg - seg.mean(-1, keepdims=True)  # authors' Epochs(detrend=0) before ICA
        rest_noica.append(seg)
        rest_e.append(P @ seg + bvec[:, None])
        sx = Xb[bx, o : o + NT]
        rest_x.append(sx - sx[:, : idx(0.0) + 1].mean(-1, keepdims=True))  # like baseline=(None, 0)
        zero = base_sample + 4 * (o + idx(0.0))
        flagged = (subject, session) in AUTHOR_BAD_BASELINES
        rest_rows.append({
            "subject": subject, "session": session, "run": "0", "trial_in_run": k + 1, "order_in_session": k,
            "onset_s": float(zero / 1024.0), "condition": "rest", "label": "", "cue": "none",
            "bad": flagged,
            "bad_reason": "baseline_highly_contaminated (authors' visual inspection, paper Data Records)" if flagged else "",
            "gloss": "", "condition_native": "baseline", "condition_authors": "rest", "task_trial_index": -1,
            "raw_sample": int(zero), "run_source": "baseline_event_13", "t_fix_s": np.nan, "t_action_s": np.nan,
            "t_relax_s": np.nan, "t_rest_s": np.nan, "soa_prev_s": np.nan, "question_after": False,
            "after_question": False, "answer_correct": np.nan, "eeg_ica": "reconstructed_projection",
            "emg_flag_nieto": False, "heog_def": signs["heog_def"], "veog_def": signs["veog_def"],
            "cue_trigger_missing": False,
        })
    # ---- assemble X (rest first: the baseline precedes run 1)
    E = np.concatenate([np.array(rest_e).reshape(-1, 128, NT), Xe]) if n_seg else Xe
    Xg = np.concatenate([np.array(rest_x).reshape(-1, 8, NT), Xx]) if n_seg else Xx
    der = np.stack([s_h * (Xg[:, 2] - Xg[:, 3]), s_v * (Xg[:, 5] - Xg[:, 4]), Xg[:, 6] - Xg[:, 7]], 1)
    X = np.concatenate([E, Xg, der], 1).astype(np.float32)
    # blink artefact in frontal EEG: ICA-cleaned vs raw baseline (validates the projection)
    fr = [EEG_NAMES.index(chm["nearest_biosemi"][t]["biosemi"]) for t in ("Fp1", "Fpz", "Fp2")]

    def corr(a, b):
        a, b = np.ravel(a), np.ravel(b)
        return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")

    veog_rest = s_v * (np.array(rest_x)[:, 5] - np.array(rest_x)[:, 4]) if n_seg else np.zeros((0, NT))
    rest_corr = {
        "veog_vs_frontal_r_rest_noica": corr(np.array(rest_noica)[:, fr].mean(1), veog_rest) if n_seg else None,
        "veog_vs_frontal_r_rest_projected": corr(np.array(rest_e)[:, fr].mean(1), veog_rest) if n_seg else None,
        "rest_eeg_var_removed_frac": float(1 - np.var(np.array(rest_e)) / np.var(np.array(rest_noica))) if n_seg else None,
    }
    # ---- label order per run
    lab = ev[:, 1]
    lo = []
    for r in np.unique(run):
        L = lab[run == r]
        cnt = np.bincount(L, minlength=4)
        N = len(L)
        lo.append({"run": int(r), "n": int(N), "counts": cnt.tolist(), "balanced": bool(cnt.min() == cnt.max()),
                   "repeats": int((L[1:] == L[:-1]).sum()),
                   "expected_balanced_shuffle": float((cnt * (cnt - 1)).sum() / (N * (N - 1)) * (N - 1)),
                   "expected_iid": float(((cnt / N) ** 2).sum() * (N - 1))})
    timing = {}
    for key in ("t_fix_s", "t_action_s", "t_relax_s", "t_rest_s"):
        v = np.array([t[key] for t in tev], float)
        timing[key] = {"median": float(np.nanmedian(v)), "min": float(np.nanmin(v)), "max": float(np.nanmax(v)),
                       "n_missing": int(np.isnan(v).sum())}
    q = [t for t in tev if t["question_after"]]
    found = np.array([t["raw_tag_found"] for t in tev])
    sess_no = int(session[-1])
    snum = int(subject[-2:])
    info = {
        "n_task": n, "n_rest": n_seg, "bdf": {k: hdr[k] for k in ("duration_s", "n_signals", "record_duration_s")},
        "bdf_prefilter_set": sorted(set(hdr["prefilter"])), "raw_sfreq": sfr,
        "raw_event_counts": {int(a): int(b) for a, b in zip(codes, counts)},
        "raw_tags_equal_events_dat": bool(len(tags) == n and np.array_equal(tags[:, 0], ev[:, 0])
                                          and np.array_equal(tags[:, 2] - 31, ev[:, 1])),
        "raw_tags_match_where_present": bool(len(tags) == int(found.sum()) and np.array_equal(
            tags[:, 0], ev[found, 0]) and np.array_equal(tags[:, 2] - 31, ev[found, 1])),
        "n_trials_without_raw_tag": int((~found).sum()),
        "trials_without_raw_tag": [
            {"task_trial_index": int(i), "raw_sample": int(ev[i, 0]), "label": LABELS[int(ev[i, 1])],
             "run": int(run[i]), "t_fix_s": tev[i]["t_fix_s"], "t_action_s": tev[i]["t_action_s"]}
            for i in np.where(~found)[0]],
        "runs": run_info, "run_sizes": np.bincount(run)[1:].tolist(),
        "instructed_condition_by_run": [COND_NATIVE[int(instr[run == r][0])] for r in np.unique(run)],
        "authors_condition_by_run": [sorted({COND_NATIVE[int(x)] for x in ev[run == r, 2]}) for r in np.unique(run)],
        "n_condition_mismatch": int((instr != ev[:, 2]).sum()),
        "timing_rel_cue_s": timing, "soa_s_pct": np.percentile(soa[1:], [0, 5, 50, 95, 100]).round(3).tolist(),
        "baseline": {"event13_sample": base_sample, "event13_s": base_sample / 1024.0, "n_samples": int(n_base),
                     "n_segments": n_seg, "first_segment_offset_s": off0 / SF,
                     "events_13_14_s": [round(float(x) / sfr, 3) for x in evr[np.isin(evr[:, 2], [13, 14]), 0]]},
        "questions": {"n": len(q), "n_wrong": int(sum(t["answer_correct"] == 0.0 for t in q)),
                      "n_no_answer": int(sum(bool(np.isnan(t["answer_correct"])) for t in q)),
                      "n_without_trigger_17": int(sum(not t["question_trigger"] for t in q)),
                      "n_raw_17": int((evr[:, 2] == 17).sum()),
                      "n_raw_answers": int(np.isin(evr[:, 2], [61, 62, 63, 64]).sum()),
                      "paper_table7": PAPER_QUESTIONS[snum][sess_no - 1]},
        "repro": repro, "ica": {"rel_residual": resid, "n_removed": n_removed, "sv_I_minus_P": sv[:8].round(3).tolist()},
        "rest_corr": rest_corr, "label_order_runs": lo,
        "eog_polarity": {"task_epochs_noica": pol_task, "baseline": pol_base, "decision": signs},
        "emg_nieto": {"n_flagged_all": int(flags.sum()),
                      "n_flagged_non_overt": int((flags & (ev[:, 2] != 0)).sum()),
                      "paper_table2": PAPER_EMG_TAGGED[snum][sess_no - 1], **emg_info},
    }
    return {"X": X, "rows": rest_rows + rows, "info": info, "files": files}


# ----------------------------------------------------------------------------- per subject
def subject_qc_and_verification(X: np.ndarray, df, chm: dict, t_action: float, t_relax: float) -> dict:
    """Adds QC columns to df (in place) and returns physiological verification statistics."""
    from scipy import signal
    from scipy.stats import mannwhitneyu

    ci = {c: i for i, c in enumerate(CH_NAMES)}
    eeg = slice(0, 128)
    cond = df["condition"].to_numpy()
    task = cond != "rest"
    # ---- QC columns
    df["eeg_absmax_uV"] = np.abs(X[:, eeg]).max(axis=(1, 2)).astype(float)
    df["eeg_sd_uV"] = np.median(X[:, eeg].std(-1), axis=1).astype(float)
    df["veog_ptp_uV"] = np.ptp(X[:, ci["VEOG"]], axis=-1).astype(float)
    df["heog_ptp_uV"] = np.ptp(X[:, ci["HEOG"]], axis=-1).astype(float)
    i_im0 = idx(0.55)
    i_im1 = i_im0 + 640  # 2.5 s inside the action interval (0.55-3.05 s)
    df["emg_lip_hf_logpsd_imagery"] = band_logpow(X[:, ci["EMG_lip"]], i_im0, i_im1, 60, 95)
    df["emg_lip_hf_logpsd_pre"] = band_logpow(X[:, ci["EMG_lip"]], idx(-0.5), idx(0.0), 60, 95)
    blinks = blink_detect(X[:, ci["VEOG"]])
    df["n_blinks"] = np.array([len(b[0]) for b in blinks], int)

    out: dict = {}
    # ---- (a) visual evoked response at posterior sites (O1, Oz, O2, PO7, PO8)
    post = [EEG_NAMES.index(chm["nearest_biosemi"][t]["biosemi"]) for t in ("O1", "Oz", "O2", "PO7", "PO8")]
    xp = X[task][:, post].astype(np.float64).mean(1)
    xp = xp - xp[:, idx(-0.2) : idx(0.0) + 1].mean(1, keepdims=True)
    erp = xp.mean(0)
    tt = TMIN + np.arange(NT) / SF

    def peak(sig, t0, t1, sign):
        a, b = idx(t0), idx(t1) + 1
        j = int(np.argmax(sign * sig[a:b]))
        return {"lat_s": float(tt[a + j]), "amp_uV": float(sig[a + j])}

    p1, n1 = peak(erp, 0.06, 0.14, 1), peak(erp, 0.12, 0.24, -1)

    def win_t(lat):
        w = xp[:, idx(lat - 0.02) : idx(lat + 0.02) + 1].mean(1)
        return float(w.mean() / (w.std(ddof=1) / np.sqrt(len(w))))

    base_sd = float(erp[idx(-0.2) : idx(0.0) + 1].std())
    out["vep"] = {
        "channels": [EEG_NAMES[i] for i in post], "n_trials": int(task.sum()),
        "P1": p1, "N1": n1, "P1_N1_uV": p1["amp_uV"] - n1["amp_uV"],
        "N1_single_trial_t": win_t(n1["lat_s"]), "P1_single_trial_t": win_t(p1["lat_s"]),
        "erp_baseline_sd_uV": base_sd,
        "offset_P1": peak(erp, t_action + 0.06, t_action + 0.16, 1),
        "offset_N1": peak(erp, t_action + 0.12, t_action + 0.26, -1),
        "relax_P": peak(erp, t_relax + 0.06, t_relax + 0.30, 1),
        "relax_N": peak(erp, t_relax + 0.06, t_relax + 0.30, -1),
        "erp_post_by_condition_4samp": {c: xp[cond[task] == c].mean(0)[::4].round(3) for c in CONDITIONS[:3]},
    }
    ga = X[task][:, eeg].mean(0, dtype=np.float64)
    ga = ga - ga[:, idx(-0.2) : idx(0.0) + 1].mean(1, keepdims=True)
    gfp = (ga - ga.mean(0)).std(0)
    out["vep"]["gfp_peak"] = peak(gfp, 0.05, 0.25, 1)
    out["vep"]["gfp_prestim_mean"] = float(gfp[idx(-0.2) : idx(0.0) + 1].mean())
    # ---- (b) EMG / high-frequency power, overt vs imagined, imagery window and pre-cue window
    sites = {"EMG_lip": ci["EMG_lip"], "EXG7": ci["EXG7"], "EXG8": ci["EXG8"], "VEOG": ci["VEOG"],
             "HEOG": ci["HEOG"]}
    for t in ("T7", "T8", "FC5", "FC6", "C3", "C4", "Cz", "Oz"):
        sites[f"EEG_{t}~{chm['nearest_biosemi'][t]['biosemi']}"] = EEG_NAMES.index(chm["nearest_biosemi"][t]["biosemi"])
    names = list(sites)
    lp_im = band_logpow(X[:, [sites[k] for k in names]], i_im0, i_im1, 60, 95)
    lp_pre = band_logpow(X[:, [sites[k] for k in names]], idx(-0.5), idx(0.0), 60, 95)
    emg = {}
    for j, k in enumerate(names):
        r = {}
        for tag, lp in (("imagery", lp_im[:, j]), ("pre", lp_pre[:, j])):
            med = {c: float(np.median(lp[cond == c])) for c in CONDITIONS if (cond == c).any()}
            r[tag] = {"median_log10psd": med,
                      "ratio_overt_imagined": float(10 ** (med["overt"] - med["imagined"])),
                      "ratio_visual_imagined": float(10 ** (med["visual_imagery"] - med["imagined"])),
                      "auc_overt_vs_imagined": float(mannwhitneyu(lp[cond == "overt"], lp[cond == "imagined"]).statistic
                                                     / ((cond == "overt").sum() * (cond == "imagined").sum()))}
            if "rest" in med:
                r[tag]["ratio_imagined_rest"] = float(10 ** (med["imagined"] - med["rest"]))
        emg[k] = r
    out["emg_60_95Hz"] = emg
    sos = signal.butter(4, [60, 95], "band", fs=SF, output="sos")
    env = signal.sosfiltfilt(sos, X[:, ci["EMG_lip"]].astype(np.float64), axis=-1) ** 2
    out["emg_lip_envelope_log10_by_condition_16samp"] = {
        c: np.log10(env[cond == c].mean(0)[: (NT // 16) * 16].reshape(-1, 16).mean(1)).round(3)
        for c in CONDITIONS if (cond == c).any()}
    # ---- (c) eyes: blinks and direction-locked deflections
    wins = {"baseline": (-0.5, 0.0), "cue": (0.0, t_action), "imagery": (t_action, t_relax), "relax": (t_relax, 4.0),
            "whole": (-0.5, 4.0)}
    bl = {}
    for c in CONDITIONS:
        m = np.where(cond == c)[0]
        if not len(m):
            continue
        rates = {}
        for w, (a, b) in wins.items():
            cnt = sum(int(((TMIN + blinks[i][0] / SF >= a) & (TMIN + blinks[i][0] / SF < b)).sum()) for i in m)
            rates[w] = cnt / (len(m) * (b - a))
        prom = np.concatenate([blinks[i][1] for i in m]) if len(m) else np.array([])
        wid = np.concatenate([blinks[i][2] for i in m]) if len(m) else np.array([])
        bl[c] = {"n_epochs": int(len(m)), "frac_epochs_with_blink": float(np.mean([len(blinks[i][0]) > 0 for i in m])),
                 "rate_per_s": rates, "n_blinks": int(len(prom)),
                 "median_prominence_uV": float(np.median(prom)) if len(prom) else None,
                 "median_width_ms": float(1000 * np.median(wid)) if len(wid) else None}
    out["blinks"] = bl
    fr = [EEG_NAMES.index(chm["nearest_biosemi"][t]["biosemi"]) for t in ("Fp1", "Fpz", "Fp2")]
    has_b = task & (df["n_blinks"].to_numpy() > 0)
    if has_b.sum() >= 3:
        a = X[has_b][:, fr].astype(np.float64).mean(1).ravel()
        b = X[has_b][:, ci["VEOG"]].astype(np.float64).ravel()
        out["veog_vs_frontal_r_task_blink_epochs"] = float(np.corrcoef(a, b)[0, 1])
    # low-frequency (0.5-4 Hz) power: VEOG vs EMG_lip vs EEG Cz, whole epoch
    lf = band_logpow(X[:, [ci["VEOG"], ci["HEOG"], ci["EMG_lip"], EEG_NAMES.index("A1")]], 0, NT, 0.5, 4.0)
    out["lowfreq_0.5_4Hz_median_log10psd"] = dict(zip(["VEOG", "HEOG", "EMG_lip", "EEG_Cz~A1"],
                                                      np.median(lf[task], 0).round(3)))
    lab = df["label"].to_numpy()
    eye = {}
    for c in CONDITIONS[:3]:
        r = {}
        for w, (a, b) in (("cue", (0.1, t_action)), ("imagery", (t_action, t_relax))):
            h = X[:, ci["HEOG"], idx(a) : idx(b)].astype(np.float64).mean(-1)
            v = X[:, ci["VEOG"], idx(a) : idx(b)].astype(np.float64).mean(-1)
            m = cond == c
            r[w] = {"heog_d_right_minus_left": cohen_d(h[m & (lab == "derecha")], h[m & (lab == "izquierda")]),
                    "heog_mean_uV_right": float(h[m & (lab == "derecha")].mean()),
                    "heog_mean_uV_left": float(h[m & (lab == "izquierda")].mean()),
                    "veog_d_up_minus_down": cohen_d(v[m & (lab == "arriba")], v[m & (lab == "abajo")]),
                    "veog_mean_uV_up": float(v[m & (lab == "arriba")].mean()),
                    "veog_mean_uV_down": float(v[m & (lab == "abajo")].mean())}
        eye[c] = r
    out["eye_direction"] = eye
    return out


@app.function(image=image, volumes={VOL: vol}, **WORKER)
def ingest_subject(subject: str) -> dict:
    import pandas as pd

    t0 = time.time()
    listing = {**list_s3(f"{DS}/derivatives/{subject}/"), **list_s3(f"{DS}/{subject}/")}
    chm = chmap()
    Xs, rows, infos, files = [], [], {}, []
    for session in SESSIONS:
        res = process_session(subject, session, listing, chm)
        Xs.append(res["X"])
        rows += res["rows"]
        infos[session] = res["info"]
        files += res["files"]
    X = np.concatenate(Xs)
    del Xs
    df = pd.DataFrame(rows)
    t_action = float(np.nanmedian(df["t_action_s"]))
    t_relax = float(np.nanmedian(df["t_relax_s"]))
    ver = subject_qc_and_verification(X, df, chm, t_action, t_relax)
    from sdx.schema import make_trial_uid

    df.insert(0, "trial_uid", [make_trial_uid(DS, s, se, r, k) for s, se, r, k in
                               zip(df["subject"], df["session"], df["run"], df["trial_in_run"])])
    assert np.isfinite(X).all()
    STAGE.mkdir(parents=True, exist_ok=True)
    np.save(STAGE / f"{subject}.npy", X)
    df.to_parquet(STAGE / f"{subject}_trials.parquet", index=False)
    vol.commit()
    counts = df.groupby(["session", "condition"]).size()
    out = _py({
        "subject": subject, "n_rows": int(len(df)), "shape": list(X.shape),
        "counts": {f"{a}|{b}": int(v) for (a, b), v in counts.items()},
        "sessions": infos, "verification": ver, "files": files, "elapsed_s": round(time.time() - t0, 1),
    })
    (STAGE / f"{subject}_result.json").write_text(json.dumps(out))  # lets finalize be re-run alone
    vol.commit()
    return out


# ----------------------------------------------------------------------------- finalize
def _agg(vals):
    v = np.array([x for x in vals if x is not None and not (isinstance(x, float) and math.isnan(x))], float)
    if not len(v):
        return None
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def build_meta(results: list[dict], chm: dict, packages: dict) -> tuple[dict, dict]:
    S = {(r["subject"], s): i for r in results for s, i in r["sessions"].items()}
    allt = {k: [i["timing_rel_cue_s"][k]["median"] for i in S.values()] for k in
            ("t_fix_s", "t_action_s", "t_relax_s", "t_rest_s")}
    tmed = {k: float(np.median(v)) for k, v in allt.items()}
    t_act, t_rel = round(tmed["t_action_s"], 2), round(tmed["t_relax_s"], 2)
    removed = [i["ica"]["n_removed"] for i in S.values()]
    exg_err = max(i["repro"]["exg_rel_err"] for i in S.values())
    base_err = max(max(i["repro"]["baseline_eeg_rel_err"], i["repro"]["baseline_exg_rel_err"]) for i in S.values())
    ica_res = max(i["ica"]["rel_residual"] for i in S.values())
    run_sizes = {f"{a}/{b}": i["run_sizes"] for (a, b), i in S.items()}
    run_order = {f"{a}/{b}": i["instructed_condition_by_run"] for (a, b), i in S.items()}
    nonstd_order = {k: v for k, v in run_order.items()
                    if v != ["pronounced", "inner", "inner", "visualized", "visualized"]}
    mism = {f"{a}/{b}": i["n_condition_mismatch"] for (a, b), i in S.items() if i["n_condition_mismatch"]}
    emg_ours = sum(i["emg_nieto"]["n_flagged_non_overt"] for i in S.values())
    emg_paper = sum(i["emg_nieto"]["paper_table2"] for i in S.values())
    # paper Table 7 method: questions = 17 triggers, a lost answer trigger counts as wrong
    q_ours = {f"{a}/{b}": [i["questions"]["n"] - i["questions"]["n_without_trigger_17"],
                           i["questions"]["n_wrong"] + i["questions"]["n_no_answer"]] for (a, b), i in S.items()}
    q_mismatch = {k: (v, list(S[tuple(k.split("/"))]["questions"]["paper_table7"])) for k, v in q_ours.items()
                  if v != list(S[tuple(k.split("/"))]["questions"]["paper_table7"])}
    q_noans = {f"{a}/{b}": i["questions"]["n_no_answer"] for (a, b), i in S.items() if i["questions"]["n_no_answer"]}
    q_no17 = {f"{a}/{b}": i["questions"]["n_without_trigger_17"] for (a, b), i in S.items()
              if i["questions"]["n_without_trigger_17"]}
    tags_ok = all(i["raw_tags_match_where_present"] for i in S.values())
    imputed = {f"{a}/{b}": [(x["task_trial_index"], x["label"]) for x in i["trials_without_raw_tag"]]
               for (a, b), i in S.items() if i["trials_without_raw_tag"]}
    n_imputed = sum(len(v) for v in imputed.values())
    short = [1000 * ((i["timing_rel_cue_s"]["t_action_s"]["median"] - i["timing_rel_cue_s"]["t_fix_s"]["median"])
                     - (x["t_action_s"] - x["t_fix_s"]))
             for i in S.values() for x in i["trials_without_raw_tag"] if np.isfinite(x["t_action_s"] - x["t_fix_s"])]
    short_txt = (f"in these trials the 42->44 interval is {min(short):.0f}-{max(short):.0f} ms shorter than the "
                 f"session median, so the true onset is uncertain by up to ~{max(short):.0f} ms" if short else
                 "no 42->44 interval available")
    pol = {f"{a}/{b}": i["eog_polarity"]["decision"] for (a, b), i in S.items()}
    v_def = sorted({d["veog_def"] for d in pol.values()})
    h_rev = [k for k, d in pol.items() if d["heog_def"] != "EXG3-EXG4"]
    v_rev = [k for k, d in pol.items() if d["veog_def"] != "EXG6-EXG5"]
    amb = [k for k, d in pol.items() if "ambiguous_default" in (d["veog"]["source"], d["heog"]["source"])]
    eog_note = (f"VEOG: EXG6 behaves as supraorbital (contrary to the paper text) in {len(pol) - len(v_rev)}/"
                f"{len(pol)} sessions (reversed: {v_rev or 'none'}); HEOG: EXG3 behaves as left temple in "
                f"{len(pol) - len(h_rev)}/{len(pol)} sessions (reversed: {h_rev or 'none'}); ambiguous evidence "
                f"(default used): {amb or 'none'}")
    del v_def
    ch_types = ["eeg"] * 128 + ["misc", "misc", "eog", "eog", "eog", "eog", "emg", "emg", "eog", "eog", "emg"]
    roles = {
        "EXG1": "left earlobe; reference electrode (after linked-ear re-referencing EXG1 = (L-R)/2 = -EXG2)",
        "EXG2": "right earlobe; reference electrode (= -EXG1 after re-referencing)",
        "EXG3": "temple, horizontal EOG (paper: left temple; data: left in most sessions, see "
                "verification.eog_polarity / heog_def) - referenced to linked earlobes, raw as published",
        "EXG4": "temple, horizontal EOG (paper: right temple) - referenced to linked earlobes, raw as published",
        "EXG5": "right eye, vertical EOG (paper text: above the eye; data: behaves as the INFRAorbital "
                "electrode - negative at blinks) - referenced to linked earlobes, raw as published",
        "EXG6": "right eye, vertical EOG (paper text: below the eye; data: behaves as the SUPRAorbital "
                "electrode - large positive blink peaks) - referenced to linked earlobes, raw as published",
        "EXG7": "over the superior right orbicularis oris (upper lip) - mouth EMG",
        "EXG8": "over the inferior right orbicularis oris (lower lip) - mouth EMG",
        "HEOG": "derived bipolar left-temple minus right-temple electrode (EXG3-EXG4, or EXG4-EXG3 where the "
                "data show the temples reversed; per-row column heog_def); positive = gaze to the left",
        "VEOG": "derived bipolar supraorbital minus infraorbital electrode (EXG6-EXG5 as determined from blink "
                "polarity; per-row column veog_def); blinks and upward gaze are positive",
        "EMG_lip": "derived bipolar EXG7 - EXG8 (upper minus lower lip, right orbicularis oris)",
    }
    windows = {"baseline": [-0.5, 0.0], "cue": [0.0, t_act], "imagery": [t_act, t_rel], "relax": [t_rel, 4.0]}
    notes = [
        "Time zero = cue trigger (codes 31-34) sent right after the Psychtoolbox flip that shows the direction "
        "triangle. Event times measured from the raw BDF triggers (median over all 30 sessions, relative to cue): "
        f"fixation circle on {tmed['t_fix_s']:+.3f} s, triangle off / action start {tmed['t_action_s']:+.3f} s, "
        f"circle turns blue / relax {tmed['t_relax_s']:+.3f} s, blank screen / rest {tmed['t_rest_s']:+.3f} s. "
        "The paper's nominal 0.5/2.5/1.0 s intervals are each ~0.03-0.05 s longer in reality (trigger pauses). "
        "'windows' use the measured values; per-trial values are in t_fix_s/t_action_s/t_relax_s/t_rest_s.",
        "The epoch ends at +4.0 s, i.e. ~0.13 s before the relax interval ends; the 'baseline' window "
        "[-0.5, 0] is the concentration interval (fixation circle visible since ~-0.55 s, no-blink instruction, "
        "cue expected) and contains the visual response to the circle onset - it is not a resting baseline.",
        f"EEG = authors' published ICA-cleaned EEG (extended infomax on the 128 EEG channels; components "
        f"correlated with EXG3..EXG8 removed). Re-running the authors' pipeline on the raw BDFs reproduces the "
        f"published EXG and baseline files to rel. error <= {max(exg_err, base_err):.1e}; the published task EEG equals "
        f"an affine spatial projection of the reproduced non-ICA EEG (rel. residual <= {ica_res:.1e}) that removes "
        f"{min(removed)}-{max(removed)} components per session (median {int(np.median(removed))}). Task EEG is therefore "
        "rank-deficient (128 minus removed components) and its eye/mouth artefacts are attenuated; EXG channels are NOT ICA-cleaned.",
        "Rest pseudo-trials (condition 'rest', run '0'): the authors' 15-s session baseline (participant told to relax "
        "and stay still; recorded before run 1 of every session) cut into 3 non-overlapping 4.5-s segments centred in "
        "the 15 s (first starts 0.746 s after baseline onset). EEG: per-segment DC removal then the session's "
        "recovered ICA projection (column eeg_ica='reconstructed_projection'), so rest and task EEG share preprocessing; "
        "EXG: baseline-corrected to the segment's first 0.5 s like task EXG. onset_s = pseudo time zero "
        "(segment start + 0.5 s). Caveats: no cue (no VEP), always at session start, different screen (text), "
        "blinking presumably allowed; rest vs task contrasts are confounded with all of these.",
        "Rest pseudo-trials of sub-03/ses-03 and sub-08/ses-02 are bad=True: the authors report these baselines as "
        "highly contaminated (visual inspection).",
        "sub-03 ses-01 run 3 was announced as inner speech (raw block code 22) but the participant reported performing "
        "the visualized task; the authors relabeled those 40 trials 'visualized'. Here condition = instructed "
        "('imagined'), condition_authors = 'visual_imagery', bad=True with bad_reason. sub-03 ses-03 used the run order "
        "pronounced, inner, inner, inner, visualized (as instructed, to rebalance).",
        f"Condition is blocked with a fixed run order (pronounced -> inner x2 -> visualized x2) in every session "
        f"(exceptions: {json.dumps(nonstd_order)}): condition is confounded with run position / time in session, "
        "fatigue and carry-over. All 3 sessions are on one day with self-paced breaks.",
        "Labels: each run is a shuffled, exactly balanced sequence (N_run/4 of each word, e.g. 10 per 40-trial run). "
        "Expected consecutive-repeat rate under such a shuffle is (n-1)/(N-1) (=0.231 for 40 trials), slightly below the "
        "i.i.d. value 0.25 used by validate_std. Within a run, late labels are partially predictable from earlier ones "
        "(the last trial is fully determined) - a sequential-context leak if decoders see label history.",
        "Cue = outline triangle pointing up/down/right/left around the central white fixation circle (paper: white "
        "triangle; the repo's MATLAB draws it in grey). Word identity is perfectly confounded with the cue's shape, "
        "spatial direction and any direction-related eye movement or attention (see verification eye_direction).",
        "Attention-control questions ('which was the last direction?', answered with arrow keys, visual feedback) "
        "followed some inner/visualized trials (question_after=True; after_question marks the next trial of the run). "
        "The MATLAB question routine blocks until an arrow key is pressed, so every question was answered. Questions "
        "are detected from raw triggers: code 17, or an answer code 61-64 when the 17 trigger was lost "
        f"({json.dumps(q_no17) if q_no17 else 'none'}); answer_correct = answered direction == label, NaN where the "
        f"answer trigger was lost ({json.dumps(q_noans) if q_noans else 'none'}). Counted the paper's way (17 triggers; "
        f"lost answer = wrong) the counts match paper Table 7 except {json.dumps(q_mismatch) if q_mismatch else 'none'} "
        "(ours, paper); in sub-03/ses-02 the paper's extra error matches its 4-codes-back answer check hitting a lost "
        "46 trigger (that answer, 64 after cue 34, is correct). "
        "sub-01 and sub-10 reported accidental key presses on the first two questions of session 1; sub-01 session 1 "
        "had 45 questions (reduced for later participants).",
        f"emg_flag_nieto re-implements the authors' EMG single-threshold control (EXG7/EXG8, 1-20 Hz, mean+3SD of the "
        f"session baseline); computed for all task trials. Non-overt trials flagged here: {emg_ours} (paper Table 2: "
        f"{emg_paper}). The authors' report.pkl (pickle) was not read. Flags are informational; bad is not set from them.",
        "Session 3 trial counts vary (100 for sub-01/03/08, 140 for sub-06, 200 otherwise): 5 runs of N/5 trials. "
        f"Run sizes: {json.dumps(run_sizes)}.",
        f"onset_s = events.dat sample / 1024 (raw BDF sample, 0 = file start). Every raw cue trigger (31-34) equals "
        f"the published event sample and label: {tags_ok}. {n_imputed} trials have NO raw cue trigger "
        f"({json.dumps(imputed)}; task_trial_index, label): the authors' events_analysis.event_correction inserted "
        f"the cue 563 samples (0.550 s) after the fixation mark 42 and gave it the label whose count was one short "
        f"in the session. Every run is exactly balanced with these labels, so the label is the only one "
        f"consistent with the design; {short_txt}. Flagged cue_trigger_missing=True, bad=False. Raw trigger "
        f"streams: aux/raw_events/*.tsv, extracted with the authors' settings (mne.find_events initial_event=True, "
        f"consecutive=True; sub-10/ses-01 also min_duration=0.002 s against a spurious trigger, as in their "
        f"data_extractions.py; BioSemi status code 65536 dropped). Isolated lost marks (42/44/45/46) leave NaN in "
        f"t_fix_s/t_action_s/t_relax_s/t_rest_s.",
        "Paper errata found: epochs have 1153 samples (paper says 1154); final rate is 256 Hz (paper text: 254 Hz); "
        "protocol-start code is 11 (Table 3 says 1); the repo's MATLAB protocol (T_Estimulo=2 s, 5-s baseline, black "
        "background) differs from the recordings and the paper (0.55-s cue, 15-s baseline, light-grey background).",
        "Channel positions: ch_pos are MNE biosemi128 template positions (head frame, m; spherical, r=95 mm) - not "
        "digitised. ch_std is the nearest 10-05 label on the spherical template (see README); exact 10-20 "
        "equivalents: A1=Cz, A19=Pz, A21=POz, A23=Oz, C17=Fpz, C21=Fz, C23=FCz, D19=C3, B22=C4, D23=T7, B26=T8, "
        "A15=O1, A28=O2, C29=Fp1, C16=Fp2, A10=PO7, B7=PO8. FC5/FC6 have no exact electrode (nearest D10/B29, ~4 deg).",
        f"EOG placement verified from data per session (reproduced non-ICA task EEG + EXG): {eog_note}. "
        "Raw EXG3..EXG8 are stored exactly as published; only the derived HEOG/VEOG apply the per-session "
        "assignment (columns heog_def / veog_def).",
        "Electrode impedance reported as '< 40 Ohm' in the paper (likely kOhm/offset); acquisition hardware low-pass "
        "208 Hz (BDF header 'HP: DC; LP: 208 Hz'), no hardware high-pass. Data above ~100 Hz are removed by the "
        "authors' 0.5-100 Hz FIR (transition to 125 Hz).",
        "QC columns (eeg_absmax_uV, eeg_sd_uV, veog_ptp_uV, heog_ptp_uV, n_blinks, emg_lip_hf_logpsd_imagery/pre) are "
        "computed on the stored arrays for convenience; no trial was dropped or flagged from them.",
    ]
    design = {
        "paradigm": "Visually cued Spanish direction words; per trial the participant repeatedly pronounced aloud "
                    "(overt), imagined saying in their own inner voice without articulating (imagined/inner speech), "
                    "or mentally moved the fixation circle in the cued direction (visual_imagery) during the action "
                    "interval; no rhythm cue (self-paced repetitions).",
        "label_set": LABELS, "gloss": dict(zip(LABELS, GLOSS)),
        "label_order": "Shuffled within each run with exact balance (each word N_run/4 times); not blocked. "
                       "Repeat-rate stats per session in verification.label_order.",
        "condition_blocking": "Blocked by run, fixed order every session: run 1 pronounced, runs 2-3 inner, runs "
                              "4-5 visualized (sub-03: see notes). Condition is confounded with time in session.",
        "run_conditions_instructed": run_order,
        "cue_modality": "visual, non-verbal: outline triangle pointing in the word's direction, ~0.55 s; the cue "
                        "identity equals the label (word, direction and cue shape are perfectly confounded).",
        "sessions_per_subject": 3, "sessions_same_day": True, "runs_per_session": 5,
        "baseline_recording": "15 s resting baseline at the start of each session (relax, stay still) -> "
                              "condition 'rest' pseudo-trials (3 x 4.5 s per session).",
        "attention_checks": "after random inner/visualized trials: report the last direction with arrow keys "
                            "(feedback shown). Not in pronounced runs.",
        "trial_timeline_measured_s": {k: round(v, 3) for k, v in tmed.items()},
        "trial_timeline_nominal_paper_s": {"t_fix_s": -0.5, "t_action_s": 0.5, "t_relax_s": 3.0, "t_rest_s": 4.0,
                                           "inter_trial_rest_s": [1.5, 2.0]},
        "windows_nominal_paper": {"baseline": [-0.5, 0.0], "cue": [0.0, 0.5], "imagery": [0.5, 3.0], "relax": [3.0, 4.0]},
        "participants": {s: {"sex": g, "age": a, "handedness": "right", "native_language": "Spanish"}
                         for s, (g, a) in PARTICIPANTS.items()},
        "ica_components_removed": {f"{a}/{b}": i["ica"]["n_removed"] for (a, b), i in S.items()},
        "eog_derivation_per_session": {k: {"heog": d["heog_def"], "veog": d["veog_def"]} for k, d in pol.items()},
    }
    files = [f for r in results for f in r["files"]]
    meta = {
        "title": "Thinking out loud: inner / pronounced / visualized Spanish direction words, BioSemi 128+8 "
                 "(OpenNeuro ds003626 'Inner Speech')",
        "source": {"url": f"https://openneuro.org/datasets/{DS}/versions/{VERSION}",
                   "s3": f"https://s3.amazonaws.com/openneuro.org/{DS}/",
                   "doi": f"10.18112/openneuro.{DS}.v{VERSION}", "paper_doi": "10.1038/s41597-022-01147-2",
                   "version": VERSION, "license": "CC0",
                   "citation": "Nieto N, Peterson V, Rufiner HL, Kamienkowski JE, Spies R. Thinking out loud, an "
                               "open-access EEG-based BCI dataset for inner speech recognition. Sci Data 9, 52 (2022).",
                   "code": "https://github.com/N-Nieto/Inner_Speech_Dataset"},
        "sfreq": SF, "tmin": TMIN, "n_times": NT,
        "time_zero": "visual cue onset (direction triangle appears; trigger 31-34)",
        "windows": windows,
        "epoch_events_s": {"fixation_on": round(tmed["t_fix_s"], 3), "cue_on": 0.0,
                           "cue_off_action_on": round(tmed["t_action_s"], 3),
                           "relax_on": round(tmed["t_relax_s"], 3), "relax_off_rest_on": round(tmed["t_rest_s"], 3)},
        "ch_names": CH_NAMES, "ch_types": ch_types,
        "ch_std": [chm["map"][c] for c in EEG_NAMES] + [None] * 11,
        "ch_std_angle_deg": [round(chm["angle_deg"][c], 2) for c in EEG_NAMES] + [None] * 11,
        "ch_pos": [chm["pos"][c] for c in EEG_NAMES] + [None] * 11,
        "ch_std_method": {
            "description": "spherical biosemi128 vs 10-05: realistic 10-05 template aligned (centre + rotation) to the "
                           "spherical easycap-M1 frame on the shared 10-10 labels, thin-plate-spline warped so those "
                           "labels coincide exactly, then nearest label by angle (ear/mastoid labels excluded)",
            "templates": chm["templates"],
            "template_note": "MNE 1.13 deprecates 'standard_1005' in favour of the identical 'colin27_1005'; the "
                             "code tries 'standard_1005' and falls back to 'colin27_1005' (value recorded here)",
            "n_anchor_labels": chm["n_anchor_labels"], "sphere_radius_m": chm["sphere_radius_m"],
            "angle_deg_median": float(np.median(list(chm["angle_deg"].values()))),
            "angle_deg_max": float(max(chm["angle_deg"].values())),
            "n_unique_labels": len(set(chm["map"].values())),
            "shared_labels": {lab: sorted(c for c, x in chm["map"].items() if x == lab)
                              for lab in sorted(set(chm["map"].values()))
                              if sum(x == lab for x in chm["map"].values()) > 1},
        },
        "ch_roles": roles, "nearest_biosemi_to_1005": chm["nearest_biosemi"],
        "montage_hints": {"eeg8_pilot": {t: chm["nearest_biosemi"][t]["biosemi"] for t in ("FC5", "FC6", "C3", "C4", "Cz")},
                          "posterior_vep": {t: chm["nearest_biosemi"][t]["biosemi"] for t in ("O1", "Oz", "O2", "PO7", "PO8")}},
        "units": "uV",
        "reference": "Linked earlobes: the authors re-referenced all EEG and EXG channels to the mean of EXG1 (left "
                     "earlobe) and EXG2 (right earlobe) (BioSemi CMS/DRL recording is reference-free). HEOG/VEOG/"
                     "EMG_lip are bipolar (reference-free).",
        "filters_applied": [
            "acquisition: BioSemi ActiveTwo, 1024 Hz, 24 bit, DC-coupled, hardware low-pass 208 Hz (BDF header)",
            "authors: re-reference to mean(EXG1, EXG2) (mne set_eeg_reference)",
            "authors: 50 Hz notch (mne notch_filter defaults: FIR, zero-phase, width 0.25 Hz)",
            "authors: band-pass 0.5-100 Hz (mne FIR firwin/hamming, zero-phase; transitions 0.5 Hz / 25 Hz)",
            "authors: epochs -0.5..4.0 s around cue trigger, decim=4 (1024 -> 256 Hz, no extra anti-alias filter)",
            "authors: EEG epochs DC-removed per epoch (detrend=0, baseline=None); EXG epochs DC-removed and "
            "baseline-corrected to mean(-0.5..0 s) (MNE default baseline)",
            "authors (EEG only): extended-infomax ICA, 128 components, components correlated with EXG3..EXG8 removed",
            "this pipeline: V -> uV, float64 -> float32; derived bipolar HEOG/VEOG/EMG_lip; no further filtering",
            "this pipeline (rest pseudo-trials only): segmenting, per-segment DC removal, recovered ICA projection "
            "(EEG); EXG baseline correction to the first 0.5 s",
        ],
        "conditions": CONDITIONS,
        "condition_map": CANON,
        "design": design,
        "notes": notes,
        "provenance": {
            "script": "datasets/ds003626/app.py",
            "raw_files": files,
            "raw_files_note": "derivatives persisted under /vol/raw/ds003626/derivatives; BDFs (persisted=False) were "
                              "downloaded to ephemeral disk for trigger timing, pipeline reproduction and ICA recovery. "
                              "*_report.pkl (pickles) were never downloaded or read.",
            "aux": {"ica_projection": "aux/ica_projection/<sub>_<ses>_ica_projection.npz (P, b: published = P @ nonICA + b)",
                    "raw_events": "aux/raw_events/<sub>_<ses>_raw_events.tsv (authors' find_events settings, 65536 removed)"},
            "packages": packages,
            "authors_software": "MNE-Python 0.21.0, Python 3.7 (paper Usage Notes)",
        },
    }
    extra = {"timing_median_s": tmed, "ica_removed": removed, "exg_err": exg_err, "base_err": base_err,
             "ica_res": ica_res, "emg_ours": emg_ours, "emg_paper": emg_paper, "q_mismatch": q_mismatch,
             "condition_mismatch": mism, "tags_ok": tags_ok, "eog_note": eog_note, "imputed_cues": imputed,
             "q_no_answer": q_noans, "q_without_17": q_no17,
             "eog_polarity": {f"{a}/{b}": i["eog_polarity"] for (a, b), i in S.items()}}
    return meta, extra


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_M, timeout=3600))
def finalize(results: list[dict]) -> dict:
    import platform

    import mne
    import pandas as pd
    import pyarrow
    import scipy

    import sdx.schema as S

    vol.reload()
    results = sorted(results, key=lambda r: r["subject"])
    subs = [r["subject"] for r in results]
    chm = chmap()
    packages = {"python": platform.python_version(), "mne": mne.__version__, "numpy": np.__version__,
                "scipy": scipy.__version__, "pandas": pd.__version__, "pyarrow": pyarrow.__version__}
    meta, extra = build_meta(results, chm, packages)
    for f in (STD_DIR / "X").glob("*.npy"):  # remove stale arrays from earlier partial runs
        if f.stem not in subs:
            f.unlink()
    w = S.StdWriter(DS)
    for s in subs:
        X = np.load(STAGE / f"{s}.npy", mmap_mode="r")
        w.add_subject(s, X, pd.read_parquet(STAGE / f"{s}_trials.parquet"))
        del X
    summary = w.finalize(meta)
    vol.commit()
    df = S.load_trials(DS)
    seq = S._label_sequence_stats(df[df["label"] != ""])
    # aggregate verification across subjects
    V = {r["subject"]: r["verification"] for r in results}
    vep = {k: _agg([V[s]["vep"][k]["lat_s"] for s in subs]) for k in ("P1", "N1", "offset_P1", "offset_N1", "relax_P", "relax_N", "gfp_peak")}
    vep_amp = {"P1_N1_uV": _agg([V[s]["vep"]["P1_N1_uV"] for s in subs]),
               "N1_single_trial_t": _agg([V[s]["vep"]["N1_single_trial_t"] for s in subs]),
               "P1_single_trial_t": _agg([V[s]["vep"]["P1_single_trial_t"] for s in subs])}
    emg = {}
    for site in V[subs[0]]["emg_60_95Hz"]:
        emg[site] = {}
        for win in ("imagery", "pre"):
            r = [V[s]["emg_60_95Hz"][site][win] for s in subs]
            ratios = np.array([x["ratio_overt_imagined"] for x in r])
            emg[site][win] = {
                "ratio_overt_imagined_geomean": float(np.exp(np.mean(np.log(ratios)))),
                "ratio_overt_imagined_min": float(ratios.min()), "ratio_overt_imagined_max": float(ratios.max()),
                "n_subjects_ratio_gt1": int((ratios > 1).sum()),
                "auc_overt_vs_imagined_mean": float(np.mean([x["auc_overt_vs_imagined"] for x in r])),
                "ratio_visual_imagined_geomean": float(np.exp(np.mean(np.log([x["ratio_visual_imagined"] for x in r])))),
                "ratio_imagined_rest_geomean": float(np.exp(np.mean(np.log([x["ratio_imagined_rest"] for x in r
                                                                           if "ratio_imagined_rest" in x])))),
            }
    blinks = {}
    for c in CONDITIONS:
        rs = [V[s]["blinks"][c] for s in subs if c in V[s]["blinks"]]
        blinks[c] = {"frac_epochs_with_blink": _agg([x["frac_epochs_with_blink"] for x in rs]),
                     "median_prominence_uV": _agg([x["median_prominence_uV"] for x in rs]),
                     "median_width_ms": _agg([x["median_width_ms"] for x in rs]),
                     "rate_per_s": {w: _agg([x["rate_per_s"][w] for x in rs]) for w in rs[0]["rate_per_s"]}}
    eye = {c: {w: {k: _agg([V[s]["eye_direction"][c][w][k] for s in subs])
                   for k in V[subs[0]]["eye_direction"][c][w]} for w in ("cue", "imagery")} for c in CONDITIONS[:3]}
    Sess = {(r["subject"], k): i for r in results for k, i in r["sessions"].items()}
    lo_sess = {}
    for (s, se), i in Sess.items():
        rep = sum(x["repeats"] for x in i["label_order_runs"])
        npairs = sum(x["n"] - 1 for x in i["label_order_runs"])
        lo_sess[f"{s}/{se}"] = {"within_run_repeat_rate": rep / npairs,
                                "expected_balanced_shuffle": sum(x["expected_balanced_shuffle"] for x in i["label_order_runs"]) / npairs,
                                "expected_iid": sum(x["expected_iid"] for x in i["label_order_runs"]) / npairs,
                                "all_runs_balanced": all(x["balanced"] for x in i["label_order_runs"])}
    verification = {
        "validate_std_summary": {k: v for k, v in summary.items() if k != "trials_by_condition_label"},
        "timing_median_rel_cue_s": extra["timing_median_s"],
        "timing_per_session": {f"{s}/{se}": i["timing_rel_cue_s"] for (s, se), i in Sess.items()},
        "raw_cue_tags_match_events_dat_where_present": extra["tags_ok"],
        "trials_without_raw_cue_tag": extra["imputed_cues"],
        "questions_without_answer_trigger": extra["q_no_answer"],
        "questions_without_trigger_17": extra["q_without_17"],
        "pipeline_reproduction": {"max_exg_rel_err": extra["exg_err"], "max_baseline_rel_err": extra["base_err"],
                                  "max_ica_projection_rel_residual": extra["ica_res"],
                                  "ica_components_removed": {f"{s}/{se}": i["ica"]["n_removed"] for (s, se), i in Sess.items()},
                                  "rest_eeg_var_removed_frac": {f"{s}/{se}": i["rest_corr"]["rest_eeg_var_removed_frac"] for (s, se), i in Sess.items()}},
        "vep_latency_s_across_subjects": vep, "vep_amplitude_across_subjects": vep_amp,
        "vep_per_subject": {s: {k: V[s]["vep"][k] for k in ("P1", "N1", "P1_N1_uV", "N1_single_trial_t", "offset_P1",
                                                             "offset_N1", "relax_P", "relax_N", "gfp_peak")} for s in subs},
        "emg_60_95Hz_across_subjects": emg,
        "emg_lip_per_subject": {s: V[s]["emg_60_95Hz"]["EMG_lip"] for s in subs},
        "blinks_across_subjects": blinks,
        "veog_frontal_corr": {"task_blink_epochs_mean_r": _agg([V[s].get("veog_vs_frontal_r_task_blink_epochs") for s in subs]),
                              "rest_noica_mean_r": _agg([i["rest_corr"]["veog_vs_frontal_r_rest_noica"] for i in Sess.values()]),
                              "rest_projected_mean_r": _agg([i["rest_corr"]["veog_vs_frontal_r_rest_projected"] for i in Sess.values()])},
        "lowfreq_0.5_4Hz_median_log10psd": {s: V[s]["lowfreq_0.5_4Hz_median_log10psd"] for s in subs},
        "eye_direction_across_subjects": eye,
        "label_order_within_run_per_session": lo_sess,
        "label_order_validate_std": [_py(x) for x in seq],
        "condition_mismatch_instructed_vs_authors": extra["condition_mismatch"],
        "emg_flag_nieto": {"non_overt_flagged_ours": extra["emg_ours"], "paper_table2_total": extra["emg_paper"],
                           "per_session": {f"{s}/{se}": [i["emg_nieto"]["n_flagged_non_overt"], i["emg_nieto"]["paper_table2"]]
                                           for (s, se), i in Sess.items()}},
        "questions_vs_paper_table7_mismatch": extra["q_mismatch"],
        "eog_polarity_summary": extra["eog_note"],
        "eog_polarity": extra["eog_polarity"],
        "per_subject_elapsed_s": {r["subject"]: r["elapsed_s"] for r in results},
        "sessions": {f"{s}/{se}": {k: v for k, v in i.items() if k != "eog_polarity"} for (s, se), i in Sess.items()},
        "erp_and_emg_timecourses": {s: {"erp_post_by_condition_4samp": V[s]["vep"]["erp_post_by_condition_4samp"],
                                        "emg_lip_envelope_log10_by_condition_16samp": V[s]["emg_lip_envelope_log10_by_condition_16samp"]}
                                    for s in subs},
    }
    verification = _py(verification)
    (STD_DIR / "verification.json").write_text(json.dumps(verification, indent=1))
    for f in STAGE.glob("*"):
        f.unlink()
    STAGE.rmdir()
    vol.commit()
    summary_out = dict(summary)
    summary_out["trials_by_condition_label"] = {f"{a}|{b}": int(v) for (a, b), v in summary["trials_by_condition_label"].items()}
    summary_out["label_sequence_stats"] = [_py(x) for x in seq]
    (STD_DIR / "summary.json").write_text(json.dumps(_py(summary_out), indent=1))
    vol.commit()
    return _py({"summary": summary_out, "verification": verification,
                "meta_windows": meta["windows"], "notes": meta["notes"]})


# ----------------------------------------------------------------------------- probe (pilot)
@app.function(image=image, volumes={VOL: vol}, **dict(CPU_M, memory=16384, timeout=1800))
def probe(subject: str, session: str) -> dict:
    """Pilot used during development: file structures, raw trigger timing, pipeline reproduction."""
    import mne

    mne.set_log_level("ERROR")
    listing = {**list_s3(f"{DS}/derivatives/{subject}/{session}/"), **list_s3(f"{DS}/{subject}/{session}/")}
    res = process_session(subject, session, listing, chmap())
    return _py({"info": res["info"], "n_rows": len(res["rows"]), "shape": list(res["X"].shape)})


@app.local_entrypoint()
def probe_main(pairs: str = "sub-01:ses-01"):
    for res in probe.starmap([tuple(p.split(":")) for p in pairs.split(",")]):
        print(json.dumps(res, indent=1))


@app.function(image=image, volumes={VOL: vol}, cpu=0.5, memory=2048, timeout=5400)
def run_all(subjects: list[str]) -> dict:
    """Remote orchestrator so that `modal run --detach` survives a client disconnect: maps the
    per-subject workers, then finalizes; summary.json / verification.json land on the volume."""
    results = []
    for r in ingest_subject.map(subjects, return_exceptions=True):
        if isinstance(r, BaseException):
            raise r
        print(r["subject"], r["n_rows"], r["shape"], f"{r['elapsed_s']} s", flush=True)
        results.append(r)
    return finalize.remote(results)


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_M, timeout=3600))
def finalize_staged() -> dict:
    """Re-run only the finalize step from the staged per-subject outputs (if finalize failed)."""
    vol.reload()
    results = [json.loads(f.read_text()) for f in sorted(STAGE.glob("*_result.json"))]
    return finalize.local(results)


def _write_local(out: dict) -> None:
    here = Path(__file__).resolve().parent
    (here / "summary.json").write_text(json.dumps(out["summary"], indent=1))
    (here / "verification.json").write_text(json.dumps(out["verification"], indent=1))
    print(json.dumps(out["summary"], indent=1)[:3000])


@app.local_entrypoint()
def finalize_main():
    _write_local(finalize_staged.remote())


@app.local_entrypoint()
def main(subjects: str = ",".join(SUBJECTS)):
    subs = [s for s in subjects.split(",") if s]
    _write_local(run_all.remote(subs))
