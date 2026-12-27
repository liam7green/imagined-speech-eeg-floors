"""Cross-validation splits that respect time, sessions and parent trials.

Every generator takes a trials DataFrame (std columns; rows = epochs in X order) and returns a
list of (train_idx, test_idx, info) with *positional* integer indices. All generators keep every
`trial_group` (parent trial shared by stage-epochs; defaults to trial_uid) on one side: a training
row sharing a group with the test set is dropped from training (counted in info).

Headline numbers: cross_session, leave_one_run_out / leave_one_group_out, contiguous_kfold,
cross_subject. leaky_random_kfold exists only to demonstrate leakage.
"""

from __future__ import annotations

import re
from typing import Sequence

import numpy as np
import pandas as pd

Split = tuple[np.ndarray, np.ndarray, dict]
RUN_KEY = ["subject", "session", "run"]
SESSION_KEY = ["subject", "session"]


class SplitError(AssertionError):
    """A split violates trial independence (shared rows, trial_uid or trial_group)."""


def natural_key(value: object) -> tuple:
    parts = re.split(r"(\d+)", str(value))
    return tuple((0, int(p)) if p.isdigit() else (1, p) for p in parts)


def trial_groups(trials: pd.DataFrame) -> np.ndarray:
    """trial_group per row as str, falling back to trial_uid when absent/empty."""
    uid = trials["trial_uid"].astype(str)
    if "trial_group" not in trials.columns:
        return uid.to_numpy()
    g = trials["trial_group"].astype(object)
    missing = g.isna() | (g.astype(str) == "")
    return g.where(~missing, uid).astype(str).to_numpy()


def group_key(trials: pd.DataFrame, cols: str | Sequence[str]) -> np.ndarray:
    """Composite string key per row, e.g. 'S01|ses-1|run-2' for ['subject','session','run']."""
    cols = [cols] if isinstance(cols, str) else list(cols)
    missing = [c for c in cols if c not in trials.columns]
    if missing:
        raise KeyError(f"trials lack columns {missing}")
    parts = [trials[c].astype(str).to_numpy() for c in cols]
    if len(parts) == 1:
        return parts[0]
    return np.array(["|".join(t) for t in zip(*parts)], dtype=object)


def chronological_order(trials: pd.DataFrame) -> np.ndarray:
    """Positional indices sorted by subject, session (natural) and order_in_session."""
    keys = list(
        zip(
            map(natural_key, trials["subject"]),
            map(natural_key, trials["session"]),
            trials["order_in_session"].astype(int),
        )
    )
    return np.array(sorted(range(len(trials)), key=keys.__getitem__), dtype=int)


def _finalize(train: np.ndarray, test: np.ndarray, groups: np.ndarray, info: dict) -> Split:
    test_groups = np.unique(groups[test])
    overlap = train & np.isin(groups, test_groups)
    train = train & ~overlap
    info["n_group_overlap_dropped"] = int(overlap.sum())
    info["n_train"] = int(train.sum())
    info["n_test"] = int(test.sum())
    return np.flatnonzero(train), np.flatnonzero(test), info


def leave_one_group_out(trials: pd.DataFrame, col: str | Sequence[str], name: str | None = None) -> list[Split]:
    """One fold per unique value of `col` (a column or list of columns forming a composite key).

    Use ["subject", "session", "run"] for runs (run labels repeat across sessions).
    """
    cols = [col] if isinstance(col, str) else list(col)
    key = group_key(trials, cols)
    values = sorted(pd.unique(key), key=natural_key)
    if len(values) < 2:
        raise ValueError(f"leave_one_group_out needs >= 2 distinct {cols}, got {len(values)}")
    groups = trial_groups(trials)
    out = []
    for fold, v in enumerate(values):
        te = key == v
        info = {"split": name or f"logo:{'+'.join(cols)}", "fold": fold, "test_group": str(v)}
        out.append(_finalize(~te, te, groups, info))
    return out


def leave_one_run_out(trials: pd.DataFrame) -> list[Split]:
    """Leave one (subject, session, run) block out."""
    return leave_one_group_out(trials, RUN_KEY, name="leave_one_run_out")


def cross_session(trials: pd.DataFrame) -> list[Split]:
    """Test on one (subject, session), train on all other sessions present (of any subject).

    Pass a single subject's trials for within-subject cross-session decoding.
    Raises ValueError if any subject has fewer than 2 sessions.
    """
    n_ses = trials.groupby(trials["subject"].astype(str))["session"].nunique()
    few = n_ses[n_ses < 2]
    if len(few):
        raise ValueError(f"cross_session needs >= 2 sessions per subject; single-session: {list(few.index)[:10]}")
    return leave_one_group_out(trials, SESSION_KEY, name="cross_session")


def cross_subject(trials: pd.DataFrame) -> list[Split]:
    """Leave one subject out (raises if < 2 subjects)."""
    return leave_one_group_out(trials, "subject", name="cross_subject")


