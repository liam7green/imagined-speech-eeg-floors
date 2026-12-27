"""X2 aggregation: rows/*.parquet -> subject-level cell table, families, Holm/BH, verdicts, ledger.

Writes /vol/results/x2_confounds/summary/{cells,ledger,paired,perm,measures}.csv
"""

from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

OUT = "/vol/results/x2_confounds"
KEY = ["dataset", "analysis", "condition", "montage", "window", "decoder", "split", "variant", "train", "test"]
EPS = 0.02  # bits/trial "clean"/"pass" bound


def _load(sub):
    fs = sorted(glob.glob(f"{OUT}/{sub}/*.parquet"))
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()


def _sl(v):
    from sdx import stats

    return stats.subject_level(v)


def role_family(r) -> tuple[str, str] | None:
    """Pre-registered family + role for a cell (None = exploratory/context)."""
    a, c, m, w, s, v, tr, te, dec = (r[k] for k in ("analysis", "condition", "montage", "window", "split", "variant", "train", "test", "decoder"))
    if v == "exploratory":
        return None
    ds = r["dataset"]
    if ds == "ds003626":
        if a == "timeresolved":
            return ("A", "null" if w == "-0.50:+0.00" else "signal")
        if a == "cue_confound" and c == "imagined" and dec == "riemann_ts_lr" and m in ("post5", "pilot5", "speech8"):
            return ("L-ds", "null" if w == "baseline" else ("probe" if m == "post5" else "signal"))
        if a == "exg" and c == "imagined" and m == "exg" and dec == "erp_slda":
            return ("L-ds", "null" if w == "baseline" else "probe")
        if a == "hf_decode" and c == "imagined":
            return ("L-ds", "probe")
        if a == "headline_variant" and v in ("bad_included", "emg_removed"):
            return ("L-ds", "signal")
        if a == "xcond" and m in ("speech8", "post5") and tr != te:
            return ("L-ds", "signal")
        if a == "condition" and s == "leave_one_run_out":
            return ("L-ds", "probe" if c.startswith(("C3", "C4")) else "signal")
        if a == "timing_words" and s == "cross_session":
            return ("L-ds", "null")
        if a == "condition_timing" and s == "leave_one_run_out":
            return ("L-ds", "null")
        return None
    if ds == "feis":
        if a == "feis_timeresolved":
            return ("B", "null" if c in ("fixation", "rest") else "signal")
        if a == "feis_stage":
            return ("L-feis", "null" if c in ("fixation", "rest") else "signal")
        if a == "feis_transfer":
            return ("L-feis", "signal")
        if a == "feis_hf_decode":
            return ("L-feis", "null" if c in ("fixation", "rest") else "probe")
        if a == "feis_timing" and s == "contiguous_kfold5":
            return ("L-feis", "null")
        return None
    if ds == "karaone":
        if "LEAKY" in s:
            return None  # reported in the leakage table
        if w not in ("stim", "imag"):
            return None
        if a in ("kara_photodiode", "kara_eog"):
            return ("L-kara", "probe")
        if a == "kara_timing":
            return ("L-kara", "null")
        if a == "kara_eeg":
            return ("L-kara", "signal")
    if ds == "ugr_mindvoice":
        if "LEAKY" in s:
            return None
        if a == "ugr_modality":
            if m == "timing" or w == "baseline":
                return ("L-ugr", "null")
            return ("L-ugr", "probe") if w == "imagery" else None
        if a == "ugr_vowel" and tr != te and tr != "both":
            return ("L-ugr", "signal")
    return None


def verdict(role, mean, p_adj, up):
    sig = np.isfinite(p_adj) and p_adj < 0.05 and mean > 0
    if role == "probe":
        return "confound present" if sig else ("clean" if up < EPS else "inconclusive")
    if role == "null":
        return "FAIL" if sig else ("pass" if up < EPS else "inconclusive")
    if role == "signal":
        return "information present" if sig else f"no evidence (<= {up:.3f} b)"
    if role == "leak":
        return "inflation present" if sig else "no inflation shown"
    return ""


