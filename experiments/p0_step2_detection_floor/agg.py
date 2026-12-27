"""Local aggregation for Phase 0 Step 2 (numpy / pandas / matplotlib only).

    .venv/bin/python experiments/p0_step2_detection_floor/agg.py
Inputs: results/raw/rows/*.csv, results/raw/c3/*.csv (fetched with app.py::fetch).
Outputs: results/*.csv, figures/*.png.
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = f"{HERE}/results/raw"
RES = f"{HERE}/results"
FIG = f"{HERE}/figures"
os.makedirs(FIG, exist_ok=True)
LEARNED = ["stlda", "erp_flat_lr", "riemann_ts_lr"]
ORACLES = ["oracle", "oracle_smear", "oracle_testtpl"]
T95 = {2: 6.314, 3: 2.920, 4: 2.353, 5: 2.132, 6: 2.015, 7: 1.943, 8: 1.895, 9: 1.860, 10: 1.833, 11: 1.812, 12: 1.796,
       13: 1.782, 14: 1.771, 15: 1.761}
MK_LABEL = {"ds8": "EEG-8 EEG-8 (ds003626 noise)", "ugr8": "EEG-8 EEG-8 (UGR noise)", "ds64": "EEG-64 (ds003626)",
            "ugr64": "EEG-64 (UGR, 62 ch)", "ds128": "EEG-128 (ds003626)", "mdl128": "EEG-128 (D5 model noise)",
            "opm128": "OPM-128 (D5 model noise, model-only)"}
COL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2 = "#191919", "#666666"


def subject_level(v, n_boot=4000, seed=0):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n == 0:
        return dict(n_subj=0, mean=np.nan, ci_low=np.nan, ci_high=np.nan, upper95=np.nan)
    m = float(v.mean())
    if n == 1:
        return dict(n_subj=1, mean=m, ci_low=np.nan, ci_high=np.nan, upper95=np.nan)
    rng = np.random.default_rng(seed)
    bs = v[rng.integers(0, n, (n_boot, n))].mean(1)
    se = v.std(ddof=1) / np.sqrt(n)
    up = max(m + T95.get(n, 1.7) * se, float(np.percentile(bs, 95)))
    return dict(n_subj=n, mean=m, ci_low=float(np.percentile(bs, 2.5)), ci_high=float(np.percentile(bs, 97.5)), upper95=up)


DRIFT_MAX = 2.0   # D9: drop a virtual participant from a montage if its own test-pool median noise rms > 2x its train pool
EXCLUDED: list = []
SPLIT = "chrono"


def load(apply_exclusion=True, split=None):
    split = split or SPLIT
    fs = [f for f in glob.glob(f"{RAW}/rows/*.csv*") if "_quick" not in f]
    fs = [f for f in fs if ("_il" in os.path.basename(f)) == (split == "interleaved")]
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    if "band" not in d:
        d["band"] = np.nan
    d["band"] = d["band"].fillna("lf")
    if "design" not in d:
        d["design"] = "exemplar"
    d.loc[d["band"] == "hg", "design"] = "exemplar"
    d["noise_src"] = d["noise_src"].fillna("within")
    dr = d[d["drift_ratio"].notna()].groupby(["mk", "sub"])["drift_ratio"].median()
    nr = d[d["noise_rms"].notna()].groupby(["mk", "sub"])["noise_rms"].median()
    bad = []
    for (m, sb), v in dr.items():
        if v > DRIFT_MAX:
            bad.append(dict(mk=m, sub=sb, drift_ratio=float(v), test_noise_rms=float(nr.get((m, sb), np.nan))))
    EXCLUDED.clear()
    EXCLUDED.extend(bad)
    if apply_exclusion and bad:
        key = set((b["mk"], b["sub"]) for b in bad)
        d = d[[(m, sb) not in key for m, sb in zip(d["mk"], d["sub"])]]
    return d


KEYS = ["mk", "band", "design", "grouping", "K", "amp", "jitter", "n", "decoder"]


def group(d):
    g = d[d["info"].notna() & d["amp"].notna()]
    rows = []
    for k, x in g.groupby(KEYS, dropna=False):
        s = subject_level(x["info"].to_numpy())
        rows.append(dict(zip(KEYS, k), **s, sd_lp=float(x["sd_lp"].mean()) if "sd_lp" in x else np.nan,
                         bal_acc=float(x["bal_acc"].mean()) if "bal_acc" in x else np.nan,
                         noise_src=",".join(sorted(set(x["noise_src"].dropna().astype(str)))),
                         within=bool(x["noise_src"].isin(["within", "model"]).all())))
    return pd.DataFrame(rows)


OT: dict = {}


def oracle_table(d):
    """D10: the oracle's score function does not depend on n (known templates, noise whitener from within-subject
    train noise); n only changes the calibration rows. Rows beyond the within-subject pool come from other subjects'
    noise and mis-calibrate it, so each participant's oracle value is taken at its largest within-subject n."""
    o = d[d["decoder"].isin(ORACLES) & d["info"].notna() & d["noise_src"].isin(["within", "model"])]
    o = o.loc[o.groupby(["mk", "band", "design", "grouping", "K", "amp", "jitter", "decoder", "sub"])["n"].idxmax()]
    rows = []
    OT.clear()
    for k, x in o.groupby(["mk", "band", "design", "grouping", "K", "amp", "jitter", "decoder"]):
        r = dict(zip(["mk", "band", "design", "grouping", "K", "amp", "jitter", "decoder"], k),
                 **subject_level(x["info"].to_numpy()), sd_lp=float(x["sd_lp"].mean()), n_cal_min=float(x["n"].min()))
        rows.append(r)
        OT[k] = r
    return pd.DataFrame(rows)


