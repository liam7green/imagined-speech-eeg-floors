"""X7 helpers (run inside the Modal image; heavy imports are local).

- FEIS: rebuild the continuous 21-s trial from the 5 stage rows, cut stage segments or continuous
  windows, build within-trial stage-pair datasets (both stages of a trial share trial_group).
- Generic: cross-validated scoring with sdx (info_bits, bal_acc, AUC), binary channel capacity
  (Blahut-Arimoto), a sliding-window engagement detector with nested threshold selection, and
  switch-channel summaries (hit / false alarm / latency / capacity).
"""

from __future__ import annotations

import math
import time

import numpy as np
import pandas as pd

SF_OUT = 125.0
BAND = (1.0, 40.0)
WIN_S = 0.5  # detector window
TRAIN_STEP_S = 0.25
TEST_STEP_S = 0.125
QUERY_OFFSET_S = 1.0
STEP_ACTUAL_S = int(round(0.125 * 125.0)) / 125.0  # 16 samples = 0.128 s  # a switch query starts 1 s after the cue (time allowed to engage)

FEIS_SF = 256.0
FEIS_ORDER = ["perceived", "fixation", "imagined", "overt", "rest"]
FEIS_LAYOUT = {"perceived": (0.0, 5.0), "fixation": (5.0, 1.0), "imagined": (6.0, 5.0), "overt": (11.0, 5.0), "rest": (16.0, 5.0)}
FEIS_TRIAL_S = 21.0
FEIS_CHSETS = {
    "all14": None,
    "np4": ["FC5", "FC6", "T7", "F7"],
    "frontal4": ["AF3", "AF4", "F7", "F8"],
    "posterior4": ["O1", "O2", "P7", "P8"],
}
SPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
DS_CHSETS = {"speech8": SPEECH8, "pilot5": ["FC5", "FC6", "C3", "C4", "Cz"], "np4": ["FC5", "FC6", "T7", "F7"]}


# ============================================================================ generic utilities
def crop(X: np.ndarray, sf: float, a: float, b: float, t0: float = 0.0) -> np.ndarray:
    """Crop [a, b) seconds along the last axis; the first sample of X is at time t0."""
    i0 = int(math.ceil((a - t0) * sf - 1e-6))
    i1 = int(math.ceil((b - t0) * sf - 1e-6))
    if not (0 <= i0 < i1 <= X.shape[-1]):
        raise ValueError(f"window [{a}, {b}) outside signal ({X.shape[-1]} samples from t0={t0} at {sf} Hz)")
    return X[..., i0:i1]


def auc(y: np.ndarray, P: np.ndarray) -> float:
    from sklearn.metrics import roc_auc_score

    y = np.asarray(y, int)
    P = np.asarray(P, float)
    K = P.shape[1]
    try:
        if K == 2:
            return float(roc_auc_score(y, P[:, 1])) if len(np.unique(y)) == 2 else float("nan")
        if len(np.unique(y)) < K:
            return float("nan")
        return float(roc_auc_score(y, P / P.sum(1, keepdims=True), multi_class="ovr", average="macro", labels=np.arange(K)))
    except ValueError:
        return float("nan")


def binary_capacity(hit: float, fa: float, iters: int = 300) -> tuple[float, float]:
    """Capacity (bits/use) of the binary channel P(fire|engaged)=hit, P(fire|rest)=fa, by
    Blahut-Arimoto; returns (capacity, optimal P(engaged))."""
    C = np.array([[1.0 - fa, fa], [1.0 - hit, hit]], dtype=float)
    C = np.clip(C, 1e-12, 1.0)
    C /= C.sum(1, keepdims=True)
    r = np.array([0.5, 0.5])
    for _ in range(iters):
        q = r @ C
        D = np.sum(C * np.log2(C / q), axis=1)
        r_new = r * np.exp2(D)
        r_new /= r_new.sum()
        if np.max(np.abs(r_new - r)) < 1e-10:
            r = r_new
            break
        r = r_new
    q = r @ C
    cap = float(np.sum(r * np.sum(C * np.log2(C / q), axis=1)))
    return max(cap, 0.0), float(r[1])


def binary_mi(hit: float, fa: float, p1: float = 0.5) -> float:
    """Mutual information (bits) of the binary channel at input prior P(engaged)=p1."""
    C = np.clip(np.array([[1.0 - fa, fa], [1.0 - hit, hit]], dtype=float), 1e-12, 1.0)
    r = np.array([1.0 - p1, p1])
    q = r @ C
    return float(max(0.0, np.sum(r[:, None] * C * np.log2(C / q))))


