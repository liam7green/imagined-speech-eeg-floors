"""X8 red-team: independent checks of X1-X7 (CPU only, tag x8_redteam).

    PYTHONPATH=. .venv/bin/modal run experiments/x8_redteam/app.py            # all checks, results -> local results/

Checks
1. ds003626 label <-> raw-trigger alignment (aux/raw_events vs trials.parquet), per session.
2. ds003626 cue-direction ERP lateralisation per subject (descriptive physiology check of label meaning).
3. ds003626 INDEPENDENT decoder (own code, not sdx decoders): 8 Hz low-pass ERP features in 50-ms bins
   -> PCA (train only) -> shrinkage LDA, temperature fitted by inner leave-one-SESSION-out (true cross-session
   calibration). Outer split = cross-session (train 2 sessions, test 1). Positive controls: cue window, overt.
   Refit permutation null (labels shuffled within run) for key cells.
4. FEIS sub-19 anomaly: what carries it (band-limited power vs ERP vs covariance), previous-trial-rest null
   control, and the same features for all 21 subjects, scored vs uniform with a within-fold count-preserving
   label-shuffle null.
"""

from __future__ import annotations

import json
import os

import modal

from cloud.common import CPU_M, VOL, app_tags, image, vol

app = modal.App("sd-x8-redteam", tags=app_tags("x8_redteam"))
OUT = f"{VOL}/results/x8_redteam"

POST5 = ["A15", "A23", "A28", "A10", "B7"]
SPEECH8 = ["D7", "D10", "D23", "D19", "D26", "B29", "B22", "A1"]
CLASSES = ["abajo", "arriba", "derecha", "izquierda"]


# ----------------------------------------------------------------------------- helpers (run remotely)
def _lowpass(X, sf, hi, order=4):
    from scipy.signal import butter, sosfiltfilt

    sos = butter(order, hi, btype="lowpass", fs=sf, output="sos")
    return sosfiltfilt(sos, X, axis=-1)


def _bin_features(X, sf, tmin, a, b, bin_s=0.05):
    i0 = int(round((a - tmin) * sf))
    i1 = int(round((b - tmin) * sf))
    w = max(1, int(round(bin_s * sf)))
    n = (i1 - i0) // w
    seg = X[..., i0 : i0 + n * w]
    return seg.reshape(seg.shape[0], seg.shape[1], n, w).mean(-1).reshape(len(X), -1)


def _fit_predict_lda(Ftr, ytr, Fte, K, n_pc=50):
    import numpy as np
    from sklearn.decomposition import PCA
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.preprocessing import StandardScaler

    sc = StandardScaler().fit(Ftr)
    Ztr, Zte = sc.transform(Ftr), sc.transform(Fte)
    k = int(min(n_pc, Ztr.shape[0] - K - 1, Ztr.shape[1]))
    pca = PCA(n_components=k, random_state=0).fit(Ztr)
    lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(pca.transform(Ztr), ytr)
    D = lda.decision_function(pca.transform(Zte))
    out = np.full((len(Fte), K), -1e9)
    out[:, lda.classes_] = D
    return out  # logits


def _softmax(z):
    import numpy as np

    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def _fit_T(logits, y):
    import numpy as np

    best = (np.inf, 1.0)
    for T in np.exp(np.linspace(np.log(0.05), np.log(200), 120)):
        P = np.clip(_softmax(logits / T), 1e-6, 1)
        nll = -np.mean(np.log(P[np.arange(len(y)), y]))
        if nll < best[0]:
            best = (nll, T)
    return best[1]


def _cross_session(F, y, sess, K):
    """Outer cross-session; temperature from inner leave-one-session-out on the training sessions."""
    import numpy as np

    P = np.zeros((len(y), K))
    for s in np.unique(sess):
        te, tr = sess == s, sess != s
        inner = []
        for s2 in np.unique(sess[tr]):
            itr, iva = tr & (sess != s2), tr & (sess == s2)
            inner.append((_fit_predict_lda(F[itr], y[itr], F[iva], K), y[iva]))
        T = _fit_T(np.concatenate([a for a, _ in inner]), np.concatenate([b for _, b in inner]))
        P[te] = _softmax(_fit_predict_lda(F[tr], y[tr], F[te], K) / T)
    return P


