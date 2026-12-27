"""P0 Step 4: Chisco decisive re-analysis (pre-registered; see the manuscript, Methods).

    PYTHONPATH=. .venv/bin/modal run experiments/p0_step4_chisco/app.py::features_main          # label-free features
    PYTHONPATH=. .venv/bin/modal run --detach experiments/p0_step4_chisco/app.py::main          # all cells
    PYTHONPATH=. .venv/bin/modal run experiments/p0_step4_chisco/app.py::collect_main           # copy results locally

Features are label-free per-trial transforms computed once per subject from /vol/std/chisco and stored
in /vol/results/p0_step4/feat/<sub>/<featureset>__<window>.npy.  Each analysis "cell" (subject x
pre-registered test) fits the same classifier under a split, scores info bits vs the training-fold
prior, and runs a circular-shift-within-block permutation test with full refitting.
"""

from __future__ import annotations

import itertools
import json
import time
from pathlib import Path

import modal
import numpy as np

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-p0-step4-chisco", tags=app_tags("p0_step4"))

STD = "chisco"
OUT = Path(VOL) / "results" / "p0_step4"
FEAT = OUT / "feat"
SUBJECTS = ["sub-01", "sub-02", "sub-03"]
K = 39
EEG_WINDOWS = ["reading", "imagery", "imagery_s05", "imagery_s10", "post", "auth_imagery", "auth_read"]
RICH_WINDOWS = ["imagery", "auth_imagery"]  # BP / ERP / probes
BP_BANDS = [(1, 4), (4, 8), (8, 13), (13, 20), (20, 30)]
MISC = ["10", "84", "85", "110", "111"]


# ============================================================================ features
def _logeuclid(C: np.ndarray) -> np.ndarray:
    w, V = np.linalg.eigh(C)
    w = np.clip(w, 1e-12, None)
    L = (V * np.log(w)[:, None, :]) @ np.swapaxes(V, 1, 2)
    n = C.shape[1]
    iu = np.triu_indices(n)
    coef = np.where(iu[0] == iu[1], 1.0, np.sqrt(2.0))
    return (L[:, iu[0], iu[1]] * coef).astype(np.float32)


def _oas_covs(X: np.ndarray) -> np.ndarray:
    """OAS-shrunk covariances for X [n, ch, t] (vectorised Chen et al. 2010 formula)."""
    X = X - X.mean(-1, keepdims=True)
    n, p, t = X.shape
    S = X @ np.swapaxes(X, 1, 2) / t
    mu = np.trace(S, axis1=1, axis2=2) / p
    alpha = (S ** 2).sum((1, 2)) / p ** 2  # mean of squared entries * p / p
    alpha = np.einsum("nij,nij->n", S, S) / p ** 2
    num = alpha + mu ** 2
    den = (t + 1.0) * (alpha - mu ** 2 / p)
    shrink = np.clip(np.where(den == 0, 1.0, num / den), 0, 1)
    eye = np.eye(p)[None]
    return (1 - shrink)[:, None, None] * S + (shrink * mu)[:, None, None] * eye


