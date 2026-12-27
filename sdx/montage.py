"""Montages: 10-05 label mapping, channel subsets, nested channel selection, EEG-8 emulation.

Position model
--------------
Every channel gets a representation from `meta["ch_pos"]` (MNE head coords, metres) or, when
that is missing, from the template position of its `meta["ch_std"]` label. Channel names are
never used for 10-05 matching (BioSemi "C3" is not 10-20 C3).

Two comparison spaces (chosen automatically, override with space=...):
- "sphere": used when >= 8 EEG positions lie on a sphere (rms residual < 2 mm), i.e. idealized
  cap templates such as MNE's biosemi*/easycap* montages. Directions about the fitted centre
  are compared with an *idealized spherical 10-05 template* derived from MNE standard_1005
  (Cz at the pole, the 10-10 circumference Fpz-T8-Oz-T7 on the equator, ring azimuths in 18
  degree steps, polar angles scaled proportionally - the convention spherical caps are built
  on). Distances are great-circle mm on the cap's fitted sphere.
- "head": Euclidean distance (mm) to standard_1005 positions in MNE head coords; used for
  anatomical/digitized positions and for label-only metadata.

8-channel consumer-headset model (defaults of emulate_eeg8): ear-clip reference, 125 Hz, 1 Hz high-pass,
16-bit ADC at gain 12 = 0.128 uV/count, range +-4194.3 uV (other gains: lsb = 1.536/gain uV,
an extrapolation from the gain-12 spec).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

import numpy as np

EEG8_PILOT5: list[str] = ["FC5", "FC6", "C3", "C4", "Cz"]
EEG8_SPEECH8: list[str] = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
EEG8: dict = {
    "n_channels": 8,
    "sfreq": 125.0,
    "adc_bits": 16,
    "gain": 12,
    "lsb_uv": 0.128,
    "range_uv": 32768 * 0.128,
    "highpass_hz": 1.0,
    "lowpass_hz": 62.5,
    "reference": "ear clip",
    "pilot_aux": ["HEOG", "VEOG", "lip EMG"],
}
EAR_LABELS: dict[str, tuple[str, ...]] = {"left": ("A1", "M1", "TP9"), "right": ("A2", "M2", "TP10")}

# 10-10 circumference, in order of idealized azimuth 0, 18, ..., 342 degrees (0 = right, 90 = nose)
_RING = ["T8", "FT8", "F8", "AF8", "Fp2", "Fpz", "Fp1", "AF7", "F7", "FT7",
         "T7", "TP7", "P7", "PO7", "O1", "Oz", "O2", "PO8", "P8", "TP8"]
_RE_1010 = re.compile(r"^(Nz|Iz|Fp|AF|F|FT|FC|C|T|CP|TP|P|PO|O|I|A|M)(z|\d+)$", re.IGNORECASE)


# ----------------------------------------------------------------------------- template
def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def fit_sphere(P: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Least-squares sphere through points (n,3): (centre, radius, rms residual) in input units."""
    P = np.asarray(P, dtype=float)
    A = np.c_[2 * P, np.ones(len(P))]
    sol, *_ = np.linalg.lstsq(A, (P**2).sum(1), rcond=None)
    c = sol[:3]
    r = float(np.sqrt(max(sol[3] + c @ c, 0.0)))
    rms = float(np.sqrt(np.mean((np.linalg.norm(P - c, axis=1) - r) ** 2)))
    return c, r, rms


def _sph_to_unit(theta: np.ndarray, phi: np.ndarray) -> np.ndarray:
    return np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)], axis=-1)


@dataclass(frozen=True)
class _Template:
    labels: tuple[str, ...]
    head: np.ndarray  # (n, 3) metres, MNE head coords
    ideal: np.ndarray  # (n, 3) unit vectors, idealized spherical 10-05
    lut: dict  # lower-case label -> row


