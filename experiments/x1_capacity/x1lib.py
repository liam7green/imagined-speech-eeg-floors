"""X1 helpers (run inside the Modal image; sdx is importable there).

- load_block      : trials + epochs for one subject/condition/window, plain or EEG-8-emulated
- resolve_config  : channel configurations (all, spread-n, random-n, 10-05 montages) -> X columns
- run_cell        : one data block x many (config, decoder) cross-validations -> records, preds
- CachedRiemannPerm: exact-refit permutation test for sdx riemann_ts_lr with cached label-free
                    steps (verified against sdx.evaluate.cross_validate / sdx.stats.permutation_test)
- fusion_curve    : evidence accumulation over k same-class held-out trials

sdx is frozen: nothing here modifies it; private sdx helpers are imported read-only.
"""

from __future__ import annotations

import json
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

EXP_ROOT = Path("/vol/results/x1_capacity")

DS_CLASSES = {
    "ds003626": ["abajo", "arriba", "derecha", "izquierda"],
    "feis": ["ae", "ao", "f", "iy", "k", "m", "n", "ng", "p", "s", "sh", "t", "uw", "v", "z", "zh"],
}
POSTERIOR5 = ["O1", "Oz", "O2", "PO7", "PO8"]
NP_OVERLAP4 = ["F7", "FC5", "T7", "FC6"]  # EEG-8 SPEECH8 labels present on the Emotiv EPOC+


# ----------------------------------------------------------------------------- labels
def task_labels(ds: str, trials: pd.DataFrame, task: str) -> tuple[np.ndarray, list[str]]:
    """Targets for a task. 'word'/'phoneme' = instructed label; 'cv' = consonant vs vowel (FEIS);
    other names = a trials column (e.g. 'place_coarse')."""
    from sdx import data

    if task in ("word", "phoneme", "label"):
        classes = DS_CLASSES.get(ds)
        lab = trials["label"].astype(str)
        if classes is None:
            classes = sorted(lab.unique())
        return data.encode_labels(lab, classes=classes)
    col = {"cv": "segment_class"}.get(task, task)
    lab = trials[col].astype(str)
    return data.encode_labels(lab, classes=sorted(lab.unique()))


# ----------------------------------------------------------------------------- loading
def load_block(
    ds: str,
    subject: str,
    condition: str,
    window,
    band=(1.0, 45.0),
    sfreq: float = 125.0,
    picks="eeg",
    emu: dict | None = None,
    include_bad: bool = False,
    query: str | None = None,
):
    """Load one subject/condition. emu=None -> sdx.data.load_epochs (full-epoch filter, resample,
    crop). emu={'labels', 'ref', 'sfreq', 'noise', 'color', 'seed'} -> sdx.montage.load_emulated on
    the full epoch, then the same band-pass at the emulated rate, then the crop."""
    from sdx import data, montage, schema

    meta = schema.load_meta(ds)
    trials = data.select(ds, subjects=[subject], conditions=[condition], include_bad=include_bad)
    if query:
        trials = trials.query(query)
    if len(trials) == 0:
        raise ValueError(f"no trials for {ds}/{subject}/{condition}")
    win = data.resolve_window(meta, window)
    if emu is None:
        X, info = data.load_epochs(ds, trials, picks=picks, window=win, band=band, sfreq=sfreq, meta=meta)
        info = {k: info[k] for k in ("sfreq", "ch_idx", "ch_names", "times")} | {"emulation": None}
        return X, info, trials, meta
    Xf, einfo = montage.load_emulated(
        ds, trials, labels=list(emu["labels"]), window=None, ref=emu.get("ref", "EXG1"), seed=int(emu.get("seed", 0)),
        target_sfreq=float(emu.get("sfreq", 125.0)), noise_uv_rms=float(emu.get("noise", 0.0)),
        noise_color=emu.get("color", "white"),
    )
    sf = float(einfo["sfreq"])
    if band is not None:
        Xf = data.filter_epochs(Xf, sf, band)
    X, times = data.crop_epochs(Xf, einfo["times"], win)
    names = list(einfo["ch_names"])
    info = {
        "sfreq": sf,
        "ch_idx": [meta["ch_names"].index(c) for c in names],
        "ch_names": names,
        "times": times,
        "emulation": {k: (v if np.isscalar(v) or v is None else str(v)) for k, v in einfo.items()
                      if k in ("ref", "lsb_uv", "clip_fraction", "highpass", "noise_uv_rms", "noise_color", "gain")}
        | {"pick_dist_mm": einfo.get("pick_dist_mm"), "steps": einfo.get("steps")},
    }
    return np.ascontiguousarray(X, dtype=np.float32), info, trials, meta