def cv_scores(X, y, trials, folds, classes, decoder="riemann_ts_lr", sfreq=SF_OUT, **kw):
    """sdx cross_validate -> (pooled scores + AUC, fold records, predictions)."""
    from sdx import decoders, evaluate

    t0 = time.perf_counter()
    model = decoders.decoder_factory(decoder, sfreq, **kw)
    recs, preds = evaluate.cross_validate(model, np.asarray(X), np.asarray(y, int), trials, folds, n_classes=len(classes), classes=list(classes))
    pooled = evaluate.pooled_scores(preds)
    P = evaluate.proba_matrix(preds)
    out = {k: float(pooled[k]) for k in ("acc", "bal_acc", "info_bits", "ce_bits", "prior_ce_bits", "ece")}
    out["n"] = int(pooled["n"])
    out["n_classes"] = int(len(classes))
    yt = preds["y_true"].to_numpy(int)
    out["auc"] = auc(yt, P)
    # fold-wise AUC (pooled AUC is distorted by fold-specific intercepts under blocked designs)
    fa = [auc(yt[m], P[m]) for m in (preds["fold"].to_numpy() == f for f in np.unique(preds["fold"]))]
    out["auc_fold"] = float(np.nanmean(fa)) if np.isfinite(fa).any() else float("nan")
    # bits against the uniform (design) prior: contiguous folds of a balanced design under-represent
    # the test-fold classes in training, which inflates info_bits vs the training-fold prior
    out["info_bits_uniform"] = float(np.log2(len(classes)) - out["ce_bits"])
    out["n_folds"] = int(len(folds))
    out["n_train_mean"] = float(np.mean([r["n_train"] for r in recs]))
    out["seconds"] = float(time.perf_counter() - t0)
    return out, recs, preds


def chronological(df: pd.DataFrame) -> pd.DataFrame:
    from sdx.data import sort_chronological

    return sort_chronological(df).reset_index(drop=True)


# ============================================================================ FEIS
def feis_load(subject: str) -> dict:
    """Load one FEIS participant and rebuild continuous trials.

    Returns dict(C=[n_trials, 14, 5376] float64 raw (offset-removed, unfiltered) continuous trials,
    T=trial table (one row per trial: trial_group, run, label, uid_/bad_/order_<stage>),
    ch_names, qc).
    """
    from sdx import data, schema

    meta = schema.load_meta("feis")
    tr = data.select("feis", subjects=[subject], include_bad=True)
    X, info = data.load_epochs("feis", tr, picks="eeg", meta=meta)
    sf = float(meta["sfreq"])
    i0 = int(round(-float(meta["tmin"]) * sf))
    groups = list(pd.unique(tr["trial_group"].astype(str)))
    gi = {g: i for i, g in enumerate(groups)}
    tr = tr.reset_index(drop=True)
    tr["_ti"] = tr["trial_group"].astype(str).map(gi).astype(int)
    n, nch, ns = len(groups), X.shape[1], int(round(FEIS_TRIAL_S * sf))
    C = np.zeros((n, nch, ns), dtype=np.float64)
    T = pd.DataFrame({"trial_group": groups})
    T["subject"] = subject
    T["session"] = "1"
    for st in FEIS_ORDER:
        sub = tr[tr["condition"] == st].sort_values("_ti")
        if len(sub) != n or not np.array_equal(sub["_ti"].to_numpy(), np.arange(n)):
            raise ValueError(f"{subject}: stage {st} rows do not cover all {n} trials")
        o, d = FEIS_LAYOUT[st]
        a, m = int(round(o * sf)), int(round(d * sf))
        C[:, :, a : a + m] = X[sub.index.to_numpy(), :, i0 : i0 + m]
        T[f"uid_{st}"] = sub["trial_uid"].astype(str).to_numpy()
        T[f"bad_{st}"] = sub["bad"].astype(bool).to_numpy()
        T[f"order_{st}"] = sub["order_in_session"].astype(int).to_numpy()
        if st == "imagined":
            T["run"] = sub["run"].astype(str).to_numpy()
            T["label"] = sub["label"].astype(str).to_numpy()
            T["trial_in_run"] = sub["trial_in_run"].astype(int).to_numpy()
            T["segment_class"] = sub["segment_class"].astype(str).to_numpy() if "segment_class" in sub else ""
    # continuity QC: the imagined row's pre-pad must equal the end of the fixation stage, and the
    # overt row's pre-pad the end of the imagined stage (same continuous source, same offset)
    qc = {}
    for st, prev_end in (("imagined", 6.0), ("overt", 11.0), ("rest", 16.0)):
        sub = tr[tr["condition"] == st].sort_values("_ti")
        pre = X[sub.index.to_numpy(), :, :i0].astype(np.float64)
        ref = C[:, :, int(round((prev_end - 0.5) * sf)) : int(round(prev_end * sf))]
        qc[f"prepad_mismatch_uV_{st}"] = float(np.max(np.abs(pre - ref)))
    qc["n_trials"] = n
    qc["bad_fraction"] = {st: float(T[f"bad_{st}"].mean()) for st in FEIS_ORDER}
    return {"C": C, "T": T, "ch_names": list(info["ch_names"]), "qc": qc, "sf": sf}