def series(G, within_only=False, **kw):
    m = np.ones(len(G), bool) if not within_only else np.array(G["within"], dtype=bool)
    for k, v in kw.items():
        m &= (G[k] == v).to_numpy()
    return G[m].sort_values("n")


def oracle_level(G, mk, design, grouping, K, amp, jitter, band="lf", dec="oracle"):
    """Within-subject-calibrated oracle (D10; see oracle_table)."""
    r = OT.get((mk, band, design, grouping, K, amp, jitter, dec))
    if r is None:
        return np.nan, np.nan
    return float(r["mean"]), float(r["sd_lp"])


def n_cross(ns, ms, thr=0.05):
    """First n (log-interpolated) where the group mean reaches thr; nan if never. If already reached at the first
    grid point the value is censored (true n0.05 <= ns[0])."""
    for i, (n, m) in enumerate(zip(ns, ms)):
        if m >= thr:
            if i == 0:
                return float(n)
            n0, m0 = ns[i - 1], ms[i - 1]
            f = (thr - m0) / (m - m0) if m != m0 else 0
            return float(np.exp(np.log(n0) + f * (np.log(n) - np.log(n0))))
    return np.nan


def asym(G, mk, design, grouping, K, a, jitter):
    """Infinite-n info of a linear decoder: the linear (expected-template) oracle, capped by the marginalized oracle."""
    O, _ = oracle_level(G, mk, design, grouping, K, a, jitter)
    Os, _ = oracle_level(G, mk, design, grouping, K, a, jitter, dec="oracle_smear")
    return float(np.nanmin([O, Os])) if np.isfinite(Os) else O


def fit_c(G, mk, design, grouping, K, jitter, dec, within_only=True):
    """info(a,n) = A(a) * n a^2 / (n a^2 + c), A = linear-oracle asymptote: one c per (mk, design, grouping, K, sigma,
    decoder), fitted to within-subject points of every amplitude (n_half = c / a^2 embodies the D3 a^-2 rule)."""
    cells = []
    for a in sorted(G.amp.unique()):
        if a <= 0:
            continue
        O = asym(G, mk, design, grouping, K, a, jitter)
        if not np.isfinite(O) or O < 0.02:
            continue
        s = series(G, within_only=within_only, mk=mk, band="lf", design=design, grouping=grouping, K=K, amp=a, jitter=jitter, decoder=dec)
        for n, m in zip(s.n, s["mean"]):
            cells.append((a, n, m, O))
    if len(cells) < 3:
        return np.nan, len(cells)
    A = np.array(cells)
    best, bc = np.inf, np.nan
    for lc in np.linspace(-2, 9, 400):
        c = 10 ** lc
        pred = A[:, 3] * A[:, 1] * A[:, 0] ** 2 / (A[:, 1] * A[:, 0] ** 2 + c)
        e = ((pred - A[:, 2]) ** 2).sum()
        if e < best:
            best, bc = e, c
    return bc, len(cells)


def _crossings(G, mk, design, grouping, K, jitter, dec, within_only):
    meas = {}
    for a in sorted(G.amp.unique()):
        if a <= 0:
            continue
        s = series(G, within_only=within_only, mk=mk, band="lf", design=design, grouping=grouping, K=K, amp=a, jitter=jitter, decoder=dec)
        if len(s):
            ns, ms = s.n.to_numpy(float), s["mean"].to_numpy()
            nc = n_cross(ns, ms)
            meas[a] = dict(n=nc, censored=bool(np.isfinite(nc) and nc <= ns[0]), nmax=float(ns.max()), last=float(ms[-1]))
    return meas


