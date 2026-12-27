"""Feature primitives for confound audits (also used by the band-power decoders).

- crop / window features: decode from cue-locked windows to measure stimulus confounds
- logpower_features: log band power per channel and band (theta/alpha/beta/low-gamma)
- highfreq_power: 55-95 Hz log power (EMG proxy; 58-62 Hz line noise excluded by default)
- timing_only_features: trial timing alone (order, run, onset) -> does time predict labels?

Typical audit: run the same cross-validation with features from EOG/EMG channels, from the cue
window, from high-frequency power or from timing only (decoder "flat_lr" accepts [n, f] arrays).
Any of these carrying information about the label is a confound to report.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd

from .data import crop_epochs, resolve_window
from .splits import natural_key

DEFAULT_BANDS: dict[str, tuple[float, float]] = {
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
    "low_gamma": (30.0, 45.0),
}


def crop(X: np.ndarray, times: np.ndarray, window: object, meta: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Crop epochs to a window: (tmin, tmax) in s or a name in meta['windows'] -> (X, times)."""
    return crop_epochs(X, times, resolve_window(meta, window))


def usable_bands(bands: dict | Sequence | None, sfreq: float) -> list[tuple[str, float, float]]:
    """Bands as (name, lo, hi), dropping bands at/above Nyquist and capping hi below it."""
    if bands is None:
        bands = DEFAULT_BANDS
    items = list(bands.items()) if isinstance(bands, dict) else [(f"{lo:g}-{hi:g}", (lo, hi)) for lo, hi in bands]
    nyq = sfreq / 2.0
    out = []
    for name, (lo, hi) in items:
        if lo >= nyq * 0.98:
            continue
        out.append((str(name), float(lo), float(min(hi, nyq * 0.98))))
    if not out:
        raise ValueError(f"no usable bands below Nyquist {nyq} Hz")
    return out


def psd(X: np.ndarray, sfreq: float, seg_s: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Welch PSD (Hann, 50% overlap, ~seg_s segments; whole window if shorter) -> (freqs, P[..., f])."""
    from scipy.signal import welch

    n = X.shape[-1]
    nperseg = int(min(n, max(8, round(seg_s * sfreq))))
    return welch(np.asarray(X, dtype=np.float64), fs=sfreq, nperseg=nperseg, noverlap=nperseg // 2, axis=-1, detrend="constant")


def _band_power(freqs: np.ndarray, P: np.ndarray, lo: float, hi: float, exclude: Sequence[tuple[float, float]] = ()) -> np.ndarray:
    m = (freqs >= lo) & (freqs < hi)
    for a, b in exclude:
        m &= ~((freqs >= a) & (freqs <= b))
    if not m.any():  # band narrower than the resolution: nearest bin
        m = np.zeros_like(freqs, dtype=bool)
        m[int(np.argmin(np.abs(freqs - (lo + hi) / 2)))] = True
    df = float(freqs[1] - freqs[0]) if len(freqs) > 1 else 1.0
    return P[..., m].sum(-1) * df


def logpower_features(
    X: np.ndarray, sfreq: float, bands: dict | Sequence | None = None, eps: float = 1e-12, return_names: bool = False
) -> np.ndarray | tuple[np.ndarray, list[str]]:
    """log10 band power, [n, ch, t] -> [n, ch * n_bands] (channel-major: ch0_band0, ch0_band1, ...)."""
    X = np.asarray(X)
    if X.ndim != 3:
        raise ValueError(f"X must be [n, ch, t], got {X.shape}")
    bl = usable_bands(bands, sfreq)
    freqs, P = psd(X, sfreq)
    F = np.stack([_band_power(freqs, P, lo, hi) for _, lo, hi in bl], axis=-1)  # n, ch, b
    F = np.log10(F + eps).reshape(len(X), -1)
    if return_names:
        names = [f"ch{c}_{b}" for c in range(X.shape[1]) for b, _, _ in bl]
        return F, names
    return F


def highfreq_power(
    X: np.ndarray, sfreq: float, band: tuple[float, float] = (55.0, 95.0), exclude: Sequence[tuple[float, float]] = ((58.0, 62.0),), eps: float = 1e-12
) -> np.ndarray:
    """log10 power in a high-frequency band per channel -> [n, ch] (EMG proxy).

    Requires sfreq > 2 * band[0]; the upper edge is capped just below Nyquist. Excludes the given
    ranges (default: 60 Hz line noise +-2 Hz; add (48, 52) for 50 Hz mains).
    """
    nyq = sfreq / 2.0
    lo, hi = band
    if lo >= nyq * 0.98:
        raise ValueError(f"band {band} needs sfreq > {2 * lo:g} Hz (have {sfreq:g})")
    freqs, P = psd(np.asarray(X), sfreq)
    return np.log10(_band_power(freqs, P, lo, min(hi, nyq * 0.98), exclude) + eps)


def timing_only_features(trials: pd.DataFrame) -> pd.DataFrame:
    """Numeric timing descriptors per trial (no signal): order_in_session, session_index,
    run_index (ordinal of run within session), trial_in_run, onset_s (NaN -> order-based fill),
    relative_position (0..1 within session). Feed `.to_numpy()` to decoder 'flat_lr'
    under the same splits: if timing alone predicts labels, label order/drift is a confound.
    """
    t = trials
    ses = t["session"].astype(str)
    subj = t["subject"].astype(str)
    ses_rank = {s: i for i, s in enumerate(sorted(ses.unique(), key=natural_key))}
    run = t["run"].astype(str).to_numpy()
    run_index = np.zeros(len(t))
    for _, idx in t.groupby([subj, ses]).indices.items():  # positional indices
        lut = {r: i for i, r in enumerate(sorted(set(run[idx]), key=natural_key))}
        run_index[idx] = [lut[r] for r in run[idx]]
    order = t["order_in_session"].astype(float).to_numpy()
    onset = t["onset_s"].astype(float).to_numpy() if "onset_s" in t else np.full(len(t), np.nan)
    if np.isnan(onset).any():
        onset = np.where(np.isnan(onset), order, onset)
    rel = np.zeros(len(t))
    for _, idx in t.groupby([subj, ses]).indices.items():
        o = order[idx]
        rng = o.max() - o.min()
        rel[idx] = (o - o.min()) / rng if rng > 0 else 0.0
    return pd.DataFrame(
        {
            "order_in_session": order,
            "session_index": ses.map(ses_rank).to_numpy(dtype=float),
            "run_index": run_index,
            "trial_in_run": t["trial_in_run"].astype(float).to_numpy(),
            "onset_s": onset,
            "relative_position": rel,
        },
        index=t.index,
    )