def feis_stage_segment(C: np.ndarray, stage: str, band=BAND, sf: float = FEIS_SF, sf_out: float = SF_OUT) -> np.ndarray:
    """Filter the stage's own [0, dur) segment (odd padding), resample; time 0 = stage onset."""
    from sdx import data

    o, d = FEIS_LAYOUT[stage]
    a, m = int(round(o * sf)), int(round(d * sf))
    seg = data.filter_epochs(C[:, :, a : a + m], sf, band)
    seg, _ = data.resample_epochs(seg, sf, sf_out)
    return seg.astype(np.float32)


def feis_continuous(C: np.ndarray, band=BAND, sf: float = FEIS_SF, sf_out: float = SF_OUT) -> np.ndarray:
    """Filter the whole 21-s trial once, resample; time axis = trial time (0 = perceived onset)."""
    from sdx import data

    Cf = data.filter_epochs(C, sf, band)
    Cf, _ = data.resample_epochs(Cf, sf, sf_out)
    return Cf.astype(np.float32)


def stage_pair(T: pd.DataFrame, A: str, B: str, XA: np.ndarray, XB: np.ndarray, keep: np.ndarray, dataset: str = "feis"):
    """Within-trial pair dataset: stage A rows (y=1) and stage B rows (y=0) of the kept trials,
    chronological. Returns (X, y, trials, classes=[B, A])."""
    if XA.shape[1:] != XB.shape[1:]:
        raise ValueError(f"window shapes differ: {XA.shape} vs {XB.shape}")
    idx = np.flatnonzero(keep)
    parts = []
    for st, lab in ((A, 1), (B, 0)):
        parts.append(pd.DataFrame({
            "trial_uid": T[f"uid_{st}"].to_numpy()[idx],
            "order_in_session": T[f"order_{st}"].to_numpy()[idx],
            "trial_group": T["trial_group"].to_numpy()[idx],
            "run": T["run"].to_numpy()[idx],
            "trial_in_run": T["trial_in_run"].to_numpy()[idx],
            "label": st, "condition": st, "_y": lab, "_i": idx,
        }))
    df = pd.concat(parts, ignore_index=True)
    df["subject"] = T["subject"].iloc[0]
    df["session"] = "1"
    df["onset_s"] = np.nan
    df["bad"] = False
    df = chronological(df)
    X = np.where((df["_y"].to_numpy() == 1)[:, None, None], XA[df["_i"].to_numpy()], XB[df["_i"].to_numpy()]).astype(np.float32)
    return X, df["_y"].to_numpy(int), df, [B, A]


# ============================================================================ sliding detector
def window_starts(n_samples: int, sf: float, win_s: float, step_s: float, a_s: float, b_s: float, t0: float) -> np.ndarray:
    """Sample indices of window starts for windows [s, s + win) fully inside [a_s, b_s)."""
    w = int(round(win_s * sf))
    first = int(math.ceil((a_s - t0) * sf - 1e-6))
    last = int(math.floor((b_s - t0) * sf + 1e-6)) - w
    step = int(round(step_s * sf))
    if last < first:
        return np.zeros(0, dtype=int)
    st = np.arange(first, last + 1, step)
    return st[(st >= 0) & (st + w <= n_samples)]


