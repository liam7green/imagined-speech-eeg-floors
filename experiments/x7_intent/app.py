"""X7 "when" vs "what": engagement detection vs content decoding (see the manuscript, Methods).

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run --detach experiments/x7_intent/app.py
    .venv/bin/modal volume get speech-decoding results/x7_intent/summary experiments/x7_intent/results

Workers write JSON to /vol/results/x7_intent/raw/; `summarize` writes /vol/results/x7_intent/summary/.
"""

from __future__ import annotations

import json
from pathlib import Path

import modal

from cloud.common import CPU_S, VOL, app_tags, image, vol

app = modal.App("sd-x7-intent", tags=app_tags("x7"))
img = image.add_local_file(str(Path(__file__).with_name("x7lib.py")), "/root/x7lib.py")
OUT = Path(VOL) / "results" / "x7_intent"
N_PERM = 200


def _save(name: str, obj) -> None:
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    (OUT / "raw" / f"{name}.json").write_text(json.dumps(obj, default=float))
    vol.commit()


def _rec(base: dict, sc: dict) -> dict:
    return {**base, **{k: sc[k] for k in ("info_bits", "info_bits_uniform", "auc", "auc_fold", "bal_acc", "acc", "ce_bits", "prior_ce_bits", "n", "n_classes", "n_folds")}}


