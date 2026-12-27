"""Participant-bootstrap re-aggregation of the saved detection-floor rows (no new simulation; local CPU only).

    .venv/bin/python -I experiments/p0_step2_detection_floor/bootstrap.py      (from project root)

Inputs (read-only): experiments/p0_step2_detection_floor/results/raw/rows/*.csv.gz (chronological split),
                    via this experiment's agg.py loaders (load / group / oracle_table).
Outputs: experiments/p0_step2_detection_floor/results/bootstrap/*.csv

What it adds to agg.py (post hoc, exploratory):
  1. Linear asymptote A(s) = expected-template ("smear") matched-filter oracle, uncapped. Capping A(s) at the
     latency-marginalised oracle is kept as a sensitivity column (n005_v1).
  2. Participant-level bootstrap (B replicates, resampling the virtual participants of each montage with
     replacement) propagated through the oracle, A(s), the fitted constant c, n0.05 and n_det. Intervals are
     2.5/97.5 percentiles; "unreachable" replicates (A <= 0.05) are kept as +inf.
  3. Injected class-difference amplitude in physical units (uV rms; fT for OPM) for every cell.
  4. Per-participant lambda, reproducible energy R and the prespecified place-of-articulation grouping.
  5. Dataset placements across amplitudes with bootstrap intervals.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXP = Path(__file__).resolve().parent
OUT = EXP / "results" / "bootstrap"
OUT.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("s2agg", EXP / "agg.py")
agg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agg)

B = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
RNG = np.random.default_rng(20261226)
AMPS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
CGRID = 10 ** np.linspace(-2, 9, 400)
NGRID = np.unique(np.round(np.logspace(np.log10(20), 6, 600)))


def pct(v):
    """2.5/50/97.5 percentiles that keep +inf ("unreachable") replicates; NaN replicates (no fit) are dropped."""
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if not len(v):
        return (np.nan,) * 4
    q = [np.quantile(v, p, method="inverted_cdf") for p in (0.025, 0.5, 0.975)]
    return q[0], q[1], q[2], float(np.mean(np.isinf(v)))


def cell_arrays(d, mk, K, jit, design="reliable", grouping="length"):
    """Per-participant arrays for one (montage, K, jitter): stLDA within-subject learning curves and oracles."""
    x = d[(d.mk == mk) & (d.band == "lf") & (d.design == design) & (d.grouping == grouping) & (d.K == K)
          & np.isclose(d.jitter, jit)]
    subs = sorted(x["sub"].unique())
    st = x[x.decoder == "stlda"]
    # n values where every row is within-subject (same rule as agg.group's 'within' flag)
    ok = st.groupby("n")["noise_src"].apply(lambda s: s.isin(["within", "model"]).all())
    ns = np.array(sorted(ok[ok].index), float)
    L = np.full((len(AMPS), len(ns), len(subs)), np.nan)
    SD = np.full_like(L, np.nan)
    O = np.full((len(AMPS), len(subs)), np.nan)
    OS = np.full_like(O, np.nan)
    OSD = np.full_like(O, np.nan)
    for ia, a in enumerate(AMPS):
        sa = st[np.isclose(st.amp, a)]
        for j, n in enumerate(ns):
            r = sa[sa.n == n].set_index("sub")
            for k, sb in enumerate(subs):
                if sb in r.index:
                    L[ia, j, k] = r.loc[sb, "info"]
                    SD[ia, j, k] = r.loc[sb, "sd_lp"]
        for dec, arr in (("oracle", O), ("oracle_smear", OS)):
            o = x[(x.decoder == dec) & np.isclose(x.amp, a) & x.noise_src.isin(["within", "model"])]
            if not len(o):
                continue
            o = o.loc[o.groupby("sub")["n"].idxmax()].set_index("sub")
            for k, sb in enumerate(subs):
                if sb in o.index:
                    arr[ia, k] = o.loc[sb, "info"]
                    if dec == "oracle":
                        OSD[ia, k] = o.loc[sb, "sd_lp"]
    return dict(subs=subs, ns=ns, L=L, SD=SD, O=O, OS=OS, OSD=OSD)


def group_means(c, idx):
    """idx: (R, nsub) participant indices -> group means per replicate."""
    m = lambda a: np.nanmean(a[..., idx], axis=-1)  # noqa: E731  (..., R, nsub) -> (..., R)
    return dict(L=m(c["L"]), SD=m(c["SD"]), O=m(c["O"]), OS=m(c["OS"]), OSD=m(c["OSD"]))


def asym(O, OS, rule):
    if rule == "smear":
        return np.where(np.isfinite(OS), OS, O)
    return np.where(np.isfinite(OS), np.fmin(O, OS), O)          # v1 (D15): smear capped by marginalised


def fit_c(L, A, ns):
    """L: (amps, ns, R); A: (amps, R). Least squares over the 400-point c grid, cells with A >= 0.02 only."""
    a = np.array(AMPS)[:, None, None, None]
    n = ns[None, :, None, None]
    pred = A[:, None, :, None] * n * a ** 2 / (n * a ** 2 + CGRID[None, None, None, :])
    use = (A >= 0.02)[:, None, :, None] & np.isfinite(L)[..., None]
    err = np.where(use, (pred - L[..., None]) ** 2, 0).sum((0, 1))          # (R, cgrid)
    ncell = use[..., 0].sum((0, 1))
    c = CGRID[np.argmin(err, axis=1)]
    return np.where(ncell >= 3, c, np.nan)


def n005_model(c, A, ia):
    a = AMPS[ia]
    Aa = A[ia]
    with np.errstate(divide="ignore", invalid="ignore"):
        v = c / a ** 2 * 0.05 / (Aa - 0.05)
    return np.where(Aa > 0.05, v, np.inf)


def n_cross(ns, m):
    out = np.full(m.shape[-1], np.nan)
    for r in range(m.shape[-1]):
        out[r] = agg.n_cross(ns, m[:, r])
    return out


def ndet_learned(ns, Lm, SDm, A, c, ia, K):
    """Vectorised version of agg.ndet for stLDA (per replicate)."""
    a = AMPS[ia]
    R = Lm.shape[-1]
    out = np.full(R, np.inf)
    ntr = 0.8 * NGRID
    for r in range(R):
        ms = Lm[ia, :, r]
        sd = np.nanmean(SDm[ia, :, r])
        if not np.isfinite(ms).all():
            out[r] = np.nan
            continue
        I = np.where(ntr <= ns.max(),
                     np.where(ntr >= ns.min(), np.interp(np.log(ntr), np.log(ns), ms), ms[0] * ntr / ns.min()),
                     (A[ia, r] * ntr * a * a / (ntr * a * a + c[r])) if np.isfinite(c[r]) else np.nan)
        hit = (I > 0) & (I * np.sqrt(NGRID * K) / sd >= 2.326)
        if hit.any():
            out[r] = NGRID[np.argmax(hit)]
    return out


def ndet_oracle(O, OSD, ia, K):
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (2.326 * OSD[ia] / O[ia]) ** 2 / K
    return np.where(O[ia] > 0, v, np.inf)


def analyse_cell(c, K):
    nsub = len(c["subs"])
    idx0 = np.arange(nsub)[None, :]
    idxb = RNG.integers(0, nsub, (B, nsub))
    rows = []
    for tag, idx in (("point", idx0), ("boot", idxb)):
        g = group_means(c, idx)
        res = {}
        for rule in ("smear", "v1cap"):
            A = asym(g["O"], g["OS"], rule)
            cc = fit_c(g["L"], A, c["ns"])
            res[rule] = (A, cc)
        for ia, a in enumerate(AMPS):
            A, cc = res["smear"]
            A1, c1 = res["v1cap"]
            rows.append(dict(tag=tag, amp=a, oracle=g["O"][ia], smear=g["OS"][ia], A=A[ia], c=cc,
                             n005=n005_model(cc, A, ia), n005_v1=n005_model(c1, A1, ia),
                             meas=n_cross(c["ns"], g["L"][ia]) if np.isfinite(g["L"][ia]).all() else np.full(idx.shape[0], np.nan),
                             ndet=ndet_learned(c["ns"], g["L"], g["SD"], A, cc, ia, K),
                             ndet_or=ndet_oracle(g["O"], g["OSD"], ia, K)))
    return rows


def main():
    d = agg.load()
    print("rows", len(d), "excluded", agg.EXCLUDED)
    # ---------------------------------------------------------------- signal size per participant / lambda / place
    sz = d[(d.design == "reliable") & d.lam.notna()].groupby(["mk", "grouping", "K", "sub"])[
        ["lam", "rel_energy", "all_energy", "sig_rms_classdiff", "noise_rms"]].first().reset_index()
    lam_rows = []
    for (mk, gp, K), x in sz.groupby(["mk", "grouping", "K"]):
        R, E = x.rel_energy.to_numpy(), x.all_energy.to_numpy()
        lam_rows.append(dict(mk=mk, grouping=gp, K=K, n_subj=len(x), n_R_le0=int((R <= 0).sum()),
                             pooled_R=float(R.sum()), mean_lam_truncated=float(x.lam.mean()),
                             lam_min=float(x.lam.min()), lam_max=float(x.lam.max()),
                             lam_pooled_untruncated=float(np.sqrt(max(0.0, R.sum()) / E.sum())),
                             # participants weighted equally: injected class-difference energy with truncation
                             # (mean of max(R/E, 0)) relative to the untruncated mean of R/E
                             trunc_energy_ratio_unweighted=float(np.mean(np.maximum(R / E, 0)) / np.mean(R / E))
                             if np.mean(R / E) > 0 else np.inf,
                             # (added in v2 of this script) energy-weighted: mean injected class-difference energy
                             # with truncation, mean(max(R, 0)), relative to the untruncated mean of R
                             trunc_energy_ratio_weighted=float(np.mean(np.maximum(R, 0)) / np.mean(R))
                             if np.mean(R) > 0 else np.inf,
                             rms_s1_mean=float(x.sig_rms_classdiff.mean()), rms_s1_min=float(x.sig_rms_classdiff.min()),
                             rms_s1_max=float(x.sig_rms_classdiff.max()), noise_rms=float(x.noise_rms.mean())))
    LAM = pd.DataFrame(lam_rows)
    LAM.to_csv(OUT / "lambda_and_amplitude.csv", index=False)
    # place grouping: per-participant oracle and stLDA at s = 0.5, sigma = 0 (reliable)
    pl = []
    for mk in ("ds8", "ds128", "ugr8", "ugr64"):
        x = d[(d.mk == mk) & (d.band == "lf") & (d.design == "reliable") & (d.grouping == "place") & (d.K == 4)
              & np.isclose(d.amp, 0.5) & np.isclose(d.jitter, 0.0)]
        if not len(x):
            continue
        o = x[(x.decoder == "oracle") & x.noise_src.isin(["within", "model"])]
        o = o.loc[o.groupby("sub")["n"].idxmax()]
        s = x[(x.decoder == "stlda") & x.noise_src.isin(["within", "model"])]
        s = s.loc[s.groupby("sub")["n"].idxmax()]
        lam = sz[(sz.mk == mk) & (sz.grouping == "place")].set_index("sub")
        for r in o.itertuples():
            pl.append(dict(mk=mk, sub=r.sub, lam=float(lam.loc[r.sub, "lam"]), R=float(lam.loc[r.sub, "rel_energy"]),
                           oracle_s05_sig0=float(r.info),
                           stlda_s05_sig0=float(s.set_index("sub").loc[r.sub, "info"]) if r.sub in set(s["sub"]) else np.nan))
    PL = pd.DataFrame(pl)
    PL.to_csv(OUT / "place_grouping_per_participant.csv", index=False)
    # ---------------------------------------------------------------- bootstrap of floors
    cells = [("ds8", 2, j) for j in (0, .025, .05, .1)] + [("ds8", 4, j) for j in (0, .025, .05, .1)] + \
            [("ugr8", 2, j) for j in (0, .025, .05, .1)] + [("ugr64", 2, j) for j in (0, .025, .05, .1)] + \
            [("ds64", 2, j) for j in (0, .025, .05, .1)] + [("ds128", 2, j) for j in (0, .025, .05, .1)] + \
            [("mdl128", 2, j) for j in (0, .05, .1)] + [("opm128", 2, j) for j in (0, .05, .1)]
    rms = {(r.mk, r.K): r.rms_s1_mean for r in LAM[LAM.grouping == "length"].itertuples()}
    out = []
    for mk, K, jit in cells:
        c = cell_arrays(d, mk, K, jit)
        rows = analyse_cell(c, K)
        pt = {r["amp"]: r for r in rows if r["tag"] == "point"}
        for r in rows:
            if r["tag"] != "boot":
                continue
            p = pt[r["amp"]]
            rec = dict(mk=mk, K=K, jitter_ms=int(round(jit * 1000)), amp=r["amp"], n_subj=len(c["subs"]),
                       inj_rms=r["amp"] * rms[(mk, K)], unit="fT" if mk.startswith("opm") else "uV",
                       n_max_within=float(c["ns"].max()))
            for k in ("oracle", "smear", "A", "c", "n005", "n005_v1", "meas", "ndet", "ndet_or"):
                lo, med, hi, pinf = pct(r[k]) if k not in ("meas",) else (np.nan,) * 4
                pv = float(np.asarray(p[k]).ravel()[0])
                rec[f"{k}"] = pv
                if k in ("oracle", "smear", "A", "n005", "n005_v1", "ndet", "ndet_or"):
                    rec[f"{k}_lo"], rec[f"{k}_hi"] = lo, hi
                    if k.startswith("n"):
                        rec[f"{k}_p_unreach"] = pinf
            # failed-fit replicates (fewer than 3 cells with A >= 0.02): counted, then dropped from the percentiles
            rec["n_boot"] = int(np.asarray(r["c"]).size)
            rec["n_failed_fit"] = int(np.isnan(np.asarray(r["c"], float)).sum())
            rec["n_failed_fit_n005"] = int(np.isnan(np.asarray(r["n005"], float)).sum())
            mb = r["meas"]
            rec["meas_lo"], rec["meas_hi"] = (np.nanpercentile(mb, 2.5), np.nanpercentile(mb, 97.5)) if np.isfinite(mb).any() else (np.nan, np.nan)
            rec["meas_frac_reached"] = float(np.mean(np.isfinite(mb)))
            out.append(rec)
        print(mk, K, jit, "done")
    F = pd.DataFrame(out)
    F.to_csv(OUT / "floors_bootstrap.csv", index=False)
    # ---------------------------------------------------------------- datasets at s = 0.5, 1, 2 with bootstrap
    dsets = [("ds003626 (128 ch)", "ds128", 55), ("ds003626 (8-ch emulation)", "ds8", 55), ("UGR-MINDVOICE", "ugr64", 120),
             ("KaraOne", "ugr64", 12), ("FEIS", "ds8", 10)]
    drows = []
    for name, mk, n in dsets:
        for jit in (0.05, 0.1):
            c = cell_arrays(d, mk, 4, jit)
            nsub = len(c["subs"])
            for tag, idx in (("point", np.arange(nsub)[None, :]), ("boot", RNG.integers(0, nsub, (B, nsub)))):
                g = group_means(c, idx)
                for ia, a in enumerate(AMPS):
                    if a not in (0.5, 1.0, 2.0, 4.0, 8.0):
                        continue
                    ntr = 0.8 * n
                    ns = c["ns"]
                    ms = g["L"][ia]
                    pred = np.array([np.interp(np.log(ntr), np.log(ns), ms[:, r]) if ntr >= ns.min() else ms[0, r] * ntr / ns.min()
                                     for r in range(ms.shape[1])])
                    sd = np.nanmean(g["SD"][ia], axis=0)
                    floor = 2.326 * sd / np.sqrt(n * 4)
                    if tag == "point":
                        drows.append(dict(dataset=name, mk=mk, n_per_class=n, jitter_ms=int(jit * 1000), amp=a,
                                          inj_rms=a * rms[(mk, 4)], pred=float(pred[0]), floor=float(floor[0]),
                                          predetermined=bool(pred[0] < floor[0])))
                    else:
                        r = [x for x in drows if x["dataset"] == name and x["jitter_ms"] == int(jit * 1000) and x["amp"] == a][0]
                        r.update(pred_lo=float(np.percentile(pred, 2.5)), pred_hi=float(np.percentile(pred, 97.5)),
                                 p_below_floor=float(np.mean(pred < floor)))
                        # (added in v2 of this script) paired ratio: prediction / floor within each resample, so the
                        # interval and p_below_floor (= fraction of resamples with ratio < 1) use the same draws
                        ratio = pred / floor
                        r.update(ratio_point=r["pred"] / r["floor"], ratio_lo=float(np.percentile(ratio, 2.5)),
                                 ratio_med=float(np.percentile(ratio, 50)), ratio_hi=float(np.percentile(ratio, 97.5)),
                                 n_ratio_below_1=int(np.sum(ratio < 1)), n_boot=int(len(ratio)))
    pd.DataFrame(drows).to_csv(OUT / "datasets_by_amplitude.csv", index=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