def make_crops(X: np.ndarray, starts: np.ndarray, w: int) -> np.ndarray:
    """X [n, ch, t] -> crops [n * len(starts), ch, w] (trial-major, time-minor order)."""
    if len(starts) == 0:
        return np.zeros((0, X.shape[1], w), dtype=np.float32)
    idx = starts[:, None] + np.arange(w)[None, :]
    out = X[:, :, idx]  # n, ch, s, w
    return np.ascontiguousarray(out.transpose(0, 2, 1, 3).reshape(-1, X.shape[1], w)).astype(np.float32)


def _fit_detector(Xc, yc, decoder="riemann_ts_lr", **kw):
    from sdx import decoders

    m = decoders.make_decoder(decoder, SF_OUT, **kw)
    m.fit(Xc, yc)
    return m


def _logodds(model, Xc: np.ndarray, chunk: int = 4096) -> np.ndarray:
    out = []
    for s in range(0, len(Xc), chunk):
        P = model.predict_proba(Xc[s : s + chunk])
        cls = list(model.classes_)
        if len(cls) < 2:
            out.append(np.zeros(len(P)))
            continue
        p1 = np.clip(P[:, cls.index(1)], 1e-6, 1 - 1e-6)
        out.append(np.log(p1 / (1 - p1)))
    return np.concatenate(out) if out else np.zeros(0)


def sliding_detector(Xs: np.ndarray, t0: float, train_segments: list, folds: list, test_starts: np.ndarray,
                     sf: float = SF_OUT, n_inner: int = 3, decoder: str = "riemann_ts_lr") -> dict:
    """Train an engaged(1)-vs-not(0) detector on 0.5-s crops and run it over whole trials.

    Xs: [n_trials, ch, n_samples] continuous signal per trial (time of sample 0 = t0).
    train_segments: per trial, list of (label, a_s, b_s) training spans (empty list -> no training data).
    folds: outer [(train_trial_idx, test_trial_idx)], trial indices are chronological positions.
    test_starts: window starts (samples) of the sliding windows applied to every trial.
    Returns L_test [n_trials, n_win] (NaN where never tested), L_oof per fold (inner out-of-fold
    log-odds for that fold's training trials), and window end times.
    """
    w = int(round(WIN_S * sf))
    n = len(Xs)
    # per-trial training crops (computed once)
    crops, labels = {}, {}
    for i in range(n):
        cs, ls = [], []
        for lab, a, b in train_segments[i]:
            st = window_starts(Xs.shape[-1], sf, WIN_S, TRAIN_STEP_S, a, b, t0)
            c = make_crops(Xs[i : i + 1], st, w)
            cs.append(c)
            ls.append(np.full(len(c), lab, dtype=int))
        crops[i] = np.concatenate(cs) if cs else np.zeros((0, Xs.shape[1], w), np.float32)
        labels[i] = np.concatenate(ls) if ls else np.zeros(0, int)

    def train_set(trials_idx):
        tri = [i for i in sorted(trials_idx) if len(labels[i])]
        if not tri:
            return None, None
        return np.concatenate([crops[i] for i in tri]), np.concatenate([labels[i] for i in tri])

    def apply(model, trials_idx):
        trials_idx = np.asarray(sorted(trials_idx), int)
        Xc = make_crops(Xs[trials_idx], test_starts, w)
        return _logodds(model, Xc).reshape(len(trials_idx), len(test_starts))

    L_test = np.full((n, len(test_starts)), np.nan, dtype=np.float32)
    fold_out = []
    for tr_idx, te_idx in folds:
        tr_idx = np.asarray(sorted(tr_idx), int)
        te_idx = np.asarray(sorted(te_idx), int)
        Xtr, ytr = train_set(tr_idx)
        model = _fit_detector(Xtr, ytr, decoder)
        L_test[te_idx] = apply(model, te_idx)
        # inner out-of-fold predictions on the training trials (contiguous blocks of trials)
        L_oof = np.full((len(tr_idx), len(test_starts)), np.nan, dtype=np.float32)
        for blk in np.array_split(np.arange(len(tr_idx)), n_inner):
            inner_tr = np.setdiff1d(np.arange(len(tr_idx)), blk)
            Xi, yi = train_set(tr_idx[inner_tr])
            if Xi is None or len(np.unique(yi)) < 2:
                continue
            mi = _fit_detector(Xi, yi, decoder)
            L_oof[blk] = apply(mi, tr_idx[blk])
        fold_out.append({"train_idx": tr_idx, "test_idx": te_idx, "L_oof": L_oof})
    t_end = t0 + (test_starts + w) / sf
    return {"L_test": L_test, "folds": fold_out, "t_end": t_end}