def _bandpow(X: np.ndarray, sf: float, bands) -> np.ndarray:
    from scipy.signal import welch

    nper = min(int(sf), X.shape[-1])
    f, P = welch(X, fs=sf, nperseg=nper, noverlap=nper // 2, axis=-1)
    out = [np.log10(P[..., (f >= lo) & (f < hi)].mean(-1) + 1e-12) for lo, hi in bands]
    return np.stack(out, -1).reshape(len(X), -1).astype(np.float32)


def _bins(X: np.ndarray, n_bins: int) -> np.ndarray:
    parts = np.array_split(np.arange(X.shape[-1]), n_bins)
    return np.stack([X[..., p].mean(-1) for p in parts], -1).reshape(len(X), -1).astype(np.float32)


@app.function(image=image, volumes={VOL: vol}, cpu=4.0, memory=16384, timeout=3 * 3600)
def features(subject: str) -> dict:
    from scipy.signal import butter, sosfiltfilt
    from sdx import data, schema
    from sdx.montage import spread_subset

    t0 = time.time()
    meta = schema.load_meta(STD)
    trials = schema.load_trials(STD)
    tr = trials[trials["subject"] == subject].sort_values("row").reset_index(drop=True)
    X = schema.load_X(STD, subject)
    sf, tmin = float(meta["sfreq"]), float(meta["tmin"])
    names, types = meta["ch_names"], meta["ch_types"]
    eeg = [i for i, (c, t) in enumerate(zip(names, types)) if t == "eeg" and c != "Cz"]
    sub = data.sub_meta(meta, eeg)
    sel32 = sorted(spread_subset(sub, 32, seed=0))  # indices into `eeg`
    eog = [names.index(c) for c in ("VEO", "HEO")]
    misc = [names.index(c) for c in MISC]
    emg = [names.index(c) for c in ("EMG", "EKG")]
    times = tmin + np.arange(X.shape[-1]) / sf
    wins = meta["windows"]
    sl = {w: np.flatnonzero((times >= wins[w][0]) & (times < wins[w][1])) for w in EEG_WINDOWS}
    sos_b = butter(4, [1, 40], btype="band", fs=sf, output="sos")
    sos_e = butter(4, [0.5, 6], btype="band", fs=sf, output="sos")
    sos_o = butter(4, [0.1, 15], btype="band", fs=sf, output="sos")
    acc: dict[str, list] = {}

    def put(k, v):
        acc.setdefault(k, []).append(v)

    n = len(tr)
    for s in range(0, n, 400):
        rows = tr["row"].to_numpy()[s : s + 400]
        x = np.asarray(X[rows], dtype=np.float64)
        xe = sosfiltfilt(sos_b, x[:, eeg], axis=-1)
        xe -= xe.mean(1, keepdims=True)
        xr = sosfiltfilt(sos_e, x[:, eeg], axis=-1)
        xr -= xr.mean(1, keepdims=True)
        for w in EEG_WINDOWS:
            seg = xe[:, sel32][:, :, sl[w]]
            put(f"ts__{w}", _logeuclid(_oas_covs(seg)))
        for w in RICH_WINDOWS:
            nb = int(round((wins[w][1] - wins[w][0]) / 0.1))
            put(f"bp__{w}", _bandpow(xe[:, :, sl[w]], sf, BP_BANDS))
            put(f"erp__{w}", _bins(xr[:, sel32][:, :, sl[w]], nb))
            for name, idx in (("eog", eog), ("misc", misc), ("emg", emg)):
                lo = sosfiltfilt(sos_o, x[:, idx], axis=-1)[:, :, sl[w]]
                hi = sosfiltfilt(sos_b, x[:, idx], axis=-1)[:, :, sl[w]]
                put(f"{name}__{w}", np.concatenate([_bins(lo, nb), _bandpow(hi, sf, BP_BANDS)], 1))
        print(subject, s, round(time.time() - t0))
    d = FEAT / subject
    d.mkdir(parents=True, exist_ok=True)
    shapes = {}
    for k, v in acc.items():
        a = np.concatenate(v)
        np.save(d / f"{k}.npy", a)
        shapes[k] = a.shape
    # high-frequency power (1000 Hz, ingestion aux): EEG channels x 3 bands
    hf = np.load(Path(VOL) / "std" / STD / "aux" / f"hf_{subject}.npy")
    wl = list(wins.keys())
    for w in RICH_WINDOWS:
        a = hf[tr["row"].to_numpy(), wl.index(w)][:, eeg, :].reshape(n, -1).astype(np.float32)
        a = np.nan_to_num(a, nan=np.nanmedian(a))
        np.save(d / f"hf__{w}.npy", a)
        shapes[f"hf__{w}"] = a.shape
    tr.to_parquet(d / "trials.parquet", index=False)
    vol.commit()
    return {"subject": subject, "n": n, "secs": time.time() - t0, "shapes": {k: list(v) for k, v in shapes.items()},
            "sel32": [names[eeg[i]] for i in sel32]}


# ============================================================================ classifiers
def _prior(ytr, k=K):
    from sdx.metrics import prior_from_labels

    return prior_from_labels(ytr, k)


def _slda_logits(Ftr, ytr, Fte):
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.preprocessing import StandardScaler

    sc = StandardScaler().fit(Ftr)
    m = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(sc.transform(Ftr), ytr)
    return _two_col(m.decision_function(sc.transform(Fte))), m.classes_


def _two_col(lg):
    """Binary decision functions are 1-D: map d -> [-d/2, d/2] (softmax == sigmoid(d))."""
    lg = np.asarray(lg)
    return np.stack([-0.5 * lg, 0.5 * lg], 1) if lg.ndim == 1 else lg


def _lr_logits(Ftr, ytr, Fte, alpha):
    import inspect
    import warnings

    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    sc = StandardScaler().fit(Ftr)
    kw = {"alpha": alpha} if "alpha" in inspect.signature(LogisticRegression).parameters else {"C": 1.0 / alpha}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        m = LogisticRegression(max_iter=300, **kw).fit(sc.transform(Ftr), ytr)
    return _two_col(m.decision_function(sc.transform(Fte))), m.classes_


def fit_predict(kind: str, Ftr, ytr, Fte, extra=None):
    """Return (n_te, K) calibrated probabilities."""
    from sdx.metrics import apply_temperature, expand_proba, fit_temperature

    pr = _prior(ytr)
    if len(np.unique(ytr)) < 2:
        return np.tile(pr, (len(Fte), 1))
    if kind == "lengthnb":  # P(y | n_chars) with Laplace smoothing
        L = np.clip(Ftr[:, 0].astype(int), 5, 13)
        Lt = np.clip(Fte[:, 0].astype(int), 5, 13)
        tab = np.ones((14, K))
        np.add.at(tab, (L, ytr), 1)
        tab /= tab.sum(1, keepdims=True)
        return tab[Lt]
    if kind == "knn":
        from sklearn.neighbors import KNeighborsClassifier
        from sklearn.preprocessing import StandardScaler

        sc = StandardScaler().fit(Ftr)
        m = KNeighborsClassifier(n_neighbors=10).fit(sc.transform(Ftr), ytr)
        P = expand_proba(m.predict_proba(sc.transform(Fte)), m.classes_, K, pr)
        return (10 * P + pr) / 11
    ntr = len(ytr)
    cut = int(round(ntr * 0.8))
    if kind == "slda":
        lg, cl = _slda_logits(Ftr[:cut], ytr[:cut], Ftr[cut:])
        T = fit_temperature(lg, np.searchsorted(cl, ytr[cut:])) if np.isin(ytr[cut:], cl).all() else 1.0
        if not np.isin(ytr[cut:], cl).all():
            keep = np.isin(ytr[cut:], cl)
            T = fit_temperature(lg[keep], np.searchsorted(cl, ytr[cut:][keep])) if keep.sum() > 10 else 1.0
        lg, cl = _slda_logits(Ftr, ytr, Fte)
    elif kind == "lr":
        best = None
        keep = None
        for a in (1.0, 10.0, 100.0, 1000.0):
            lg, cl = _lr_logits(Ftr[:cut], ytr[:cut], Ftr[cut:], a)
            keep = np.isin(ytr[cut:], cl)
            Tq = fit_temperature(lg[keep], np.searchsorted(cl, ytr[cut:][keep]))
            P = apply_temperature(lg[keep], Tq)
            ce = -np.mean(np.log(np.clip(P[np.arange(keep.sum()), np.searchsorted(cl, ytr[cut:][keep])], 1e-12, 1)))
            if best is None or ce < best[0]:
                best = (ce, a, Tq)
        _, a, T = best
        lg, cl = _lr_logits(Ftr, ytr, Fte, a)
    else:
        raise ValueError(kind)
    P = apply_temperature(lg, T)
    return expand_proba(P, cl, K, pr)


# ============================================================================ splits
def make_splits(tr, kind: str, extra=None):
    days = tr["day"].to_numpy()
    if kind == "lodo":
        return [(np.flatnonzero(days != d), np.flatnonzero(days == d)) for d in np.unique(days)]
    if kind == "auth":
        pos = np.arange(len(tr))
        return [(np.flatnonzero(pos % 5 != 1), np.flatnonzero(pos % 5 == 1))]
    if kind == "lobo":
        runs = tr["run_idx"].to_numpy()
        out = []
        for r in np.unique(runs):
            d = days[runs == r][0]
            trn = np.flatnonzero((days == d) & (runs != r))
            if len(trn) >= 100:
                out.append((trn, np.flatnonzero(runs == r)))
        return out
    raise ValueError(kind)


def run_cv(kind, F, y, splits):
    """Pooled predictions over folds: P (n_test_total, K), y_test, priors, test indices."""
    Ps, ys, prs, idx = [], [], [], []
    for trn, te in splits:
        P = fit_predict(kind, F[trn], y[trn], F[te])
        Ps.append(P)
        ys.append(y[te])
        prs.append(np.tile(_prior(y[trn]), (len(te), 1)))
        idx.append(te)
    return np.concatenate(Ps), np.concatenate(ys), np.concatenate(prs), np.concatenate(idx)


def score(P, y, pr):
    from sdx.metrics import scores

    s = scores(y, P, prior=pr)
    s["prior_acc"] = float(np.mean(pr.argmax(1) == y))
    return {k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in s.items()}


def circ_shift(y, runs, rng):
    yp = y.copy()
    for r in np.unique(runs):
        ix = np.flatnonzero(runs == r)
        n = len(ix)
        if n < 2:
            continue
        lo, hi = (10, n - 10) if n >= 21 else (1, n - 1)
        yp[ix] = np.roll(y[ix], int(rng.integers(lo, hi + 1)))
    return yp


# ============================================================================ cells
def cell_specs() -> list[dict]:
    S = []
    add = lambda **k: S.append(k)  # noqa: E731
    # F1
    add(name="F1_lodo_imagery_ts", fam="F1", feat="ts__imagery", clf="slda", split="lodo", label="y", perm=200)
    # F2 baselines / probes (LODO)
    add(name="F2_length", fam="F2", feat="len", clf="lengthnb", split="lodo", label="y", perm=1000)
    add(name="F2_timing", fam="F2", feat="timing", clf="slda", split="lodo", label="y", perm=1000)
    add(name="F2_eog", fam="F2", feat="eog__imagery", clf="slda", split="lodo", label="y", perm=1000)
    add(name="F2_misc", fam="F2", feat="misc__imagery", clf="slda", split="lodo", label="y", perm=1000)
    add(name="F2_emg_ekg", fam="F2", feat="emg__imagery", clf="slda", split="lodo", label="y", perm=1000)
    add(name="F2_hf30", fam="F2", feat="hf__imagery", clf="slda", split="lodo", label="y", perm=500)
    # F3 window controls (LODO, TS)
    for w in ["imagery_s05", "imagery_s10", "post", "reading"]:
        add(name=f"F3_lodo_{w}_ts", fam="F3", feat=f"ts__{w}", clf="slda", split="lodo", label="y", perm=200)
    add(name="F3_lodo_authimg_ts", fam="F3", feat="ts__auth_imagery", clf="slda", split="lodo", label="y", perm=200)
    add(name="F3_lodo_authimg_ts_ynext", fam="F3", feat="ts__auth_imagery", clf="slda", split="lodo", label="y_next", perm=200)
    add(name="F3_lodo_imagery_ts_lenstrat", fam="F3", feat="ts__imagery", clf="slda", split="lodo", label="y", perm=200,
        strata=[7, 8, 9])
    # F4 replication / leakage
    add(name="F4_auth_authimg_ts", fam="F4", feat="ts__auth_imagery", clf="slda", split="auth", label="y", perm=200)
    add(name="F4_auth_timing_knn", fam="F4", feat="timing2", clf="knn", split="auth", label="y", perm=500)
    add(name="F4_lobo_imagery_ts", fam="F4", feat="ts__imagery", clf="slda", split="lobo", label="y", perm=100)
    # descriptive (no permutation unless cheap)
    add(name="D_auth_timing_slda", fam="D", feat="timing", clf="slda", split="auth", label="y", perm=0)
    add(name="D_auth_imagery_ts", fam="D", feat="ts__imagery", clf="slda", split="auth", label="y", perm=0)
    add(name="D_auth_authimg_ts_ynext", fam="D", feat="ts__auth_imagery", clf="slda", split="auth", label="y_next", perm=0)
    add(name="D_auth_length", fam="D", feat="len", clf="lengthnb", split="auth", label="y", perm=0)
    add(name="D_lodo_authread_ts", fam="D", feat="ts__auth_read", clf="slda", split="lodo", label="y", perm=0)
    add(name="D_lodo_imagery_ts_ynext", fam="D", feat="ts__imagery", clf="slda", split="lodo", label="y_next", perm=0)
    add(name="D_lodo_reading_ts_ynext", fam="D", feat="ts__reading", clf="slda", split="lodo", label="y_next", perm=0)
    add(name="D_lodo_authimg_length_next", fam="D", feat="len_next", clf="lengthnb", split="lodo", label="y", perm=0)
    for f in ["bp", "erp"]:
        for w in RICH_WINDOWS:
            add(name=f"D_lodo_{w}_{f}", fam="D", feat=f"{f}__{w}", clf="slda", split="lodo", label="y", perm=0)
    add(name="D_lodo_imagery_ts_lr", fam="D", feat="ts__imagery", clf="lr", split="lodo", label="y", perm=0)
    add(name="D_lodo_authimg_ts_lr", fam="D", feat="ts__auth_imagery", clf="lr", split="lodo", label="y", perm=0)
    add(name="D_auth_authimg_ts_lr", fam="D", feat="ts__auth_imagery", clf="lr", split="auth", label="y", perm=0)
    for p in ["eog", "misc", "emg", "hf"]:
        add(name=f"D_lodo_authimg_{p}", fam="D", feat=f"{p}__auth_imagery", clf="slda", split="lodo", label="y", perm=0)
        add(name=f"D_lodo_authimg_{p}_ynext", fam="D", feat=f"{p}__auth_imagery", clf="slda", split="lodo", label="y_next", perm=0)
    # pre-registered secondary treatment for TS+LR (triggered: LR beat sLDA by > 0.01 bits in 3/3)
    add(name="S_lodo_imagery_ts_lr", fam="S1", feat="ts__imagery", clf="lr", split="lodo", label="y", perm=200)
    for w in ["imagery_s05", "imagery_s10", "post"]:
        add(name=f"S_lodo_{w}_ts_lr", fam="S3", feat=f"ts__{w}", clf="lr", split="lodo", label="y", perm=0)
    # exploratory positive controls (added after the pre-registered analysis; see REPORT 4.7)
    for w in ["reading", "imagery", "post"]:
        add(name=f"X_lodo_{w}_ts_len2", fam="X", feat=f"ts__{w}", clf="slda", split="lodo", label="len2", perm=100)
    add(name="X_lodo_imagery_eog_len2", fam="X", feat="eog__imagery", clf="slda", split="lodo", label="len2", perm=100)
    return S


def load_cell_data(subject: str, spec: dict):
    import pandas as pd

    d = FEAT / subject
    tr = pd.read_parquet(d / "trials.parquet")
    keep = ~tr["bad"].to_numpy()
    if spec["label"] == "y_next":
        keep &= tr["label_next_id"].to_numpy() >= 0
    f = spec["feat"]
    if f == "len":
        F = tr[["n_chars"]].to_numpy(float)
    elif f == "len_next":
        F = tr[["n_chars_next"]].to_numpy(float)
        keep &= tr["n_chars_next"].to_numpy() > 0
    elif f == "timing":
        F = tr[["run_idx", "trial_in_run", "onset_s", "order_in_session"]].to_numpy(float)
    elif f == "timing2":
        F = tr[["run_idx", "trial_in_run"]].to_numpy(float)
    else:
        F = np.load(d / f"{f}.npy")
    if spec.get("strata"):
        keep &= tr["n_chars"].isin(spec["strata"]).to_numpy()
    if spec["label"] == "len2":  # exploratory positive control: short (<=7) vs long (>=10) sentence
        nc = tr["n_chars"].to_numpy()
        keep &= (nc <= 7) | (nc >= 10)
    tr = tr[keep].reset_index(drop=True)
    F = F[keep]
    if spec["label"] == "len2":
        y = (tr["n_chars"].to_numpy() >= 10).astype(int)
    else:
        y = (tr["label_next_id"] if spec["label"] == "y_next" else tr["label_id"]).to_numpy(int)
    return tr, F, y


def eval_cell(tr, F, y, spec):
    if spec.get("strata"):
        Ps, ys, prs, idx = [], [], [], []
        for L in spec["strata"]:
            m = np.flatnonzero(tr["n_chars"].to_numpy() == L)
            sub = tr.iloc[m].reset_index(drop=True)
            P, yy, pr, ix = run_cv(spec["clf"], F[m], y[m], make_splits(sub, spec["split"]))
            Ps.append(P), ys.append(yy), prs.append(pr), idx.append(m[ix])
        return np.concatenate(Ps), np.concatenate(ys), np.concatenate(prs), np.concatenate(idx)
    return run_cv(spec["clf"], F, y, make_splits(tr, spec["split"]))


@app.function(image=image, volumes={VOL: vol}, cpu=4.0, memory=8192, timeout=4 * 3600)
def cell(subject: str, spec: dict) -> dict:
    import os

    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from joblib import Parallel, delayed
    from threadpoolctl import threadpool_limits

    t0 = time.time()
    vol.reload()
    tr, F, y = load_cell_data(subject, spec)
    with threadpool_limits(4):
        P, yt, pr, idx = eval_cell(tr, F, y, spec)
    obs = score(P, yt, pr)
    runs = tr["run_idx"].to_numpy()
    res = dict(subject=subject, **{k: v for k, v in spec.items()}, n_trials=int(len(tr)), observed=obs)
    if spec["perm"] > 0:
        seeds = np.random.SeedSequence(abs(hash((subject, spec["name"]))) % (2 ** 32)).spawn(spec["perm"])

        def one(ss):
            with threadpool_limits(1):
                yp = circ_shift(y, runs, np.random.default_rng(ss))
                Pp, ytp, prp, _ = eval_cell(tr, F, yp, spec)
                sc = score(Pp, ytp, prp)
                return sc["info_bits"], sc["bal_acc"], sc["acc"]

        nulls = np.array(Parallel(n_jobs=4)(delayed(one)(s) for s in seeds))
        null = nulls[:, 0]
        res["null_mean"] = float(null.mean())
        res["null_sd"] = float(null.std())
        res["null_q95"] = float(np.quantile(null, 0.95))
        res["p"] = float((1 + np.sum(null >= obs["info_bits"])) / (1 + len(null)))
        # secondary (deviation logged in REPORT): same null draws, balanced accuracy and accuracy
        res["null_bal_mean"] = float(nulls[:, 1].mean())
        res["null_acc_mean"] = float(nulls[:, 2].mean())
        res["p_bal"] = float((1 + np.sum(nulls[:, 1] >= obs["bal_acc"])) / (1 + len(null)))
        res["p_acc"] = float((1 + np.sum(nulls[:, 2] >= obs["acc"])) / (1 + len(null)))
    out = OUT / "cells" / subject
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"{spec['name']}.npz", P=P.astype(np.float32), y=yt, prior=pr.astype(np.float32), idx=idx,
                        run=runs[idx], day=tr["day"].to_numpy()[idx], uid=tr["trial_uid"].to_numpy()[idx])
    res["secs"] = time.time() - t0
    (out / f"{spec['name']}.json").write_text(json.dumps(res, default=float))
    vol.commit()
    print(subject, spec["name"], obs["acc"], obs["info_bits"], res.get("p"), round(res["secs"]))
    return res