# ============================================================================ FEIS
@app.function(image=img, volumes={VOL: vol}, **CPU_S)
def feis_job(subject: str, n_perm: int = N_PERM) -> dict:
    import numpy as np
    import pandas as pd

    import x7lib as L
    from sdx import splits

    vol.reload()
    D = L.feis_load(subject)
    C, T, ch = D["C"], D["T"], D["ch_names"]
    sf = L.SF_OUT
    seg = {st: L.crop(L.feis_stage_segment(C, st), sf, 1.0, 4.0) for st in ("perceived", "imagined", "overt", "rest")}
    cont = L.feis_continuous(C)
    one = {st: L.crop(cont, sf, o, o + 1.0) for st, (o, _) in L.FEIS_LAYOUT.items()}
    one["imagined_1to2"] = L.crop(cont, sf, 7.0, 8.0)
    cont_win = {st: L.crop(cont, sf, L.FEIS_LAYOUT[st][0] + 1.0, L.FEIS_LAYOUT[st][0] + 4.0) for st in ("imagined", "rest")}
    idx = {k: (list(range(len(ch))) if v is None else [ch.index(c) for c in v]) for k, v in L.FEIS_CHSETS.items()}
    bad = {st: T[f"bad_{st}"].to_numpy(bool) for st in L.FEIS_ORDER}
    recs, perms = [], {}

    def pair(A, B, XA, XB, chsets, analysis, window, bstA=None, decoder="riemann_ts_lr", perm=False, **kw):
        keep = ~bad[bstA or A] & ~bad[B]
        X, y, df, classes = L.stage_pair(T, A, B, XA, XB, keep)
        folds = splits.contiguous_kfold(df, 5)
        for cs in chsets:
            Xc = X[:, idx[cs]]
            sc, _, _ = L.cv_scores(Xc, y, df, folds, classes, decoder=decoder, **kw)
            recs.append(_rec(dict(dataset="feis", subject=subject, analysis=analysis, contrast=f"{A.split('_')[0]}_vs_{B}",
                                  chset=cs, window=window, split="contiguous_kfold5", decoder=decoder), sc))
            if perm:
                from sdx import decoders, stats

                model = decoders.decoder_factory(decoder, sf, **kw)
                pt = stats.permutation_test(model, Xc, y, df, folds, n_perm=n_perm, permute_within="trial_group", permute_groups=False, seed=int(subject))
                perms[cs] = {"observed": float(pt["observed"]), "null": [float(v) for v in pt["null"]], "p": float(pt["p"])}

    # primary (+ refit permutation test)
    pair("imagined", "rest", seg["imagined"], seg["rest"], ["all14", "np4"], "primary", "[1,4) stage-seg", perm=True)
    # secondary 3-s
    pair("imagined", "perceived", seg["imagined"], seg["perceived"], ["all14", "np4"], "secondary", "[1,4) stage-seg")
    pair("imagined", "overt", seg["imagined"], seg["overt"], ["all14", "np4"], "secondary", "[1,4) stage-seg")
    # secondary matched 1-s (continuous filtering)
    pair("imagined", "fixation", one["imagined"], one["fixation"], ["all14", "np4"], "secondary", "[0,1) cont")
    pair("fixation", "rest", one["fixation"], one["rest"], ["all14", "np4"], "secondary", "[0,1) cont")
    pair("imagined", "rest", one["imagined"], one["rest"], ["all14", "np4"], "secondary", "[0,1) cont")
    pair("imagined", "fixation", one["imagined_1to2"], one["fixation"], ["all14", "np4"], "sensitivity", "imag[1,2) vs fix[0,1) cont")
    # exploratory confound / sensitivity
    pair("imagined", "rest", seg["imagined"], seg["rest"], ["frontal4", "posterior4"], "exploratory", "[1,4) stage-seg")
    pair("imagined", "rest", seg["imagined"], seg["rest"], ["all14"], "exploratory_hf", "[1,4) stage-seg", decoder="bandpower_lr", bands=[(30.0, 43.0)])
    pair("imagined", "rest", seg["imagined"], seg["rest"], ["all14"], "exploratory_bp4", "[1,4) stage-seg", decoder="bandpower_lr")
    pair("imagined", "rest", cont_win["imagined"], cont_win["rest"], ["all14", "np4"], "exploratory_contfilt", "[1,4) cont")

    # content: 16-way phoneme and vowel-vs-consonant in imagined [1,4)
    keep = ~bad["imagined"]
    df = pd.DataFrame({"trial_uid": T["uid_imagined"], "order_in_session": T["order_imagined"], "trial_group": T["trial_group"],
                       "run": T["run"], "label": T["label"], "segment_class": T["segment_class"]})[keep].reset_index(drop=True)
    df["subject"], df["session"], df["bad"] = subject, "1", False
    Xi = seg["imagined"][keep]
    folds = splits.contiguous_kfold(df, 5)
    for target, analysis in (("label", "content16"), ("segment_class", "content_vc")):
        classes = sorted(df[target].unique())
        y = df[target].map({c: i for i, c in enumerate(classes)}).to_numpy(int)
        for cs in ("all14", "np4"):
            sc, _, _ = L.cv_scores(Xi[:, idx[cs]], y, df, folds, classes)
            recs.append(_rec(dict(dataset="feis", subject=subject, analysis=analysis, contrast=f"imagined_{target}",
                                  chset=cs, window="[1,4) stage-seg", split="contiguous_kfold5", decoder="riemann_ts_lr"), sc))

    # sliding onset detector over the whole 21-s trial
    n = len(T)
    segs = [([(1, 7.0, 10.0)] if not bad["imagined"][i] else []) + ([(0, 17.0, 20.0)] if not bad["rest"][i] else []) for i in range(n)]
    folds = [(np.setdiff1d(np.arange(n), b), b) for b in np.array_split(np.arange(n), 5)]
    starts = L.window_starts(cont.shape[-1], sf, L.WIN_S, L.TEST_STEP_S, 0.0, L.FEIS_TRIAL_S, 0.0)
    sw = []
    for cs in ("np4", "all14"):
        det = L.sliding_detector(cont[:, idx[cs]], 0.0, segs, folds, starts)
        rows = L.switch_summary(
            det, np.full(n, 7.0), np.full(n, 17.0), ~bad["imagined"], ~bad["rest"], [0.5, 1, 1.5, 2, 3, 4],
            extra_neg={"perceived": (~bad["perceived"], np.full(n, 1.0)), "overt": (~bad["overt"], np.full(n, 12.0))},
            idle=(~bad["rest"], 16.0, 21.0), primary_T=3.0)
        sw += [dict(dataset="feis", subject=subject, contrast="imagined_vs_rest", chset=cs, primary_T=3.0, **r) for r in rows]
    out = {"records": recs, "perms": perms, "switch": sw, "qc": D["qc"]}
    _save(f"feis_{subject}", out)
    return {"subject": subject, "n_records": len(recs)}