def _idealize(head: np.ndarray, lut: dict) -> np.ndarray:
    c, _, _ = fit_sphere(head)
    v = _unit(head - c)
    pole = v[lut["cz"]]
    ant = v[lut["fpz"]] - (v[lut["fpz"]] @ pole) * pole
    ey = _unit(ant)
    ex = np.cross(ey, pole)
    theta = np.arccos(np.clip(v @ pole, -1, 1))
    phi = np.arctan2(v @ ey, v @ ex)
    ring = np.array([lut[s.lower()] for s in _RING])
    rphi = np.unwrap(phi[ring])
    if not np.all(np.diff(rphi) > 0):
        raise RuntimeError("10-10 ring azimuths are not monotonic in the template")
    xp = np.r_[rphi, rphi[0] + 2 * np.pi]
    ideal_phi = np.r_[np.deg2rad(np.arange(0, 360, 18.0)), 2 * np.pi]
    ring_theta = np.r_[theta[ring], theta[ring][0]]
    ph = (phi - rphi[0]) % (2 * np.pi) + rphi[0]
    theta_eq = np.interp(ph, xp, ring_theta)
    return _sph_to_unit(0.5 * np.pi * theta / theta_eq, np.interp(ph, xp, ideal_phi))


@lru_cache(maxsize=1)
def _template() -> _Template:
    import mne

    try:  # MNE >= 1.13 renamed standard_1005 -> colin27_1005 (same positions)
        mont = mne.channels.make_standard_montage("colin27_1005")
    except ValueError:
        mont = mne.channels.make_standard_montage("standard_1005")
    info = mne.create_info(mont.ch_names, 1000.0, "eeg")
    info.set_montage(mont)
    labels = tuple(ch["ch_name"] for ch in info["chs"])
    head = np.array([ch["loc"][:3] for ch in info["chs"]], dtype=float)
    lut = {s.lower(): i for i, s in enumerate(labels)}
    return _Template(labels, head, _idealize(head, lut), lut)


def std_labels(subset: str = "1005") -> list[str]:
    """All standard labels of MNE's standard_1005 template, or the 10-10 subset ("1010")."""
    labs = list(_template().labels)
    if subset == "1010":
        return [s for s in labs if _RE_1010.match(s)]
    if subset != "1005":
        raise ValueError("subset must be '1005' or '1010'")
    return labs


def is_std_label(label: str) -> bool:
    return str(label).lower() in _template().lut


def canonical_label(label: str) -> str:
    """Template spelling of a 10-05 label ('CZ' -> 'Cz'); raises on unknown labels."""
    t = _template()
    key = str(label).lower()
    if key not in t.lut:
        raise ValueError(f"{label!r} is not a standard 10-05 label")
    return t.labels[t.lut[key]]


def _label_vectors(labels: Sequence[str], space: str) -> np.ndarray:
    t = _template()
    rows = []
    for s in labels:
        key = str(s).lower()
        if key not in t.lut:
            raise ValueError(f"{s!r} is not a standard 10-05 label")
        rows.append(t.lut[key])
    return (t.ideal if space == "sphere" else t.head)[rows]


# ----------------------------------------------------------------------------- channel positions
@dataclass
class _Reps:
    space: str  # "sphere" | "head"
    idx: np.ndarray  # channel indices into meta channels
    vec: np.ndarray  # (m, 3) unit vectors ("sphere") or metres ("head")
    radius: float  # metres, converts great-circle angle to distance ("sphere")


def _valid_pos(p: object) -> bool:
    if p is None:
        return False
    a = np.asarray(p, dtype=float).ravel()
    return a.size == 3 and bool(np.all(np.isfinite(a))) and float(np.abs(a).sum()) > 0


def _detect_space(P: np.ndarray) -> tuple[str, np.ndarray | None, float]:
    if len(P) >= 8:
        c, r, rms = fit_sphere(P)
        if rms < 0.002 and 0.06 < r < 0.13:
            return "sphere", c, r
    return "head", None, 0.095


