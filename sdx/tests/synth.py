"""Synthetic trials and epochs for tests and leakage demonstrations (importable as sdx.tests.synth).

make_trials   std-format trials table (runs, sessions, random or blocked label order)
make_epochs   pink background noise + optional class-specific induced 10 Hz power (random phase)
              and class-specific evoked responses (phase-locked), in microvolts
add_drift     slow per-channel random-walk gain drift across each subject's timeline
write_std     write a small std dataset with sdx.schema.StdWriter (for data-loading tests)
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from sdx import schema


def make_trials(
    n_subjects: int = 1,
    n_sessions: int = 1,
    n_runs: int = 4,
    n_per_run: int = 40,
    classes: Sequence[str] = ("a", "b", "c", "d"),
    order: str = "random",
    block_len: int = 10,
    fixed_block_order: bool = False,
    seed: int = 0,
    dataset_id: str = "synth",
    condition: str = "imagined",
) -> pd.DataFrame:
    """Balanced trials. order='random' shuffles labels within each run; order='blocked' puts
    labels in contiguous blocks of block_len (block order random per run unless fixed_block_order)."""
    rng = np.random.default_rng(seed)
    K = len(classes)
    if n_per_run % K:
        raise ValueError("n_per_run must be a multiple of the number of classes")
    rows = []
    for s in range(n_subjects):
        subj = f"S{s + 1:02d}"
        row_in_file = 0
        for ses_i in range(n_sessions):
            ses = f"ses-{ses_i + 1}"
            o = 0
            for run_i in range(n_runs):
                run = f"run-{run_i + 1}"
                if order == "random":
                    labs = rng.permutation(np.repeat(np.arange(K), n_per_run // K))
                elif order == "blocked":
                    n_blocks = n_per_run // block_len
                    if n_blocks % K:
                        raise ValueError("n_per_run / block_len must be a multiple of K")
                    blocks = np.tile(np.arange(K), n_blocks // K)
                    if not fixed_block_order:
                        blocks = rng.permutation(blocks)
                    labs = np.repeat(blocks, block_len)
                else:
                    raise ValueError("order must be 'random' or 'blocked'")
                for t, lab in enumerate(labs):
                    rows.append(
                        dict(
                            trial_uid=schema.make_trial_uid(dataset_id, subj, ses, run, t),
                            subject=subj, session=ses, run=run, trial_in_run=t, order_in_session=o,
                            onset_s=float(o) * 4.0, condition=condition, label=str(classes[lab]),
                            cue=f"text:{classes[lab]}", file=f"X/{subj}.npy", row=row_in_file, bad=False,
                        )
                    )
                    o += 1
                    row_in_file += 1
    return pd.DataFrame(rows)


def _pink(rng: np.random.Generator, shape: tuple[int, ...], sfreq: float) -> np.ndarray:
    n = shape[-1]
    f = np.fft.rfftfreq(n, 1.0 / sfreq)
    w = np.zeros_like(f)
    w[1:] = 1.0 / np.sqrt(np.maximum(f[1:], 1.0))
    spec = (rng.standard_normal(shape[:-1] + (len(f),)) + 1j * rng.standard_normal(shape[:-1] + (len(f),))) * w
    x = np.fft.irfft(spec, n=n, axis=-1)
    return x / x.std()


def make_epochs(
    y: Sequence[int],
    n_channels: int = 8,
    sfreq: float = 125.0,
    tmin: float = -0.5,
    tmax: float = 2.5,
    induced: float = 0.0,
    evoked: float = 0.0,
    noise_uv: float = 10.0,
    signal_channels: Sequence[int] | None = None,
    seed: int = 0,
) -> np.ndarray:
    """float32 [n, ch, t] in uV. Class k adds (a) a 10 Hz oscillation with random phase and
    amplitude `induced` uV on spatial pattern a_k during 0.5-2.5 s, and (b) an evoked bump
    (Gaussian, peak 0.3 s, sd 0.08 s) of amplitude `evoked` uV on pattern b_k. Patterns live on
    `signal_channels` (default: all). Background: spatially mixed pink noise, `noise_uv` rms."""
    y = np.asarray(y, dtype=int)
    rng = np.random.default_rng(seed)
    n = len(y)
    K = int(y.max()) + 1
    T = int(round((tmax - tmin) * sfreq))
    t = tmin + np.arange(T) / sfreq
    mix = np.eye(n_channels) + 0.3 * rng.standard_normal((n_channels, n_channels)) / np.sqrt(n_channels)
    X = np.einsum("ij,njt->nit", mix, _pink(rng, (n, n_channels, T), sfreq))
    X *= noise_uv / X.std()
    sig = np.arange(n_channels) if signal_channels is None else np.asarray(signal_channels)
    pat_rng = np.random.default_rng(seed + 1000)
    if induced:
        A = np.zeros((K, n_channels))
        A[:, sig] = np.abs(pat_rng.standard_normal((K, len(sig)))) + 0.2
        A /= np.linalg.norm(A, axis=1, keepdims=True)
        env = np.clip((t - 0.5) / 0.1, 0, 1) * np.clip((2.5 - t) / 0.1, 0, 1)
        phase = rng.uniform(0, 2 * np.pi, n)
        amp = induced * np.exp(0.2 * rng.standard_normal(n))
        s = amp[:, None] * env[None] * np.sin(2 * np.pi * 10.0 * t[None] + phase[:, None])
        X += A[y][:, :, None] * s[:, None, :]
    if evoked:
        B = np.zeros((K, n_channels))
        B[:, sig] = pat_rng.standard_normal((K, len(sig)))
        B /= np.linalg.norm(B, axis=1, keepdims=True)
        w = np.exp(-0.5 * ((t - 0.3) / 0.08) ** 2)
        X += evoked * B[y][:, :, None] * w[None, None, :]
    return X.astype(np.float32)


def add_drift(
    X: np.ndarray,
    trials: pd.DataFrame,
    step_sd: float = 0.15,
    seed: int = 0,
    kind: str = "walk",
    amp: float = 0.6,
    periods: Sequence[float] = (30.0, 60.0, 120.0),
) -> np.ndarray:
    """Multiply each channel by exp(d(t)) over every subject's chronological timeline (continuous
    across runs and sessions): a label-independent drift. kind='walk': random walk with step_sd
    per trial; kind='slow': per-channel sum of sinusoids with the given periods (in trials) and
    random phases, rms ~ amp (nearly constant within a 10-trial block)."""
    from sdx.splits import chronological_order

    rng = np.random.default_rng(seed)
    X = np.array(X, dtype=np.float64, copy=True)
    order = chronological_order(trials)
    subj = trials["subject"].astype(str).to_numpy()
    for s in pd.unique(subj):
        rows = order[subj[order] == s]
        if kind == "walk":
            d = np.cumsum(rng.normal(0.0, step_sd, size=(len(rows), X.shape[1])), axis=0)
        elif kind == "slow":
            tt = np.arange(len(rows))[:, None]
            d = np.zeros((len(rows), X.shape[1]))
            for P in periods:
                d += np.sin(2 * np.pi * tt / P + rng.uniform(0, 2 * np.pi, X.shape[1])[None, :])
            d *= amp * np.sqrt(2.0 / len(periods))
        else:
            raise ValueError("kind must be 'walk' or 'slow'")
        X[rows] *= np.exp(d)[:, :, None]
    return X.astype(np.float32)


def std_meta(ch_names: Sequence[str], ch_types: Sequence[str], ch_std: Sequence, sfreq: float, tmin: float, n_times: int, ch_pos=None, conditions=("imagined",)) -> dict:
    meta = {
        "title": "synthetic test dataset",
        "source": {"url": "", "doi": "", "version": "0", "license": "CC0", "citation": "synthetic"},
        "sfreq": float(sfreq),
        "tmin": float(tmin),
        "n_times": int(n_times),
        "time_zero": "cue onset",
        "windows": {"baseline": [-0.5, 0.0], "cue": [0.0, 0.5], "imagery": [0.5, 2.5]},
        "ch_names": list(ch_names),
        "ch_types": list(ch_types),
        "ch_std": list(ch_std),
        "units": "uV",
        "reference": "synthetic",
        "filters_applied": "none",
        "conditions": list(conditions),
        "design": {"label_order": "random", "condition_blocking": "none", "cue_modality": "text"},
        "notes": [],
        "provenance": {"script": "sdx/tests/synth.py"},
    }
    if ch_pos is not None:
        meta["ch_pos"] = ch_pos
    return meta


def write_std(root: Path, dataset_id: str, trials: pd.DataFrame, X_by_subject: dict, meta: dict) -> Path:
    """Write a std dataset under root/dataset_id; returns its absolute directory."""
    w = schema.StdWriter(dataset_id, root=Path(root))
    for subj, X in X_by_subject.items():
        t = trials[trials["subject"] == subj].drop(columns=["file", "row"], errors="ignore")
        w.add_subject(subj, X, t)
    w.finalize(meta)
    return (Path(root) / dataset_id).resolve()