def query_stat(L: np.ndarray, t_end: np.ndarray, q0: np.ndarray | float, T_int: float, rule: str):
    """Per-trial decision statistic over windows ending in [q0 + WIN_S, q0 + T_int].
    rule 'first_crossing' -> max log-odds (fires if any window exceeds θ); 'integrate' -> mean.
    Returns (stat [n], mask [n, n_win])."""
    q0 = np.broadcast_to(np.asarray(q0, float), (L.shape[0],))
    w_s = int(round(WIN_S * SF_OUT)) / SF_OUT  # actual window length (62 samples = 0.496 s)
    lo = q0[:, None] + w_s - 1e-6  # windows start at or after q0
    hi = q0[:, None] + T_int + STEP_ACTUAL_S - 1e-6  # >= 1 window on the 0.128-s grid; decision_s includes this slack
    m = (t_end[None, :] >= lo) & (t_end[None, :] <= hi)
    Lm = np.where(m, L, np.nan)
    with np.errstate(all="ignore"):
        s = np.nanmax(Lm, axis=1) if rule == "first_crossing" else np.nanmean(Lm, axis=1)
    return s, m


def best_threshold(pos: np.ndarray, neg: np.ndarray) -> tuple[float, float]:
    """θ maximizing binary-channel capacity of (P(pos > θ), P(neg > θ)); returns (θ, capacity)."""
    pos, neg = pos[np.isfinite(pos)], neg[np.isfinite(neg)]
    if len(pos) == 0 or len(neg) == 0:
        return 0.0, 0.0
    v = np.unique(np.concatenate([pos, neg]))
    cand = np.concatenate([[v[0] - 1.0], (v[1:] + v[:-1]) / 2.0, [v[-1] + 1.0]]) if len(v) > 1 else np.array([v[0] - 1, v[0] + 1])
    if len(cand) > 400:  # quantile grid keeps BA cheap
        cand = np.unique(np.quantile(cand, np.linspace(0, 1, 400)))
    best = (0.0, -1.0)
    for th in cand:
        h, f = float(np.mean(pos > th)), float(np.mean(neg > th))
        c, _ = binary_capacity(h, f, iters=100)
        if c > best[1] + 1e-12:
            best = (float(th), c)
    return best


def first_crossing_latency(L: np.ndarray, t_end: np.ndarray, q0: float | np.ndarray, T_int: float, th: float) -> np.ndarray:
    """Time from query start to the first window end with log-odds > θ (NaN if none)."""
    _, m = query_stat(L, t_end, q0, T_int, "first_crossing")
    q0 = np.broadcast_to(np.asarray(q0, float), (L.shape[0],))
    hit = m & (L > th)
    out = np.full(L.shape[0], np.nan)
    any_ = hit.any(1)
    first = np.argmax(hit, axis=1)
    out[any_] = t_end[first[any_]] - q0[any_]
    return out


def idle_false_alarms_per_min(L: np.ndarray, t_end: np.ndarray, a_s: np.ndarray | float, b_s: np.ndarray | float, th: float,
                              refractory_s: float = 1.0) -> tuple[int, float]:
    """Count detector events (log-odds > θ, then a refractory period) among windows ending in
    [a_s + WIN_S, b_s] per trial; returns (n_events, minutes observed)."""
    a = np.broadcast_to(np.asarray(a_s, float), (L.shape[0],))
    b = np.broadcast_to(np.asarray(b_s, float), (L.shape[0],))
    n_ev, minutes = 0, 0.0
    for i in range(L.shape[0]):
        m = (t_end >= a[i] + WIN_S - 1e-6) & (t_end <= b[i] + 1e-6) & np.isfinite(L[i])
        if not m.any():
            continue
        tt, ll = t_end[m], L[i, m]
        minutes += (b[i] - (a[i] + WIN_S)) / 60.0
        last = -np.inf
        for t, v in zip(tt, ll):
            if v > th and t - last >= refractory_s:
                n_ev += 1
                last = t
    return n_ev, minutes