def _channel_reps(
    meta: dict, types: Iterable[str] | None = ("eeg",), space: str = "auto", restrict: Iterable[int] | None = None
) -> _Reps:
    names = list(meta["ch_names"])
    n = len(names)
    ch_types = list(meta.get("ch_types") or ["eeg"] * n)
    ch_std = list(meta.get("ch_std") or [None] * n)
    ch_pos = list(meta.get("ch_pos") or [None] * n)
    t = _template()
    eeg_pos = [np.asarray(ch_pos[i], float).ravel() for i in range(n) if ch_types[i] == "eeg" and _valid_pos(ch_pos[i])]
    det_space, centre, radius = _detect_space(np.array(eeg_pos)) if eeg_pos else ("head", None, 0.095)
    if space == "auto":
        space = det_space
    elif space == "sphere" and centre is None:
        if len(eeg_pos) >= 8:
            centre, radius, _ = fit_sphere(np.array(eeg_pos))
        else:
            centre = None  # label-only: positions fall back to template directions
    elif space not in ("sphere", "head"):
        raise ValueError("space must be 'auto', 'sphere' or 'head'")
    allowed = None if types is None else set(types)
    keep = set(range(n)) if restrict is None else {int(i) for i in restrict}
    idx, vec = [], []
    for i in range(n):
        if i not in keep or (allowed is not None and ch_types[i] not in allowed):
            continue
        if _valid_pos(ch_pos[i]) and (space == "head" or centre is not None):
            p = np.asarray(ch_pos[i], float).ravel()
            vec.append(_unit(p - centre) if space == "sphere" else p)
        elif ch_std[i] is not None and str(ch_std[i]).lower() in t.lut:
            row = t.lut[str(ch_std[i]).lower()]
            vec.append(t.ideal[row] if space == "sphere" else t.head[row])
        else:
            continue
        idx.append(i)
    return _Reps(space, np.array(idx, dtype=int), np.array(vec, dtype=float).reshape(-1, 3), float(radius))


def _dist_mm(reps: _Reps, Q: np.ndarray) -> np.ndarray:
    """Distances (mm) from query vectors Q (L,3) in reps.space to each represented channel -> (L, m)."""
    if reps.space == "sphere":
        return np.arccos(np.clip(Q @ reps.vec.T, -1, 1)) * reps.radius * 1000.0
    return np.linalg.norm(Q[:, None, :] - reps.vec[None, :, :], axis=-1) * 1000.0


def pick_std(
    meta: dict,
    labels: Sequence[str],
    max_dist_mm: float = 20.0,
    types: Iterable[str] | None = ("eeg",),
    unique: bool = True,
    space: str = "auto",
    restrict: Iterable[int] | None = None,
) -> tuple[list[int], list[float]]:
    """Map requested 10-05 labels to this dataset's channels -> (channel indices, distances in mm).

    Nearest channel by position (see module docstring); with unique=True channels are assigned
    greedily in order of increasing distance so no channel serves two labels. Raises ValueError
    listing every label without a channel within max_dist_mm.
    """
    labels = list(labels)
    if not labels:
        return [], []
    reps = _channel_reps(meta, types, space, restrict)
    if len(reps.idx) == 0:
        raise ValueError("no channels with a position or ch_std label among the requested types")
    D = _dist_mm(reps, _label_vectors(labels, reps.space))
    chosen = np.full(len(labels), -1)
    if unique:
        if len(labels) > len(reps.idx):
            raise ValueError(f"{len(labels)} labels requested but only {len(reps.idx)} candidate channels")
        used: set[int] = set()
        for flat in np.argsort(D, axis=None, kind="stable"):
            li, cj = divmod(int(flat), D.shape[1])
            if chosen[li] < 0 and cj not in used:
                chosen[li] = cj
                used.add(cj)
            if (chosen >= 0).all():
                break
    else:
        chosen = D.argmin(axis=1)
    dist = D[np.arange(len(labels)), chosen]
    bad = [f"{lab} (nearest {meta['ch_names'][reps.idx[c]]} at {d:.1f} mm)" for lab, c, d in zip(labels, chosen, dist) if d > max_dist_mm]
    if bad:
        raise ValueError(f"no channel within {max_dist_mm} mm for: " + "; ".join(bad))
    return [int(reps.idx[c]) for c in chosen], [float(d) for d in dist]


