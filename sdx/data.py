"""Trial selection and epoch loading for std-format datasets (see sdx.schema).

    from sdx.data import select, load_epochs, encode_labels
    trials = select("ds003626", subjects=["01"], conditions=["imagined"])
    X, info = load_epochs("ds003626", trials, picks="eeg", window="imagery", band=(1, 40), sfreq=125)
    y, classes = encode_labels(trials["label"])

Processing order inside load_epochs (all on the *full* stored epoch, so filter and
resampling edge effects stay outside the analysis window):
    pick channels -> zero-phase IIR filter -> polyphase resample (anti-aliased) -> crop window

`dataset_id` may also be an absolute path to a std dataset directory (used by the tests).
"""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

from . import schema
from .splits import chronological_order, natural_key  # noqa: F401  (natural_key re-exported)

Window = tuple[float, float]
Band = tuple[float | None, float | None]

CHANNEL_TYPES = ("eeg", "eog", "emg", "ecg", "misc", "audio", "stim")


# ----------------------------------------------------------------------------- trials
def ensure_trial_columns(trials: pd.DataFrame) -> pd.DataFrame:
    """Add optional convention columns with their defaults (copy).

    - trial_group: parent-trial id shared by stage-epochs of one trial (default: trial_uid)
    - condition_native: the source dataset's own condition name (default: condition)
    """
    t = trials.copy()
    if "trial_group" not in t.columns:
        t["trial_group"] = t["trial_uid"]
    else:
        g = t["trial_group"].astype(object)
        missing = g.isna() | (g.astype(str) == "")
        t["trial_group"] = g.where(~missing, t["trial_uid"]).astype(str)
    if "condition_native" not in t.columns:
        t["condition_native"] = t["condition"]
    return t


def sort_chronological(trials: pd.DataFrame) -> pd.DataFrame:
    """Stable sort by subject, session (natural order) and order_in_session."""
    return trials.iloc[chronological_order(trials)]


def _as_list(v: object) -> list | None:
    if v is None:
        return None
    if isinstance(v, (str, bytes)):
        return [v]
    return list(v)  # type: ignore[arg-type]


def select(
    dataset_id: str | Path,
    subjects: Iterable[str] | str | None = None,
    conditions: Iterable[str] | str | None = None,
    labels: Iterable[str] | str | None = None,
    include_bad: bool = False,
    sessions: Iterable[str] | str | None = None,
) -> pd.DataFrame:
    """Return the trials table filtered and sorted chronologically, with a fresh RangeIndex.

    Positional row i of the result corresponds to row i of the X returned by load_epochs,
    and to the positional indices used by sdx.splits.
    """
    df = ensure_trial_columns(schema.load_trials(dataset_id))
    mask = np.ones(len(df), dtype=bool)
    for col, vals in (("subject", subjects), ("condition", conditions), ("label", labels), ("session", sessions)):
        vals = _as_list(vals)
        if vals is not None:
            mask &= df[col].astype(str).isin([str(v) for v in vals]).to_numpy()
    if not include_bad:
        mask &= ~df["bad"].astype(bool).to_numpy()
    return sort_chronological(df[mask]).reset_index(drop=True)


def encode_labels(labels: Sequence | pd.Series | np.ndarray, classes: Sequence | None = None) -> tuple[np.ndarray, list]:
    """Map labels to integer codes 0..K-1 with a stable class order.

    classes=None uses the sorted unique labels. Passing `classes` fixes the order (and K)
    across subjects/folds; unknown labels raise ValueError.
    """
    lab = list(pd.Series(labels).astype(str))
    if classes is None:
        classes = sorted(set(lab))
    classes = [str(c) for c in classes]
    if len(set(classes)) != len(classes):
        raise ValueError(f"duplicate classes: {classes}")
    lut = {c: i for i, c in enumerate(classes)}
    unknown = sorted(set(lab) - set(lut))
    if unknown:
        raise ValueError(f"labels not in classes: {unknown[:10]}")
    return np.array([lut[v] for v in lab], dtype=np.int64), classes