# ============================================================================ ds003626
@app.function(image=img, volumes={VOL: vol}, **CPU_S)
def ds_job(subject: str) -> dict:
    import numpy as np
    import pandas as pd

    import x7lib as L
    from sdx import data, montage, splits

    vol.reload()
    ds, sf, t0 = "ds003626", L.SF_OUT, -0.5
    tr = data.select(ds, subjects=[subject]).reset_index(drop=True)
    X, info = montage.load_emulated(ds, tr, labels=L.SPEECH8, ref="EXG1", highpass=None)
    X = data.filter_epochs(X, sf, (None, 40.0)).astype(np.float32)
    lab = list(info["labels"])
    idx = {k: [lab.index(c) for c in v] for k, v in L.DS_CHSETS.items()}
    Xe, _ = data.load_epochs(ds, tr, picks=["name:HEOG", "name:VEOG", "name:EMG_lip"], band=(1.0, 55.0), sfreq=sf)
    idx["exg3"] = None
    recs = []
    cond = tr["condition"].to_numpy()

    def win(A, a, b):
        return L.crop(A, sf, a, b, t0)

    def run_cv(Xw, y, df, classes, folds, chsets, base, src=None):
        for cs in chsets:
            Xc = (Xe_w(src) if cs == "exg3" else Xw[:, idx[cs]])
            sc, _, _ = L.cv_scores(Xc, y, df, folds, classes)
            recs.append(_rec(dict(dataset=ds, subject=subject, chset=cs, decoder="riemann_ts_lr", **base), sc))

    cur = {}

    def Xe_w(_):
        return cur["exg"]

    def rows_of(mask):
        m = np.flatnonzero(mask)
        return tr.iloc[m].reset_index(drop=True), m

    # (a) inner vs visual imagery [1,3)
    df, m = rows_of(np.isin(cond, ["imagined", "visual_imagery"]))
    y = (df["condition"] == "imagined").to_numpy(int)
    cur["exg"] = win(Xe[m], 1.0, 3.0)
    for split_name, fn in (("leave_one_run_out", splits.leave_one_run_out), ("cross_session", splits.cross_session)):
        run_cv(win(X[m], 1.0, 3.0), y, df, ["visual_imagery", "imagined"], fn(df),
               ["speech8", "pilot5", "np4"] + (["exg3"] if split_name == "cross_session" else []),
               dict(analysis="secondary_a", contrast="inner_vs_visual", window="[1,3)", split=split_name))

    # (b) time-in-session controls (runs by condition ordinal within session)
    rk = tr.groupby(["session", "run"]).agg(c=("condition", "first"), o=("order_in_session", "min")).reset_index()
    rk = rk[rk["c"] != "rest"].sort_values(["session", "o"])
    rk["ord"] = rk.groupby(["session", "c"]).cumcount() + 1
    tag = {(r.session, r.run): f"{r.c}{r.ord}" for r in rk.itertuples()}
    rtag = np.array([tag.get((s, r), "rest") for s, r in zip(tr["session"], tr["run"])])
    ctrl = {"i_inner1_vs_inner2": ("imagined1", "imagined2"), "ii_visual1_vs_visual2": ("visual_imagery1", "visual_imagery2"),
            "iii_inner2_vs_visual1": ("imagined2", "visual_imagery1"), "iv_overt1_vs_inner1": ("overt1", "imagined1")}
    adj = {}
    for name, (A, B) in ctrl.items():
        df, m = rows_of(np.isin(rtag, [A, B]))
        y = (rtag[m] == B).astype(int)
        try:
            folds = splits.cross_session(df)
        except ValueError:
            continue
        # adjacency check: are A and B consecutive task runs in every session?
        adj[name] = all(abs(rk[(rk.session == s) & (rk.c + rk.ord.astype(str) == A)].o.min()
                            - rk[(rk.session == s) & (rk.c + rk.ord.astype(str) == B)].o.min()) <= 45 for s in df["session"].unique())
        run_cv(win(X[m], 1.0, 3.0), y, df, [A, B], folds, ["speech8", "np4"],
               dict(analysis="secondary_b", contrast=name, window="[1,3)", split="cross_session"))

    # (c) within-trial 0.5-s windows
    wins = {"imagery": (2.5, 3.0), "relax": (3.5, 4.0), "baseline": (-0.5, 0.0)}
    for c_name, chsets in (("imagined", ["speech8", "pilot5", "np4", "exg3"]), ("visual_imagery", ["speech8", "exg3"]), ("overt", ["speech8"])):
        base_df, m = rows_of(cond == c_name)
        for A, B in (("imagery", "relax"), ("imagery", "baseline"), ("relax", "baseline")):
            if c_name != "imagined" and (A, B) != ("imagery", "relax"):
                continue
            if (A, B) != ("imagery", "relax"):
                chsets_ = [c for c in chsets if c != "exg3"]
            else:
                chsets_ = chsets
            dA, dB = base_df.copy(), base_df.copy()
            dA["label"], dB["label"] = A, B
            dA["trial_uid"] = dA["trial_uid"] + "/" + A
            dB["trial_uid"] = dB["trial_uid"] + "/" + B
            df = pd.concat([dA, dB], ignore_index=True)
            df["_y"] = [1] * len(dA) + [0] * len(dB)
            XA, XB = win(X[m], *wins[A]), win(X[m], *wins[B])
            XX = np.concatenate([XA, XB])
            EE = np.concatenate([win(Xe[m], *wins[A]), win(Xe[m], *wins[B])])
            o = data.chronological_order(df)
            df, XX, EE = df.iloc[o].reset_index(drop=True), XX[o], EE[o]
            cur["exg"] = EE
            run_cv(XX, df["_y"].to_numpy(int), df, [B, A], splits.cross_session(df), chsets_,
                   dict(analysis="secondary_c", contrast=f"{c_name}:{A}_vs_{B}", window="0.5s", split="cross_session"))

    # (d) imagined (or visual) vs rest pseudo-trials [1,3)
    for c_name, chsets in (("imagined", ["speech8", "pilot5", "np4", "exg3"]), ("visual_imagery", ["speech8"])):
        df, m = rows_of(np.isin(cond, [c_name, "rest"]))
        y = (df["condition"] == c_name).to_numpy(int)
        cur["exg"] = win(Xe[m], 1.0, 3.0)
        run_cv(win(X[m], 1.0, 3.0), y, df, ["rest", c_name], splits.cross_session(df), chsets,
               dict(analysis="secondary_d", contrast=f"{c_name}_vs_restpseudo", window="[1,3)", split="cross_session"))

    # content: 4-way word, imagined (+ visual / overt exploratory) [1,3)
    for c_name, chsets, an in (("imagined", ["speech8", "pilot5", "np4"], "content4"), ("visual_imagery", ["speech8"], "content4_expl"),
                               ("overt", ["speech8"], "content4_expl")):
        df, m = rows_of(cond == c_name)
        classes = sorted(df["label"].unique())
        y = df["label"].map({c: i for i, c in enumerate(classes)}).to_numpy(int)
        run_cv(win(X[m], 1.0, 3.0), y, df, classes, splits.cross_session(df), chsets,
               dict(analysis=an, contrast=f"{c_name}_word4", window="[1,3)", split="cross_session"))

    # sliding detector: imagined [1,3) vs rest pseudo-trial crops; applied over [-0.5, 4.0)
    n = len(tr)
    segs = [[(1, 1.0, 3.0)] if c == "imagined" else ([(0, -0.5, 4.0)] if c == "rest" else []) for c in cond]
    folds = [(f[0], f[1]) for f in splits.cross_session(tr)]
    starts = L.window_starts(X.shape[-1], sf, L.WIN_S, L.TEST_STEP_S, -0.5, 4.0, t0)
    q = np.full(n, 1.0)
    sw = []
    for cs in ("np4", "speech8"):
        det = L.sliding_detector(X[:, idx[cs]], t0, segs, folds, starts)
        rows = L.switch_summary(det, q, q, cond == "imagined", cond == "rest", [0.5, 1, 1.5, 2],
                                extra_neg={"visual_imagery": (cond == "visual_imagery", q), "overt": (cond == "overt", q)},
                                idle=(cond == "rest", -0.5, 4.0), primary_T=2.0)
        sw += [dict(dataset=ds, subject=subject, contrast="imagined_vs_restpseudo", chset=cs, primary_T=2.0, **r) for r in rows]
    _save(f"ds003626_{subject}", {"records": recs, "switch": sw, "adjacent": adj})
    return {"subject": subject, "n_records": len(recs)}