def nearest_std_labels(
    ch_pos: Sequence[object], labels: Sequence[str] | None = None, return_dist: bool = False, space: str = "auto"
) -> list[str | None] | tuple[list[str | None], list[float]]:
    """Nearest standard 10-05 label for each position (None stays None). Useful at ingestion.

    ch_pos: list of [x, y, z] (metres, MNE head coords) or None. labels restricts candidates,
    e.g. std_labels("1010"). Spherical template caps are compared in the idealized sphere space.
    """
    ok = [i for i, p in enumerate(ch_pos) if _valid_pos(p)]
    P = np.array([np.asarray(ch_pos[i], float).ravel() for i in ok]).reshape(-1, 3)
    det, centre, radius = _detect_space(P) if len(P) else ("head", None, 0.095)
    if space == "auto":
        space = det
    if space == "sphere" and centre is None:
        if len(P) < 8:
            raise ValueError("space='sphere' needs >= 8 positions to fit a sphere")
        centre, radius, _ = fit_sphere(P)
    cand = list(labels) if labels is not None else std_labels()
    cand = [canonical_label(s) for s in cand]
    Q = _label_vectors(cand, space)
    vec = _unit(P - centre) if space == "sphere" else P
    D = _dist_mm(_Reps(space, np.arange(len(P)), vec, radius), Q)  # (L, m)
    best = D.argmin(axis=0) if len(P) else np.array([], int)
    out: list[str | None] = [None] * len(ch_pos)
    dist = [float("nan")] * len(ch_pos)
    for j, i in enumerate(ok):
        out[i] = cand[int(best[j])]
        dist[i] = float(D[best[j], j])
    return (out, dist) if return_dist else out


def channel_distances_mm(meta: dict, types: Iterable[str] | None = ("eeg",), space: str = "auto") -> tuple[list[int], np.ndarray]:
    """Pairwise distances (mm) between represented channels -> (channel indices, (m, m) matrix)."""
    reps = _channel_reps(meta, types, space)
    return [int(i) for i in reps.idx], _dist_mm(reps, reps.vec)


def spread_subset(meta: dict, n: int, seed: int = 0, types: Iterable[str] | None = ("eeg",)) -> list[int]:
    """Spatially uniform channel subset by farthest-point sampling (start channel drawn from seed).

    Returned in selection order, so for a fixed seed spread_subset(meta, k) is the first k of
    spread_subset(meta, k + 1): nested subsets for channel-count curves (2..all).
    """
    idx, D = channel_distances_mm(meta, types)
    m = len(idx)
    if m == 0:
        raise ValueError("no positioned channels")
    n = int(min(max(n, 1), m))
    rng = np.random.default_rng(seed)
    order = [int(rng.integers(m))]
    dmin = D[order[0]].copy()
    while len(order) < n:
        dmin[order] = -1.0
        j = int(np.argmax(dmin))
        order.append(j)
        dmin = np.minimum(dmin, D[j])
    return [idx[j] for j in order]


