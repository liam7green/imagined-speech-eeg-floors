"""X6 phase 2: frozen foundation-model embeddings on imagined speech (ds003626, FEIS).

Models (chosen from phase 1 at 8/5 channels and CPU cost): eegdino_small, guetschel2026.
Features = frozen embeddings (mean / concat pooling) -> sdx flat_lr; baseline = riemann_ts_lr on the
same X (identical trials, folds, labels). Embeddings are per-trial and label-free (rule 4).

    PYTHONPATH=. .venv/bin/modal run --detach experiments/x6_foundation/speech.py            # run all
    PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/speech.py::summarize          # tables
Writes /vol/results/x6_foundation/speech/{preds/*.parquet, subj/*.json, summary.json}.
"""

from __future__ import annotations

import modal

from cloud.common import CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

image = with_local(base_image.env({"HF_XET_CACHE": "/tmp/hf_xet", "HF_HUB_DISABLE_XET": "1"}))
app = modal.App("sd-x6-speech", tags=app_tags("x6"))

OUT = f"{VOL}/results/x6_foundation/speech"
DS = "ds003626"
DS_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 11)]
FEIS_SUBJECTS = [f"{i:02d}" for i in range(1, 22)]
SPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
PILOT5 = ["FC5", "FC6", "C3", "C4", "Cz"]
STD19 = ["Fp1", "Fp2", "F7", "F3", "Fz", "F4", "F8", "T7", "C3", "Cz", "C4", "T8", "P7", "P3", "Pz", "P4", "P8",
         "O1", "O2"]
NP4 = ["F7", "FC5", "T7", "FC6"]
MODELS = ["eegdino_small", "guetschel2026"]
SF, BAND = 125.0, (1.0, 45.0)


def _save(rel, obj):
    import json
    from pathlib import Path

    p = Path(OUT) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, default=str))