# paired contrasts: (name, dataset, base-cell filter, leaky/positive-cell filter)
def _pairs():
    P = []
    for dsn, an, mo, win, var, proper in (("ds003626", "leakage", "speech8", "late", "trial_level", "cross_session"),
                                          ("ds003626", "leakage", "eeg128", "late", "trial_level", "contiguous_kfold5"),
                                          ("feis", "feis_leakage", "emotiv14", "6:11", "trial_level", "contiguous_kfold5")):
        P.append((f"{dsn} trial-level random − {proper} ({mo})", dict(dataset=dsn, analysis=an, montage=mo, window=win, variant=var, split="LEAKY_random_kfold5"),
                  dict(dataset=dsn, analysis=an, montage=mo, window=win, variant=var, split=proper)))
    P.append(("ds003626 contiguous − cross_session (speech8)", dict(dataset="ds003626", analysis="leakage", montage="speech8", variant="trial_level", split="contiguous_kfold5"),
              dict(dataset="ds003626", analysis="leakage", montage="speech8", variant="trial_level", split="cross_session")))
    for dsn, an, proper in (("ds003626", "leakage", "contiguous_kfold5"), ("feis", "feis_leakage", "contiguous_kfold5")):
        for var in ("crops_per_crop", "crops_per_trial"):
            P.append((f"{dsn} crops of one trial in train+test − trial-grouped random ({var})", dict(dataset=dsn, analysis=an, variant=var, split="LEAKY_crop_random_kfold5"),
                      dict(dataset=dsn, analysis=an, variant=var, split="LEAKY_random_kfold5")))
            P.append((f"{dsn} crop-random − {proper} ({var})", dict(dataset=dsn, analysis=an, variant=var, split="LEAKY_crop_random_kfold5"),
                      dict(dataset=dsn, analysis=an, variant=var, split=proper)))
    P.append(("feis stage-epochs of one trial pooled, random − contiguous", dict(dataset="feis", analysis="feis_leakage", variant="stage_pooled", split="LEAKY_stage_random_kfold5"),
              dict(dataset="feis", analysis="feis_leakage", variant="stage_pooled", split="contiguous_kfold5")))
    for c in ("imagined_phonemic7", "imagined_words4"):
        P.append((f"karaone {c} random − contiguous (eeg)", dict(dataset="karaone", analysis="kara_leakage", condition=c, window="imag", split="LEAKY_random_kfold5"),
                  dict(dataset="karaone", analysis="kara_eeg", condition=c, window="imag", montage="eeg_avgref", split="contiguous_kfold5")))
    P.append(("ds003626 C2 adjacent imag-vs-vis − mean(C3,C4) time control (speech8)", "C2C34", "speech8"))
    P.append(("ds003626 C2 adjacent imag-vs-vis − mean(C3,C4) time control (post5)", "C2C34", "post5"))
    for w in ("cue", "early", "late", "relax"):
        P.append((f"ds003626 post5 − pilot5 imagined ({w})", dict(dataset="ds003626", analysis="cue_confound", condition="imagined", montage="post5", window=w, decoder="riemann_ts_lr"),
                  dict(dataset="ds003626", analysis="cue_confound", condition="imagined", montage="pilot5", window=w, decoder="riemann_ts_lr")))
    P.append(("karaone imag block(phon vs word) − time(half1 vs half2) (eeg, random CV)", dict(dataset="karaone", analysis="kara_block", condition="imagined_block_phon_vs_word", montage="eeg_avgref"),
              dict(dataset="karaone", analysis="kara_block", condition="imagined_time_phon_half1_vs_half2", montage="eeg_avgref")))
    return P


def _sel(rows, f):
    m = np.ones(len(rows), bool)
    for k, v in f.items():
        m &= rows[k].astype(str).to_numpy() == v
    return rows[m].groupby("subject")["info_bits"].mean()