def random_subsets(meta: dict, n: int, n_draws: int, seed: int = 0, types: Iterable[str] | None = ("eeg",)) -> list[list[int]]:
    """n_draws distinct random subsets (sorted channel indices) of n channels of the given types."""
    ch_types = list(meta.get("ch_types") or ["eeg"] * len(meta["ch_names"]))
    cand = [i for i, t in enumerate(ch_types) if types is None or t in set(types)]
    if n > len(cand):
        raise ValueError(f"n={n} exceeds {len(cand)} candidate channels")
    rng = np.random.default_rng(seed)
    max_unique = math.comb(len(cand), n)
    seen: set[tuple[int, ...]] = set()
    out: list[list[int]] = []
    tries = 0
    while len(out) < n_draws and tries < 100 * n_draws:
        tries += 1
        draw = tuple(sorted(int(c) for c in rng.choice(cand, size=n, replace=False)))
        if draw in seen and len(seen) < max_unique:
            continue
        seen.add(draw)
        out.append(list(draw))
    return out


# ----------------------------------------------------------------------------- nested selection
def _fisher_J(F: np.ndarray, y: np.ndarray, shrink: float) -> float:
    """Multiclass Fisher criterion tr((Sw + lam I)^-1 Sb) for features F (n, d)."""
    mu = F.mean(0)
    Sb = np.zeros((F.shape[1], F.shape[1]))
    Sw = np.zeros_like(Sb)
    for c in np.unique(y):
        Fc = F[y == c]
        d = Fc.mean(0) - mu
        Sb += len(Fc) * np.outer(d, d)
        R = Fc - Fc.mean(0)
        Sw += R.T @ R
    Sb /= len(F)
    Sw /= len(F)
    lam = shrink * np.trace(Sw) / Sw.shape[0] + 1e-12
    return float(np.trace(np.linalg.solve(Sw + lam * np.eye(Sw.shape[0]), Sb)))


def _logm_vec(C: np.ndarray) -> np.ndarray:
    """Log-Euclidean tangent vectors (upper triangle, off-diagonals * sqrt 2) of SPD batch (n,s,s)."""
    w, V = np.linalg.eigh(C)
    L = (V * np.log(np.maximum(w, 1e-12))[:, None, :]) @ np.swapaxes(V, 1, 2)
    s = C.shape[1]
    iu = np.triu_indices(s)
    wts = np.where(iu[0] == iu[1], 1.0, np.sqrt(2.0))
    return L[:, iu[0], iu[1]] * wts


def _trace_ratio(V: np.ndarray, y: np.ndarray) -> float:
    mu = V.mean(0)
    between = within = 0.0
    for c in np.unique(y):
        Vc = V[y == c]
        mc = Vc.mean(0)
        between += len(Vc) * float(((mc - mu) ** 2).sum())
        within += float(((Vc - mc) ** 2).sum())
    return between / max(within, 1e-12)


def select_channels_nested(
    X_train: np.ndarray,
    y_train: np.ndarray,
    k: int,
    method: str = "fisher",
    sfreq: float | None = None,
    bands: dict | None = None,
    shrink: float = 0.1,
) -> list[int]:
    """Data-driven channel selection computed ONLY from training data (call inside each fold).

    method:
      - "fisher"     greedy forward selection maximizing the multiclass Fisher criterion
                     tr((Sw + lam I)^-1 Sb) of standardized log band power (needs sfreq)
      - "univariate" top-k channels by summed per-band Fisher ratio (needs sfreq)
      - "riemann"    greedy forward selection maximizing the between/within class dispersion
                     ratio of log-Euclidean tangent vectors of the channel-subset covariances
    Returns channel indices into X_train's channel axis, in selection order.
    """
    X = np.asarray(X_train, dtype=np.float64)
    y = np.asarray(y_train)
    n, C, _ = X.shape
    k = int(min(max(k, 1), C))
    if method in ("fisher", "univariate"):
        if sfreq is None:
            raise ValueError(f"method={method!r} needs sfreq")
        from .confounds import logpower_features

        F = logpower_features(X, sfreq, bands).reshape(n, C, -1)
        F = (F - F.mean(0)) / (F.std(0) + 1e-12)
        if method == "univariate":
            score = np.zeros(C)
            for b in range(F.shape[2]):
                for c in range(C):
                    score[c] += _trace_ratio(F[:, c, b : b + 1], y)
            return [int(i) for i in np.argsort(-score, kind="stable")[:k]]
        crit = lambda S: _fisher_J(F[:, S, :].reshape(n, -1), y, shrink)  # noqa: E731
    elif method == "riemann":
        Xc = X - X.mean(-1, keepdims=True)
        covs = Xc @ np.swapaxes(Xc, 1, 2) / X.shape[-1]
        tr = np.trace(covs, axis1=1, axis2=2)[:, None, None] / C
        covs = (1 - shrink) * covs + shrink * tr * np.eye(C)
        crit = lambda S: _trace_ratio(_logm_vec(covs[:, S][:, :, S]), y)  # noqa: E731
    else:
        raise ValueError("method must be 'fisher', 'univariate' or 'riemann'")
    selected: list[int] = []
    for _ in range(k):
        best, best_j = -np.inf, -1
        for c in range(C):
            if c in selected:
                continue
            j = crit(selected + [c])
            if j > best:
                best, best_j = j, c
        selected.append(best_j)
    return selected


