"""X1: neural channel capacity under EEG-8 constraints (see the manuscript, Methods).

Run from the project root (always detached; the orchestrators run remotely and write to the volume):
    PYTHONPATH=. .venv/bin/modal run experiments/x1_capacity/app.py::bench
    PYTHONPATH=. .venv/bin/modal run --detach experiments/x1_capacity/app.py::launch --stage primary
    PYTHONPATH=. .venv/bin/modal run --detach experiments/x1_capacity/app.py::launch --stage perm
    PYTHONPATH=. .venv/bin/modal run --detach experiments/x1_capacity/app.py::launch --stage curve
    ...
    PYTHONPATH=. .venv/bin/modal run experiments/x1_capacity/app.py::summarize_main
Outputs: /vol/results/x1_capacity/{cells,cellpreds,preds,perm,summary}/
"""

from __future__ import annotations

from pathlib import Path

import modal

from cloud.common import CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

HERE = Path(__file__).resolve().parent
image = with_local(base_image).add_local_file(str(HERE / "x1lib.py"), "/root/x1lib.py")
app = modal.App("sd-x1-capacity", tags=app_tags("x1"))

DS = "ds003626"
SUBJECTS = [f"sub-{i:02d}" for i in range(1, 11)]
FEIS_SUBJECTS = [f"{i:02d}" for i in range(1, 22)]
LATE = [1.0, 3.0]
FULL = [0.55, 3.08]
CUE = [0.0, 0.55]
BAND = [1.0, 45.0]
SPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
PILOT5 = ["FC5", "FC6", "C3", "C4", "Cz"]
POST5 = ["O1", "Oz", "O2", "PO7", "PO8"]
NP4 = ["F7", "FC5", "T7", "FC6"]
CLASSIC = ["prior", "bandpower_lr", "riemann_ts_lr", "fb_riemann_ts_lr", "erp_slda", "xdawn_ts_lr"]
NETS = ["shallow_net", "eegnet"]


def _lib():
    import sys

    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    import x1lib

    return x1lib


def cfg_all():
    return {"name": "all", "kind": "all"}


def cfg_std(name, labels):
    return {"name": name, "kind": "std", "labels": list(labels)}


def cfg_spread(n):
    return {"name": f"spread{n}", "kind": "spread", "n": n, "seed": 0}


def cfg_random(n, d, n_draws=5):
    return {"name": f"rand{n}_d{d}", "kind": "random", "n": n, "n_draws": n_draws, "draw": d, "seed": 0}


def decs(names, select_k=None):
    return [{"name": n, **({"select_k": select_k} if select_k else {})} for n in names]


# ----------------------------------------------------------------------------- workers
@app.function(image=image, volumes={VOL: vol}, max_containers=40, **{**CPU_S, "timeout": 3 * 3600})
def cell_s(spec: dict) -> list[dict]:
    rows = _lib().run_cell(spec)
    vol.commit()
    return rows


@app.function(image=image, volumes={VOL: vol}, max_containers=20, **{**CPU_M, "timeout": 4 * 3600})
def cell_m(spec: dict) -> list[dict]:
    rows = _lib().run_cell(spec)
    vol.commit()
    return rows