def _a2(meas, a, prefer_bracketed=True):
    """D3 a^-2 rule from a higher amplitude that reached 0.05. Pre-registered: the largest such amplitude.
    D11: prefer the largest amplitude whose crossing is bracketed (not censored at the first grid point)."""
    reached = [(a2, v) for a2, v in meas.items() if a2 > a and np.isfinite(v["n"])]
    if not reached:
        return np.nan, "no amplitude reached 0.05", np.nan
    br = [(a2, v) for a2, v in reached if not v["censored"]]
    if prefer_bracketed and br:
        a2, v = max(br, key=lambda t: t[0])
        tag = f"a^-2 from s={a2:g}"
    else:
        a2, v = max(reached, key=lambda t: t[0])
        tag = f"a^-2 from s={a2:g}" + (" (censored: upper bound)" if v["censored"] else "")
    a3, v3 = min(reached, key=lambda t: t[0])
    return v["n"] * (a2 / a) ** 2, tag, v3["n"] * (a3 / a) ** 2


def n005_table(G):
    out = []
    lf = G[(G.band == "lf") & (G.amp > 0)]
    for (mk, design, grouping, K, jitter, dec), _ in lf.groupby(["mk", "design", "grouping", "K", "jitter", "decoder"]):
        if dec not in LEARNED:
            continue
        c, ncell = fit_c(G, mk, design, grouping, K, jitter, dec, within_only=True)
        mw = _crossings(G, mk, design, grouping, K, jitter, dec, True)
        mp = _crossings(G, mk, design, grouping, K, jitter, dec, False)
        for a, v in mw.items():
            O, _ = oracle_level(G, mk, design, grouping, K, a, jitter)
            A = asym(G, mk, design, grouping, K, a, jitter)
            row = dict(mk=mk, design=design, grouping=grouping, K=K, jitter=jitter, decoder=dec, amp=a, oracle_info=O,
                       linear_oracle_info=A, info_at_nmax_within=v["last"], n_max_within=v["nmax"], c_model=c, n_cells_model=ncell)
            if np.isfinite(v["n"]):
                row.update(n005=v["n"], how="measured" + (" (censored <= first grid n)" if v["censored"] else ""), n005_nearest=v["n"])
            elif not np.isfinite(O) or O < 0.05:
                row.update(n005=np.inf, how="unreachable: oracle < 0.05", n005_nearest=np.inf)
            else:
                n2, tag, n3 = _a2(mw, a)
                row.update(n005=n2, how=tag, n005_nearest=n3)
            if np.isfinite(c) and np.isfinite(A) and A > 0.05:
                row["n005_model"] = c / a ** 2 * 0.05 / (A - 0.05)
            else:
                row["n005_model"] = np.inf if (np.isfinite(A) and A <= 0.05) else np.nan
            # pre-registered variant: pooled points count as measured, largest amplitude even if censored
            vp = mp.get(a)
            if vp is not None and np.isfinite(vp["n"]):
                row.update(n005_prereg=vp["n"], how_prereg="measured (pooled noise allowed)")
            elif not np.isfinite(O) or O < 0.05:
                row.update(n005_prereg=np.inf, how_prereg="unreachable: oracle < 0.05")
            else:
                n2, tag, _ = _a2(mp, a, prefer_bracketed=False)
                row.update(n005_prereg=n2, how_prereg=tag)
            out.append(row)
    return pd.DataFrame(out)


def ndet(G, mk, design, grouping, K, a, jitter, dec, c=np.nan):
    """Trials/class N for one-sided p<0.01 in a single-subject 5-fold CV study: I(0.8N) sqrt(N K)/sd >= 2.326.
    Learned: measured within-subject curve, model-extrapolated beyond it."""
    O, sdO = oracle_level(G, mk, design, grouping, K, a, jitter)
    if dec == "oracle":
        if not (np.isfinite(O) and O > 0):
            return np.inf
        return float((2.326 * sdO / O) ** 2 / K)
    s = series(G, within_only=True, mk=mk, band="lf", design=design, grouping=grouping, K=K, amp=a, jitter=jitter, decoder=dec)
    if not len(s):
        return np.nan
    A = asym(G, mk, design, grouping, K, a, jitter)
    ns, ms, sd = s.n.to_numpy(float), s["mean"].to_numpy(), float(s["sd_lp"].mean())
    for N in np.unique(np.round(np.logspace(np.log10(20), 6, 600))):
        ntr = 0.8 * N
        if ntr <= ns.max():
            I = np.interp(np.log(ntr), np.log(ns), ms) if ntr >= ns.min() else ms[0] * ntr / ns.min()
        elif np.isfinite(c) and np.isfinite(A):
            I = A * ntr * a * a / (ntr * a * a + c)
        else:
            return np.nan
        if I > 0 and I * np.sqrt(N * K) / sd >= 2.326:
            return float(N)
    return np.inf