def switch_summary(det: dict, q0_pos: np.ndarray, q0_neg: np.ndarray, pos_rows: np.ndarray, neg_rows: np.ndarray,
                   T_ints, rules=("first_crossing", "integrate"), extra_neg: dict | None = None,
                   idle: tuple | None = None, primary_T: float | None = None) -> list[dict]:
    """Switch-channel parameters from a sliding_detector result.

    pos_rows / neg_rows: boolean [n_trials] engaged / not-engaged trials, with query start times
    q0_pos / q0_neg (per trial, seconds; 1 s after the cue). Per outer fold θ is chosen on that
    fold's inner OOF statistics, then applied to its test trials. extra_neg: name -> (rows, q0) of
    other states (P(fire) reported, not used for θ). idle: (rows, a_s, b_s) span for false alarms
    per minute (first_crossing rule, θ of primary_T).
    """
    L, t_end, out = det["L_test"], det["t_end"], []
    for rule in rules:
        for T_int in T_ints:
            fired_pos, fired_neg, lat, ths = [], [], [], []
            ext = {k: [] for k in (extra_neg or {})}
            idle_ev, idle_min = 0, 0.0
            for f in det["folds"]:
                tr, te, Lo = f["train_idx"], f["test_idx"], f["L_oof"]
                # threshold on inner OOF of the training trials
                sp, _ = query_stat(Lo[pos_rows[tr]], t_end, q0_pos[tr][pos_rows[tr]], T_int, rule)
                sn, _ = query_stat(Lo[neg_rows[tr]], t_end, q0_neg[tr][neg_rows[tr]], T_int, rule)
                th, _ = best_threshold(sp, sn)
                ths.append(th)
                tp = te[pos_rows[te]]
                tn = te[neg_rows[te]]
                if len(tp):
                    s, _ = query_stat(L[tp], t_end, q0_pos[tp], T_int, rule)
                    fired_pos.append(s > th)
                    if rule == "first_crossing":
                        la = first_crossing_latency(L[tp], t_end, q0_pos[tp], T_int, th)
                        lat.append(la[s > th])
                if len(tn):
                    s, _ = query_stat(L[tn], t_end, q0_neg[tn], T_int, rule)
                    fired_neg.append(s > th)
                for k, (rows, q0) in (extra_neg or {}).items():
                    tk = te[rows[te]]
                    if len(tk):
                        s, _ = query_stat(L[tk], t_end, q0[tk], T_int, rule)
                        ext[k].append(s > th)
                if idle is not None and rule == "first_crossing" and primary_T is not None and abs(T_int - primary_T) < 1e-9:
                    rows, a_s, b_s = idle
                    ti = te[rows[te]]
                    if len(ti):
                        e, mnt = idle_false_alarms_per_min(L[ti], t_end, np.broadcast_to(a_s, (len(rows),))[ti],
                                                           np.broadcast_to(b_s, (len(rows),))[ti], th)
                        idle_ev += e
                        idle_min += mnt
            fp = np.concatenate(fired_pos) if fired_pos else np.zeros(0, bool)
            fn = np.concatenate(fired_neg) if fired_neg else np.zeros(0, bool)
            hit = float(fp.mean()) if len(fp) else float("nan")
            fa = float(fn.mean()) if len(fn) else float("nan")
            cap, r1 = binary_capacity(hit, fa) if np.isfinite(hit) and np.isfinite(fa) else (float("nan"), float("nan"))
            la = np.concatenate(lat) if lat else np.zeros(0)
            decision_s = QUERY_OFFSET_S + T_int + STEP_ACTUAL_S
            rec = {
                "rule": rule, "T_int": float(T_int), "n_pos": int(len(fp)), "n_neg": int(len(fn)),
                "hit_rate": hit, "false_alarm_rate": fa,
                "latency_s": float(QUERY_OFFSET_S + np.median(la)) if (rule == "first_crossing" and len(la)) else (decision_s if rule == "integrate" else float("nan")),
                "decision_s": decision_s, "bits_per_decision": cap, "p_engaged_opt": r1,
                "mi_uniform_bits": binary_mi(hit, fa) if np.isfinite(hit) and np.isfinite(fa) else float("nan"),
                "bits_per_s": cap / decision_s if np.isfinite(cap) else float("nan"),
                "theta_mean": float(np.mean(ths)), "theta_sd": float(np.std(ths)),
            }
            for k, v in ext.items():
                vv = np.concatenate(v) if v else np.zeros(0, bool)
                rec[f"p_fire_{k}"] = float(vv.mean()) if len(vv) else float("nan")
                rec[f"n_{k}"] = int(len(vv))
            if idle_min > 0:
                rec["idle_fa_per_min"] = idle_ev / idle_min
                rec["idle_minutes"] = idle_min
            out.append(rec)
    return out
