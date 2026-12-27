"""Inference: blocked label permutation (with refitting), subject-level bootstrap / sign-flip,
binomial tests, multiple-comparison corrections and paired information differences.

p-values use the +1 correction p = (1 + #{null >= observed}) / (1 + n_perm), so p >= 1/(n_perm+1).
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np
import pandas as pd

from .evaluate import as_fit_predict, pooled_from_folds, run_folds
from .metrics import EPS, clip_probs, scores
from .splits import RUN_KEY, SESSION_KEY, group_key, trial_groups

_LOWER_IS_BETTER = {"ce_bits", "ece"}


def block_ids(trials: pd.DataFrame, permute_within: object = "run") -> np.ndarray:
    """Exchangeability blocks: 'run' -> (subject, session, run); 'session' -> (subject, session);
    'subject'; None/'all' -> one block; a column name or list of columns; or an explicit array."""
    n = len(trials)
    if permute_within is None or (isinstance(permute_within, str) and permute_within in ("all", "none")):
        return np.zeros(n, dtype=object)
    if isinstance(permute_within, str):
        cols = {"run": RUN_KEY, "session": SESSION_KEY}.get(permute_within, [permute_within])
        return group_key(trials, cols)
    if isinstance(permute_within, (list, tuple)) and all(isinstance(c, str) for c in permute_within) and set(permute_within) <= set(trials.columns):
        return group_key(trials, list(permute_within))
    arr = np.asarray(permute_within, dtype=object)
    if arr.shape != (n,):
        raise ValueError("permute_within array must have one entry per trial")
    return arr


def permute_labels(y: np.ndarray, blocks: np.ndarray, groups: np.ndarray | None, rng: np.random.Generator) -> np.ndarray:
    """Shuffle labels within blocks; at the trial_group level when groups span several rows."""
    y = np.asarray(y)
    out = y.copy()
    for b in pd.unique(blocks):
        rows = np.flatnonzero(blocks == b)
        if groups is None:
            out[rows] = rng.permutation(y[rows])
            continue
        g = groups[rows]
        _, first, inv = np.unique(g, return_index=True, return_inverse=True)
        if len(first) == len(rows):
            out[rows] = rng.permutation(y[rows])
            continue
        glab = y[rows][first]
        if np.any(y[rows] != glab[inv]):
            raise ValueError(
                "labels differ within a trial_group, so labels cannot be permuted at the group level; "
                "pass permute_groups=False to permute rows (only if rows of a group are exchangeable)"
            )
        out[rows] = rng.permutation(glab)[inv]
    return out


def _metric(s: dict, metric: str) -> float:
    v = float(s[metric])
    return -v if metric in _LOWER_IS_BETTER else v


def _p_value(observed: float, null: np.ndarray) -> float:
    return float((1 + np.sum(null >= observed - 1e-12)) / (1 + len(null)))


def permutation_test(
    fit_predict: object,
    X: np.ndarray,
    y: Sequence[int],
    trials: pd.DataFrame,
    splits: Sequence,
    n_perm: int = 200,
    metric: str = "info_bits",
    permute_within: object = "run",
    n_jobs: int = 1,
    seed: int = 0,
    n_classes: int | None = None,
    permute_groups: bool = True,
) -> dict:
    """Blocked permutation test with full refitting (Ojala & Garriga test 1).

    Labels are shuffled within exchangeability blocks (default: runs; at the trial_group level
    when groups have several rows), then the whole cross-validation is re-run and the pooled
    metric recomputed. Same splits for observed and null. Lower-is-better metrics (ce_bits, ece)
    are sign-flipped internally; returned values are in natural units.

    fit_predict: estimator, zero-argument factory, or fit_predict(X_tr, y_tr, X_te) -> (n, K).
    Returns {observed, null (ndarray), p, n_perm, metric, permute_within, observed_scores}.
    """
    X = np.asarray(X)
    y = np.asarray(y, dtype=int)
    K = int(n_classes or y.max() + 1)
    fp = as_fit_predict(fit_predict, K)
    blocks = block_ids(trials, permute_within)
    groups = trial_groups(trials) if permute_groups else None
    obs_scores = pooled_from_folds(run_folds(fp, X, y, splits, K), y)
    observed = _metric(obs_scores, metric)
    seeds = np.random.SeedSequence(seed).spawn(n_perm)

    def one(ss: np.random.SeedSequence) -> float:
        yp = permute_labels(y, blocks, groups, np.random.default_rng(ss))
        return _metric(pooled_from_folds(run_folds(fp, X, yp, splits, K), yp), metric)

    if n_jobs == 1:
        null = np.array([one(s) for s in seeds])
    else:
        from joblib import Parallel, delayed

        null = np.array(Parallel(n_jobs=n_jobs)(delayed(one)(s) for s in seeds))
    p = _p_value(observed, null)
    sign = -1.0 if metric in _LOWER_IS_BETTER else 1.0
    return {
        "observed": sign * observed,
        "null": sign * null,
        "p": p,
        "n_perm": int(n_perm),
        "metric": metric,
        "permute_within": str(permute_within),
        "observed_scores": obs_scores,
    }


def test_label_permutation(
    y: Sequence[int],
    P: np.ndarray,
    prior: np.ndarray | None = None,
    blocks: np.ndarray | None = None,
    n_perm: int = 1000,
    metric: str = "info_bits",
    seed: int = 0,
    groups: np.ndarray | None = None,
) -> dict:
    """Fast variant: keep out-of-sample predictions fixed and permute the *test* labels within
    blocks (no refitting). Tests association between predictions and labels given the trained
    models; it does not account for selection done on the test data.
    prior: (K,) or per-trial (n, K) training priors (needed for info_bits).
    """
    y = np.asarray(y, dtype=int)
    n = len(y)
    blocks = np.zeros(n, dtype=object) if blocks is None else np.asarray(blocks, dtype=object)
    rng = np.random.default_rng(seed)
    Pc = clip_probs(P)
    K = Pc.shape[1]
    pr = None if prior is None else clip_probs(np.broadcast_to(np.asarray(prior, float), (n, K)))
    r = np.arange(n)
    pred = Pc.argmax(1)

    def stat(lab: np.ndarray) -> float:
        if metric == "info_bits":
            prr = pr if pr is not None else np.full((n, K), 1.0 / K)
            return float(np.mean(np.log2(Pc[r, lab]) - np.log2(prr[r, lab])))
        if metric == "acc":
            return float(np.mean(pred == lab))
        if metric == "bal_acc":
            return float(np.mean([np.mean(pred[lab == c] == c) for c in np.unique(lab)]))
        if metric == "ce_bits":
            return -float(np.mean(-np.log2(Pc[r, lab])))
        raise ValueError(f"unsupported metric {metric!r}")

    observed = stat(y)
    null = np.array([stat(permute_labels(y, blocks, groups, rng)) for _ in range(n_perm)])
    sign = -1.0 if metric in _LOWER_IS_BETTER else 1.0
    return {"observed": sign * observed, "null": sign * null, "p": _p_value(observed, null), "n_perm": int(n_perm), "metric": metric}


test_label_permutation.__test__ = False  # not a pytest test despite the name


def bootstrap_ci(
    values: Sequence[float], n_boot: int = 10000, ci: float = 0.95, seed: int = 0, clusters: Sequence | None = None
) -> tuple[float, float]:
    """Percentile bootstrap CI of the mean (cluster bootstrap when cluster ids are given)."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    if clusters is None:
        boots = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(1)
    else:
        cl = np.asarray(clusters)
        ids = pd.unique(cl)
        sums = np.array([v[cl == c].sum() for c in ids])
        cnts = np.array([np.sum(cl == c) for c in ids])
        pick = rng.integers(0, len(ids), size=(n_boot, len(ids)))
        boots = sums[pick].sum(1) / cnts[pick].sum(1)
    a = (1 - ci) / 2
    return float(np.quantile(boots, a)), float(np.quantile(boots, 1 - a))