# ----------------------------------------------------------------------------- EEG-8 emulation
def _noise(shape: tuple[int, ...], sfreq: float, rms: float, color: str, rng: np.random.Generator, f_lo: float) -> np.ndarray:
    if color == "white":
        return rng.standard_normal(shape) * rms
    if color not in ("pink", "1/f"):
        raise ValueError("noise_color must be 'white' or 'pink' ('1/f')")
    n = shape[-1]
    freqs = np.fft.rfftfreq(n, 1.0 / sfreq)
    spec = rng.standard_normal(shape[:-1] + (len(freqs),)) + 1j * rng.standard_normal(shape[:-1] + (len(freqs),))
    w = np.zeros_like(freqs)
    m = freqs >= max(f_lo, freqs[1] if len(freqs) > 1 else 0.0)
    w[m] = 1.0 / np.sqrt(freqs[m])
    z = np.fft.irfft(spec * w, n=n, axis=-1)
    z /= np.sqrt(np.mean(z**2, axis=-1, keepdims=True)) + 1e-30
    return z * rms


def find_ear_proxy(
    meta: dict, ch_names: Sequence[str], side: str = "left", types: Iterable[str] = ("eeg", "misc")
) -> tuple[str, str, float]:
    """Channel (among ch_names) nearest to the ear/mastoid labels of one side -> (name, label, mm)."""
    names = list(meta["ch_names"])
    restrict = [names.index(c) for c in ch_names]
    reps = _channel_reps(meta, types, "auto", restrict)
    if len(reps.idx) == 0:
        raise ValueError("no positioned channels available for an ear-reference proxy")
    labs = list(EAR_LABELS[side])
    D = _dist_mm(reps, _label_vectors(labs, reps.space))
    li, cj = np.unravel_index(int(np.argmin(D)), D.shape)
    return names[int(reps.idx[cj])], labs[int(li)], float(D[li, cj])