# ============================================================================ KaraOne
@app.function(image=img, volumes={VOL: vol}, **CPU_S)
def karaone_job(subject: str) -> dict:
    import numpy as np
    import pandas as pd

    import x7lib as L
    from sdx import data, splits

    vol.reload()
    ds, sf, t0 = "karaone", L.SF_OUT, -0.5
    tr = data.select(ds, subjects=[subject], include_bad=True)
    I = tr[tr["condition"] == "imagined"].set_index("trial_group")
    R = tr[tr["condition"] == "rest"].set_index("trial_group")
    g = [x for x in I.index if x in R.index and not I.loc[x, "bad"] and not R.loc[x, "bad"]]
    I, R = I.loc[g].reset_index(), R.loc[g].reset_index()
    XI, info = data.load_epochs(ds, I, picks="eeg", band=(1.0, 40.0), sfreq=sf)
    XR, _ = data.load_epochs(ds, R, picks="eeg", band=(1.0, 40.0), sfreq=sf)
    ch = [c.upper() for c in info["ch_names"]]
    assert "EMG" not in ch and "EKG" not in ch, "photodiode/misc leaked into picks"
    EI, _ = data.load_epochs(ds, I, picks="eog", band=(1.0, 40.0), sfreq=sf)
    ER, _ = data.load_epochs(ds, R, picks="eog", band=(1.0, 40.0), sfreq=sf)
    idx = {"all": list(range(len(ch))), "speech8": [ch.index(c.upper()) for c in L.SPEECH8], "np4": [ch.index(c.upper()) for c in L.DS_CHSETS["np4"]]}
    recs = []
    w = lambda A: L.crop(A, sf, 1.0, 4.0, t0)  # noqa: E731
    # pair dataset: imagined (1) vs rest (0) of the same trial
    dI, dR = I.copy(), R.copy()
    dI["_y"], dR["_y"] = 1, 0
    df = pd.concat([dI, dR], ignore_index=True)
    XX = np.concatenate([w(XI), w(XR)])
    EE = np.concatenate([w(EI), w(ER)])
    o = data.chronological_order(df)
    df, XX, EE = df.iloc[o].reset_index(drop=True), XX[o], EE[o]
    df["label"] = np.where(df["_y"] == 1, "imagined", "rest")
    folds = splits.contiguous_kfold(df, 5)
    for cs in ("all", "speech8", "np4", "eog"):
        Xc = EE if cs == "eog" else XX[:, idx[cs]]
        sc, _, _ = L.cv_scores(Xc, df["_y"].to_numpy(int), df, folds, ["rest", "imagined"])
        recs.append(_rec(dict(dataset=ds, subject=subject, analysis="secondary_karaone", contrast="imagined_vs_rest",
                              chset=cs, window="[1,4)", split="contiguous_kfold5", decoder="riemann_ts_lr"), sc))
    # content: 11-way prompt, and 4-way words, imagined [1,4)
    dfc = I.copy()
    dfc["label"] = dfc["prompt_label"].astype(str)
    # content11 dropped: prompt order is blocked (phonemes, then words), so contiguous folds test unseen classes
    for an, mask in (("content4_words", dfc["is_word"].astype(str).str.lower().eq("true").to_numpy()),):
        d = dfc[mask].reset_index(drop=True)
        classes = sorted(d["label"].unique())
        y = d["label"].map({c: i for i, c in enumerate(classes)}).to_numpy(int)
        fo = splits.contiguous_kfold(d, 5)
        for cs in ("all", "speech8", "np4"):
            sc, _, _ = L.cv_scores(w(XI)[mask][:, idx[cs]], y, d, fo, classes)
            recs.append(_rec(dict(dataset=ds, subject=subject, analysis=an, contrast=f"imagined_{an}", chset=cs,
                                  window="[1,4)", split="contiguous_kfold5", decoder="riemann_ts_lr"), sc))
    # detector: per trial, [imagined epoch | rest epoch] side by side (imagined onset 0 s, rest onset 6 s)
    Xs = np.concatenate([XI, XR], axis=-1)
    n = len(I)
    segs = [[(1, 1.0, 4.0), (0, 7.0, 10.0)] for _ in range(n)]
    fo = [(np.setdiff1d(np.arange(n), b), b) for b in np.array_split(np.arange(n), 5)]
    starts = L.window_starts(Xs.shape[-1], sf, L.WIN_S, L.TEST_STEP_S, -0.5, 11.5, t0)
    starts = starts[(t0 + starts / sf >= 5.5 - 1e-9) | (t0 + (starts + int(L.WIN_S * sf)) / sf <= 5.5 + 1e-9)]  # no junction windows
    sw = []
    ones = np.ones(n, bool)
    for cs in ("np4", "speech8"):
        det = L.sliding_detector(Xs[:, idx[cs]], t0, segs, fo, starts)
        rows = L.switch_summary(det, np.full(n, 1.0), np.full(n, 7.0), ones, ones, [0.5, 1, 1.5, 2, 3],
                                idle=(ones, 6.0, 11.0), primary_T=3.0)
        sw += [dict(dataset=ds, subject=subject, contrast="imagined_vs_rest", chset=cs, primary_T=3.0, **r) for r in rows]
    _save(f"karaone_{subject}", {"records": recs, "switch": sw, "n_trials": n})
    return {"subject": subject, "n_records": len(recs)}