@app.function(image=image, volumes={VOL: vol}, cpu=4.0, memory=8192, timeout=4 * 3600)
def learning_curve(subject: str, feat: str, label: str = "y") -> dict:
    from threadpoolctl import threadpool_limits

    vol.reload()
    spec = dict(feat=feat, label=label)
    tr, F, y = load_cell_data(subject, spec)
    days = tr["day"].to_numpy()
    ud = list(np.unique(days))
    rows = []
    with threadpool_limits(4):
        for d in ud:
            te = np.flatnonzero(days == d)
            others = [x for x in ud if x != d]
            for k in range(1, len(others) + 1):
                for comb in itertools.combinations(others, k):
                    trn = np.flatnonzero(np.isin(days, comb))
                    P = fit_predict("slda", F[trn], y[trn], F[te])
                    s = score(P, y[te], np.tile(_prior(y[trn]), (len(te), 1)))
                    rows.append(dict(test_day=int(d), k=k, train_days=list(map(int, comb)), n_train=int(len(trn)),
                                     acc=s["acc"], bal_acc=s["bal_acc"], info_bits=s["info_bits"]))
    res = dict(subject=subject, feat=feat, label=label, rows=rows)
    out = OUT / "lc"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{subject}_{feat}_{label}.json").write_text(json.dumps(res))
    vol.commit()
    return res


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=3600)
def paired(subject: str, pairs: list[tuple[str, str]]) -> list[dict]:
    """Paired bits A vs B on identical test trials (block-cluster bootstrap)."""
    from sdx.stats import paired_bits

    vol.reload()
    d = OUT / "cells" / subject
    out = []
    for a, b in pairs:
        A, B = np.load(d / f"{a}.npz", allow_pickle=True), np.load(d / f"{b}.npz", allow_pickle=True)  # our own outputs (uid object array)
        ua, ub = A["uid"].astype(str), B["uid"].astype(str)
        common = np.intersect1d(ua, ub)
        ia = np.searchsorted(ua, common, sorter=np.argsort(ua))
        ia = np.argsort(ua)[ia]
        ib = np.argsort(ub)[np.searchsorted(ub, common, sorter=np.argsort(ub))]
        ya, yb = A["y"][ia], B["y"][ib]
        r = dict(subject=subject, a=a, b=b, n=int(len(common)), same_labels=bool((ya == yb).all()))
        if (ya == yb).all():
            pb = paired_bits(A["P"][ia], B["P"][ib], ya, clusters=A["run"][ia])
            r.update({k: pb[k] for k in ("mean", "ci_low", "ci_high", "n_clusters")})
        else:  # different targets (y vs y_next): compare info bits per trial vs each prior
            from sdx.metrics import true_class_bits

            ba = true_class_bits(ya, A["P"][ia], A["prior"][ia])
            bb = true_class_bits(yb, B["P"][ib], B["prior"][ib])
            from sdx.stats import bootstrap_ci

            dlt = ba - bb
            lo, hi = bootstrap_ci(dlt, clusters=A["run"][ia])
            r.update(mean=float(dlt.mean()), ci_low=lo, ci_high=hi)
        out.append(r)
    fn = "paired_lr.json" if pairs and pairs[0][0].startswith("S_") else "paired.json"
    (d / fn).write_text(json.dumps(out, default=float))
    vol.commit()
    return out