# ----------------------------------------------------------------------------- channels
def resolve_picks(meta: dict, picks: object = "eeg") -> list[int]:
    """Channel indices for `picks`.

    picks:
      - None or "eeg": all EEG channels (never silently includes EOG/EMG)
      - "all", or a channel type ("eog", "emg", ...): channels of that type
      - list of strings, each one of
          * "name:XYZ"  an exact channel name
          * "std:C3"    a standard 10-05 label, mapped via sdx.montage.pick_std (ch_std / ch_pos)
          * "eog" etc.  a channel type (expanded in place)
          * "XYZ"       a channel name if one exists, else a 10-05 label. A string that is both a
                        channel name and a 10-05 label for a *different* position (BioSemi "C3"
                        is not 10-20 C3) raises ValueError: disambiguate with name:/std:.
      - list of ints: channel indices
    """
    names: list[str] = list(meta["ch_names"])
    types: list[str] = list(meta.get("ch_types", ["eeg"] * len(names)))
    ch_std: list = list(meta.get("ch_std") or [None] * len(names))
    if picks is None:
        picks = "eeg"
    if isinstance(picks, str):
        if picks == "all":
            return list(range(len(names)))
        if picks in CHANNEL_TYPES:
            idx = [i for i, t in enumerate(types) if t == picks]
            if not idx:
                raise ValueError(f"no channels of type {picks!r}")
            return idx
        picks = [picks]
    out: list[int] = []
    lower = {n.lower(): i for i, n in enumerate(names)}
    from . import montage  # local import: montage imports data

    for p in picks:  # type: ignore[union-attr]
        if isinstance(p, (int, np.integer)):
            if not 0 <= int(p) < len(names):
                raise ValueError(f"channel index {p} out of range")
            out.append(int(p))
            continue
        p = str(p)
        if p in CHANNEL_TYPES:
            out.extend(i for i, t in enumerate(types) if t == p)
            continue
        if p.startswith("name:"):
            nm = p[5:]
            if nm not in names:
                raise ValueError(f"no channel named {nm!r}")
            out.append(names.index(nm))
            continue
        if p.startswith("std:"):
            idx, _ = montage.pick_std(meta, [p[4:]])
            out.extend(idx)
            continue
        i = names.index(p) if p in names else lower.get(p.lower())
        if i is not None:
            is_label = montage.is_std_label(p)
            std_i = ch_std[i]
            if is_label and std_i is not None and str(std_i).lower() != p.lower():
                raise ValueError(
                    f"{p!r} is a channel name whose position is {std_i!r} but also a 10-05 label; "
                    f"use 'name:{p}' or 'std:{p}'"
                )
            out.append(i)
            continue
        idx, _ = montage.pick_std(meta, [p])
        out.extend(idx)
    if len(set(out)) != len(out):
        dup = sorted({names[i] for i in out if out.count(i) > 1})
        raise ValueError(f"channels picked more than once: {dup}")
    return out


# ----------------------------------------------------------------------------- signal ops
def epoch_times(tmin: float, sfreq: float, n_times: int) -> np.ndarray:
    return float(tmin) + np.arange(int(n_times)) / float(sfreq)


def resolve_window(meta: dict | None, window: object) -> Window | None:
    """None -> None; a name -> meta['windows'][name]; (tmin, tmax) -> floats."""
    if window is None:
        return None
    if isinstance(window, str):
        wins = (meta or {}).get("windows", {})
        if window not in wins:
            raise ValueError(f"unknown window {window!r}; available: {sorted(wins)}")
        a, b = wins[window]
    else:
        a, b = window  # type: ignore[misc]
    a, b = float(a), float(b)
    if not b > a:
        raise ValueError(f"window must have tmax > tmin, got {(a, b)}")
    return (a, b)