def subject_level(values: Sequence[float], n_boot: int = 10000, seed: int = 0) -> dict:
    """Group-level summary of one value per subject (e.g. info_bits).

    mean, sd, sem; 95% percentile-bootstrap CI (ci_low, ci_high); one-sided sign-flip p vs 0
    (exact for n <= 16); upper95 = one-sided 95% upper bound = max(t-based, bootstrap) - use it
    to state "at most X bits/trial" for null results.
    """
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    n = len(v)
    out: dict = {"n": int(n)}
    if n == 0:
        return out | {k: float("nan") for k in ("mean", "sd", "sem", "ci_low", "ci_high", "p_signflip", "upper95", "upper95_t", "upper95_boot")}
    mean = float(v.mean())
    sd = float(v.std(ddof=1)) if n > 1 else float("nan")
    sem = sd / math.sqrt(n) if n > 1 else float("nan")
    rng = np.random.default_rng(seed)
    boots = v[rng.integers(0, n, size=(n_boot, n))].mean(1)
    if n <= 16:
        signs = 1 - 2 * ((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
        null = (signs * v).mean(1)
        p = float(np.mean(null >= mean - 1e-12))
    else:
        signs = rng.choice([-1.0, 1.0], size=(n_boot, n))
        null = (signs * v).mean(1)
        p = float((1 + np.sum(null >= mean - 1e-12)) / (1 + n_boot))
    if n > 1:
        from scipy.stats import t as student_t

        up_t = mean + float(student_t.ppf(0.95, n - 1)) * sem
    else:
        up_t = float("nan")
    up_b = float(np.quantile(boots, 0.95))
    return out | {
        "mean": mean,
        "sd": sd,
        "sem": sem,
        "ci_low": float(np.quantile(boots, 0.025)),
        "ci_high": float(np.quantile(boots, 0.975)),
        "p_signflip": p,
        "upper95": float(np.nanmax([up_t, up_b])),
        "upper95_t": float(up_t),
        "upper95_boot": up_b,
    }


def binomial_p(k: int, n: int, p0: float = 0.5) -> float:
    """Exact one-sided P(X >= k) for X ~ Binomial(n, p0)."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if p0 <= 0:
        return 0.0
    if p0 >= 1:
        return 1.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p0) + (n - i) * math.log1p(-p0) for i in range(k, n + 1)]
    m = max(logs)
    return float(min(1.0, math.exp(m) * sum(math.exp(x - m) for x in logs)))


def holm(pvals: Sequence[float]) -> np.ndarray:
    """Holm-Bonferroni adjusted p-values (original order)."""
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adj = np.minimum(1.0, np.maximum.accumulate((m - np.arange(m)) * p[order]))
    out = np.empty(m)
    out[order] = adj
    return out


def bh_fdr(pvals: Sequence[float]) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (q-values, original order)."""
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    order = np.argsort(p)
    q = p[order] * m / np.arange(1, m + 1)
    q = np.minimum(1.0, np.minimum.accumulate(q[::-1])[::-1])
    out = np.empty(m)
    out[order] = q
    return out


def paired_bits(
    P_a: np.ndarray,
    P_b: np.ndarray,
    y: Sequence[int],
    n_boot: int = 10000,
    seed: int = 0,
    clusters: Sequence | None = None,
    eps: float = EPS,
) -> dict:
    """Added bits of model A over model B on identical trials: per-trial log2 P_a(true) - log2 P_b(true).

    P_b may be a (K,) prior or per-trial (n, K) priors (then the mean equals A's info_bits).
    clusters (e.g. run or subject ids) gives a cluster bootstrap, respecting dependence.
    Returns mean, ci_low, ci_high (95% percentile bootstrap), sd, n, n_clusters, per_trial.
    """
    y = np.asarray(y, dtype=int)
    n = len(y)
    Pa = clip_probs(P_a, eps)
    Pb = clip_probs(np.broadcast_to(np.asarray(P_b, float), Pa.shape), eps)
    r = np.arange(n)
    d = np.log2(Pa[r, y]) - np.log2(Pb[r, y])
    lo, hi = bootstrap_ci(d, n_boot=n_boot, seed=seed, clusters=clusters)
    return {
        "mean": float(d.mean()),
        "ci_low": lo,
        "ci_high": hi,
        "sd": float(d.std(ddof=1)) if n > 1 else float("nan"),
        "n": int(n),
        "n_clusters": int(len(pd.unique(np.asarray(clusters)))) if clusters is not None else int(n),
        "per_trial": d,
    }


__all__ = [
    "block_ids",
    "permute_labels",
    "permutation_test",
    "test_label_permutation",
    "bootstrap_ci",
    "subject_level",
    "binomial_p",
    "holm",
    "bh_fdr",
    "paired_bits",
]