@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "timeout": 1800})
def bench() -> dict:
    """Timing/memory benchmark on one subject and one fold. Prints no scores."""
    import time

    import numpy as np

    from sdx import decoders, splits

    L = _lib()
    out = {}
    t0 = time.time()
    X, info, trials, meta = L.load_block(DS, "sub-01", "imagined", LATE, band=tuple(BAND), sfreq=125.0)
    out["load_s"] = time.time() - t0
    out["shape"] = list(X.shape)
    y, classes = L.task_labels(DS, trials, "word")
    tr, te, _ = splits.cross_session(trials)[0]
    for cfg in [cfg_all(), cfg_spread(64), cfg_spread(32), cfg_std("SPEECH8", SPEECH8)]:
        cols = L.resolve_config(meta, info, cfg)
        Xc = np.ascontiguousarray(X[:, cols])
        for name in CLASSIC[1:] + (NETS if cfg["name"] in ("all", "SPEECH8") else []):
            t1 = time.time()
            try:
                est = decoders.make_decoder(name, 125.0)
                est.fit(Xc[tr], y[tr])
                est.predict_proba(Xc[te])
                out[f"{cfg['name']}|{name}"] = round(time.time() - t1, 1)
            except Exception as e:  # noqa: BLE001
                out[f"{cfg['name']}|{name}"] = f"ERR {e!r}"
            print(cfg["name"], name, out[f"{cfg['name']}|{name}"], f"rss={L._peak_rss_mb():.0f}MB", flush=True)
        t1 = time.time()
        if cfg["name"] == "all":
            est = decoders.make_decoder("riemann_ts_lr", 125.0, select_k=8)
            est.fit(Xc[tr], y[tr])
            est.predict_proba(Xc[te])
            out["all|riemann+sel8"] = round(time.time() - t1, 1)
    t1 = time.time()
    Xe, ie, _, _ = L.load_block(DS, "sub-01", "imagined", LATE, band=tuple(BAND), emu={"labels": SPEECH8, "ref": "EXG1"})
    out["emu_load_s"] = round(time.time() - t1, 1)
    out["emu_info"] = str(ie["emulation"])[:500]
    folds = splits.cross_session(trials)
    for cfg in [cfg_all(), cfg_std("SPEECH8", SPEECH8)]:
        cols = L.resolve_config(meta, info, cfg)
        t1 = time.time()
        cp = L.CachedRiemannPerm(np.ascontiguousarray(X[:, cols]), folds, 125.0, len(classes))
        out[f"perm_cache_{cfg['name']}_s"] = round(time.time() - t1, 1)
        perms = list(L.permuted_labels(y, trials, 2, seed=123))
        t1 = time.time()
        for yp in perms:
            cp.predict(yp)
        out[f"perm_per_iter_{cfg['name']}_s"] = round((time.time() - t1) / 2, 2)
    out["peak_rss_mb"] = L._peak_rss_mb()
    print(out)
    return out


@app.local_entrypoint()
def bench_main():
    print(bench.remote())


# ----------------------------------------------------------------------------- stage specs
# Scope actually run (budget ~$3 for the whole experiment; see the manuscript).
EXP = "/vol/results/x1_capacity"
CHEAP = ["prior", "bandpower_lr", "riemann_ts_lr", "fb_riemann_ts_lr"]
SLOW_OK_MAXCH = 32  # erp_slda / xdawn_ts_lr only up to this many channels (cost; amendment A2)


def _spec(cell_id, ds, subject, condition, window, configs, decoders_, split="cross_session", task="word",
          emu=None, save=None, band=BAND):
    return {"cell_id": cell_id, "ds": ds, "subject": subject, "condition": condition, "window": list(window),
            "band": list(band) if band else None, "sfreq": 125.0, "split": split, "task": task, "emu": emu,
            "configs": configs, "decoders": decoders_, "save_preds_as": save or {}}


