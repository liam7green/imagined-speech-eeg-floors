"""Aggregate R2-D3 pilot results locally (numpy/pandas only). Writes results/*.csv.
    .venv/bin/python experiments/r2_d3_eeg_potential/agg.py
"""

from __future__ import annotations

import glob
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "results" / "raw"
T95 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812, 11: 1.796,
       12: 1.782, 13: 1.771, 14: 1.761, 15: 1.753, 16: 1.746, 17: 1.740, 18: 1.734, 19: 1.729, 20: 1.725}


def subject_level(values, n_boot=10000, seed=0):
    """Replicates sdx.stats.subject_level (exact sign flip n<=16, else 10k random; upper95 = max(t, boot))."""
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n == 0:
        return {"n": 0}
    mean = float(v.mean())
    sd = float(v.std(ddof=1)) if n > 1 else float("nan")
    sem = sd / math.sqrt(n) if n > 1 else float("nan")
    rng = np.random.default_rng(seed)
    boots = v[rng.integers(0, n, size=(n_boot, n))].mean(1)
    if n <= 16:
        signs = 1 - 2 * ((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
        p = float(np.mean((signs * v).mean(1) >= mean - 1e-12))
    else:
        signs = rng.choice([-1.0, 1.0], size=(n_boot, n))
        p = float((1 + np.sum((signs * v).mean(1) >= mean - 1e-12)) / (1 + n_boot))
    up_t = mean + T95.get(n - 1, 1.645) * sem
    return {"n": n, "mean": mean, "ci_low": float(np.quantile(boots, 0.025)), "ci_high": float(np.quantile(boots, 0.975)),
            "p_signflip": p, "upper95": float(max(up_t, np.quantile(boots, 0.95))), "n_pos": int((v > 0).sum())}


def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    adj = np.minimum(1.0, np.maximum.accumulate((m - np.arange(m)) * p[o]))
    out = np.empty(m)
    out[o] = adj
    return out


def load(kind):
    fs = sorted(glob.glob(str(RAW / kind / "*.csv")))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()


def p34():
    d = load("p3")
    if d.empty:
        return
    errs = d[d["error"].fillna("").astype(str).str.len() > 0]
    print("P3/P4 rows", len(d), "errors", len(errs))
    keys = ["dataset", "analysis", "feat", "window", "train", "test"]
    for k in keys:
        if k not in d:
            d[k] = ""
    d[keys] = d[keys].fillna("")
    rows = []
    d = d[d["error"].fillna("").astype(str).str.len() == 0]
    for g, x in d[d["analysis"].isin(["p3_imagined", "p3_null", "p4_transfer", "p4_source"])].groupby(keys):
        s = subject_level(x["info"])
        rows.append(dict(zip(keys, g)) | s | {"info_prior_mean": x["info_prior"].mean(), "info_unif_mean": x["info_unif"].mean(),
                                               "bal_acc_mean": x["bal_acc"].mean(), "bal_acc_p": subject_level(x["bal_acc"] - 1 / {"ds003626": 4, "feis": 16, "karaone": 7, "ugr_mindvoice": 5}[g[0]]).get("p_signflip", np.nan)})
    S = pd.DataFrame(rows)
    # family P3: 4 datasets x {lfphase, pac, combo} on p3_imagined
    fam = S["analysis"].eq("p3_imagined") & S["feat"].isin(["lfphase", "pac", "combo"])
    S.loc[fam, "p_holm_P3"] = holm(S.loc[fam, "p_signflip"])
    fam4 = S["analysis"].eq("p4_transfer") & S["feat"].eq("erp_lfphase")
    S.loc[fam4, "p_holm_P4"] = holm(S.loc[fam4, "p_signflip"])
    S.to_csv(HERE / "results" / "p34_summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 200):
        print(S[keys + ["n", "mean", "ci_low", "ci_high", "upper95", "p_signflip", "p_holm_P3", "p_holm_P4", "bal_acc_mean", "bal_acc_p", "info_prior_mean"]].round(4).to_string())


def p2():
    d = load("p2")
    if d.empty:
        return
    d2 = pd.concat([d, load("p3")[lambda x: x["analysis"].eq("real_curve_ugr_vowels")] if not load("p3").empty else None])
    print("P2 rows", len(d), "errors", int((d["error"].fillna("").astype(str).str.len() > 0).sum()))
    info = d[d["analysis"].isin(["noise_sd", "rank"])].groupby(["analysis", "montage"])["value"].agg(["mean", "min", "max"])
    print(info)
    pl = d[d["analysis"].str.startswith("planted")].copy()
    base = pl[pl["amp"] == 0].set_index(["subject", "analysis", "montage", "n_train"])["info_unif"]
    pl["delta"] = pl["info_unif"].to_numpy() - base.reindex(pd.MultiIndex.from_frame(pl[["subject", "analysis", "montage", "n_train"]])).to_numpy()
    rows = []
    for g, x in pl.groupby(["analysis", "montage", "amp", "jitter", "n_train"]):
        s = subject_level(x["info_unif"])
        rows.append(dict(zip(["analysis", "montage", "amp", "jitter", "n_train"], g)) | {"info_mean": s["mean"], "info_ci_low": s["ci_low"],
                    "info_ci_high": s["ci_high"], "delta_mean": x["delta"].mean(), "bal_acc_mean": x["bal_acc"].mean(), "n": s["n"]})
    P = pd.DataFrame(rows)
    P.to_csv(HERE / "results" / "p2_planted_summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 400):
        print(P.round(4).to_string())
    rc = d2[d2["analysis"].astype(str).str.startswith("real_curve")]
    rows = []
    for g, x in rc.groupby(["analysis", "montage", "decoder", "n_train"] if "real_curve_ugr_vowels" not in set(rc["analysis"]) else ["analysis", "montage", "decoder"]):
        pass
    R = []
    for g, x in rc.assign(n_train=rc["n_train"].astype(float)).groupby(["analysis", "montage", "decoder"]):
        # n_train 'all' differs by subject: label the largest per subject as 'all'
        x = x.copy()
        mx = x.groupby("subject")["n_train"].transform("max")
        x["n_label"] = np.where(x["n_train"] == mx, "all", x["n_train"].astype(int).astype(str))
        for nl, y in x.groupby("n_label"):
            s = subject_level(y["info_unif"])
            R.append(dict(zip(["analysis", "montage", "decoder"], g)) | {"n_label": nl, "n_train_mean": y["n_train"].mean()} | s | {"bal_acc_mean": y["bal_acc"].mean()})
    R = pd.DataFrame(R)
    R.to_csv(HERE / "results" / "p2_real_curves.csv", index=False)
    with pd.option_context("display.width", 250):
        print(R.round(4).to_string())


def p1():
    fs = sorted(glob.glob(str(RAW / "p1" / "*.json")))
    if not fs:
        return
    rows = []
    for f in fs:
        r = json.load(open(f))
        fw = r.get("fw", {})
        row = {"subject": r["subject"], "n_bad": r["n_bad"]}
        for k in ("bw_all", "bw_sp8_avg", "bw_sp8_ear"):
            if k in r:
                row[f"{k}_r"] = r[k]["r_mean"]
                row[f"{k}_mm"] = r[k]["mm_acc"]
                row[f"{k}_bits_s"] = r[k]["mm_bits_per_s"]
        for k in ("phon", "lex", "surp", "semdis"):
            if f"d_{k}" in fw:
                row[f"d_{k}"] = fw[f"d_{k}"]
                row[f"d_{k}_null_mean"] = float(np.mean(fw[f"d_{k}_null"]))
                row[f"d_{k}_stat"] = fw[f"d_{k}"] - float(np.mean(fw[f"d_{k}_null"]))
                row[f"d_{k}_perm_p"] = (1 + sum(v >= fw[f"d_{k}"] for v in fw[f"d_{k}_null"])) / (1 + len(fw[f"d_{k}_null"]))
        for k in ("r_ac", "r_ac_phon", "r_ac_wordon", "r_lex"):
            if k in fw:
                row[k] = fw[k]
        rows.append(row)
    D = pd.DataFrame(rows)
    D.to_csv(HERE / "results" / "p1_subjects.csv", index=False)
    out = []
    tests = [("P1a_all_mm", D.get("bw_all_mm"), 0.5), ("P1a_sp8_ear_mm", D.get("bw_sp8_ear_mm"), 0.5),
             ("P1b_phon", D.get("d_phon_stat"), 0.0), ("P1c_lex", D.get("d_lex_stat"), 0.0)]
    for name, v, ref in tests:
        if v is not None:
            out.append({"test": name, **subject_level(v - ref)})
    for name in ("bw_all_r", "bw_sp8_avg_mm", "bw_sp8_avg_r", "bw_sp8_ear_r", "bw_all_bits_s", "bw_sp8_ear_bits_s", "d_surp_stat", "d_semdis_stat", "d_phon", "d_lex", "r_ac"):
        if name in D:
            ref = 0.5 if name.endswith("_mm") else 0.0
            out.append({"test": name + " (secondary)", **subject_level(D[name] - ref)})
    O = pd.DataFrame(out)
    prim = O["test"].str.startswith("P1")
    O.loc[prim, "p_holm"] = holm(O.loc[prim, "p_signflip"])
    O.to_csv(HERE / "results" / "p1_summary.csv", index=False)
    with pd.option_context("display.width", 250):
        print(D.round(4).to_string())
        print(O.round(5).to_string())


if __name__ == "__main__":
    p34()
    p2()
    p1()


def p2_trials_needed(target=0.05):
    """Trials needed to reach `target` bits/trial (delta vs amplitude 0), interpolated in log n within 50-400,
    else extrapolated with the n* ~ a^-2 rule from the nearest larger amplitude that reached it (stated as such)."""
    P = pd.read_csv(HERE / "results" / "p2_planted_summary.csv")
    out = []
    for (an, mo, jit), x in P[P["amp"] > 0].groupby(["analysis", "montage", "jitter"]):
        reached = {}
        for a, y in x.groupby("amp"):
            y = y.sort_values("n_train")
            n, d = y["n_train"].to_numpy(float), y["delta_mean"].to_numpy(float)
            k = np.flatnonzero(d >= target)
            if len(k) == 0:
                reached[a] = None
                continue
            i = k[0]
            if i == 0:
                nstar = n[0]
            else:
                f = (target - d[i - 1]) / (d[i] - d[i - 1])
                nstar = float(np.exp(np.log(n[i - 1]) + f * (np.log(n[i]) - np.log(n[i - 1]))))
            reached[a] = nstar
        for a in sorted(reached):
            src = "interpolated"
            ns = reached[a]
            if ns is None:
                bigger = [b for b in sorted(reached) if b > a and reached[b] is not None]
                if bigger:
                    b = bigger[0]
                    ns = reached[b] * (b / a) ** 2
                    src = f"extrapolated from {b} uV (n*~a^-2)"
                else:
                    src = "not reached at any amplitude <= 8 uV, n <= 400"
            out.append({"analysis": an, "montage": mo, "jitter_s": jit, "amp_uV": a, "trials_for_0.05_bits": ns, "how": src})
    O = pd.DataFrame(out)
    O.to_csv(HERE / "results" / "p2_trials_needed.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(O.round(0).to_string())


if __name__ == "__main__":
    p2_trials_needed()