def resolve_config(meta: dict, info: dict, cfg: dict) -> list[int]:
    """Column indices into X (whose channels are info['ch_idx'] meta indices) for a config.

    kinds: all | spread (n, seed) | random (n, n_draws, draw, seed) | std (labels) | names (names)
    """
    from sdx import montage

    pos = {int(mi): p for p, mi in enumerate(info["ch_idx"])}
    kind = cfg["kind"]
    if kind == "all":
        return list(range(len(info["ch_idx"])))
    if kind == "spread":
        mi = montage.spread_subset(meta, int(cfg["n"]), seed=int(cfg.get("seed", 0)))
    elif kind == "random":
        draws = montage.random_subsets(meta, int(cfg["n"]), int(cfg["n_draws"]), seed=int(cfg.get("seed", 0)))
        mi = draws[int(cfg["draw"])]
    elif kind == "std":
        mi, _ = montage.pick_std(meta, list(cfg["labels"]))
    elif kind == "names":
        mi = [meta["ch_names"].index(c) for c in cfg["names"]]
    else:
        raise ValueError(f"unknown config kind {kind!r}")
    missing = [i for i in mi if int(i) not in pos]
    if missing:
        raise ValueError(f"config {cfg} needs channels not loaded: {[meta['ch_names'][i] for i in missing]}")
    return [pos[int(i)] for i in mi]


def make_folds(trials: pd.DataFrame, split: str):
    from sdx import splits

    if split == "cross_session":
        return splits.cross_session(trials)
    if split == "loro":
        return splits.leave_one_run_out(trials)
    if split.startswith("contig"):  # contig5_gap1
        parts = split.replace("contig", "").split("_gap")
        return splits.contiguous_kfold(trials, n_splits=int(parts[0]), gap=int(parts[1]) if len(parts) > 1 else 0)
    raise ValueError(f"unknown split {split!r}")