def contiguous_kfold(trials: pd.DataFrame, n_splits: int = 5, gap: int = 0) -> list[Split]:
    """Chronological blocks: each subject's timeline (session, then order_in_session) is cut into
    n_splits contiguous blocks of ~equal size (never splitting a trial_group); fold k tests block k
    of every subject. `gap` trials on each side of the test block (within the subject's timeline)
    are removed from training to limit leakage from slow drift.
    """
    if n_splits < 2:
        raise ValueError("n_splits must be >= 2")
    n = len(trials)
    groups = trial_groups(trials)
    subj = trials["subject"].astype(str).to_numpy()
    order = chronological_order(trials)
    fold_of = np.full(n, -1)
    timelines: dict[str, np.ndarray] = {}
    for s in sorted(pd.unique(subj), key=natural_key):
        rows = order[subj[order] == s]
        timelines[s] = rows
        g_rows = groups[rows]
        _, first = np.unique(g_rows, return_index=True)
        g_seq = g_rows[np.sort(first)]
        if len(g_seq) < n_splits:
            raise ValueError(f"subject {s}: {len(g_seq)} trial groups < n_splits={n_splits}")
        sizes = pd.Series(g_rows).value_counts().reindex(g_seq).to_numpy()
        mid = np.cumsum(sizes) - sizes / 2.0
        g_fold = np.minimum(n_splits - 1, np.floor(n_splits * mid / sizes.sum()).astype(int))
        if len(np.unique(g_fold)) < n_splits:  # very unequal group sizes: split by group count
            g_fold = np.concatenate([np.full(len(b), k) for k, b in enumerate(np.array_split(np.arange(len(g_seq)), n_splits))])
        lut = dict(zip(g_seq, g_fold))
        fold_of[rows] = [lut[g] for g in g_rows]
    out = []
    for k in range(n_splits):
        te = fold_of == k
        excluded = np.zeros(n, dtype=bool)
        spans = []
        for s, rows in timelines.items():
            pos = np.flatnonzero(te[rows])
            if len(pos) == 0:
                continue
            a, b = int(pos.min()), int(pos.max())
            lo, hi = max(0, a - gap), min(len(rows), b + gap + 1)
            near = rows[lo:hi]
            excluded[near[~te[near]]] = True
            t_rows = trials.iloc[rows[[a, b]]]
            spans.append(
                f"{s}:{t_rows['session'].iloc[0]}#{int(t_rows['order_in_session'].iloc[0])}"
                f"-{t_rows['session'].iloc[1]}#{int(t_rows['order_in_session'].iloc[1])}"
            )
        # drop whole groups touched by the exclusion zone
        excluded |= np.isin(groups, np.unique(groups[excluded])) & ~te
        info = {
            "split": f"contiguous_kfold{n_splits}" + (f"_gap{gap}" if gap else ""),
            "fold": k,
            "test_group": "; ".join(spans),
            "n_gap_removed": int(excluded.sum()),
        }
        out.append(_finalize(~te & ~excluded, te, groups, info))
    return out


def leaky_random_kfold(trials: pd.DataFrame, n_splits: int = 5, seed: int = 0) -> list[Split]:
    """FOR LEAKAGE DEMONSTRATIONS ONLY. Shuffled k-fold over trial groups, ignoring time.

    Temporal neighbours land on both sides, so slow drift + blocked labels look decodable.
    Never use for headline numbers.
    """
    groups = trial_groups(trials)
    ug = np.array(sorted(pd.unique(groups)))
    if len(ug) < n_splits:
        raise ValueError(f"{len(ug)} trial groups < n_splits={n_splits}")
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(ug))
    out = []
    for k, part in enumerate(np.array_split(perm, n_splits)):
        te = np.isin(groups, ug[part])
        info = {
            "split": f"leaky_random_kfold{n_splits}",
            "fold": k,
            "test_group": f"random part {k}",
            "warning": "random CV leaks temporal drift; demonstration only",
        }
        out.append(_finalize(~te, te, groups, info))
    return out


def check_split(trials: pd.DataFrame, train_idx: Sequence[int], test_idx: Sequence[int], label_col: str = "label") -> dict:
    """Raise SplitError if the split shares rows, trial_uid or trial_group; else return diagnostics.

    Diagnostics: sizes, class counts per side, classes missing from train/test, subjects/sessions.
    """
    tr = np.asarray(train_idx, dtype=int)
    te = np.asarray(test_idx, dtype=int)
    n = len(trials)
    if tr.size == 0 or te.size == 0:
        raise SplitError(f"empty side: n_train={tr.size}, n_test={te.size}")
    for nm, ix in (("train", tr), ("test", te)):
        if ix.min() < 0 or ix.max() >= n:
            raise SplitError(f"{nm} indices out of range [0, {n})")
        if len(np.unique(ix)) != len(ix):
            raise SplitError(f"duplicate {nm} indices")
    both = np.intersect1d(tr, te)
    if both.size:
        raise SplitError(f"{both.size} rows on both sides, e.g. {both[:5].tolist()}")
    uid = trials["trial_uid"].astype(str).to_numpy()
    shared_uid = np.intersect1d(uid[tr], uid[te])
    if shared_uid.size:
        raise SplitError(f"{shared_uid.size} trial_uid on both sides, e.g. {shared_uid[:3].tolist()}")
    groups = trial_groups(trials)
    shared_g = np.intersect1d(groups[tr], groups[te])
    if shared_g.size:
        raise SplitError(f"{shared_g.size} trial_group on both sides, e.g. {shared_g[:3].tolist()}")
    diag: dict = {"n_train": int(tr.size), "n_test": int(te.size)}
    if label_col in trials.columns:
        lab = trials[label_col].astype(str).to_numpy()
        ctr = pd.Series(lab[tr]).value_counts().sort_index()
        cte = pd.Series(lab[te]).value_counts().sort_index()
        diag["train_counts"] = {str(k): int(v) for k, v in ctr.items()}
        diag["test_counts"] = {str(k): int(v) for k, v in cte.items()}
        diag["classes_missing_in_train"] = sorted(set(cte.index) - set(ctr.index))
        diag["classes_missing_in_test"] = sorted(set(ctr.index) - set(cte.index))
        diag["test_majority_fraction"] = float(cte.max() / cte.sum())
    for col in ("subject", "session"):
        if col in trials.columns:
            v = trials[col].astype(str).to_numpy()
            diag[f"train_{col}s"] = sorted(set(v[tr]), key=natural_key)
            diag[f"test_{col}s"] = sorted(set(v[te]), key=natural_key)
    return diag
