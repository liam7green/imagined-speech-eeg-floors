"""Cross-validation with leakage checks and training-fold priors.

    from sdx.evaluate import cross_validate, pooled_scores
    from sdx.decoders import make_decoder
    from sdx.splits import leave_one_run_out
    recs, preds = cross_validate(lambda: make_decoder("riemann_ts_lr", sfreq=125), X, y, trials,
                                 leave_one_run_out(trials), n_classes=len(classes))
    pooled_scores(preds)   # info_bits etc. over all test trials, each with its own fold prior

`model` may be a zero-argument factory, an unfitted estimator (deep-copied per fold), or a function
fit_predict(X_train, y_train, X_test) -> probabilities (columns 0..K-1).
"""

from __future__ import annotations

import copy
import inspect
import time
from typing import Callable, Sequence

import numpy as np
import pandas as pd

from .metrics import expand_proba, prior_from_labels, scores
from .splits import check_split

FitPredict = Callable[[np.ndarray, np.ndarray, np.ndarray], np.ndarray]


def as_fit_predict(model: object, n_classes: int) -> FitPredict:
    """Normalize a factory / estimator / fit_predict function into fit_predict returning (n, K)."""
    if hasattr(model, "fit") and hasattr(model, "predict_proba"):
        proto = model

        def make():
            return copy.deepcopy(proto)

    elif callable(model):
        n_req = sum(
            1
            for p in inspect.signature(model).parameters.values()
            if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
        )
        if n_req >= 3:
            fp = model

            def run(Xtr, ytr, Xte):
                P = np.asarray(fp(Xtr, ytr, Xte), dtype=float)
                if P.shape != (len(Xte), n_classes):
                    raise ValueError(f"fit_predict returned {P.shape}, expected ({len(Xte)}, {n_classes})")
                return P

            return run
        make = model  # type: ignore[assignment]
    else:
        raise TypeError("model must be an estimator, a zero-argument factory or fit_predict(Xtr, ytr, Xte)")

    def run_est(Xtr, ytr, Xte):
        est = make()
        est.fit(Xtr, ytr)
        P = np.asarray(est.predict_proba(Xte), dtype=float)
        present = getattr(est, "classes_", np.arange(P.shape[1]))
        return expand_proba(P, np.asarray(present, dtype=int), n_classes, prior_from_labels(ytr, n_classes))

    return run_est


def run_folds(fit_predict: FitPredict, X: np.ndarray, y: np.ndarray, splits: Sequence, n_classes: int) -> list[dict]:
    """Fit/predict every split -> list of {test_idx, P, prior, seconds} (no checks, no scoring)."""
    out = []
    for tr, te, *_ in splits:
        tr = np.asarray(tr, dtype=int)
        te = np.asarray(te, dtype=int)
        t0 = time.perf_counter()
        P = fit_predict(X[tr], y[tr], X[te])
        out.append({"test_idx": te, "P": P, "prior": prior_from_labels(y[tr], n_classes), "seconds": time.perf_counter() - t0})
    return out


def pooled_from_folds(folds: list[dict], y: np.ndarray) -> dict:
    """Scores over all test trials of all folds (each trial scored against its fold's prior)."""
    te = np.concatenate([f["test_idx"] for f in folds])
    P = np.concatenate([f["P"] for f in folds])
    pr = np.concatenate([np.broadcast_to(f["prior"], f["P"].shape) for f in folds])
    return scores(y[te], P, pr)


def cross_validate(
    model: object,
    X: np.ndarray,
    y: Sequence[int],
    trials: pd.DataFrame,
    splits: Sequence,
    n_classes: int | None = None,
    classes: Sequence[str] | None = None,
    check: bool = True,
) -> tuple[list[dict], pd.DataFrame]:
    """Run every split; returns (fold_records, predictions).

    - check_split() runs on every fold (raises on shared rows / trial_uid / trial_group)
    - probabilities are expanded to all K classes; scores use the training-fold prior
    fold_records: split info + n_train/n_test + scores + fit seconds + classes missing in train.
    predictions: trial_uid, fold, y_true, y_pred, p_0..p_{K-1}, prior_0..prior_{K-1}
    (+ subject/session/run/label when present). `classes` names are stored in .attrs["classes"].
    """
    X = np.asarray(X)
    y = np.asarray(y, dtype=int)
    if len(X) != len(y) or len(y) != len(trials):
        raise ValueError(f"X ({len(X)}), y ({len(y)}) and trials ({len(trials)}) must align")
    K = int(n_classes if n_classes is not None else (len(classes) if classes is not None else y.max() + 1))
    if y.min() < 0 or y.max() >= K:
        raise ValueError(f"labels must be in 0..{K - 1}")
    fp = as_fit_predict(model, K)
    records, frames = [], []
    for fold, split in enumerate(splits):
        tr, te = np.asarray(split[0], dtype=int), np.asarray(split[1], dtype=int)
        info = dict(split[2]) if len(split) > 2 else {}
        diag = check_split(trials, tr, te) if check else {}
        res = run_folds(fp, X, y, [(tr, te)], K)[0]
        P, prior = res["P"], res["prior"]
        s = scores(y[te], P, prior)
        rec = {k: v for k, v in info.items() if np.isscalar(v) or v is None}
        rec.update(fold=int(info.get("fold", fold)), n_train=int(len(tr)), n_test=int(len(te)), **s)
        rec["fit_seconds"] = float(res["seconds"])
        rec["train_classes_missing"] = int(np.sum(np.bincount(y[tr], minlength=K) == 0))
        if diag:
            rec["test_majority_fraction"] = diag.get("test_majority_fraction")
        records.append(rec)
        df = pd.DataFrame({"trial_uid": trials["trial_uid"].astype(str).to_numpy()[te], "fold": rec["fold"]})
        for col in ("subject", "session", "run", "label"):
            if col in trials.columns:
                df[col] = trials[col].astype(str).to_numpy()[te]
        df["y_true"] = y[te]
        df["y_pred"] = P.argmax(1)
        for k in range(K):
            df[f"p_{k}"] = P[:, k]
        for k in range(K):
            df[f"prior_{k}"] = prior[k]
        frames.append(df)
    preds = pd.concat(frames, ignore_index=True)
    if classes is not None:
        preds.attrs["classes"] = [str(c) for c in classes]
    return records, preds


def proba_matrix(predictions: pd.DataFrame, prefix: str = "p_") -> np.ndarray:
    cols = sorted((c for c in predictions.columns if c.startswith(prefix) and c[len(prefix) :].isdigit()), key=lambda c: int(c[len(prefix) :]))
    return predictions[cols].to_numpy(dtype=float)


def pooled_scores(predictions: pd.DataFrame) -> dict:
    """Scores over all rows of a predictions table, each row against its own fold prior."""
    return scores(predictions["y_true"].to_numpy(int), proba_matrix(predictions, "p_"), proba_matrix(predictions, "prior_"))


def summarize_folds(records: list[dict], keys: Sequence[str] = ("acc", "bal_acc", "info_bits", "ce_bits", "ece")) -> dict:
    """Mean and SD across folds for the given score keys."""
    df = pd.DataFrame(records)
    out: dict = {"n_folds": int(len(df))}
    for k in keys:
        if k in df:
            out[f"{k}_mean"] = float(df[k].mean())
            out[f"{k}_sd"] = float(df[k].std(ddof=1)) if len(df) > 1 else float("nan")
    return out
