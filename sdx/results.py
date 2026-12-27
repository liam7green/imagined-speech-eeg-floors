"""Standard result records and storage under /vol/results/<experiment>/.

    from sdx.results import make_record, write_records, write_predictions, collect
    recs = [make_record(experiment="x1", dataset="ds003626", subject=s, decoder="riemann_ts_lr",
                        split="cross_session", **fold_rec) for fold_rec in fold_records]
    write_records(recs, "x1", "riemann_cross_session")       # .parquet + .csv
    write_predictions(preds, "x1", "riemann_cross_session")  # per-trial probabilities
    vol.commit()                                             # in Modal, after writing

Keep failures and null results: write them like any other record (fill `notes`).
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from .paths import RESULTS

RECORD_COLUMNS: list[str] = [
    "experiment", "dataset", "subject", "condition", "split", "fold", "decoder", "montage",
    "n_channels", "window", "sfreq", "emulation", "n_train", "n_test", "n_classes", "acc",
    "bal_acc", "ce_bits", "prior_ce_bits", "info_bits", "ece", "perm_p", "n_perm", "seed",
    "code_version", "timestamp", "notes",
]
_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")


def code_version() -> str:
    """Short SHA-1 over the sdx library sources (tests excluded) - identifies the code state."""
    root = Path(__file__).resolve().parent
    h = hashlib.sha1()
    for p in sorted(root.glob("*.py")):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def _plain(v: object) -> object:
    """Parquet-friendly scalar: numpy -> python, containers -> JSON strings."""
    if isinstance(v, np.generic):
        return v.item()
    if isinstance(v, (list, tuple, dict, np.ndarray)):
        if isinstance(v, np.ndarray):
            v = v.tolist()
        return json.dumps(v, default=str)
    return v


def make_record(**fields: object) -> dict:
    """One result row: standard columns (missing -> None) + any extra fields, plus
    code_version and timestamp when not given."""
    rec = {c: None for c in RECORD_COLUMNS}
    rec.update(fields)
    if rec.get("code_version") is None:
        rec["code_version"] = code_version()
    if rec.get("timestamp") is None:
        rec["timestamp"] = _now()
    return {k: _plain(v) for k, v in rec.items()}


def records_frame(records: Iterable[dict]) -> pd.DataFrame:
    """DataFrame with standard columns first (in order), extras after."""
    recs = [make_record(**r) for r in records]
    df = pd.DataFrame(recs)
    extra = [c for c in df.columns if c not in RECORD_COLUMNS]
    df = df[RECORD_COLUMNS + extra]
    for c in df.columns:  # mixed object columns (e.g. None + float) -> keep parquet happy
        if df[c].dtype == object:
            vals = [v for v in df[c] if v is not None and not (isinstance(v, float) and math.isnan(v))]
            if vals and not all(isinstance(v, (int, float, bool)) for v in vals):
                df[c] = df[c].map(lambda v: None if v is None else str(v))
    return df


def _out_dir(experiment: str, root: Path | str | None) -> Path:
    if not _NAME_RE.match(experiment):
        raise ValueError(f"bad experiment name {experiment!r}")
    d = Path(root) if root is not None else RESULTS
    d = d / experiment
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_records(records: Iterable[dict], experiment: str, name: str, root: Path | str | None = None) -> Path:
    """Write records to <root>/<experiment>/<name>.parquet and .csv (root default /vol/results)."""
    if not _NAME_RE.match(name):
        raise ValueError(f"bad file name {name!r}")
    df = records_frame(records)
    d = _out_dir(experiment, root)
    path = d / f"{name}.parquet"
    df.to_parquet(path, index=False)
    df.to_csv(d / f"{name}.csv", index=False)
    return path


def write_predictions(predictions: pd.DataFrame, experiment: str, name: str, root: Path | str | None = None, **meta: object) -> Path:
    """Per-trial predictions -> <root>/<experiment>/<name>.predictions.parquet.

    meta (e.g. decoder, dataset, classes) is added as constant columns; class names stored in
    predictions.attrs['classes'] are written as a JSON 'classes' column.
    """
    if not _NAME_RE.match(name):
        raise ValueError(f"bad file name {name!r}")
    df = predictions.copy()
    for k, v in meta.items():
        df[k] = _plain(v)
    if "classes" not in df.columns and predictions.attrs.get("classes"):
        df["classes"] = json.dumps(list(predictions.attrs["classes"]))
    df["code_version"] = code_version()
    path = _out_dir(experiment, root) / f"{name}.predictions.parquet"
    df.attrs = {}
    df.to_parquet(path, index=False)
    return path


def collect(experiment: str, root: Path | str | None = None, predictions: bool = False) -> pd.DataFrame:
    """Concatenate all record files (or all prediction files) of an experiment, adding 'source'."""
    d = (Path(root) if root is not None else RESULTS) / experiment
    if predictions:
        files = sorted(d.glob("*.predictions.parquet"))
    else:
        files = sorted(p for p in d.glob("*.parquet") if not p.name.endswith(".predictions.parquet"))
    if not files:
        return pd.DataFrame(columns=RECORD_COLUMNS if not predictions else None)
    frames = []
    for f in files:
        df = pd.read_parquet(f)
        df["source"] = f.name
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def records_from_cv(fold_records: Iterable[dict], **common: object) -> list[dict]:
    """Merge cross_validate fold records with experiment-level fields into standard records."""
    return [make_record(**{**common, **r}) for r in fold_records]