def aggregate() -> dict:
    from sdx import stats

    os.makedirs(f"{OUT}/summary", exist_ok=True)
    rows = _load("rows")
    if rows.empty:
        return {"error": "no rows"}
    rows = rows[rows["error"].astype(str).isin(["", "nan"])].copy()
    rows["info_bits"] = rows["info_bits"].astype(float)
    # Pitfall (X6): with contiguous/blocked splits the training-fold prior can be miscalibrated for the test block,
    # so a near-flat predictor earns positive info_bits vs that prior. Conservative metric: beat BOTH the
    # training prior and a uniform 1/K reference. info_bits below = this conservative value.
    rows["info_prior"] = rows["info_bits"]
    rows["info_unif"] = np.log2(rows["n_classes"].astype(float)) - rows["ce_bits"].astype(float)
    rows["prior_vs_unif"] = np.log2(rows["n_classes"].astype(float)) - rows["prior_ce_bits"].astype(float)  # >0: uniform beats the training prior
    rows["info_bits"] = np.minimum(rows["info_prior"], rows["info_unif"])
    rows["bal_acc"] = rows["bal_acc"].astype(float)
    for k in KEY:
        rows[k] = rows[k].astype(str).replace("nan", "")
    cells = []
    for key, g in rows.groupby(KEY, sort=False):
        g = g.groupby("subject")[["info_bits", "info_prior", "info_unif", "prior_vs_unif", "bal_acc", "n_classes"]].mean()
        s = _sl(g["info_bits"].to_numpy())
        r = dict(zip(KEY, key))
        r.update(n_subj=s["n"], info_bits=s["mean"], ci_low=s["ci_low"], ci_high=s["ci_high"], p=s["p_signflip"], upper95=s["upper95"],
                 info_prior=float(g["info_prior"].mean()), info_unif=float(g["info_unif"].mean()), prior_vs_unif=float(g["prior_vs_unif"].mean()),
                 bal_acc=float(g["bal_acc"].mean()), chance=float(1.0 / g["n_classes"].astype(float).mean()))
        rf = role_family(r)
        r["family"], r["role"] = rf if rf else ("explor", "")
        cells.append(r)
    C = pd.DataFrame(cells)
    # paired contrasts
    pr = []
    for item in _pairs():
        if item[1] == "C2C34":
            mo = item[2]
            base = dict(dataset="ds003626", analysis="condition", montage=mo, split="leave_one_run_out")
            a = _sel(rows, {**base, "condition": "C2_adjacent_imag_vs_vis"})
            b3 = _sel(rows, {**base, "condition": "C3_imag_run1_vs_run2"})
            b4 = _sel(rows, {**base, "condition": "C4_vis_run1_vs_run2"})
            b = pd.concat([b3, b4], axis=1).mean(axis=1)
        else:
            a, b = _sel(rows, item[1]), _sel(rows, item[2])
        d = (a - b).dropna()
        if len(d) == 0:
            continue
        s = _sl(d.to_numpy())
        pr.append(dict(contrast=item[0], n_subj=s["n"], diff_bits=s["mean"], ci_low=s["ci_low"], ci_high=s["ci_high"], p=s["p_signflip"],
                       upper95=s["upper95"], leaky_bits=float(a.reindex(d.index).mean()), proper_bits=float(b.reindex(d.index).mean())))
    PR = pd.DataFrame(pr)
    if len(PR):
        PR["family"] = "Leak"
        PR["p_holm"] = stats.holm(PR["p"].to_numpy())
        PR["verdict"] = [verdict("leak", m_, p_, u_) for m_, p_, u_ in zip(PR["diff_bits"], PR["p_holm"], PR["upper95"])]
    # permutation claims
    perm = _load("perm")
    PK = []
    if not perm.empty:
        for k, g in perm.groupby("claim"):
            nulls = [np.array([float(x) for x in str(s).split(",")]) for s in g["null"]]
            L = min(len(n) for n in nulls)
            gnull = np.mean([n[:L] for n in nulls], axis=0)
            obs = float(g["observed"].mean())
            s = _sl(g["observed"].to_numpy(float))
            PK.append(dict(claim=k, n_subj=len(g), n_perm=L, info_bits=obs, ci_low=s["ci_low"], ci_high=s["ci_high"], upper95=s["upper95"],
                           p_signflip=s["p_signflip"], p_perm=float((1 + np.sum(gnull >= obs - 1e-12)) / (1 + L)),
                           bal_acc=float(g["bal_acc"].astype(float).mean()), n_subj_p05=int((g["p"].astype(float) < 0.05).sum())))
    PK = pd.DataFrame(PK)
    if len(PK):
        PK["p_holm"] = stats.holm(PK["p_perm"].to_numpy())
    # Holm within families, BH across all pre-registered tests
    C["p_holm"] = np.nan
    for fam, idx in C.groupby("family").groups.items():
        if fam != "explor":
            C.loc[idx, "p_holm"] = stats.holm(C.loc[idx, "p"].to_numpy())
    pre = C["family"] != "explor"
    allp = np.concatenate([C.loc[pre, "p"].to_numpy(), PR["p"].to_numpy() if len(PR) else [], PK["p_perm"].to_numpy() if len(PK) else []])
    q = stats.bh_fdr(allp) if len(allp) else np.array([])
    C["q_bh"] = np.nan
    C.loc[pre, "q_bh"] = q[: pre.sum()]
    if len(PR):
        PR["q_bh"] = q[pre.sum(): pre.sum() + len(PR)]
    if len(PK):
        PK["q_bh"] = q[pre.sum() + len(PR):]
    C["verdict"] = [verdict(r, m_, p_, u_) if f != "explor" else "" for r, m_, p_, u_, f in zip(C["role"], C["info_bits"], C["p_holm"], C["upper95"], C["family"])]
    meas = _load("measures")
    C.to_csv(f"{OUT}/summary/cells.csv", index=False)
    PR.to_csv(f"{OUT}/summary/paired.csv", index=False)
    PK.to_csv(f"{OUT}/summary/perm.csv", index=False)
    if not meas.empty:
        meas.to_csv(f"{OUT}/summary/measures.csv", index=False)
    rows.to_csv(f"{OUT}/summary/rows_all.csv.gz", index=False)
    n_tests = int(pre.sum()) + len(PR) + len(PK)
    return {"cells": len(C), "pre_registered_tests": n_tests, "paired": len(PR), "perm": len(PK),
            "families": C["family"].value_counts().to_dict(), "subjects": rows.groupby("dataset")["subject"].nunique().to_dict()}