def emulate_eeg8(
    X: np.ndarray,
    sfreq: float,
    ch_names: Sequence[str],
    meta: dict,
    ref: str | Sequence[str] = "ear",
    target_sfreq: float = 125.0,
    highpass: float | None = 1.0,
    gain: float = 12,
    noise_uv_rms: float = 0.0,
    noise_color: str = "white",
    seed: int = 0,
    picks_out: Sequence[str] | None = None,
    tmin: float | None = None,
    max_ref_dist_mm: float | None = None,
    max_pick_dist_mm: float = 20.0,
) -> tuple[np.ndarray, float, dict]:
    """Make dense-cap epochs look like 8-channel consumer headset recordings.

    X [n, ch, t] in uV with channel names `ch_names` (a subset of meta['ch_names']). Pass the full,
    wide epoch (resampling/high-pass edge effects) and include candidate reference channels.
    Steps: re-reference -> keep picks_out -> anti-alias + resample (resample_poly) ->
    zero-phase 2nd-order Butterworth high-pass -> additive Gaussian noise (input-referred, in the
    delivered band) -> 16-bit quantization with clipping.

    ref: "ear"/"ear_left" (nearest positioned channel to A1/M1/TP9; documented in info),
         "ear_right", "linked_ears", "average", "none", or explicit channel name(s) - a str or a
         list averaged - e.g. a recorded earlobe electrode without position ("EXG1" in ds003626).
         Prefer a real earlobe channel when the dataset has one. Reference channels are dropped
         from the output. picks_out: 10-05 labels to keep (e.g. EEG8_PILOT5),
         mapped by pick_std; None keeps all remaining channels.
    Returns (X_out float32, sfreq_out, info).
    """
    X = np.asarray(X, dtype=np.float64)
    ch_names = list(ch_names)
    if X.ndim != 3 or X.shape[1] != len(ch_names):
        raise ValueError(f"X must be [n, {len(ch_names)}, t], got {X.shape}")
    names = list(meta["ch_names"])
    missing = [c for c in ch_names if c not in names]
    if missing:
        raise ValueError(f"channels not in meta: {missing}")
    info: dict = {"ref": ref, "steps": []}
    ref_idx: list[int] = []
    if ref in ("ear", "ear_left", "ear_right", "linked_ears"):
        sides = {"ear": ["left"], "ear_left": ["left"], "ear_right": ["right"], "linked_ears": ["left", "right"]}[ref]
        proxies = [find_ear_proxy(meta, ch_names, s) for s in sides]
        for name, lab, d in proxies:
            if max_ref_dist_mm is not None and d > max_ref_dist_mm:
                raise ValueError(f"ear proxy {name} is {d:.1f} mm from {lab} (> {max_ref_dist_mm})")
        ref_idx = sorted({ch_names.index(p[0]) for p in proxies})
        X = X - X[:, ref_idx].mean(axis=1, keepdims=True)
        info["ref_channels"] = [p[0] for p in proxies]
        info["ref_proxy_for"] = [p[1] for p in proxies]
        info["ref_dist_mm"] = [round(p[2], 1) for p in proxies]
    elif ref == "average":
        types = [meta["ch_types"][names.index(c)] for c in ch_names]
        eeg = [i for i, t in enumerate(types) if t == "eeg"]
        X = X - X[:, eeg].mean(axis=1, keepdims=True)
    elif ref == "none":
        pass
    else:  # explicit channel name(s), e.g. a recorded earlobe electrode ("EXG1") or ["M1", "M2"]
        refs = [ref] if isinstance(ref, str) else list(ref)
        missing_ref = [r for r in refs if r not in ch_names]
        if missing_ref or not refs:
            raise ValueError(f"unknown ref {ref!r}: not a mode and not in ch_names ({missing_ref})")
        ref_idx = [ch_names.index(r) for r in refs]
        X = X - X[:, ref_idx].mean(axis=1, keepdims=True)
        info["ref_channels"] = refs
    info["steps"].append(f"re-reference: {ref}")

    keep = [i for i in range(len(ch_names)) if i not in ref_idx]
    if picks_out is not None:
        sub_idx = [names.index(ch_names[i]) for i in keep]
        idx, dist = pick_std(meta, picks_out, max_dist_mm=max_pick_dist_mm, restrict=sub_idx)
        keep = [ch_names.index(names[i]) for i in idx]
        info["picks_out"] = list(picks_out)
        info["pick_dist_mm"] = [round(d, 1) for d in dist]
    X = X[:, keep]
    out_names = [ch_names[i] for i in keep]

    from .data import filter_epochs, resample_epochs, resample_ratio

    sf = float(sfreq)
    if target_sfreq is not None and abs(target_sfreq - sf) > 1e-9:
        info["resample"] = resample_ratio(sf, target_sfreq)
        X, sf = resample_epochs(X, sf, target_sfreq)
        info["steps"].append(f"resample_poly to {sf:g} Hz")
    if highpass:
        X = filter_epochs(X, sf, (highpass, None), order=2)
        info["steps"].append(f"high-pass {highpass:g} Hz (butterworth order 2, zero-phase)")
    if noise_uv_rms and noise_uv_rms > 0:
        rng = np.random.default_rng(seed)
        X = X + _noise(X.shape, sf, float(noise_uv_rms), noise_color, rng, float(highpass or 0.5))
        info["steps"].append(f"+ {noise_color} noise {noise_uv_rms:g} uV rms")
    lsb = 1.536 / float(gain)
    counts = np.rint(X / lsb)
    clipped = (counts > 32767) | (counts < -32768)
    X = (np.clip(counts, -32768, 32767) * lsb).astype(np.float32)
    info["steps"].append(f"quantize 16 bit, lsb {lsb:.4g} uV, range +-{32768 * lsb:.1f} uV")
    info.update(
        sfreq=sf,
        ch_names=out_names,
        lsb_uv=lsb,
        range_uv=32768 * lsb,
        clip_fraction=float(clipped.mean()),
        highpass=highpass,
        noise_uv_rms=float(noise_uv_rms),
        noise_color=noise_color,
        gain=gain,
        n_times=int(X.shape[-1]),
    )
    if tmin is not None:
        info["times"] = float(tmin) + np.arange(X.shape[-1]) / sf
    return X, sf, info