PAIRS = [
    ("F1_lodo_imagery_ts", "F2_length"),
    ("F1_lodo_imagery_ts", "F2_timing"),
    ("F1_lodo_imagery_ts", "F2_eog"),
    ("F1_lodo_imagery_ts", "F2_misc"),
    ("F1_lodo_imagery_ts", "F2_hf30"),
    ("F1_lodo_imagery_ts", "F3_lodo_post_ts"),
    ("F3_lodo_authimg_ts", "F2_length"),
    ("F3_lodo_authimg_ts", "F2_timing"),
    ("F3_lodo_authimg_ts", "D_lodo_authimg_eog"),
    ("F3_lodo_authimg_ts", "F1_lodo_imagery_ts"),
    ("F3_lodo_authimg_ts_ynext", "F3_lodo_authimg_ts"),
    ("F3_lodo_reading_ts", "F1_lodo_imagery_ts"),
]


@app.local_entrypoint()
def features_main():
    for r in features.map(SUBJECTS):
        print(json.dumps(r)[:600])


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=8 * 3600)
def run_all(only: str = "") -> dict:
    specs = cell_specs()
    if only:
        specs = [s for s in specs if s["name"] in only.split(",")]
    jobs = [(s, sp) for s in SUBJECTS for sp in specs]
    res = list(cell.starmap(jobs, return_exceptions=True, order_outputs=False))
    errs = [repr(r)[:300] for r in res if isinstance(r, Exception)]
    if only:
        return {"n_cells": len(res), "errors": errs}
    lcs = list(learning_curve.starmap([(s, f, "y") for s in SUBJECTS for f in ("ts__imagery", "ts__auth_imagery")],
                                      return_exceptions=True))
    lcs += list(learning_curve.starmap([(s, "ts__auth_imagery", "y_next") for s in SUBJECTS], return_exceptions=True))
    if only:
        return {"n_cells": len(res), "errors": errs}
    pr = list(paired.starmap([(s, PAIRS) for s in SUBJECTS], return_exceptions=True))
    return {"n_cells": len(res), "errors": errs, "lc_errors": [repr(r)[:300] for r in lcs if isinstance(r, Exception)],
            "paired_errors": [repr(r)[:300] for r in pr if isinstance(r, Exception)]}