def specs_main() -> list[dict]:
    S = []
    for s in SUBJECTS:
        ss = s.replace("-", "")
        save = {f"{c}|riemann_ts_lr": f"ds003626_imagined_late_{c}_riemann_{ss}" for c in ("all", "SPEECH8", "PILOT5")}
        # primary + curve, imagined late window
        S.append(_spec(f"curveA__{s}__all", DS, s, "imagined", LATE, [cfg_all()],
                       decs(CHEAP) + decs(["riemann_ts_lr", "bandpower_lr"], select_k=8), save=save))
        S.append(_spec(f"curveA__{s}__s64", DS, s, "imagined", LATE, [cfg_spread(64)], decs(CHEAP)))
        S.append(_spec(f"curveA__{s}__small", DS, s, "imagined", LATE,
                       [cfg_spread(32), cfg_spread(16), cfg_spread(8), cfg_spread(4), cfg_spread(2), cfg_std("SPEECH8", SPEECH8),
                        cfg_std("PILOT5", PILOT5)] + [cfg_random(8, d) for d in range(5)],
                       decs(["erp_slda", "xdawn_ts_lr"] + CHEAP), save=save))
        # emulated hardware (S3 subset + primary config d)
        for lab, mont in (("SPEECH8emu", SPEECH8), ("PILOT5emu", PILOT5)):
            for noise in (0.0, 1.0, 3.0):
                if lab == "PILOT5emu" and noise > 0:
                    continue
                name = lab if noise == 0 else f"{lab}_n{noise:g}"
                S.append(_spec(f"emu__{s}__{name}", DS, s, "imagined", LATE, [{"name": name, "kind": "all"}],
                               decs(["riemann_ts_lr"] + (["bandpower_lr", "fb_riemann_ts_lr", "erp_slda"] if noise == 0 else [])),
                               emu={"labels": mont, "ref": "EXG1", "noise": noise, "seed": 0},
                               save={f"{name}|riemann_ts_lr": f"ds003626_imagined_late_{name}_riemann_{ss}"} if noise == 0 else None))
        # conditions (positive / non-speech controls), late window
        for cond in ("overt", "visual_imagery"):
            S.append(_spec(f"cond_{cond}__{s}", DS, s, cond, LATE,
                           [cfg_all(), cfg_spread(8), cfg_std("SPEECH8", SPEECH8), cfg_std("PILOT5", PILOT5)],
                           decs(["prior", "bandpower_lr", "riemann_ts_lr"])))
        # windows (S2 subset)
        for wname, win in (("full", FULL), ("cue", CUE)):
            S.append(_spec(f"win_{wname}__{s}", DS, s, "imagined", win,
                           [cfg_all(), cfg_spread(8), cfg_std("SPEECH8", SPEECH8), cfg_std("PILOT5", PILOT5), cfg_std("POST5", POST5)],
                           decs(["bandpower_lr", "riemann_ts_lr"])))
    # FEIS (S4)
    for s in FEIS_SUBJECTS:
        S.append(_spec(f"feis16__{s}", "feis", s, "imagined", [1.0, 5.0],
                       [cfg_all(), cfg_std("NP4", NP4), cfg_spread(8), cfg_spread(4), cfg_spread(2)],
                       decs(CLASSIC), split="contig5_gap1", task="phoneme",
                       save={"all|riemann_ts_lr": f"feis_imagined_1to5_all_riemann_{s}"}))
        S.append(_spec(f"feiscv__{s}", "feis", s, "imagined", [1.0, 5.0], [cfg_all(), cfg_std("NP4", NP4)],
                       decs(["prior", "bandpower_lr", "riemann_ts_lr"]), split="contig5_gap1", task="cv"))
        S.append(_spec(f"feis16w0__{s}", "feis", s, "imagined", [0.0, 5.0], [cfg_all()],
                       decs(["bandpower_lr", "riemann_ts_lr"]), split="contig5_gap1", task="phoneme"))
        for st in ("perceived", "overt"):
            S.append(_spec(f"feis16_{st}__{s}", "feis", s, st, [1.0, 5.0], [cfg_all()],
                           decs(["bandpower_lr", "riemann_ts_lr"]), split="contig5_gap1", task="phoneme"))
    return S


# ----------------------------------------------------------------------------- permutation worker
@app.function(image=image, volumes={VOL: vol}, max_containers=20, **{**CPU_M, "timeout": 3 * 3600})
def perm_job(spec: dict) -> dict:
    import json
    import time

    import numpy as np
    import pandas as pd

    from sdx import decoders, evaluate, splits, stats

    L = _lib()
    t0 = time.time()
    X, info, trials, meta = L.load_block(DS, spec["subject"], "imagined", LATE, band=tuple(BAND), sfreq=125.0)
    y, classes = L.task_labels(DS, trials, "word")
    cols = L.resolve_config(meta, info, spec["cfg"])
    Xc = np.ascontiguousarray(X[:, cols])
    folds = splits.cross_session(trials)
    K = len(classes)
    sf = float(info["sfreq"])
    fac = decoders.decoder_factory("riemann_ts_lr", sf)
    _, preds = evaluate.cross_validate(fac, Xc, y, trials, folds, n_classes=K, classes=classes)
    sdx_obs = float(evaluate.pooled_scores(preds)["info_bits"])
    cp = L.CachedRiemannPerm(Xc, folds, sf, K)
    cache_obs = cp.score(y)
    out = {"subject": spec["subject"], "config": spec["cfg"]["name"], "n_channels": len(cols), "sdx_obs": sdx_obs,
           "cache_obs": cache_obs, "obs_absdiff": abs(sdx_obs - cache_obs), "seed": spec["seed"]}
    if spec.get("check_sdx_perm"):
        n_chk = 2
        ref = stats.permutation_test(fac, Xc, y, trials, folds, n_perm=n_chk, seed=spec["seed"], n_classes=K)
        mine = [cp.score(yp) for yp in L.permuted_labels(y, trials, n_chk, seed=spec["seed"])]
        out["perm_check_sdx"] = json.dumps([float(v) for v in ref["null"]])
        out["perm_check_cache"] = json.dumps([float(v) for v in mine])
        out["perm_check_maxdiff"] = float(np.max(np.abs(np.asarray(ref["null"]) - np.asarray(mine))))
    null = np.array([cp.score(yp) for yp in L.permuted_labels(y, trials, spec["n_perm"], seed=spec["seed"])])
    out.update(n_perm=int(spec["n_perm"]), null_mean=float(null.mean()), null_sd=float(null.std()),
               null_q95=float(np.quantile(null, 0.95)), p=float((1 + np.sum(null >= sdx_obs - 1e-12)) / (1 + len(null))),
               null=json.dumps([round(float(v), 6) for v in null]), seconds=time.time() - t0)
    d = L.EXP_ROOT / "perm"
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([out]).to_parquet(d / f"{spec['subject']}_{spec['cfg']['name']}.parquet", index=False)
    vol.commit()
    print({k: v for k, v in out.items() if k != "null"}, flush=True)
    return {k: v for k, v in out.items() if k != "null"}