# ============================================================================ UGR MindVoice (added after the orchestrator note; exploratory)
@app.function(image=img, volumes={VOL: vol}, **CPU_S)
def ugr_job(subject: str) -> dict:
    import numpy as np
    import pandas as pd

    import x7lib as L
    from sdx import data, splits

    vol.reload()
    ds, sf = "ugr_mindvoice", L.SF_OUT
    tr = data.select(ds, subjects=[subject])
    tr = tr[(tr["block_condition"] == "imagined") & ~tr["is_practice"].astype(str).str.lower().eq("true")].reset_index(drop=True)
    # balanced, drift-matched pairs: each silence (rest) trial + the nearest imagined trial of the same block
    rows, grp = [], []
    for k, (i, r) in enumerate(tr[tr["condition"] == "rest"].iterrows()):
        cand = tr[(tr["condition"] == "imagined") & (tr["session"] == r["session"]) & (tr["run"] == r["run"])]
        if not len(cand):
            continue
        j = (cand["order_in_session"] - r["order_in_session"]).abs().idxmin()
        rows += [i, j]
        grp += [f"pair{k}", f"pair{k}"]
    df = tr.loc[rows].copy()
    df["trial_group"] = [f"{subject}/{g}" for g in grp]
    df = df.drop_duplicates("trial_uid")
    o = data.chronological_order(df)
    df = df.iloc[o].reset_index(drop=True)
    meta_tmin = -1.5
    X, info = data.load_epochs(ds, df, picks="eeg", band=(1.0, 40.0), sfreq=sf)
    X = X - X.mean(1, keepdims=True)  # common average reference (online reference undocumented)
    E, _ = data.load_epochs(ds, df, picks="eog", band=(1.0, 40.0), sfreq=sf)
    ch = list(info["ch_names"])
    idx = {"all": list(range(len(ch))), "speech8": [ch.index(c) for c in L.SPEECH8], "np4": [ch.index(c) for c in L.DS_CHSETS["np4"]]}
    go = df["go_on_rel"].astype(float).to_numpy()
    n_w = int(round(1.5 * sf))
    i0 = np.round((go - meta_tmin) * sf).astype(int)
    crop = lambda A: np.stack([A[t, :, a:a + n_w] for t, a in enumerate(i0)])  # noqa: E731
    Xw, Ew = crop(X), crop(E)
    y = (df["condition"] == "imagined").to_numpy(int)
    df["label"] = df["condition"]
    folds = splits.contiguous_kfold(df, 5)
    recs = []
    for cs in ("all", "speech8", "np4", "eog"):
        sc, _, _ = L.cv_scores(Ew if cs == "eog" else Xw[:, idx[cs]], y, df, folds, ["rest", "imagined"])
        recs.append(_rec(dict(dataset=ds, subject=subject, analysis="secondary_ugr", contrast="imagined_vs_silence",
                              chset=cs, window="go-locked [0,1.5)", split="contiguous_kfold5", decoder="riemann_ts_lr"), sc))
    _save(f"ugr_{subject}", {"records": recs, "switch": [], "n_pairs": int(y.sum())})
    return {"subject": subject, "n_records": len(recs), "n_pairs": int(y.sum())}