@app.local_entrypoint()
def main(only: str = ""):
    print(run_all.remote(only))


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=1800)
def gather() -> dict:
    vol.reload()
    cells = [json.loads(p.read_text()) for p in sorted((OUT / "cells").glob("*/*.json")) if not p.name.startswith("paired")]
    paired_ = {p.parent.name + "/" + p.stem: json.loads(p.read_text()) for p in (OUT / "cells").glob("*/paired*.json")}
    lc = [json.loads(p.read_text()) for p in sorted((OUT / "lc").glob("*.json"))]
    summ = json.loads((Path(VOL) / "std" / STD / "summary.json").read_text())
    return {"cells": cells, "paired": paired_, "lc": lc, "ingest": summ}


@app.local_entrypoint()
def collect_main():
    r = gather.remote()
    d = Path("experiments/p0_step4_chisco/results")
    d.mkdir(parents=True, exist_ok=True)
    for k, v in r.items():
        (d / f"{k}.json").write_text(json.dumps(v, indent=1, default=float))
    print({k: len(v) for k, v in r.items()})


@app.local_entrypoint()
def smoke(name: str = "F1_lodo_imagery_ts", subject: str = "sub-01", perm: int = 4):
    sp = dict([s for s in cell_specs() if s["name"] == name][0])
    sp["perm"] = perm
    sp["name"] = "SMOKE_" + name
    r = cell.remote(subject, sp)
    print(json.dumps(r, default=float, indent=1)[:1500])


PAIRS_LR = [
    ("S_lodo_imagery_ts_lr", "F2_length"),
    ("S_lodo_imagery_ts_lr", "F2_timing"),
    ("S_lodo_imagery_ts_lr", "F2_eog"),
    ("S_lodo_imagery_ts_lr", "S_lodo_post_ts_lr"),
    ("S_lodo_imagery_ts_lr", "F1_lodo_imagery_ts"),
]


@app.local_entrypoint()
def paired_main(lr: bool = False):
    for r in paired.starmap([(s, PAIRS_LR if lr else PAIRS) for s in SUBJECTS]):
        for x in r:
            print(x["subject"], x["a"], "vs", x["b"], round(x["mean"], 4), round(x["ci_low"], 4), round(x["ci_high"], 4), x["n"])