def specs_perm(n_perm=200) -> list[dict]:
    S = []
    for i, s in enumerate(SUBJECTS):
        for j, cfg in enumerate((cfg_all(), cfg_std("SPEECH8", SPEECH8))):
            S.append({"subject": s, "cfg": cfg, "n_perm": n_perm, "seed": 1000 + 10 * i + j, "check_sdx_perm": s == "sub-01"})
    return S


UGR_WIN = [2.25, 3.25]  # inside the go period for every ISI jitter (go on 1.75-2.25 s, off 3.25-3.75 s)


def specs_ugr(subs) -> list[dict]:
    S = []
    q_ptbd = "contrast in ['PT', 'BD'] and not is_practice"
    q_syl = "stim_set == 'syllables' and place in ['labial', 'coronal'] and not is_practice"
    cfgs = [cfg_all(), cfg_spread(8), cfg_std("SPEECH8", SPEECH8), cfg_std("PILOT5", PILOT5)]
    for s in subs:
        ss = s.replace("-", "")
        for blk, cond, q in (("ugrPTBD", "imagined", q_ptbd), ("ugrSYL", "imagined", q_syl), ("ugrSYL_overt", "overt", q_syl)):
            sp = _spec(f"{blk}__{s}", "ugr_mindvoice", s, cond, UGR_WIN, cfgs, decs(CHEAP), split="contig5_gap1", task="place",
                       save={f"{c}|riemann_ts_lr": f"ugr_{blk}_{c}_riemann_{ss}" for c in ("all", "SPEECH8")} if blk != "ugrSYL_overt" else None)
            sp["query"] = q
            S.append(sp)
    return S


# ----------------------------------------------------------------------------- orchestration
@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=6 * 3600)
def orchestrate(stage: str, only: str = "") -> dict:
    import json
    from pathlib import Path

    log = Path(EXP) / "logs"
    log.mkdir(parents=True, exist_ok=True)
    if stage == "main":
        specs = specs_main()
        if only:
            specs = [s for s in specs if s["cell_id"].split("__")[0] in only.split(",")]
        hs = [(sp, (cell_m if sp["ds"] == DS else cell_s).spawn(sp)) for sp in specs]
        errs = []
        for sp, h in hs:
            try:
                h.get()
            except Exception as e:  # noqa: BLE001
                errs.append({"cell": sp["cell_id"], "err": repr(e)[:500]})
    elif stage == "perm":
        specs = specs_perm()
        hs = [(sp, perm_job.spawn(sp)) for sp in specs]
        errs = []
        for sp, h in hs:
            try:
                h.get()
            except Exception as e:  # noqa: BLE001
                errs.append({"cell": f"{sp['subject']}_{sp['cfg']['name']}", "err": repr(e)[:500]})
    elif stage == "ugr":
        from sdx import data

        subs = sorted(data.select("ugr_mindvoice", conditions=["imagined"])["subject"].astype(str).unique())
        specs = specs_ugr(subs)
        hs = [(sp, cell_s.spawn(sp)) for sp in specs]
        errs = []
        for sp, h in hs:
            try:
                h.get()
            except Exception as e:  # noqa: BLE001
                errs.append({"cell": sp["cell_id"], "err": repr(e)[:500]})
    else:
        raise ValueError(stage)
    (log / f"{stage}_errors.json").write_text(json.dumps(errs, indent=1))
    vol.commit()
    print(f"{stage}: {len(specs)} jobs, {len(errs)} errors", errs[:5], flush=True)
    return {"n": len(specs), "errors": errs}