def _score(P, y, K):
    import numpy as np

    Pc = np.clip(P, 1e-6, 1)
    Pc /= Pc.sum(1, keepdims=True)
    pred = Pc.argmax(1)
    return {
        "acc": float(np.mean(pred == y)),
        "bal_acc": float(np.mean([np.mean(pred[y == c] == c) for c in np.unique(y)])),
        "info_unif": float(np.log2(K) + np.mean(np.log2(Pc[np.arange(len(y)), y]))),
        "n": int(len(y)),
    }


def _permute_within(y, blocks, rng):
    import numpy as np

    out = y.copy()
    for b in np.unique(blocks):
        m = np.flatnonzero(blocks == b)
        out[m] = rng.permutation(y[m])
    return out


# ----------------------------------------------------------------------------- ds003626
@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def ds_subject(subject: str, n_perm: int = 100) -> dict:
    import glob

    import numpy as np
    import pandas as pd

    root = f"{VOL}/std/ds003626"
    meta = json.load(open(f"{root}/meta.json"))
    T = pd.read_parquet(f"{root}/trials.parquet")
    T = T[T.subject == subject].copy()
    res: dict = {"subject": subject}

    # ---- 1. raw-trigger alignment
    align = []
    tsvs = sorted(glob.glob(f"{root}/aux/raw_events/*{subject}*"))
    res["raw_event_files"] = [os.path.basename(f) for f in tsvs]
    code_of = {"arriba": 31, "abajo": 32, "derecha": 33, "izquierda": 34}
    for f in tsvs:
        ev = pd.read_csv(f, sep="\t")
        cols = [c.lower() for c in ev.columns]
        ev.columns = cols
        scol = next(c for c in cols if "sample" in c)
        ccol = next(c for c in cols if c in ("code", "value", "trigger", "event", "id") or "code" in c)
        ses = next((s for s in T.session.unique() if s in os.path.basename(f)), None)
        tt = T[(T.session == ses) & (T.condition != "rest")]
        cues = ev[ev[ccol].isin([31, 32, 33, 34])]
        cue_s = cues[scol].to_numpy()
        # nearest raw cue per trial
        smp = np.round(tt.onset_s.to_numpy() * 1024).astype(int)
        j = np.searchsorted(cue_s, smp)
        j = np.clip(j, 1, len(cue_s) - 1)
        jj = np.where(np.abs(cue_s[j - 1] - smp) < np.abs(cue_s[j] - smp), j - 1, j)
        dist = np.abs(cue_s[jj] - smp)
        matched = dist <= 2
        codes = cues[ccol].to_numpy()[jj]
        exp = tt.label.map(code_of).to_numpy()
        align.append({
            "file": os.path.basename(f), "session": ses, "n_trials": int(len(tt)), "n_raw_cues": int(len(cues)),
            "n_matched_within_2_samples": int(matched.sum()),
            "n_label_agree_among_matched": int((codes[matched] == exp[matched]).sum()),
            "n_unmatched": int((~matched).sum()),
            "n_unmatched_flagged_missing": int(tt.cue_trigger_missing.to_numpy()[~matched].sum()) if "cue_trigger_missing" in tt else -1,
        })
    res["alignment"] = align

    # ---- load EEG
    Xall = np.load(f"{root}/X/{subject}.npy", mmap_mode="r")
    names = list(meta["ch_names"])
    sf, tmin = float(meta["sfreq"]), float(meta["tmin"])
    T = T[~T.bad.astype(bool) & (T.condition != "rest")].sort_values(["session", "order_in_session"]).reset_index(drop=True)
    X = np.asarray(Xall[T.row.to_numpy()][:, :128], dtype=np.float64)
    X8 = _lowpass(X, sf, 8.0)
    idx = {n: i for i, n in enumerate(names)}

    # ---- 2. lateralisation (all conditions; identical cue)
    X20 = _lowpass(X, sf, 20.0)
    t = tmin + np.arange(X.shape[-1]) / sf
    base = (t >= -0.1) & (t < 0)
    X20 = X20 - X20[..., base].mean(-1, keepdims=True)
    lat = {}
    for nm, (a, b) in {"p1n1_80_200ms": (0.08, 0.20), "late_250_400ms": (0.25, 0.40), "offset_600_800ms": (0.60, 0.80)}.items():
        m = (t >= a) & (t < b)
        d = X20[:, idx["A10"], m].mean(-1) - X20[:, idx["B7"], m].mean(-1)  # PO7 - PO8
        r, l = d[T.label == "derecha"], d[T.label == "izquierda"]
        se = np.sqrt(r.var(ddof=1) / len(r) + l.var(ddof=1) / len(l))
        oz = X20[:, idx["A23"], m].mean(-1)
        u, dn = oz[T.label == "arriba"], oz[T.label == "abajo"]
        se2 = np.sqrt(u.var(ddof=1) / len(u) + dn.var(ddof=1) / len(dn))
        lat[nm] = {"PO7mPO8_right_minus_left_uV": float(r.mean() - l.mean()), "t": float((r.mean() - l.mean()) / se),
                   "Oz_up_minus_down_uV": float(u.mean() - dn.mean()), "t_updown": float((u.mean() - dn.mean()) / se2)}
    res["lateralisation"] = lat

    # ---- 3. independent decoder
    y_all = T.label.map({c: i for i, c in enumerate(CLASSES)}).to_numpy()
    sess = T.session.to_numpy()
    runs = (T.session.astype(str) + "|" + T.run.astype(str)).to_numpy()
    wins = {"baseline": (-0.5, 0.0), "cue": (0.0, 0.55), "early": (0.55, 1.5), "late": (1.0, 3.0), "full": (0.55, 3.08)}
    mont = {"all128": list(range(128)), "speech8": [idx[c] for c in SPEECH8], "post5": [idx[c] for c in POST5]}
    cells = []
    plan = [("imagined", w, m) for w in wins for m in mont] + [("overt", w, m) for w in ("cue", "early", "late") for m in ("all128", "speech8")] + [
        ("visual_imagery", w, "all128") for w in ("cue", "late")]
    perm_cells = {("imagined", "early", "all128"), ("imagined", "late", "all128"), ("imagined", "full", "all128"),
                  ("imagined", "late", "speech8"), ("imagined", "cue", "post5"), ("imagined", "cue", "all128")}
    rng = np.random.default_rng(int(subject[-2:]))
    for cond, w, mname in plan:
        m = (T.condition == cond).to_numpy()
        y, s, rr = y_all[m], sess[m], runs[m]
        if len(np.unique(s)) < 2:
            continue
        F = _bin_features(X8[m][:, mont[mname]], sf, tmin, *wins[w])
        P = _cross_session(F, y, s, 4)
        rec = {"condition": cond, "window": w, "montage": mname, **_score(P, y, 4)}
        if (cond, w, mname) in perm_cells and n_perm:
            null = []
            for _ in range(n_perm):
                yp = _permute_within(y, rr, rng)
                null.append(_score(_cross_session(F, yp, s, 4), yp, 4))
            for key in ("acc", "info_unif"):
                v = np.array([d[key] for d in null])
                rec[f"perm_mean_{key}"] = float(v.mean())
                rec[f"perm_p_{key}"] = float((1 + np.sum(v >= rec[key] - 1e-12)) / (1 + len(v)))
            rec["n_perm"] = n_perm
        cells.append(rec)
    res["cells"] = cells
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(f"{OUT}/ds_{subject}.json", "w"), indent=1)
    vol.commit()
    return res