# ----------------------------------------------------------------------------- one cell
def _peak_rss_mb() -> float:
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def run_cell(spec: dict) -> list[dict]:
    """Run every (config, decoder) of one data block; write results to the volume incrementally.

    spec: cell_id, ds, subject, condition, window, band, sfreq, split, task, emu (optional),
          picks (optional), configs [{name, kind, ...}], decoders [{name, select_k?, kw?}],
          save_preds_as (optional {config|decoder: name}) for headline prediction files.
    Returns pooled summary rows (plain python).
    """
    from sdx import decoders, evaluate, results

    t_start = time.time()
    cell = spec["cell_id"]
    out_dir = EXP_ROOT / "cells"
    out_dir.mkdir(parents=True, exist_ok=True)
    band = tuple(spec["band"]) if spec.get("band") else None
    X, info, trials, meta = load_block(
        spec["ds"], spec["subject"], spec["condition"], spec["window"], band=band, sfreq=spec.get("sfreq", 125.0),
        picks=spec.get("picks", "eeg"), emu=spec.get("emu"), query=spec.get("query"),
    )
    y, classes = task_labels(spec["ds"], trials, spec.get("task", "word"))
    K = len(classes)
    folds = make_folds(trials, spec["split"])
    sf = float(info["sfreq"])
    t_load = time.time() - t_start
    pooled_rows, fold_rows, pred_frames = [], [], []
    common = dict(
        experiment="x1_capacity", dataset=spec["ds"], subject=spec["subject"], condition=spec["condition"],
        split=spec["split"], window=json.dumps(list(spec["window"]) if not isinstance(spec["window"], str) else spec["window"]),
        sfreq=sf, emulation=json.dumps(info.get("emulation"), default=str), n_classes=K,
    )
    for cfg in spec["configs"]:
        try:
            cols = resolve_config(meta, info, cfg)
        except Exception as e:  # noqa: BLE001
            pooled_rows.append({**common, "cell_id": cell, "config": cfg["name"], "decoder": None, "status": f"config error: {e!r}"})
            continue
        Xc = np.ascontiguousarray(X[:, cols])
        ch_names = [info["ch_names"][c] for c in cols]
        for dec in spec["decoders"]:
            dname = dec["name"]
            label = dec.get("label", dname + (f"+sel{dec['select_k']}" if dec.get("select_k") else ""))
            t0 = time.time()
            row = {**common, "cell_id": cell, "config": cfg["name"], "config_kind": cfg["kind"], "n_channels": len(cols),
                   "channels": json.dumps(ch_names), "decoder": label, "base_decoder": dname, "task": spec.get("task", "word"),
                   "n_trials": int(len(y))}
            try:
                factory = decoders.decoder_factory(dname, sf, select_k=dec.get("select_k"), **(dec.get("kw") or {}))
                recs, preds = evaluate.cross_validate(factory, Xc, y, trials, folds, n_classes=K, classes=classes)
                pooled = evaluate.pooled_scores(preds)
                row.update({k: pooled[k] for k in ("n", "acc", "bal_acc", "top2", "ce_bits", "prior_ce_bits", "info_bits", "ece")})
                row.update(status="ok", fold_info_mean=float(np.mean([r["info_bits"] for r in recs])),
                           seconds=time.time() - t0)
                for r in recs:
                    fold_rows.append(results.make_record(**{k: v for k, v in common.items()}, **{
                        k: r.get(k) for k in ("fold", "n_train", "n_test", "acc", "bal_acc", "ce_bits", "prior_ce_bits", "info_bits", "ece")
                    }, decoder=label, montage=cfg["name"], n_channels=len(cols), notes=cell, test_group=r.get("test_group"),
                        fit_seconds=r.get("fit_seconds"), task=spec.get("task", "word")))
                p = preds.copy()
                p["config"], p["decoder"], p["cell_id"], p["task"] = cfg["name"], label, cell, spec.get("task", "word")
                p["condition"], p["window"], p["dataset"] = spec["condition"], common["window"], spec["ds"]
                pred_frames.append(p)
                sp = (spec.get("save_preds_as") or {}).get(f"{cfg['name']}|{label}")
                if sp:
                    ppath = results.write_predictions(
                        preds, "preds", sp, root=EXP_ROOT, dataset=spec["ds"], decoder=label, montage=cfg["name"],
                        condition=spec["condition"], window=common["window"], split=spec["split"], task=spec.get("task", "word"),
                        channels=ch_names, emulation=common["emulation"],
                    )
                    row["preds_file"] = str(ppath)
            except Exception as e:  # noqa: BLE001
                row.update(status=f"error: {e!r}", traceback=traceback.format_exc()[-2000:], seconds=time.time() - t0)
            pooled_rows.append(row)
            print(f"[{cell}] {cfg['name']:>12s} {label:>22s} {row.get('status')} {row.get('seconds', 0):.1f}s", flush=True)
    meta_row = {"cell_id": cell, "load_seconds": t_load, "total_seconds": time.time() - t_start, "peak_rss_mb": _peak_rss_mb()}
    for r in pooled_rows:
        r.update(meta_row)
    pd.DataFrame(pooled_rows).to_parquet(out_dir / f"{cell}.pooled.parquet", index=False)
    if fold_rows:
        results.records_frame(fold_rows).to_parquet(out_dir / f"{cell}.folds.parquet", index=False)
    if pred_frames:
        pp = pd.concat(pred_frames, ignore_index=True)
        pp.attrs = {}
        (EXP_ROOT / "cellpreds").mkdir(parents=True, exist_ok=True)
        pp.to_parquet(EXP_ROOT / "cellpreds" / f"{cell}.parquet", index=False)
    return [{k: (v if (v is None or isinstance(v, (str, int, float, bool))) else str(v)) for k, v in r.items()} for r in pooled_rows]