def crop_slice(tmin: float, sfreq: float, n_times: int, window: Window | None) -> slice:
    """Half-open sample slice for times in [window[0], window[1])."""
    if window is None:
        return slice(0, int(n_times))
    a, b = window
    i0 = math.ceil((a - tmin) * sfreq - 1e-6)
    i1 = math.ceil((b - tmin) * sfreq - 1e-6)
    if i0 < 0 or i1 > n_times:
        tmax = tmin + n_times / sfreq
        raise ValueError(f"window {window} outside epoch [{tmin:.4g}, {tmax:.4g}) s")
    if i1 <= i0:
        raise ValueError(f"window {window} contains no samples at {sfreq} Hz")
    return slice(i0, i1)


def crop_epochs(X: np.ndarray, times: np.ndarray, window: Window | None) -> tuple[np.ndarray, np.ndarray]:
    """Crop [n, ch, t] epochs to [tmin, tmax) using their time axis."""
    times = np.asarray(times, dtype=float)
    if window is None:
        return X, times
    sfreq = 1.0 / float(np.median(np.diff(times))) if len(times) > 1 else 1.0
    sl = crop_slice(float(times[0]), sfreq, len(times), window)
    return X[..., sl], times[sl]


def _sos(band: Band, sfreq: float, order: int):
    from scipy.signal import butter

    lo, hi = band
    nyq = sfreq / 2.0
    if lo is not None and lo <= 0:
        lo = None
    if hi is not None and hi >= nyq:
        raise ValueError(f"high cutoff {hi} Hz must be below Nyquist ({nyq} Hz)")
    if lo is not None and hi is not None:
        if not lo < hi:
            raise ValueError(f"invalid band {band}")
        return butter(order, [lo, hi], btype="bandpass", fs=sfreq, output="sos")
    if lo is not None:
        return butter(order, lo, btype="highpass", fs=sfreq, output="sos")
    if hi is not None:
        return butter(order, hi, btype="lowpass", fs=sfreq, output="sos")
    return None


def filter_epochs(X: np.ndarray, sfreq: float, band: Band | None, order: int = 4) -> np.ndarray:
    """Zero-phase Butterworth filter along the last axis (sosfiltfilt, odd padding).

    band = (l_freq, h_freq); either may be None (high-pass / low-pass only).
    Padding is long (about one period of the lowest cutoff) to limit edge transients.
    Returns float64.
    """
    X = np.asarray(X, dtype=np.float64)
    if band is None:
        return X
    sos = _sos(band, float(sfreq), order)
    if sos is None:
        return X
    from scipy.signal import sosfiltfilt

    n = X.shape[-1]
    lo = band[0] if band[0] else None
    f_ref = lo if lo else band[1]
    padlen = int(min(n - 1, max(3 * (2 * len(sos) + 1), round(2.0 * sfreq / float(f_ref)))))
    return sosfiltfilt(sos, X, axis=-1, padtype="odd", padlen=padlen)


def resample_ratio(sfreq: float, sfreq_new: float) -> tuple[int, int]:
    """(up, down) integers with sfreq * up / down == sfreq_new (raises if not representable)."""
    frac = Fraction(float(sfreq_new) / float(sfreq)).limit_denominator(100000)
    up, down = frac.numerator, frac.denominator
    if abs(sfreq * up / down - sfreq_new) > 1e-6 * sfreq_new:
        raise ValueError(f"cannot resample {sfreq} -> {sfreq_new} Hz with a rational ratio")
    return up, down


def resample_epochs(X: np.ndarray, sfreq: float, sfreq_new: float) -> tuple[np.ndarray, float]:
    """Anti-aliased polyphase resampling (scipy.signal.resample_poly) along the last axis.

    Output sample k sits at time tmin + k / sfreq_new (resample_poly is zero-phase).
    Returns (X_new float64, sfreq_new).
    """
    X = np.asarray(X, dtype=np.float64)
    if abs(float(sfreq_new) - float(sfreq)) < 1e-9:
        return X, float(sfreq)
    from scipy.signal import resample_poly

    up, down = resample_ratio(sfreq, sfreq_new)
    return resample_poly(X, up, down, axis=-1, padtype="line"), float(sfreq) * up / down