# ============================================================================ summary
@app.function(image=img, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=1800)
def summarize() -> dict:
    import numpy as np
    import pandas as pd

    import x7lib as L
    from sdx import stats

    vol.reload()
    recs, sw, perms, extra = [], [], {}, {}
    for p in sorted((OUT / "raw").glob("*.json")):
        d = json.loads(p.read_text())
        recs += d["records"]
        sw += d["switch"]
        if d.get("perms"):
            perms[p.stem] = d["perms"]
        if d.get("adjacent") is not None:
            extra[p.stem] = d["adjacent"]
    R = pd.DataFrame(recs)
    S = pd.DataFrame(sw)
    for c in ("info_bits_uniform", "auc_fold"):
        if c not in R:
            R[c] = np.nan
    sd = OUT / "summary"
    sd.mkdir(parents=True, exist_ok=True)
    R.to_csv(sd / "records_subject.csv", index=False)
    S.to_csv(sd / "switch_subject.csv", index=False)
    keys = ["dataset", "analysis", "contrast", "chset", "window", "split", "decoder"]
    rows = []
    for k, g in R.groupby(keys):
        sl = stats.subject_level(g["info_bits"].to_numpy())
        rows.append(dict(zip(keys, k)) | {"n_sub": sl["n"], "info_mean": sl["mean"], "info_lo": sl["ci_low"], "info_hi": sl["ci_high"],
                                           "p_signflip": sl["p_signflip"], "upper95": sl["upper95"], "auc_mean": g["auc"].mean(),
                                           "auc_lo": stats.bootstrap_ci(g["auc"].dropna().to_numpy())[0] if g["auc"].notna().sum() > 2 else np.nan,
                                           "auc_hi": stats.bootstrap_ci(g["auc"].dropna().to_numpy())[1] if g["auc"].notna().sum() > 2 else np.nan,
                                           "balacc_mean": g["bal_acc"].mean(), "info_unif_mean": g["info_bits_uniform"].mean(),
                                           "p_signflip_unif": stats.subject_level(g["info_bits_uniform"].to_numpy())["p_signflip"],
                                           "auc_fold_mean": g["auc_fold"].mean(), "n_classes": int(g["n_classes"].iloc[0])})
    G = pd.DataFrame(rows)
    sec = G["analysis"].str.startswith("secondary")
    G["q_bh_secondary"] = np.nan
    G.loc[sec, "q_bh_secondary"] = stats.bh_fdr(G.loc[sec, "p_signflip"].fillna(1).to_numpy())
    # primary: group permutation (mean over subjects of null info_bits), Holm over channel sets
    prim = {}
    for cs in ("all14", "np4"):
        nulls = np.array([v[cs]["null"] for v in perms.values() if cs in v])
        obs = np.mean([v[cs]["observed"] for v in perms.values() if cs in v])
        gnull = nulls.mean(0)
        prim[cs] = {"n_sub": int(len(nulls)), "obs_mean_bits": float(obs), "null_mean": float(gnull.mean()), "null_max": float(gnull.max()),
                    "p_perm": float((1 + np.sum(gnull >= obs)) / (1 + len(gnull))),
                    "p_signflip": float(G[(G.analysis == "primary") & (G.chset == cs)]["p_signflip"].iloc[0])}
    hp = stats.holm([prim[c]["p_perm"] for c in prim])
    hs = stats.holm([prim[c]["p_signflip"] for c in prim])
    for i, c in enumerate(prim):
        prim[c] |= {"p_perm_holm": float(hp[i]), "p_signflip_holm": float(hs[i]), "supported": bool(hp[i] < 0.05 and hs[i] < 0.05)}
    # pre-specified paired tests
    tests = {}
    metric = ["info_bits"]

    def per_sub(**q):
        m = np.ones(len(R), bool)
        for k, v in q.items():
            m &= R[k].to_numpy() == v
        return R[m].set_index("subject")[metric[0]]

    def paired(name, a, b, scale_a=1.0, scale_b=1.0):
        j = a.index.intersection(b.index)
        dlt = a.loc[j] / scale_a - b.loc[j] / scale_b
        tests[f"{name}|{metric[0]}"] = stats.subject_level(dlt.to_numpy()) | {"a_mean": float((a.loc[j] / scale_a).mean()), "b_mean": float((b.loc[j] / scale_b).mean())}

    for met in ("info_bits", "info_bits_uniform", "auc_fold"):
        metric[0] = met
        for cs in ("all14", "np4"):
            paired(f"feis_intent_minus_content16_bps_{cs}", per_sub(dataset="feis", analysis="primary", chset=cs),
                   per_sub(dataset="feis", analysis="content16", chset=cs), 4.0, 4.0)
            paired(f"feis_imag_vs_rest_minus_fix_vs_rest_1s_{cs}",
                   per_sub(dataset="feis", analysis="secondary", contrast="imagined_vs_rest", window="[0,1) cont", chset=cs),
                   per_sub(dataset="feis", analysis="secondary", contrast="fixation_vs_rest", chset=cs))
        for cs in ("speech8", "np4"):
            paired(f"ds_intent_minus_content4_bps_{cs}", per_sub(dataset="ds003626", analysis="secondary_d", contrast="imagined_vs_restpseudo", chset=cs),
                   per_sub(dataset="ds003626", analysis="content4", chset=cs), 3.0, 3.0)
            b = lambda c: per_sub(dataset="ds003626", analysis="secondary_b", contrast=c, chset=cs)  # noqa: E731
            try:
                same = (b("i_inner1_vs_inner2") + b("ii_visual1_vs_visual2")) / 2
                paired(f"ds_runctrl_iii_minus_mean_i_ii_{cs}", b("iii_inner2_vs_visual1"), same.dropna())
            except Exception as e:  # noqa: BLE001
                tests[f"ds_runctrl_{cs}|{met}"] = {"error": repr(e)}
        for cs in ("speech8", "np4", "all"):
            paired(f"karaone_intent_minus_content4_bps_{cs}", per_sub(dataset="karaone", analysis="secondary_karaone", chset=cs),
                   per_sub(dataset="karaone", analysis="content4_words", chset=cs), 4.0, 4.0)
    # switch channel: pool counts over subjects
    srows = []
    for k, g in S.groupby(["dataset", "contrast", "chset", "rule", "T_int"]):
        npos, nneg = g["n_pos"].sum(), g["n_neg"].sum()
        hit = float((g["hit_rate"] * g["n_pos"]).sum() / npos)
        fa = float((g["false_alarm_rate"] * g["n_neg"]).sum() / nneg)
        cap, r1 = L.binary_capacity(hit, fa)
        dec = float(g["decision_s"].iloc[0])
        persub = [L.binary_capacity(h, f)[0] for h, f in zip(g["hit_rate"], g["false_alarm_rate"])]
        r = dict(zip(["dataset", "contrast", "chset", "rule", "T_int"], k)) | {
            "n_sub": len(g), "n_pos": int(npos), "n_neg": int(nneg), "hit_rate": hit, "false_alarm_rate": fa,
            "latency_s": float(np.nanmedian(g["latency_s"])), "decision_s": dec, "bits_per_decision": cap, "bits_per_s": cap / dec,
            "bits_per_decision_subj_mean": float(np.mean(persub)), "primary": bool(abs(k[4] - g["primary_T"].iloc[0]) < 1e-9)}
        for c in g.columns:
            if c.startswith("p_fire_"):
                nk = "n_" + c[len("p_fire_"):]
                r[c] = float((g[c] * g[nk]).sum() / g[nk].sum()) if nk in g and g[nk].sum() else np.nan
        if "idle_fa_per_min" in g and g["idle_fa_per_min"].notna().any():
            gg = g.dropna(subset=["idle_fa_per_min"])
            r["idle_fa_per_min"] = float((gg["idle_fa_per_min"] * gg["idle_minutes"]).sum() / gg["idle_minutes"].sum())
        srows.append(r)
    SW = pd.DataFrame(srows)
    G.to_csv(sd / "group.csv", index=False)
    SW.to_csv(sd / "switch_full.csv", index=False)
    sc = SW[SW["primary"] & (SW["rule"] == "first_crossing")].copy()
    sc["channels"] = sc["chset"]
    sc[["dataset", "contrast", "channels", "hit_rate", "false_alarm_rate", "latency_s", "decision_s", "bits_per_decision", "bits_per_s"]].to_csv(
        sd / "switch_channels.csv", index=False)
    (sd / "tests.json").write_text(json.dumps({"primary": prim, "paired": tests, "ds_adjacent": extra,
                                               "n_secondary_tests": int(sec.sum())}, indent=1, default=float))
    vol.commit()
    return {"n_records": len(R), "n_switch": len(S), "primary": prim}