def _ft_full(name, ch_names, n_classes):
    """fit_predict for sdx.cross_validate: full fine-tune, early stopping on the last 25% of the
    (chronological) training rows, i.e. a blocked validation split inside the training fold."""
    import numpy as np

    from sdx import foundation as fm
    from sdx.metrics import prior_from_labels

    def fp(Xtr, ytr, Xte):
        nv = max(1, len(ytr) // 4)
        m = fm.finetune(name, Xtr[:-nv], ytr[:-nv], SF, ch_names, X_val=Xtr[-nv:], y_val=ytr[-nv:], mode="full",
                        pooling="mean", epochs=30, patience=6, lr=1e-3, encoder_lr_scale=0.1)
        Pp = m.predict_proba(Xte)
        present = np.unique(ytr[:-nv])
        P = np.tile(prior_from_labels(ytr, n_classes), (len(Xte), 1)) * 1e-3
        P[:, present] = Pp
        return P / P.sum(1, keepdims=True)

    return fp


def _run_cells(ds, subject, X, names, cols_by_montage, trials, folds, tag, ft=()):
    """Evaluate riemann_ts_lr and FM embeddings on identical folds; return summary rows, save preds."""
    import time

    import numpy as np
    import pandas as pd

    from sdx import data, decoders, evaluate
    from sdx import foundation as fm

    y, classes = data.encode_labels(trials["label"])
    rows, preds = [], []

    def run(feat_name, montage, F, dec):
        t0 = time.time()
        model = decoders.decoder_factory(dec, SF) if isinstance(dec, str) else dec
        _, P = evaluate.cross_validate(model, F, y, trials, folds, n_classes=len(classes), classes=classes)
        s = evaluate.pooled_scores(P)
        rows.append(dict(dataset=ds, subject=subject, montage=montage, feature=feat_name, dim=int(np.prod(F.shape[1:])),
                         n_ch=len(cols_by_montage[montage][0]), sec=round(time.time() - t0, 1),
                         **{k: float(s[k]) for k in ("acc", "bal_acc", "info_bits", "ce_bits", "prior_ce_bits")}))
        P = P.assign(montage=montage, feature=feat_name, subject=subject, dataset=ds)
        preds.append(P)

    for montage, (cols, std_names, models) in cols_by_montage.items():
        Xm = np.ascontiguousarray(X[:, cols])
        run("riemann_ts_lr", montage, Xm, "riemann_ts_lr")
        for m in models:
            t0 = time.time()
            pools = ("mean",) if len(cols) > 32 else ("mean", "concat")
            Z = fm.embed(m, Xm, SF, std_names, pooling=pools, batch_size=64)
            emb_s = time.time() - t0
            for p, F in Z.items():
                run(f"{m}:{p}", montage, F[:, :, None], "flat_lr")
                rows[-1]["embed_sec"] = round(emb_s, 1)
        for m in ft if montage in ("speech8", "np4") else ():
            run(f"{m}:ft_full", montage, Xm, _ft_full(m, std_names, len(classes)))
    P = pd.concat(preds, ignore_index=True)
    from pathlib import Path

    Path(f"{OUT}/preds").mkdir(parents=True, exist_ok=True)
    P.to_parquet(f"{OUT}/preds/{tag}.parquet")
    _save(f"subj/{tag}.json", rows)
    vol.commit()
    return rows


@app.function(image=image, volumes={VOL: vol}, max_containers=10, **CPU_M)
def ds_subject(subject: str) -> list[dict]:
    import numpy as np

    from sdx import data, montage, schema, splits
    from sdx import foundation as fm

    meta = schema.load_meta(DS)
    trials = data.select(DS, subjects=[subject], conditions=["imagined"])
    X, info = data.load_epochs(DS, trials, picks="eeg", window=data.resolve_window(meta, [1.0, 3.0]), band=BAND,
                               sfreq=SF, meta=meta)
    pos = {int(mi): c for c, mi in enumerate(info["ch_idx"])}
    cells = {}
    # all: riemann on every EEG channel; guetschel2026 on the channels with a unique nearest 10-05 label
    labs, dist = montage.nearest_std_labels([meta["ch_pos"][i] for i in info["ch_idx"]], return_dist=True)
    best = {}
    for c, (l, d) in enumerate(zip(labs, dist)):
        if l is None:
            continue
        try:
            fm.standardize_ch_names([l])
        except ValueError:
            continue
        if l not in best or d < best[l][1]:
            best[l] = (c, d)
    keep = sorted(best.values())
    fm_cols = [c for c, _ in keep]
    fm_names = [labs[c] for c in fm_cols]
    if len(fm_cols) == X.shape[1]:  # every channel has its own 10-05 label (BioSemi-128: yes)
        cells["all"] = (fm_cols, fm_names, ["guetschel2026"])
    else:
        cells["all"] = (list(range(X.shape[1])), None, [])
        cells["all_fm"] = (fm_cols, fm_names, ["guetschel2026"])
    for name, labels, models in (("std19", STD19, MODELS), ("speech8", SPEECH8, MODELS), ("pilot5", PILOT5, MODELS)):
        try:
            mi, _ = montage.pick_std(meta, labels)
        except ValueError as e:
            print(subject, name, "skipped:", e)
            continue
        cells[name] = ([pos[int(i)] for i in mi], list(labels), models)
    folds = splits.cross_session(trials)
    rows = _run_cells(DS, subject, X, None, cells, trials, folds, f"ds003626_{subject}", ft=("eegdino_small",))
    for r in rows:
        r["n_trials"], r["mean_map_mm"] = len(trials), float(np.mean([d for _, d in keep]))
    return rows


@app.function(image=image, volumes={VOL: vol}, max_containers=11, **CPU_S)
def feis_subject(subject: str) -> list[dict]:
    from sdx import data, schema, splits

    meta = schema.load_meta("feis")
    trials = data.select("feis", subjects=[subject], conditions=["imagined"])
    X, info = data.load_epochs("feis", trials, picks="eeg", window=data.resolve_window(meta, [1.0, 5.0]), band=BAND,
                               sfreq=SF, meta=meta)
    names = list(info["ch_names"])
    from sdx.foundation import standardize_ch_names

    std = standardize_ch_names(names)
    cells = {"all14": (list(range(len(names))), std, MODELS),
             "np4": ([std.index(c) for c in NP4], NP4, MODELS)}
    folds = splits.contiguous_kfold(trials, n_splits=5, gap=1)
    rows = _run_cells("feis", subject, X, std, cells, trials, folds, f"feis_{subject}", ft=("eegdino_small",))
    for r in rows:
        r["n_trials"] = len(trials)
    return rows


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def smoke() -> dict:
    """Checks the foundation.py patch: SignalJEPA pretrained-channel table, EEGPT vocabulary."""
    import numpy as np

    from sdx import foundation as fm

    out = {}
    for m, chs in (("signaljepa", SPEECH8), ("signaljepa", ["Fp1", "Fz", "Cz"]), ("eegpt", SPEECH8),
                   ("eegpt", ["AF7", "Cz"]), ("labram", SPEECH8)):
        try:
            fm.check_channels(m, chs)
            Z = fm.embed(m, np.random.default_rng(0).normal(0, 20, (4, len(chs), 500)).astype("float32"), SF, chs)
            out[f"{m}:{','.join(chs)}"] = f"ok {Z.shape} sd={float(Z.std()):.3g}"
        except Exception as e:  # noqa: BLE001
            out[f"{m}:{','.join(chs)}"] = f"{type(e).__name__}: {str(e)[:160]}"
    out["signaljepa_supported_of_std19"] = fm.supported_channels("signaljepa", STD19)
    _save("smoke.json", out)
    vol.commit()
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=3600)
def orchestrate() -> int:
    hs = [smoke.spawn()] + [ds_subject.spawn(s) for s in DS_SUBJECTS] + [feis_subject.spawn(s) for s in FEIS_SUBJECTS]
    n = 0
    for h in hs:
        try:
            h.get()
            n += 1
        except Exception as e:  # noqa: BLE001
            print("FAILED", e)
    summarize_remote.remote()
    return n


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=1200)
def summarize_remote() -> dict:
    import glob
    import json

    import numpy as np
    import pandas as pd

    from sdx import stats
    from sdx.evaluate import proba_matrix

    vol.reload()
    rows = sum((json.load(open(f)) for f in sorted(glob.glob(f"{OUT}/subj/*.json"))), [])
    R = pd.DataFrame(rows)
    P = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{OUT}/preds/*.parquet"))], ignore_index=True)
    out = []
    K_OF = {DS: 4, "feis": 16}
    for (ds, mo, ft), g in R.groupby(["dataset", "montage", "feature"]):
        K = K_OF[ds]
        pc = [f"p_{k}" for k in range(K)]
        sl = stats.subject_level(g["info_bits"].to_numpy())
        a = P[(P.dataset == ds) & (P.montage == mo) & (P.feature == ft)]
        # information vs a uniform 1/K reference: immune to train/test prior shift between contiguous folds
        lu = np.log2(np.clip(a[pc].to_numpy(float), 1e-6, 1)[np.arange(len(a)), a["y_true"].to_numpy(int)]) + np.log2(K)
        su = stats.subject_level(pd.Series(lu, index=a.index).groupby(a["subject"].to_numpy()).mean().to_numpy())
        rec = dict(dataset=ds, montage=mo, feature=ft, n_subj=len(g), dim=int(g["dim"].iloc[0]),
                   acc=float(g["acc"].mean()), bal_acc=float(g["bal_acc"].mean()), bits=sl["mean"],
                   bits_lo=sl["ci_low"], bits_hi=sl["ci_high"], p_signflip=sl["p_signflip"], upper95=sl["upper95"],
                   bits_u=su["mean"], bits_u_lo=su["ci_low"], bits_u_hi=su["ci_high"], bits_u_upper95=su["upper95"],
                   embed_sec=float(g["embed_sec"].mean()) if "embed_sec" in g else float("nan"))
        if ft != "riemann_ts_lr":
            b = P[(P.dataset == ds) & (P.montage == mo) & (P.feature == "riemann_ts_lr")]
            m = a.merge(b, on=["subject", "trial_uid"], suffixes=("_a", "_b"))
            pa = m[[c + "_a" for c in pc]].to_numpy(float)
            pb = m[[c + "_b" for c in pc]].to_numpy(float)
            yy = m["y_true_a"].to_numpy(int)
            pr = stats.paired_bits(pa, pb, yy, clusters=m["subject"].to_numpy())
            subj = m["subject"].to_numpy()
            per_s = [float(stats.paired_bits(pa[subj == s], pb[subj == s], yy[subj == s], n_boot=10)["mean"])
                     for s in np.unique(subj)]
            sd = stats.subject_level(per_s)
            rec.update(d_bits_vs_riemann=pr["mean"], d_lo=pr["ci_low"], d_hi=pr["ci_high"],
                       d_subj_p=sd["p_signflip"], n_paired=int(len(m)), baseline=f"riemann_ts_lr@{mo}")
        out.append(rec)
    S = pd.DataFrame(out).sort_values(["dataset", "montage", "bits"], ascending=[True, True, False])
    S.to_csv(f"{OUT}/summary.csv", index=False)
    R.to_csv(f"{OUT}/per_subject.csv", index=False)
    vol.commit()
    return {"summary": S.to_dict("records")}


@app.local_entrypoint()
def main():
    h = orchestrate.spawn()
    print("orchestrate call:", h.object_id)


@app.local_entrypoint()
def summarize():
    import json
    from pathlib import Path

    res = summarize_remote.remote()
    Path("experiments/x6_foundation/speech_summary.json").write_text(json.dumps(res["summary"], indent=1))
    for r in res["summary"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})


@app.local_entrypoint()
def test():
    print(smoke.remote())
    hs = [ds_subject.spawn("sub-01"), feis_subject.spawn("01")]
    for h in hs:
        for r in h.get():
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