@app.local_entrypoint()
def launch(stage: str = "main", only: str = ""):
    print(orchestrate.remote(stage, only))


# ----------------------------------------------------------------------------- summary
@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "timeout": 3600})
def summarize() -> dict:
    """Group tables, primary family, contrasts, permutation family and fusion curves -> summary/*.csv."""
    import glob
    import json

    import numpy as np
    import pandas as pd

    from sdx import stats

    L = _lib()
    vol.reload()
    R = L.EXP_ROOT
    out = R / "summary"
    out.mkdir(parents=True, exist_ok=True)
    pooled = pd.concat([pd.read_parquet(f) for f in glob.glob(f"{R}/cells/*.pooled.parquet")], ignore_index=True)
    pooled["block"] = pooled["cell_id"].str.split("__").str[0]
    pooled.drop(columns=[c for c in ("traceback",) if c in pooled]).to_csv(out / "pooled_all.csv", index=False)
    ok = pooled[pooled["status"] == "ok"].copy()
    # curveA cells of one subject never share a (config, decoder); dedupe defensively anyway
    ok = ok.drop_duplicates(["block", "subject", "config", "decoder", "task"], keep="last")
    rows = []
    for (b, cfg, dec, task), g in ok.groupby(["block", "config", "decoder", "task"]):
        sl = stats.subject_level(g["info_bits"].to_numpy())
        su = stats.subject_level((np.log2(g["n_classes"]) - g["ce_bits"]).to_numpy())
        unif = {"unif_mean": su["mean"], "unif_ci_low": su["ci_low"], "unif_ci_high": su["ci_high"], "unif_p": su["p_signflip"],
                "unif_upper95": su["upper95"], "prior_vs_unif": float((np.log2(g["n_classes"]) - g["prior_ce_bits"]).mean())}
        rows.append({**unif, "block": b, "config": cfg, "decoder": dec, "task": task, "n_channels": int(g["n_channels"].iloc[0]),
                     "n_subj": sl["n"], "info_mean": sl["mean"], "ci_low": sl["ci_low"], "ci_high": sl["ci_high"],
                     "p_signflip": sl["p_signflip"], "upper95": sl["upper95"], "bal_acc": g["bal_acc"].mean(),
                     "bal_acc_sd": g["bal_acc"].std(), "acc": g["acc"].mean(), "chance": 1.0 / g["n_classes"].iloc[0],
                     "ece": g["ece"].mean()})
    grp = pd.DataFrame(rows)
    grp["q_bh_block"] = np.nan
    for b, ix in grp.groupby("block").groups.items():
        m = grp.loc[ix, "decoder"] != "prior"
        ii = grp.loc[ix][m].index
        if len(ii):
            grp.loc[ii, "q_bh_block"] = stats.bh_fdr(grp.loc[ii, "p_signflip"].to_numpy())
    grp.to_csv(out / "group.csv", index=False)

    # primary family
    def subj(block, cfg, dec="riemann_ts_lr"):
        g = ok[(ok.block == block) & (ok.config == cfg) & (ok.decoder == dec)]
        return g.set_index("subject")["info_bits"]

    prim = {"all128": subj("curveA", "all"), "SPEECH8": subj("curveA", "SPEECH8"), "PILOT5": subj("curveA", "PILOT5"),
            "SPEECH8-emu": subj("emu", "SPEECH8emu")}
    pr = []
    for k, v in prim.items():
        sl = stats.subject_level(v.to_numpy())
        ba = ok[(ok.decoder == "riemann_ts_lr") & (((ok.block == "curveA") & (ok.config == {"all128": "all"}.get(k, k)))
                                                   | ((ok.block == "emu") & (ok.config == "SPEECH8emu") & (k == "SPEECH8-emu")))]["bal_acc"]
        pr.append({"config": k, **{kk: sl[kk] for kk in ("n", "mean", "ci_low", "ci_high", "p_signflip", "upper95")},
                   "bal_acc": float(ba.mean()) if len(ba) else np.nan, "per_subject": json.dumps(v.round(4).to_dict())})
    pr = pd.DataFrame(pr)
    pr["p_holm"] = stats.holm(pr["p_signflip"].to_numpy())
    pr.to_csv(out / "primary.csv", index=False)
    con = []
    for a, b in (("all128", "SPEECH8"), ("SPEECH8", "PILOT5"), ("SPEECH8", "SPEECH8-emu")):
        d = (prim[a] - prim[b]).dropna()
        sl = stats.subject_level(d.to_numpy())
        sl_neg = stats.subject_level(-d.to_numpy())
        p2 = min(1.0, 2 * min(sl["p_signflip"], sl_neg["p_signflip"]))
        con.append({"contrast": f"{a} - {b}", "n": sl["n"], "mean": sl["mean"], "ci_low": sl["ci_low"], "ci_high": sl["ci_high"],
                    "p_two_sided": p2})
    con = pd.DataFrame(con)
    con["p_holm"] = stats.holm(con["p_two_sided"].to_numpy())
    con.to_csv(out / "contrasts.csv", index=False)

    # paired per-decoder degradation (exploratory)
    dg = []
    for dec in CHEAP[1:]:
        for small in ("spread8", "SPEECH8"):
            d = (subj("curveA", "all", dec) - subj("curveA", small, dec)).dropna()
            if len(d):
                sl = stats.subject_level(d.to_numpy())
                dg.append({"decoder": dec, "contrast": f"all - {small}", "mean": sl["mean"], "ci_low": sl["ci_low"], "ci_high": sl["ci_high"]})
    pd.DataFrame(dg).to_csv(out / "degradation.csv", index=False)

    # permutations
    pf = sorted(glob.glob(f"{R}/perm/*.parquet"))
    if pf:
        pm = pd.concat([pd.read_parquet(f) for f in pf], ignore_index=True)
        pm["q_bh"] = stats.bh_fdr(pm["p"].to_numpy())
        pm["p_holm"] = stats.holm(pm["p"].to_numpy())
        pm.drop(columns=["null"]).to_csv(out / "perm.csv", index=False)

    # fusion (S6)
    fr = []
    for f in sorted(glob.glob(f"{R}/preds/*.predictions.parquet")):
        name = f.split("/")[-1].replace(".predictions.parquet", "")
        p = pd.read_parquet(f)
        cfg, subj_ = name.rsplit("_riemann_", 1)
        fc = L.fusion_curve(p, ks=(1, 2, 4, 8), n_draws=200, group_cols=("fold",), seed=0)
        for r in fc.to_dict("records"):
            fr.append({"set": cfg, "subject": subj_, **r})
    fr = pd.DataFrame(fr)
    fr.to_csv(out / "fusion_subject.csv", index=False)
    fg = []
    for (st, k), g in fr.groupby(["set", "k"]):
        sl = stats.subject_level(g["info_k"].to_numpy())
        T = 5.0 if st.startswith("feis") else 4.5
        fg.append({"set": st, "k": k, "n": sl["n"], "info_k": sl["mean"], "ci_low": sl["ci_low"], "ci_high": sl["ci_high"],
                   "p_signflip": sl["p_signflip"], "upper95": sl["upper95"], "bits_per_min_T": sl["mean"] * 60 / (k * T),
                   "bits_per_min_alt": sl["mean"] * 60 / (k * (22.0 if st.startswith("feis") else 6.5))})
    pd.DataFrame(fg).to_csv(out / "fusion_group.csv", index=False)
    vol.commit()
    errs = pooled[pooled["status"] != "ok"][["cell_id", "config", "decoder", "status"]]
    return {"n_ok": int(len(ok)), "n_err": int(len(errs)), "errs": errs.head(20).to_dict("records")}


@app.local_entrypoint()
def summarize_main():
    print(summarize.remote())