# ----------------------------------------------------------------------------- loading
def load_epochs(
    dataset_id: str | Path,
    trials: pd.DataFrame,
    picks: object = "eeg",
    window: object = None,
    band: Band | None = None,
    sfreq: float | None = None,
    meta: dict | None = None,
    filter_order: int = 4,
    chunk: int = 64,
) -> tuple[np.ndarray, dict]:
    """Load epochs for `trials` (row order preserved) as float32 [n_trials, n_channels, n_times].

    picks  : see resolve_picks (default: EEG channels only)
    window : None (full epoch), (tmin, tmax) in s relative to time zero, or a name in meta['windows']
    band   : (l_freq, h_freq) zero-phase Butterworth applied to the full stored epoch
    sfreq  : target sampling rate (anti-aliased polyphase resampling of the full epoch)

    info: dataset_id, sfreq, times, tmin, ch_names, ch_types, ch_std, ch_pos, ch_idx,
          window, band, resample (up, down) and the trial_uids in order.
    """
    meta = meta or schema.load_meta(dataset_id)
    ddir = schema.dataset_dir(dataset_id)
    ch_idx = resolve_picks(meta, picks)
    sf0, tmin0, n0 = float(meta["sfreq"]), float(meta["tmin"]), int(meta["n_times"])
    win = resolve_window(meta, window)
    if band is not None and band[0] is None and band[1] is None:
        band = None
    if sfreq is not None and abs(float(sfreq) - sf0) > 1e-9:
        up, down = resample_ratio(sf0, float(sfreq))
        sf1, n1 = sf0 * up / down, int(math.ceil(n0 * up / down))
    else:
        up = down = 1
        sf1, n1 = sf0, n0
    sl = crop_slice(tmin0, sf1, n1, win)
    times = epoch_times(tmin0, sf1, n1)[sl]

    n = len(trials)
    X = np.empty((n, len(ch_idx), sl.stop - sl.start), dtype=np.float32)
    files = trials["file"].astype(str).to_numpy()
    rows = trials["row"].astype(int).to_numpy()
    for rel in pd.unique(files):
        pos = np.flatnonzero(files == rel)
        pos = pos[np.argsort(rows[pos], kind="stable")]
        arr = np.load(ddir / rel, mmap_mode="r")
        for s in range(0, len(pos), chunk):
            p = pos[s : s + chunk]
            data = np.asarray(arr[rows[p]][:, ch_idx], dtype=np.float64)
            data = filter_epochs(data, sf0, band, order=filter_order)
            if up != down:
                data, _ = resample_epochs(data, sf0, sf1)
            X[p] = data[..., sl]
    ch_pos = meta.get("ch_pos")
    info = {
        "dataset_id": str(meta.get("dataset_id", dataset_id)),
        "sfreq": float(sf1),
        "times": times,
        "tmin": float(times[0]),
        "ch_idx": list(ch_idx),
        "ch_names": [meta["ch_names"][i] for i in ch_idx],
        "ch_types": [meta["ch_types"][i] for i in ch_idx],
        "ch_std": [meta["ch_std"][i] for i in ch_idx] if meta.get("ch_std") else [None] * len(ch_idx),
        "ch_pos": [ch_pos[i] for i in ch_idx] if ch_pos else None,
        "window": win,
        "band": band,
        "filter": f"butterworth order {filter_order} zero-phase (sosfiltfilt)" if band else None,
        "resample": (up, down),
        "trial_uid": trials["trial_uid"].astype(str).tolist(),
    }
    return X, info


def sub_meta(meta: dict, ch_idx: Sequence[int]) -> dict:
    """A copy of meta restricted to the given channels (for montage helpers on loaded X)."""
    out = dict(meta)
    for k in ("ch_names", "ch_types", "ch_std", "ch_pos"):
        if out.get(k) is not None:
            out[k] = [meta[k][i] for i in ch_idx]
    return out