# ----------------------------------------------------------------------------- FEIS
@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def feis_subject(subject: str, n_shuffle: int = 500) -> dict:
    import numpy as np
    import pandas as pd

    from sdx.data import filter_epochs, resample_epochs, select
    from sdx.decoders import make_decoder
    from sdx.evaluate import cross_validate, proba_matrix
    from sdx.splits import contiguous_kfold

    root = f"{VOL}/std/feis"
    meta = json.load(open(f"{root}/meta.json"))
    sf0, tmin0 = float(meta["sfreq"]), float(meta["tmin"])
    T = select("feis", subjects=[subject])
    Xall = np.load(f"{root}/X/{subject}.npy", mmap_mode="r")
    out = {"subject": subject, "cells": []}
    classes = sorted(T[T.condition == "imagined"].label.unique())

    def epochs(rows, a, b, band=(1.0, 40.0)):
        X = np.asarray(Xall[rows.row.to_numpy()], dtype=np.float64)
        # crop to the valid stage range [0, 5) before filtering (pads are zero-filled)
        i0 = int(round((0.0 - tmin0) * sf0))
        X = X[..., i0 : i0 + int(5 * sf0)]
        X = filter_epochs(X, sf0, band)
        X, sf = resample_epochs(X, sf0, 128.0)
        return X[..., int(a * sf) : int(b * sf)], sf

    im = T[(T.condition == "imagined")].reset_index(drop=True)
    y, _ = np.array([classes.index(l) for l in im.label]), None
    folds = contiguous_kfold(im, n_splits=5, gap=1)

    def run(X, name, decoder, **kw):
        recs, pr = cross_validate(lambda: make_decoder(decoder, sfreq=128.0, **kw), X, y, im, folds, n_classes=16)
        P = np.clip(proba_matrix(pr, "p_"), 1e-6, 1)
        yt = pr.y_true.to_numpy()
        fold = pr.fold.to_numpy()
        r = np.arange(len(yt))
        obs = 4 + np.mean(np.log2(P[r, yt]))
        rng = np.random.default_rng(0)
        null = []
        for _ in range(n_shuffle):
            yp = yt.copy()
            for f in np.unique(fold):
                mm = np.flatnonzero(fold == f)
                yp[mm] = rng.permutation(yt[mm])
            null.append(4 + np.mean(np.log2(P[r, yp])))
        null = np.array(null)
        out["cells"].append({"cell": name, "decoder": decoder, "info_unif": float(obs), "acc": float(np.mean(P.argmax(1) == yt)),
                             "shuffle_null_mean": float(null.mean()), "excess_over_null": float(obs - null.mean()),
                             "p_shuffle": float((1 + np.sum(null >= obs - 1e-12)) / (1 + n_shuffle))})

    Xi, sf = epochs(im, 1.0, 5.0)
    run(Xi, "imagined_1to5_riemann", "riemann_ts_lr")
    run(Xi, "imagined_1to5_bp_30_43", "bandpower_lr", bands={"hf": (30.0, 43.0)})
    run(Xi, "imagined_1to5_bp_4band", "bandpower_lr")
    Xl, _ = epochs(im, 1.0, 5.0, band=(1.0, 8.0))
    run(Xl, "imagined_1to5_erp8", "erp_slda")
    # previous-trial rest (label unknown to participant) paired with current label: N1 null control
    rest = T[T.condition == "rest"].set_index("trial_group")
    tg = im.trial_group.to_numpy()
    # previous trial group within the same run = previous trial in order
    allimg = T[T.condition == "imagined"].sort_values(["session", "order_in_session"])
    order = {g: k for k, g in enumerate(T.drop_duplicates("trial_group").sort_values(["session", "order_in_session"]).trial_group)}
    inv = {k: g for g, k in order.items()}
    prev = [inv.get(order[g] - 1) for g in tg]
    ok = np.array([p is not None and p in rest.index and not bool(rest.loc[p, "bad"]) for p in prev])
    if ok.sum() > 50:
        rr = rest.loc[[p for p, o in zip(prev, ok) if o]].reset_index()
        Xr, _ = epochs(rr, 0.5, 4.5)
        im_sub = im[ok].reset_index(drop=True)
        y_save, im_save, folds_save = y, im, folds
        y, im = y_save[ok], im_sub
        folds = contiguous_kfold(im, n_splits=5, gap=1)
        run(Xr, "prev_rest_riemann_NULLCTRL", "riemann_ts_lr")
        y, im, folds = y_save, im_save, folds_save
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(f"{OUT}/feis_{subject}.json", "w"), indent=1)
    vol.commit()
    return out


@app.local_entrypoint()
def main(what: str = "ds,feis", n_perm: int = 100):
    import pathlib

    here = pathlib.Path(__file__).parent / "results"
    here.mkdir(exist_ok=True)
    if "ds" in what:
        subs = [f"sub-{i:02d}" for i in range(1, 11)]
        res = list(ds_subject.map(subs, kwargs={"n_perm": n_perm}, return_exceptions=True))
        json.dump([r if isinstance(r, dict) else {"error": repr(r)} for r in res], open(here / "ds003626_checks.json", "w"), indent=1)
        print("ds done", sum(isinstance(r, dict) for r in res))
    if "feis" in what:
        subs = [f"{i:02d}" for i in range(1, 22)]
        res = list(feis_subject.map(subs, return_exceptions=True))
        json.dump([r if isinstance(r, dict) else {"error": repr(r)} for r in res], open(here / "feis_checks.json", "w"), indent=1)
        print("feis done", sum(isinstance(r, dict) for r in res))
