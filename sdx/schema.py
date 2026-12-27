"""Standardized dataset contract ("std format").

Every public dataset is converted once into this layout on the Modal volume:

    /vol/std/<dataset_id>/meta.json        dataset-level metadata (REQUIRED_META)
    /vol/std/<dataset_id>/trials.parquet   one row per epoch (REQUIRED_TRIAL_COLS + extras)
    /vol/std/<dataset_id>/X/<subject>.npy  float32 [n_trials, n_channels, n_times], microvolts

Conventions
- One epoch per trial, all channels of the recording (EEG and auxiliary EOG/EMG/audio),
  time-locked to a single documented event (`meta["time_zero"]`, usually cue onset).
- Epochs are wide: keep >= 0.5 s before time zero when the source allows it, and >= 0.5 s
  after the end of the imagery/production window. Windows are named in `meta["windows"]`.
- Keep the source sampling rate when <= 512 Hz; otherwise anti-alias and downsample to
  ~500 Hz. Do not band-limit beyond what the authors already applied (record it in
  `filters_applied`). High-frequency content is needed for muscle-artifact controls.
- Never drop trials for being "hard". Flag them with `bad=True` and keep them.
- Labels are what the participant was instructed to produce (ground truth = instruction).
- `trial_uid` is globally unique and stable: "<dataset_id>/<subject>/<session>/<run>/<trial_in_run:04d>".
- `run` is the finest contiguous recording unit (block). `order_in_session` is chronological.
- `ch_std` maps each channel to a standard 10-05 label (nearest position for non-10-20 caps,
  e.g. BioSemi ABC labels) or None for non-scalp channels. Montage emulation relies on it.

Use StdWriter to write and validate_std() to check. Experiments use load_meta/load_trials/load_X.
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .paths import STD

REQUIRED_TRIAL_COLS: dict[str, str] = {
    "trial_uid": "str",
    "subject": "str",
    "session": "str",
    "run": "str",
    "trial_in_run": "int",
    "order_in_session": "int",
    "onset_s": "float",  # seconds from start of the source recording file (NaN if unknown)
    "condition": "str",  # e.g. inner, pronounced, visualized, imagined, articulated, perceived, rest
    "label": "str",  # instructed target in the canonical label set ("" for rest/no-target)
    "cue": "str",  # what was presented, e.g. "arrow_up", "text:BA", "audio:BA"
    "file": "str",  # X file relative to the dataset dir (set by StdWriter)
    "row": "int",  # row in that X file (set by StdWriter)
    "bad": "bool",
}

REQUIRED_META: list[str] = [
    "dataset_id",
    "title",
    "source",  # {"url", "doi", "version", "license", "citation"}
    "sfreq",
    "tmin",  # time of first sample relative to time zero (s)
    "n_times",
    "time_zero",  # e.g. "visual cue onset"
    "windows",  # {"baseline": [a, b], "cue": [a, b], "imagery": [a, b], ...} relative to time zero
    "ch_names",
    "ch_types",  # eeg | eog | emg | ecg | misc | audio | stim
    "ch_std",  # nearest standard 10-05 label per channel, None for non-scalp
    "units",  # must be "uV"
    "reference",
    "filters_applied",
    "conditions",
    "design",  # {"label_order", "condition_blocking", "cue_modality", "sessions_per_subject", ...}
    "notes",  # list of strings: quirks, known confounds, QC decisions
    "provenance",  # {"script", "created_at", "raw_files": [...], "packages": {...}}
]

CH_TYPES = {"eeg", "eog", "emg", "ecg", "misc", "audio", "stim"}


def dataset_dir(dataset_id: str | Path, root: Path = STD) -> Path:
    p = Path(dataset_id)
    return p if p.is_absolute() else root / str(dataset_id)


def make_trial_uid(dataset_id: str, subject: str, session: str, run: str, trial_in_run: int) -> str:
    return f"{dataset_id}/{subject}/{session}/{run}/{int(trial_in_run):04d}"


class StdWriter:
    """Write a dataset in std format, one subject at a time (keeps memory bounded)."""

    def __init__(self, dataset_id: str, root: Path = STD):
        self.dataset_id = dataset_id
        self.dir = dataset_dir(dataset_id, root)
        (self.dir / "X").mkdir(parents=True, exist_ok=True)
        self._trials: list[pd.DataFrame] = []
        self._shape: tuple[int, int] | None = None

    def add_subject(self, subject: str, X: np.ndarray, trials: pd.DataFrame) -> None:
        if X.ndim != 3:
            raise ValueError(f"X must be [trials, channels, times], got {X.shape}")
        if len(trials) != len(X):
            raise ValueError(f"{subject}: {len(trials)} trial rows vs {len(X)} epochs")
        X = np.ascontiguousarray(X, dtype=np.float32)
        if not np.isfinite(X).all():
            raise ValueError(f"{subject}: non-finite values in X")
        if self._shape is None:
            self._shape = X.shape[1:]
        elif X.shape[1:] != self._shape:
            raise ValueError(f"{subject}: shape {X.shape[1:]} differs from {self._shape}")
        rel = f"X/{subject}.npy"
        np.save(self.dir / rel, X)
        t = trials.reset_index(drop=True).copy()
        t["subject"] = subject
        t["file"] = rel
        t["row"] = np.arange(len(X))
        self._trials.append(t)

    def finalize(self, meta: dict) -> dict:
        df = pd.concat(self._trials, ignore_index=True)
        meta = dict(meta)
        meta["dataset_id"] = self.dataset_id
        meta["n_trials"] = int(len(df))
        meta["n_subjects"] = int(df["subject"].nunique())
        meta.setdefault("provenance", {})
        meta["provenance"].setdefault("created_at", _dt.datetime.now(_dt.timezone.utc).isoformat())
        df.to_parquet(self.dir / "trials.parquet", index=False)
        (self.dir / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
        return validate_std(self.dir)


def load_meta(dataset_id: str | Path) -> dict:
    return json.loads((dataset_dir(dataset_id) / "meta.json").read_text())


def load_trials(dataset_id: str | Path) -> pd.DataFrame:
    return pd.read_parquet(dataset_dir(dataset_id) / "trials.parquet")


def load_X(dataset_id: str | Path, subject: str, mmap: bool = True) -> np.ndarray:
    return np.load(dataset_dir(dataset_id) / "X" / f"{subject}.npy", mmap_mode="r" if mmap else None)


def _label_sequence_stats(df: pd.DataFrame) -> list[dict]:
    """Repeat rate of consecutive labels vs. the rate expected under random order.

    Strongly elevated repeat rates mean labels are blocked in time, so slow drifts
    (impedance, fatigue, alpha) can masquerade as decodable content.
    """
    out = []
    keys = ["subject", "session", "condition"]
    for key, g in df.sort_values("order_in_session").groupby(keys):
        labels = g["label"].to_numpy()
        if len(labels) < 3 or len(set(labels)) < 2:
            continue
        observed = float(np.mean(labels[1:] == labels[:-1]))
        freqs = pd.Series(labels).value_counts(normalize=True).to_numpy()
        expected = float(np.sum(freqs**2))
        out.append(dict(zip(keys, key), n=len(labels), repeat_rate=observed, expected=expected))
    return out


def validate_std(dataset_id: str | Path, check_all_values: bool = True) -> dict:
    """Check a std dataset; raise ValueError listing every violation, else return a summary."""
    d = dataset_dir(dataset_id)
    problems: list[str] = []
    meta = json.loads((d / "meta.json").read_text())
    df = pd.read_parquet(d / "trials.parquet")

    for k in REQUIRED_META:
        if k not in meta:
            problems.append(f"meta missing '{k}'")
    n_ch = len(meta.get("ch_names", []))
    for k in ("ch_types", "ch_std"):
        if len(meta.get(k, [])) != n_ch:
            problems.append(f"meta '{k}' length {len(meta.get(k, []))} != {n_ch} channels")
    bad_types = set(meta.get("ch_types", [])) - CH_TYPES
    if bad_types:
        problems.append(f"unknown ch_types {bad_types}")
    if meta.get("units") != "uV":
        problems.append("units must be 'uV'")

    for col in REQUIRED_TRIAL_COLS:
        if col not in df.columns:
            problems.append(f"trials missing column '{col}'")
    if problems:
        raise ValueError("std validation failed:\n- " + "\n- ".join(problems))

    if df["trial_uid"].duplicated().any():
        problems.append(f"{int(df['trial_uid'].duplicated().sum())} duplicate trial_uid")
    if df[["file", "row"]].duplicated().any():
        problems.append("duplicate (file, row) pairs")
    dup = df.duplicated(["subject", "session", "order_in_session"])
    if dup.any():
        problems.append(f"{int(dup.sum())} duplicate order_in_session within subject/session")
    unknown_cond = set(df["condition"]) - set(meta["conditions"])
    if unknown_cond:
        problems.append(f"conditions not declared in meta: {unknown_cond}")

    eeg_idx = [i for i, t in enumerate(meta["ch_types"]) if t == "eeg"]
    amp = {}
    for rel, g in df.groupby("file"):
        f = d / rel
        if not f.exists():
            problems.append(f"missing {rel}")
            continue
        X = np.load(f, mmap_mode="r")
        if X.dtype != np.float32:
            problems.append(f"{rel}: dtype {X.dtype} (want float32)")
        if X.shape[0] != len(g) or sorted(g["row"]) != list(range(X.shape[0])):
            problems.append(f"{rel}: {X.shape[0]} epochs vs rows {len(g)}")
        if X.shape[1] != n_ch or X.shape[2] != int(meta["n_times"]):
            problems.append(f"{rel}: shape {X.shape[1:]} vs ({n_ch}, {meta['n_times']})")
        sample = X if check_all_values else X[: min(20, X.shape[0])]
        if not np.isfinite(sample).all():
            problems.append(f"{rel}: non-finite values")
        if eeg_idx:
            sd = np.median(np.asarray(sample[: min(50, sample.shape[0])][:, eeg_idx]).std(axis=-1))
            amp[rel] = float(sd)
            if not 0.3 <= sd <= 300:
                problems.append(f"{rel}: median EEG SD {sd:.3g} uV is implausible (units?)")
    if problems:
        raise ValueError("std validation failed:\n- " + "\n- ".join(problems))

    seq = _label_sequence_stats(df[df["label"] != ""])
    return {
        "dataset_id": meta["dataset_id"],
        "n_subjects": int(df["subject"].nunique()),
        "n_trials": int(len(df)),
        "n_channels": n_ch,
        "sfreq": meta["sfreq"],
        "trials_by_condition_label": df.groupby(["condition", "label"]).size().to_dict(),
        "bad_fraction": float(df["bad"].mean()),
        "median_eeg_sd_uV": amp,
        "label_repeat_rate_mean": float(np.mean([s["repeat_rate"] for s in seq])) if seq else None,
        "label_repeat_expected_mean": float(np.mean([s["expected"] for s in seq])) if seq else None,
    }
