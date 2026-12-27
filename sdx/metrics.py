"""Scores in bits. Headline metric: info_bits = prior_ce_bits - ce_bits, where the prior is the
*training-fold* class prior (Laplace-smoothed). Positive = the decoder assigns the true class more
probability than the label base rate does; 1 bit = doubling the (geometric-mean) probability of the
true class. Pure numpy.
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np

EPS = 1e-6


def clip_probs(P: np.ndarray, eps: float = EPS) -> np.ndarray:
    """Clip probabilities to [eps, 1] and renormalize rows."""
    P = np.clip(np.asarray(P, dtype=float), eps, 1.0)
    return P / P.sum(axis=-1, keepdims=True)


def softmax(z: np.ndarray, axis: int = -1) -> np.ndarray:
    z = np.asarray(z, dtype=float)
    z = z - z.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def prior_from_labels(y_train: Sequence[int], K: int, alpha: float = 1.0) -> np.ndarray:
    """Laplace-smoothed class prior (counts + alpha) / (n + K * alpha) over classes 0..K-1."""
    y = np.asarray(y_train, dtype=int)
    counts = np.bincount(y, minlength=K)[:K].astype(float)
    return (counts + alpha) / (counts.sum() + K * alpha)


def expand_proba(P: np.ndarray, present: Sequence[int], K: int, prior: np.ndarray | None = None) -> np.ndarray:
    """Map probabilities over the classes a model saw (`present`) to all K classes.

    Classes absent from training get their (smoothed) prior probability; the model's
    probabilities are scaled into the remaining mass. With the 'prior' decoder this reproduces
    prior_from_labels exactly.
    """
    P = np.asarray(P, dtype=float)
    present = np.asarray(present, dtype=int)
    if len(present) == K and np.array_equal(present, np.arange(K)):
        return P
    prior = np.full(K, 1.0 / K) if prior is None else np.asarray(prior, dtype=float)
    missing = np.setdiff1d(np.arange(K), present)
    out = np.zeros((P.shape[0], K))
    out[:, present] = P * (1.0 - prior[missing].sum())
    out[:, missing] = prior[missing]
    return out


def _prior_matrix(prior: np.ndarray | None, n: int, K: int) -> np.ndarray:
    if prior is None:
        return np.full((n, K), 1.0 / K)
    pr = np.asarray(prior, dtype=float)
    if pr.ndim == 1:
        pr = np.broadcast_to(pr, (n, K))
    if pr.shape != (n, K):
        raise ValueError(f"prior shape {pr.shape} incompatible with ({n}, {K})")
    return clip_probs(pr)


def true_class_bits(y_true: Sequence[int], P: np.ndarray, prior: np.ndarray | None = None, eps: float = EPS) -> np.ndarray:
    """Per-trial information gain log2 P(true) - log2 prior(true) (its mean is info_bits)."""
    y = np.asarray(y_true, dtype=int)
    P = clip_probs(P, eps)
    pr = _prior_matrix(prior, len(y), P.shape[1])
    r = np.arange(len(y))
    return np.log2(P[r, y]) - np.log2(pr[r, y])


def ece_score(y_true: Sequence[int], P: np.ndarray, n_bins: int = 10) -> float:
    """Top-label expected calibration error with equal-width confidence bins."""
    y = np.asarray(y_true, dtype=int)
    P = np.asarray(P, dtype=float)
    conf = P.max(1)
    correct = (P.argmax(1) == y).astype(float)
    bins = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    ece = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            ece += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return float(ece)


def confusion(y_true: Sequence[int], y_pred: Sequence[int], K: int) -> np.ndarray:
    """Counts [true, predicted]."""
    M = np.zeros((K, K), dtype=int)
    np.add.at(M, (np.asarray(y_true, int), np.asarray(y_pred, int)), 1)
    return M


def scores(y_true: Sequence[int], P: np.ndarray, prior: np.ndarray | None = None, eps: float = EPS) -> dict:
    """acc, bal_acc, top2, ce_bits, prior_ce_bits, info_bits, ece, n, n_classes.

    prior: (K,) training-fold prior, or (n, K) per-trial priors when pooling folds;
    None = uniform (only for quick looks - headline numbers must pass the training prior).
    bal_acc averages recall over classes present in y_true.
    """
    y = np.asarray(y_true, dtype=int)
    Pc = clip_probs(P, eps)
    n, K = Pc.shape
    if len(y) != n:
        raise ValueError(f"{len(y)} labels vs {n} probability rows")
    if n == 0:
        raise ValueError("no trials to score")
    pr = _prior_matrix(prior, n, K)
    r = np.arange(n)
    pred = Pc.argmax(1)
    present = np.unique(y)
    top2 = np.argsort(-Pc, axis=1)[:, : min(2, K)]
    ce = float(np.mean(-np.log2(Pc[r, y])))
    pce = float(np.mean(-np.log2(pr[r, y])))
    return {
        "n": int(n),
        "n_classes": int(K),
        "acc": float(np.mean(pred == y)),
        "bal_acc": float(np.mean([np.mean(pred[y == c] == c) for c in present])),
        "top2": float(np.mean((top2 == y[:, None]).any(1))),
        "ce_bits": ce,
        "prior_ce_bits": pce,
        "info_bits": pce - ce,
        "ece": ece_score(y, Pc),
    }


def itr_wolpaw(acc: float, K: int) -> float:
    """Wolpaw information transfer rate in bits/selection (0 at or below chance).

    Assumes equiprobable classes and uniformly spread errors; prefer info_bits for claims.
    """
    p = float(acc)
    if K < 2 or p <= 1.0 / K:
        return 0.0
    if p >= 1.0:
        return math.log2(K)
    return math.log2(K) + p * math.log2(p) + (1 - p) * math.log2((1 - p) / (K - 1))


def bits_per_min(bits: float, trial_s: float) -> float:
    """Convert bits/trial to bits/min given the full trial duration in seconds (incl. cue, rest)."""
    return float(bits) * 60.0 / float(trial_s)


def plugin_mi_bits(y_true: Sequence[int], y_pred: Sequence[int], K: int, bias_correct: bool = True) -> float:
    """Mutual information (bits) between true and predicted labels from the confusion matrix.

    bias_correct subtracts the Miller-Madow/Panzeri-Treves bias (K-1)^2 / (2 n ln 2); the
    corrected estimate can be negative (report it as is).
    """
    M = confusion(y_true, y_pred, K).astype(float)
    n = M.sum()
    if n == 0:
        return float("nan")
    pxy = M / n
    px = pxy.sum(1, keepdims=True)
    py = pxy.sum(0, keepdims=True)
    nz = pxy > 0
    mi = float(np.sum(pxy[nz] * np.log2(pxy[nz] / (px @ py)[nz])))
    if bias_correct:
        mi -= (K - 1) ** 2 / (2.0 * n * math.log(2))
    return mi


def fuse_trials(P_list: Sequence[np.ndarray] | np.ndarray, prior: np.ndarray) -> np.ndarray:
    """Naive-Bayes evidence accumulation over R independent repetitions of the same target.

    posterior ∝ prior * prod_r P_r / prior. P_list: R arrays (n, K) (row i = same target in each).
    """
    Ps = [clip_probs(P) for P in P_list]
    pr = clip_probs(np.asarray(prior, dtype=float))
    logp = np.log(pr) + sum(np.log(P) - np.log(pr) for P in Ps)
    return softmax(logp, axis=-1)


def fit_temperature(logits: np.ndarray, y: Sequence[int], bounds: tuple[float, float] = (0.1, 10.0)) -> float:
    """Temperature T > 0 minimizing the NLL of softmax(logits / T) (convex in 1/T; bisection)."""
    z = np.asarray(logits, dtype=float)
    y = np.asarray(y, dtype=int)
    if len(y) == 0:
        return 1.0
    z = z - z.max(1, keepdims=True)
    zy = z[np.arange(len(y)), y]

    def grad(beta: float) -> float:
        p = softmax(beta * z, axis=1)
        return float(np.mean((p * z).sum(1) - zy))

    lo, hi = 1.0 / bounds[1], 1.0 / bounds[0]
    if grad(lo) >= 0:
        return float(bounds[1])
    if grad(hi) <= 0:
        return float(bounds[0])
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if grad(mid) > 0:
            hi = mid
        else:
            lo = mid
    return float(1.0 / (0.5 * (lo + hi)))


def apply_temperature(logits: np.ndarray, T: float) -> np.ndarray:
    return softmax(np.asarray(logits, dtype=float) / float(T), axis=-1)