# ----------------------------------------------------------------------------- permutation test
def _project(Ftr: np.ndarray, *others: np.ndarray, rtol: float = 1e-10):
    """Rotate features onto the row space of Ftr (thin SVD). An L2-penalized LR with unpenalized
    intercept has its optimum in that row space, and L-BFGS started at 0 stays there, so fitting
    on the rotated (rank <= n) features is the same problem at a fraction of the cost."""
    if Ftr.shape[1] <= Ftr.shape[0]:
        return (Ftr, *others)
    _, s, Vt = np.linalg.svd(Ftr, full_matrices=False)
    keep = s > rtol * s[0]
    V = Vt[keep].T
    return (Ftr @ V, *[o @ V for o in others])


class CachedRiemannPerm:
    """Exact refit of sdx `riemann_ts_lr` (defaults) for many label vectors on fixed X and folds.

    Label-free steps - per-trial OAS covariances, tangent-space reference mean, standardization -
    depend only on the training rows, so they are computed once per (outer, inner) fold. All
    label-dependent steps (alpha selection by inner contiguous CV log-loss, final LR, temperature)
    are refitted for every label vector, mirroring sdx.decoders._FeatureLR line by line.
    """

    def __init__(self, X: np.ndarray, folds, sfreq: float, K: int, project: bool = True):
        from sklearn.preprocessing import StandardScaler

        from sdx import decoders

        proto = decoders.make_decoder("riemann_ts_lr", sfreq)
        self.alphas = sorted(float(a) for a in np.atleast_1d(proto.alphas))
        self.n_inner, self.max_iter, self.K = int(proto.n_inner), int(proto.max_iter), int(K)
        fx = proto._extractor()
        t0 = time.time()
        Z = fx.pre(np.asarray(X))
        self.folds = []
        for split in folds:
            tr, te = np.asarray(split[0], int), np.asarray(split[1], int)
            Ztr = Z[tr]
            inner = []
            for itr, iva in decoders.contiguous_folds(len(tr), self.n_inner):
                post = fx.make_post()
                post.fit(Ztr[itr])
                a, b = post.transform(Ztr[itr]), post.transform(Ztr[iva])
                sc = StandardScaler().fit(a)
                a, b = sc.transform(a), sc.transform(b)
                if project:
                    a, b = _project(a, b)
                inner.append((itr, iva, a, b))
            post = fx.make_post()
            post.fit(Ztr)
            F, Fte = post.transform(Ztr), post.transform(Z[te])
            sc = StandardScaler().fit(F)
            F, Fte = sc.transform(F), sc.transform(Fte)
            if project:
                F, Fte = _project(F, Fte)
            self.folds.append((tr, te, inner, F, Fte))
        self.cache_seconds = time.time() - t0

    def predict(self, y: np.ndarray):
        """Held-out probabilities (n_test_total, K), priors and test indices for labels y."""
        import warnings

        from sklearn.exceptions import ConvergenceWarning

        from sdx.decoders import _lr, _temper
        from sdx.metrics import clip_probs, expand_proba, fit_temperature, prior_from_labels

        y = np.asarray(y, int)
        Ps, prs, tes = [], [], []
        for tr, te, inner, F, Fte in self.folds:
            ytr = y[tr]
            classes = np.unique(ytr)
            codes = np.searchsorted(classes, ytr)
            k = len(classes)
            prior_k = prior_from_labels(codes, k)
            if k < 2:
                P = np.ones((len(te), 1))
            else:
                oof = [np.zeros((len(codes), k)) for _ in self.alphas]
                for itr, iva, a, b in inner:
                    prior = prior_from_labels(codes[itr], k)
                    if len(np.unique(codes[itr])) < 2:
                        for o in oof:
                            o[iva] = prior
                        continue
                    for ai, al in enumerate(self.alphas):
                        with warnings.catch_warnings():
                            warnings.simplefilter("ignore", ConvergenceWarning)
                            lr = _lr(al, self.max_iter).fit(a, codes[itr])
                        oof[ai][iva] = expand_proba(lr.predict_proba(b), lr.classes_, k, prior)
                r = np.arange(len(codes))
                losses = np.array([np.mean(-np.log(clip_probs(o)[r, codes])) for o in oof])
                best = int(np.flatnonzero(losses <= losses.min() + 1e-9).max())
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", ConvergenceWarning)
                    lr = _lr(self.alphas[best], self.max_iter).fit(F, codes)
                T = fit_temperature(np.log(clip_probs(oof[best])), codes)
                P = expand_proba(lr.predict_proba(Fte), lr.classes_, k, prior_k)
                P = np.asarray(_temper(P, T), float)
                P = P / P.sum(axis=1, keepdims=True)
            P = expand_proba(P, classes, self.K, prior_from_labels(ytr, self.K))
            Ps.append(P)
            prs.append(np.broadcast_to(prior_from_labels(ytr, self.K), P.shape))
            tes.append(te)
        return np.concatenate(Ps), np.concatenate(prs), np.concatenate(tes)

    def score(self, y: np.ndarray, metric: str = "info_bits") -> float:
        from sdx.metrics import scores

        P, pr, te = self.predict(y)
        return float(scores(np.asarray(y, int)[te], P, pr)[metric])