def fmt_n(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    if np.isinf(x):
        return "unreachable"
    if x >= 1e6:
        return ">1e6"
    return f"{x:,.0f}"


def pred_info(G, mk, design, grouping, K, a, jit, dec, ntr, c):
    s = series(G, within_only=True, mk=mk, band="lf", design=design, grouping=grouping, K=K, amp=a, jitter=jit, decoder=dec)
    if not len(s):
        return np.nan, np.nan
    ns, ms, sd = s.n.to_numpy(float), s["mean"].to_numpy(), float(s["sd_lp"].mean())
    if ntr <= ns.max():
        return (np.interp(np.log(ntr), np.log(ns), ms) if ntr >= ns.min() else ms[0] * ntr / ns.min()), sd
    A = asym(G, mk, design, grouping, K, a, jit)
    if np.isfinite(c) and np.isfinite(A):
        return A * ntr * a * a / (ntr * a * a + c), sd
    return np.nan, sd


def category(n):
    if n is None or (isinstance(n, float) and np.isnan(n)):
        return "undetermined"
    if np.isinf(n):
        return ">10k (unreachable)"
    return "<=2k: N-of-1 feasible" if n <= 2000 else ("2k-10k: better EEG / more people" if n <= 10000 else ">10k: null predetermined")


def main(split="chrono"):
    global SPLIT, RES
    SPLIT = split
    RES = f"{HERE}/results" if split == "chrono" else f"{HERE}/results/interleaved"
    os.makedirs(RES, exist_ok=True)
    d = load()
    print("rows", len(d), d.mk.value_counts().to_dict())
    print("D9 excluded:", EXCLUDED)
    pd.DataFrame(EXCLUDED).to_csv(f"{RES}/excluded_participants.csv", index=False)
    G = group(d)
    G.to_csv(f"{RES}/group_cells.csv", index=False)
    OTd = oracle_table(d)
    OTd.to_csv(f"{RES}/oracle_within_calibrated.csv", index=False)
    # within-subject n range per montage/K
    wr = G[(G.decoder == "stlda") & (G.band == "lf")].groupby(["mk", "K"]).apply(lambda x: x[x.within].n.max()).rename("n_max_within")
    wr.reset_index().to_csv(f"{RES}/within_range.csv", index=False)
    print(wr.to_string())
    # ---------------- signal size
    sz = d[d.design.notna() & d.get("sig_rms_classdiff", pd.Series(dtype=float)).notna()]
    sz = sz.groupby(["mk", "design", "grouping", "K"])[[c for c in ("sig_rms_classdiff", "sig_peak_classdiff", "sig_rms_exemplar", "noise_rms", "lam", "rel_energy") if c in sz]].mean().reset_index()
    sz.to_csv(f"{RES}/signal_size.csv", index=False)
    # ---------------- controls
    ctl = []
    z = G[(G.amp == 0)]
    for (mk, band, design, dec), x in z.groupby(["mk", "band", "design", "decoder"]):
        if dec.startswith("paired"):
            continue
        big = x[x.n >= 100] if (x.n >= 100).any() else x
        ctl.append(dict(control="C1 amp=0", mk=mk, band=band, design=design, decoder=dec, max_abs_mean=float(x["mean"].abs().max()),
                        max_mean=float(x["mean"].max()), min_mean=float(x["mean"].min()), min_mean_n_ge_100=float(big["mean"].min()),
                        max_upper95=float(x["upper95"].max()), n_cells=len(x),
                        no_positive_bias=bool((x["upper95"] <= 0.02).all() and (x["mean"] <= 0.01).all()),
                        passed=bool((x["mean"].abs() <= 0.01).all() and (x["upper95"] <= 0.02).all())))
    sh = G[G.decoder.str.endswith("_shuffled")]
    for (mk, design, dec), x in sh.groupby(["mk", "design", "decoder"]):
        ctl.append(dict(control="C2 shuffled labels (s=8, n=200)", mk=mk, band="lf", design=design, decoder=dec,
                        max_abs_mean=float(x["mean"].abs().max()), max_upper95=float(x["upper95"].max()), n_cells=len(x),
                        passed=bool((x["mean"].abs() <= 0.01).all() and (x["upper95"] <= 0.02).all())))
    # C4 oracle (within-calibrated) >= learned, at within-subject n; pooled n reported separately
    viol = []
    Lc = G[G.decoder.isin(LEARNED) & (G.amp > 0)]
    for scope in ("within", "pooled"):
        Ls = Lc[Lc.within] if scope == "within" else Lc[~Lc.within]
        for dec, x in Ls.groupby("decoder"):
            O = np.array([OT.get((r.mk, r.band, r.design, r.grouping, r.K, r.amp, r.jitter, "oracle"), {}).get("mean", np.nan) for r in x.itertuples()])
            diff = O - x["mean"].to_numpy()
            ok = np.isfinite(diff)
            bad = ok & (diff < -0.01)
            ctl.append(dict(control=f"C4 oracle >= learned (tol 0.01), {scope} n", decoder=dec, n_cells=int(ok.sum()),
                            n_violations=int(bad.sum()), worst=float(np.nanmin(diff)) if ok.any() else np.nan, passed=bool(bad.sum() == 0)))
            for r, v in zip(x[bad].itertuples(), diff[bad]):
                viol.append(dict(scope=scope, mk=r.mk, band=r.band, design=r.design, grouping=r.grouping, K=r.K, amp=r.amp,
                                 jitter=r.jitter, n=r.n, decoder=dec, learned=r.mean, oracle_minus=float(v)))
    pd.DataFrame(viol).to_csv(f"{RES}/c4_violations.csv", index=False)
    C = pd.DataFrame(ctl)
    C.to_csv(f"{RES}/controls.csv", index=False)
    print(C.to_string())
    # ---------------- C3
    c3 = [pd.read_csv(f) for f in glob.glob(f"{RAW}/c3/*.csv*")]
    if c3:
        c3 = pd.concat(c3)
        d3 = []
        for f in glob.glob(f"{HERE}/../r2_d3_eeg_potential/results/raw/p2/ds003626_sub-0[123]_p2.csv"):
            x = pd.read_csv(f)
            x = x[(x.analysis == "planted_evoked") & (x.montage == "speech8") & (x.jitter == 0)]
            d3.append(x[["subject", "amp", "n_train", "info_unif"]])
        d3 = pd.concat(d3) if d3 else pd.DataFrame()
        c3s = c3.groupby(["part", "decoder", "amp", "n_total"])["info"].mean().unstack("n_total").round(3)
        c3s.to_csv(f"{RES}/c3_summary.csv")
        print(c3s.to_string())
        if len(d3):
            dd = d3.groupby(["amp", "n_train"])["info_unif"].mean().unstack().round(3)
            dd.to_csv(f"{RES}/c3_d3_original_rows.csv")
    # ---------------- ceilings & HG
    ce = d[d.decoder.astype(str).str.startswith("ceiling")]
    cer = [dict(decoder=k[0], grouping=k[1], K=k[2], **subject_level(x.groupby("sub")["info"].mean().to_numpy())) for k, x in ce.groupby(["decoder", "grouping", "K"])]
    pd.DataFrame(cer).to_csv(f"{RES}/ceilings.csv", index=False)
    hg = G[G.band == "hg"]
    hg.to_csv(f"{RES}/hg_cells.csv", index=False)
    # ---------------- n0.05 and design table
    N5 = n005_table(G)
    N5.to_csv(f"{RES}/n005.csv", index=False)
    dt = []
    for mk in ("ds8", "ugr8", "ds64", "ugr64", "ds128", "mdl128", "opm128"):
        for design in ("reliable", "exemplar"):
            for K in (2, 4):
                for jit in (0.0, 0.025, 0.05, 0.1, 0.2, 0.3):
                    for a in (0.25, 0.5, 1.0, 2.0, 4.0, 8.0):
                        r = N5[(N5.mk == mk) & (N5.design == design) & (N5.grouping == "length") & (N5.K == K) & (N5.jitter == jit)
                               & (N5.amp == a) & (N5.decoder == "stlda")]
                        if not len(r):
                            continue
                        r = r.iloc[0]
                        dt.append(dict(mk=mk, design=design, K=K, jitter_ms=int(round(jit * 1000)), amp=a, oracle_info=r.oracle_info,
                                       linear_oracle_info=r.linear_oracle_info, stlda_info_at_nmax_within=r.info_at_nmax_within,
                                       n_max_within=r.n_max_within, n005_stlda=r.n005, how=r.how, n005_nearest=r.n005_nearest,
                                       n005_model=r.n005_model, n005_prereg=r.n005_prereg, how_prereg=r.how_prereg,
                                       ndet_stlda=ndet(G, mk, design, "length", K, a, jit, "stlda", r.c_model),
                                       ndet_oracle=ndet(G, mk, design, "length", K, a, jit, "oracle")))
    DT = pd.DataFrame(dt)
    DT.to_csv(f"{RES}/design_table_full.csv", index=False)
    # ---------------- decision rule
    dec_rows = []
    for mk in ("ds8", "ugr8"):
        for design in ("reliable", "exemplar"):
            for K in (2, 4):
                for jit in (0.025, 0.05):
                    r = DT[(DT.mk == mk) & (DT.design == design) & (DT.K == K) & (DT.jitter_ms == int(jit * 1000)) & (DT.amp == 0.5)]
                    if not len(r):
                        continue
                    r = r.iloc[0]
                    dec_rows.append(dict(mk=mk, design=design, K=K, jitter_ms=int(jit * 1000), oracle_info=r.oracle_info,
                                         linear_oracle_info=r.linear_oracle_info, n005_stlda=r.n005_stlda, how=r.how,
                                         outcome=category(r.n005_stlda), n005_nearest=r.n005_nearest, outcome_nearest=category(r.n005_nearest),
                                         n005_model=r.n005_model, outcome_model=category(r.n005_model),
                                         n005_prereg=r.n005_prereg, outcome_prereg=category(r.n005_prereg),
                                         ndet_stlda=r.ndet_stlda, ndet_oracle=r.ndet_oracle))
    DR = pd.DataFrame(dec_rows)
    DR.to_csv(f"{RES}/decision_rule.csv", index=False)
    print(DR.to_string())
    # ---------------- datasets
    dsets = [("ds003626", "ds128", 4, 55, "4 imagined Spanish words, 200-240 trials, 128 ch"),
             ("ds003626 (8-ch emul.)", "ds8", 4, 55, "same, EEG-8 sites"),
             ("UGR MindVoice", "ugr64", 4, 120, "5 vowels (K=4 surface), ~120 per vowel, 62 ch"),
             ("KaraOne", "ugr64", 4, 12, "11 prompts (K=4 surface), 64 ch"),
             ("FEIS", "ds8", 4, 10, "16 phonemes (K=4 surface), 14-ch Emotiv ~ EEG-8")]
    out = []
    for name, mk, K, n, note in dsets:
        for design in ("reliable", "exemplar"):
            for jit in (0.05, 0.1, 0.2):
                c, _ = fit_c(G, mk, design, "length", K, jit, "stlda")
                for a in (0.5, 1.0, 2.0, 4.0, 8.0):
                    pred, sd = pred_info(G, mk, design, "length", K, a, jit, "stlda", 0.8 * n, c)
                    O, sdO = oracle_level(G, mk, design, "length", K, a, jit)
                    if not np.isfinite(sd):
                        continue
                    floor = 2.326 * sd / np.sqrt(n * K)
                    out.append(dict(dataset=name, mk=mk, design=design, K_surface=K, n_per_class=n, jitter_ms=int(jit * 1000), amp=a,
                                    pred_learned_info=pred, oracle_info=O, detection_floor_p01=floor,
                                    predetermined_null=bool(pred < floor), oracle_below_floor=bool(O < 2.326 * sdO / np.sqrt(n * K)), note=note))
    DS = pd.DataFrame(out)
    DS.to_csv(f"{RES}/datasets.csv", index=False)
    # ---------------- oracle-learned gap (paired bits), within-subject n only
    pb = d[(d.decoder == "paired_oracle_minus_stlda") & d.noise_src.isin(["within", "model"])]
    gap = []
    for k, x in pb.groupby(["mk", "design", "grouping", "K", "amp", "jitter", "n"]):
        gap.append(dict(zip(["mk", "design", "grouping", "K", "amp", "jitter", "n"], k), **subject_level(x["info"].to_numpy())))
    pd.DataFrame(gap).to_csv(f"{RES}/paired_oracle_minus_stlda.csv", index=False)
    # ---------------- sensitivity: D9 exclusion off
    da = load(apply_exclusion=False)
    load()   # restore EXCLUDED
    sens = []
    for mk in ("ugr8", "ugr64"):
        for dec in ("stlda", "oracle"):
            for a in (0.0, 0.5, 2.0, 8.0):
                for jit in (0.0, 0.05):
                    if a == 0 and jit > 0:
                        continue
                    for incl, dd in (("excluded", d), ("included", da)):
                        x = dd[(dd.mk == mk) & (dd.band == "lf") & (dd.design == "reliable") & (dd.grouping == "length") & (dd.K == 2)
                               & (dd.amp == a) & (dd.jitter == jit) & (dd.n == 50) & (dd.decoder == dec)]
                        sens.append(dict(mk=mk, decoder=dec, amp=a, jitter=jit, n=50, sub07=incl, **subject_level(x["info"].to_numpy())))
    pd.DataFrame(sens).to_csv(f"{RES}/sensitivity_D9.csv", index=False)
    if split == "chrono":
        figures(G, DT, N5)
    return G, DT, DR, DS


def _ax(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(True, color="#eeeeee", lw=0.6)
    ax.set_axisbelow(True)


def figures(G, DT, N5):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    seq = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0f4a96"])
    mks = [m for m in ("ds8", "ugr8", "ds64", "ugr64", "ds128", "mdl128", "opm128") if m in set(G.mk)]
    amps = [a for a in sorted(G.amp.unique()) if a > 0]
    # Fig 1: oracle (solid) and stLDA at n = 50/class (dashed) vs amplitude
    for design in ("reliable", "exemplar"):
        fig, axs = plt.subplots(2, 2, figsize=(10, 7), sharey="row")
        for j, jit in enumerate((0.0, 0.05)):
            for i, K in enumerate((2, 4)):
                ax = axs[i, j]
                for c, mk in enumerate(mks):
                    xa, o, l = [], [], []
                    for a in amps:
                        O, _ = oracle_level(G, mk, design, "length", K, a, jit)
                        s = series(G, within_only=True, mk=mk, band="lf", design=design, grouping="length", K=K, amp=a, jitter=jit, decoder="stlda")
                        s = s[s.n == 50]
                        if not len(s) or not np.isfinite(O):
                            continue
                        xa.append(a); o.append(O); l.append(s["mean"].iloc[0])
                    if xa:
                        ax.plot(xa, o, "-o", color=COL[c], lw=2, ms=4, label=MK_LABEL[mk])
                        ax.plot(xa, l, "--", color=COL[c], lw=1.2)
                ax.axhline(0.05, color=INK2, lw=0.8, ls=":")
                ax.axvline(0.5, color=INK2, lw=0.8, ls=":")
                ax.set_xscale("log", base=2)
                ax.set_title(f"K = {K}, jitter σ = {int(jit*1000)} ms", fontsize=9, color=INK)
                ax.set_xlabel("amplitude s (× D5 central overt estimate; imagined ≈ 0.5)", fontsize=8, color=INK2)
                ax.set_ylabel("bits / trial", fontsize=8, color=INK2)
                _ax(ax)
        axs[0, 0].legend(fontsize=7, frameon=False, loc="upper left")
        fig.suptitle(f"Information vs amplitude ({design} design). Solid: oracle matched filter (no training). "
                     f"Dashed: stLDA, 50 training trials/class", fontsize=9, color=INK)
        fig.tight_layout()
        fig.savefig(f"{FIG}/fig1_info_vs_amp_{design}.png", dpi=130)
        plt.close(fig)
    # Fig 2: heatmaps amplitude x jitter: oracle and stLDA at n = 100/class, reliable K = 2
    sel = [m for m in ("ds8", "ugr8", "ds128", "opm128") if m in mks]
    fig, axs = plt.subplots(2, len(sel), figsize=(3.6 * len(sel), 6.6))
    axs = np.atleast_2d(axs)
    for j, mk in enumerate(sel):
        jits = sorted(G[(G.mk == mk) & (G.design == "reliable")].jitter.dropna().unique())
        for i, dec in enumerate(("oracle", "stlda")):
            M = np.full((len(jits), len(amps)), np.nan)
            for jj, jit in enumerate(jits):
                for aa, a in enumerate(amps):
                    if dec == "oracle":
                        M[jj, aa] = oracle_level(G, mk, "reliable", "length", 2, a, jit)[0]
                    else:
                        s = series(G, mk=mk, band="lf", design="reliable", grouping="length", K=2, amp=a, jitter=jit, decoder="stlda")
                        s = s[s.n == 100]
                        M[jj, aa] = s["mean"].iloc[0] if len(s) else np.nan
            ax = axs[i, j]
            im = ax.imshow(np.clip(M, 0, 1), cmap=seq, vmin=0, vmax=1, aspect="auto", origin="lower")
            for jj in range(len(jits)):
                for aa in range(len(amps)):
                    if np.isfinite(M[jj, aa]):
                        ax.text(aa, jj, f"{M[jj, aa]:.2f}", ha="center", va="center", fontsize=6.5,
                                color="white" if M[jj, aa] > 0.55 else INK)
            ax.set_xticks(range(len(amps)), [f"{a:g}" for a in amps], fontsize=7)
            ax.set_yticks(range(len(jits)), [f"{int(round(x*1000))}" for x in jits], fontsize=7)
            ax.set_xlabel("amplitude s", fontsize=8, color=INK2)
            ax.set_ylabel("jitter σ (ms)", fontsize=8, color=INK2)
            ax.set_title(f"{MK_LABEL[mk]}\n{'oracle' if dec == 'oracle' else 'stLDA, n = 100/class'}", fontsize=8, color=INK)
        fig.colorbar(im, ax=axs[:, j].tolist(), shrink=0.6, label="bits/trial (K = 2, max 1)")
    fig.suptitle("Bits/trial surface, reliable-template design, K = 2 (chronological split)", fontsize=9, color=INK)
    fig.savefig(f"{FIG}/fig2_surfaces_reliable_K2.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    # Fig 3: learning curves (measured within-subject = filled; pooled other-subject noise = open; model = thin)
    panels = [("ds8", 0.0), ("ds8", 0.05), ("ds8", 0.1), ("mdl128", 0.05)]
    panels = [p for p in panels if p[0] in mks]
    fig, axs = plt.subplots(1, len(panels), figsize=(3.6 * len(panels), 3.6), sharey=True)
    axs = np.atleast_1d(axs)
    nn = np.logspace(np.log10(25), 5, 200)
    for j, (mk, jit) in enumerate(panels):
        ax = axs[j]
        c_fit, _ = fit_c(G, mk, "reliable", "length", 2, jit, "stlda")
        for c, a in enumerate((0.5, 1.0, 2.0, 4.0, 8.0)):
            s = series(G, mk=mk, band="lf", design="reliable", grouping="length", K=2, amp=a, jitter=jit, decoder="stlda")
            if not len(s):
                continue
            w = s[s.within]
            p = s[~s.within]
            ax.plot(w.n, w["mean"], "-o", color=COL[c], lw=2, ms=4, label=f"s = {a:g}")
            if len(p):
                ax.plot(p.n, p["mean"], "o", mfc="white", mec=COL[c], ms=4)
            A = asym(G, mk, "reliable", "length", 2, a, jit)
            if np.isfinite(c_fit) and np.isfinite(A):
                ax.plot(nn, A * nn * a * a / (nn * a * a + c_fit), "-", color=COL[c], lw=0.8, alpha=0.8)
        ax.axhline(0.05, color=INK2, lw=0.8, ls="--")
        ax.set_xscale("log")
        ax.set_ylim(-0.05, 1.02)
        ax.set_title(f"{MK_LABEL[mk]}\nreliable K = 2, σ = {int(jit*1000)} ms", fontsize=8, color=INK)
        ax.set_xlabel("training trials per class", fontsize=8, color=INK2)
        _ax(ax)
    axs[0].set_ylabel("stLDA bits / trial", fontsize=8, color=INK2)
    axs[0].legend(fontsize=7, frameon=False, loc="upper left")
    fig.text(0.5, -0.02, "filled: within-subject noise (measured); open: training noise pooled from other subjects; "
             "thin line: model A(s)·n s²/(n s² + c)", ha="center", fontsize=7.5, color=INK2)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig3_learning_curves.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    # Fig 4: n0.05 (stLDA, primary rule) vs amplitude for EEG-8, K = 2 and 4, by jitter; decision bands
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    top = 3e5
    for i, K in enumerate((2, 4)):
        ax = axs[i]
        ax.axhspan(1, 2000, color="#00b894", alpha=0.07, lw=0)
        ax.axhspan(2000, 10000, color="#f2a600", alpha=0.08, lw=0)
        ax.axhspan(10000, top, color="#ec4647", alpha=0.06, lw=0)
        for c, jit in enumerate((0.0, 0.025, 0.05, 0.1)):
            r = N5[(N5.mk == "ds8") & (N5.design == "reliable") & (N5.grouping == "length") & (N5.K == K) & (N5.jitter == jit)
                   & (N5.decoder == "stlda")].sort_values("amp")
            if not len(r):
                continue
            y = np.where(np.isinf(r.n005), top * 0.8, r.n005)
            ax.plot(r.amp, y, "-o", color=COL[c], lw=2, ms=4, label=f"σ = {int(jit*1000)} ms")
            ym = np.where(np.isinf(r.n005_model), np.nan, r.n005_model)
            ax.plot(r.amp, ym, ":", color=COL[c], lw=1.2)
        ax.axvline(0.5, color=INK2, lw=0.8, ls=":")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_ylim(10, top)
        ax.text(0.27, top * 0.55, "unreachable (oracle < 0.05)", fontsize=7, color=INK2)
        ax.set_title(f"EEG-8 EEG-8 (ds003626 noise), reliable design, K = {K}", fontsize=9, color=INK)
        ax.set_xlabel("amplitude s (imagined ≈ 0.5)", fontsize=8, color=INK2)
        _ax(ax)
    axs[0].set_ylabel("trials/class for 0.05 bits/trial (stLDA)", fontsize=8, color=INK2)
    axs[0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.text(0.5, -0.03, "solid: pre-registered rule (measured or a⁻² extrapolation, capped by the oracle); dotted: model extrapolation. "
             "Bands: ≤2k N-of-1 feasible, 2k-10k, >10k", ha="center", fontsize=7.5, color=INK2)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig4_n005_eeg8.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    import sys
    for sp in (sys.argv[1:] or ["chrono", "interleaved"]):
        print("=" * 30, sp)
        main(sp)