def load_emulated(
    dataset_id: str,
    trials,
    labels: Sequence[str] = tuple(EEG8_PILOT5),
    window: object = None,
    ref: str | Sequence[str] = "ear",
    chunk: int = 128,
    seed: int = 0,
    **emu_kw,
) -> tuple[np.ndarray, dict]:
    """Load trials of a std dataset through emulate_eeg8, then crop `window`.

    Loads every positioned EEG/misc channel (so an ear proxy can be found) plus any explicit
    `ref` channel(s) over the full stored epoch, emulates in chunks (noise seeded per chunk from
    `seed`), and crops last.
    """
    from . import schema
    from .data import crop_slice, load_epochs, resolve_window

    meta = schema.load_meta(dataset_id)
    reps = _channel_reps(meta, ("eeg", "misc"))
    picks = [int(i) for i in reps.idx]
    if ref not in ("ear", "ear_left", "ear_right", "linked_ears", "average", "none"):
        for r in [ref] if isinstance(ref, str) else list(ref):  # explicit (possibly unpositioned) reference
            if r not in meta["ch_names"]:
                raise ValueError(f"reference channel {r!r} not in {dataset_id}")
            if meta["ch_names"].index(r) not in picks:
                picks.append(meta["ch_names"].index(r))
    win = resolve_window(meta, window)
    out, info = None, {}
    for ci, s in enumerate(range(0, len(trials), chunk)):
        part = trials.iloc[s : s + chunk]
        Xp, li = load_epochs(dataset_id, part, picks=picks, meta=meta)
        child = int(np.random.SeedSequence([seed, ci]).generate_state(1)[0])
        Xe, sf, info = emulate_eeg8(
            Xp, li["sfreq"], li["ch_names"], meta, ref=ref, picks_out=list(labels), seed=child, **emu_kw
        )
        sl = crop_slice(float(meta["tmin"]), sf, Xe.shape[-1], win)
        if out is None:
            out = np.empty((len(trials), Xe.shape[1], sl.stop - sl.start), dtype=np.float32)
        out[s : s + len(part)] = Xe[..., sl]
        info["times"] = float(meta["tmin"]) + np.arange(sl.start, sl.stop) / sf
    if out is None:
        raise ValueError("no trials")
    info["window"] = win
    info["labels"] = list(labels)
    return out, info