def permuted_labels(y, trials, n_perm: int, seed: int = 0, permute_within="run"):
    """The exact label vectors sdx.stats.permutation_test would use (same seeds and blocks)."""
    from sdx import splits, stats

    blocks = stats.block_ids(trials, permute_within)
    groups = splits.trial_groups(trials)
    seeds = np.random.SeedSequence(seed).spawn(n_perm)
    for ss in seeds:
        yield stats.permute_labels(np.asarray(y), blocks, groups, np.random.default_rng(ss))


# ----------------------------------------------------------------------------- fusion
def fuse_bits(P_list, prior_list, y_true: int, prior_ref) -> float:
    """log2 posterior(true) - log2 prior_ref(true) after naive-Bayes fusion of R posteriors, each
    produced under its own training prior (equals sdx.metrics.fuse_trials when priors are equal)."""
    from sdx.metrics import clip_probs, softmax

    pr = clip_probs(np.asarray(prior_ref, float))
    logp = np.log(pr) + sum(np.log(clip_probs(P)) - np.log(clip_probs(q)) for P, q in zip(P_list, prior_list))
    post = softmax(logp)
    return float(np.log2(clip_probs(post)[y_true]) - np.log2(pr[y_true]))


def fusion_curve(preds: pd.DataFrame, ks=(1, 2, 4, 8), n_draws: int = 200, group_cols=("session",), seed: int = 0) -> pd.DataFrame:
    """Evidence accumulation within (group, class) cells of one subject's held-out predictions.

    For each k, n_draws random k-subsets (without replacement) per cell; per-cell mean bits are
    combined with weights = cell size, so info(1) equals the pooled per-trial info_bits.
    Returns rows: k, info_k, n_cells_used, n_trials_used.
    """
    from sdx.evaluate import proba_matrix
    from sdx.metrics import fuse_trials, true_class_bits

    rng = np.random.default_rng(seed)
    P = proba_matrix(preds, "p_")
    PR = proba_matrix(preds, "prior_")
    y = preds["y_true"].to_numpy(int)
    gkey = preds[list(group_cols)].astype(str).agg("|".join, axis=1).to_numpy() if group_cols else np.zeros(len(y), str)
    out = []
    for k in ks:
        tot, wsum, ncell, ntr = 0.0, 0.0, 0, 0
        for g in pd.unique(gkey):
            for c in np.unique(y):
                rows = np.flatnonzero((gkey == g) & (y == c))
                n = len(rows)
                if n < k:
                    continue
                if k == 1:
                    vals = true_class_bits(y[rows], P[rows], PR[rows])
                else:
                    vals = []
                    same_prior = np.allclose(PR[rows], PR[rows][0])
                    for _ in range(n_draws):
                        pick = rng.choice(rows, size=k, replace=False)
                        if same_prior:
                            post = fuse_trials([P[i : i + 1] for i in pick], PR[pick[0]])
                            vals.append(float(true_class_bits([c], post, PR[pick[0]][None])[0]))
                        else:
                            vals.append(fuse_bits([P[i] for i in pick], [PR[i] for i in pick], c, PR[rows].mean(0)))
                tot += n * float(np.mean(vals))
                wsum += n
                ncell += 1
                ntr += n
        out.append({"k": int(k), "info_k": tot / wsum if wsum else float("nan"), "n_cells": ncell, "n_trials": ntr})
    return pd.DataFrame(out)