@app.local_entrypoint()
def main(only: str = "all", summary_only: bool = False, smoke: bool = False, feis_subjects: str = ""):
    import time

    if smoke:
        t = time.time()
        hs = [feis_job.spawn("02", 4), ds_job.spawn("sub-02"), karaone_job.spawn("MM08")]
        for h in hs:
            print(h.get(), round(time.time() - t), "s", flush=True)
        return
    if not summary_only:
        calls = []
        if only in ("all", "feis", "feis_karaone"):
            calls.append(feis_job.map(feis_subjects.split(",") if feis_subjects else [f"{i:02d}" for i in range(1, 22)], return_exceptions=True))
        if only in ("all", "ds"):
            calls.append(ds_job.map([f"sub-{i:02d}" for i in range(1, 11)], return_exceptions=True))
        if only in ("all", "karaone", "feis_karaone"):
            calls.append(karaone_job.map(["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18", "MM19",
                                          "MM20", "MM21", "P02"], return_exceptions=True))
        if only == "ugr":
            calls.append(ugr_job.map([f"sub-{i:02d}" for i in range(1, 16)], return_exceptions=True))
        for it in calls:
            for r in it:
                print("DONE" if isinstance(r, dict) else "ERR", r, flush=True)
    print(json.dumps(summarize.remote(), indent=1, default=float))
