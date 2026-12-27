"""Chisco: nested nuisance vs nuisance + EEG test under leave-one-day-out (exploratory, post hoc).

Plan: written 2026-12-27, before this script was run; summarised in the manuscript (Supplementary S4.5).

    PYTHONPATH=. .venv/bin/modal run experiments/p0_step4_chisco/nested.py            # all subjects, writes results/nested*.csv

Reuses the saved per-trial features of the prespecified audit (/vol/results/p0_step4/feat/<sub>/) and the audit's
classifier, calibration and split code (app.py). No re-ingestion. Billing tag: stage "p0_step4_nested".
Outputs (local): results/nested_paired.csv, results/nested_eta2.csv, results/nested_gfp.csv.
"""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

import modal
import numpy as np

from cloud.common import VOL, app_tags, image, vol

HERE = Path(__file__).resolve().parent
app = modal.App("sd-p0-step4-nested", tags=app_tags("p0_step4_nested"))
img = image.add_local_file(str(HERE / "app.py"), "/root/chisco_audit_app.py")
SUBJECTS = ["sub-01", "sub-02", "sub-03"]
N_PERM = 100


def _audit():
    p = Path("/root/chisco_audit_app.py")
    spec = importlib.util.spec_from_file_location("chisco_audit_app", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _features(A, subject):
    """Nuisance and EEG feature blocks on the F1 trial set (same exclusions as the prespecified F1 cell)."""
    spec = dict(feat="ts__imagery", label="y")
    tr, eeg, y = A.load_cell_data(subject, spec)
    d = A.FEAT / subject
    import pandas as pd

    full = pd.read_parquet(d / "trials.parquet")
    keep = ~full["bad"].to_numpy()
    eog = np.load(d / "eog__imagery.npy")[keep]
    nuis = np.concatenate([tr[["n_chars"]].to_numpy(float),
                           tr[["run_idx", "trial_in_run", "onset_s", "order_in_session"]].to_numpy(float), eog], 1)
    return tr, nuis.astype(np.float64), np.asarray(eeg, np.float64), y


@app.function(image=img, volumes={VOL: vol}, cpu=4.0, memory=8192, timeout=3 * 3600)
def nested(subject: str) -> dict:
    import os

    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from joblib import Parallel, delayed
    from threadpoolctl import threadpool_limits

    from sdx.stats import paired_bits

    t0 = time.time()
    vol.reload()
    A = _audit()
    tr, N, E, y = _features(A, subject)
    splits = A.make_splits(tr, "lodo")
    runs = tr["run_idx"].to_numpy()
    NE = np.concatenate([N, E], 1)
    out = dict(subject=subject, n_trials=int(len(y)), n_nuisance_features=int(N.shape[1]), n_eeg_features=int(E.shape[1]))
    with threadpool_limits(4):
        for clf in ("slda", "lr"):
            Pn, yt, pr, idx = A.run_cv(clf, N, y, splits)
            Pe, yt2, _, idx2 = A.run_cv(clf, NE, y, splits)
            assert (idx == idx2).all() and (yt == yt2).all()
            pb = paired_bits(Pe, Pn, yt, clusters=runs[idx])
            out[clf] = dict(info_nuis=A.score(Pn, yt, pr)["info_bits"], info_nuis_eeg=A.score(Pe, yt, pr)["info_bits"],
                            diff=pb["mean"], ci_low=pb["ci_low"], ci_high=pb["ci_high"], n_clusters=pb["n_clusters"])
            if clf == "slda":
                obs = pb["mean"]
                seeds = np.random.SeedSequence(20261227 + int(subject[-2:])).spawn(N_PERM)

                def one(ss):
                    rng = np.random.default_rng(ss)
                    perm = np.arange(len(y))
                    for r in np.unique(runs):  # circular shift of EEG rows within each block
                        ix = np.flatnonzero(runs == r)
                        if len(ix) > 20:
                            perm[ix] = np.roll(ix, int(rng.integers(10, len(ix) - 10 + 1)))
                    with threadpool_limits(1):
                        Pp, ytp, _, _ = A.run_cv(clf, np.concatenate([N, E[perm]], 1), y, splits)
                    return paired_bits(Pp, Pn, ytp, n_boot=1, clusters=None)["mean"]

                null = np.array(Parallel(n_jobs=4, prefer="threads")(delayed(one)(s) for s in seeds))
                out[clf].update(null_mean=float(null.mean()), null_q95=float(np.quantile(null, 0.95)),
                                p_perm=float((1 + np.sum(null >= obs)) / (1 + len(null))), n_perm=N_PERM)
    # eta^2 of sentence length by category (one-way ANOVA), on the same trials
    L = tr["n_chars"].to_numpy(float)
    grand = L.mean()
    ssb = sum(((y == k).sum() * (L[y == k].mean() - grand) ** 2) for k in np.unique(y))
    out["eta2_length_by_category"] = float(ssb / ((L - grand) ** 2).sum())
    out["secs"] = time.time() - t0
    print(json.dumps(out, default=float))
    return out


@app.function(image=img, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=3600)
def gfp(subject: str) -> dict:
    """Marker-aligned global field power (EEG channels, 1-40 Hz, average reference) of the saved epochs."""
    from scipy.signal import butter, sosfiltfilt

    from sdx import schema

    vol.reload()
    meta = schema.load_meta("chisco")
    trials = schema.load_trials("chisco")
    tr = trials[(trials["subject"] == subject)].sort_values("row")
    if "bad" in tr:
        tr = tr[~tr["bad"].astype(bool)]
    X = schema.load_X("chisco", subject)
    sf, tmin = float(meta["sfreq"]), float(meta["tmin"])
    names, types = meta["ch_names"], meta["ch_types"]
    eeg = [i for i, (c, t) in enumerate(zip(names, types)) if t == "eeg" and c != "Cz"]
    sos = butter(4, [1, 40], btype="band", fs=sf, output="sos")
    acc, n = None, 0
    rows = tr["row"].to_numpy()
    for s in range(0, len(rows), 400):
        x = sosfiltfilt(sos, np.asarray(X[rows[s:s + 400]][:, eeg], np.float64), axis=-1)
        x -= x.mean(1, keepdims=True)
        acc = x.sum(0) if acc is None else acc + x.sum(0)
        n += len(x)
    erp = acc / n
    g = erp.std(0)
    times = tmin + np.arange(len(g)) / sf
    return dict(subject=subject, times=times.tolist(), gfp=g.tolist(), n_trials=int(n), tmin=tmin, sfreq=sf)


@app.local_entrypoint()
def main():
    import csv

    res = list(nested.map(SUBJECTS))
    out = HERE / "results"
    with open(out / "nested_paired.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subject", "clf", "n_trials", "info_nuisance", "info_nuisance_eeg", "diff", "ci_low", "ci_high",
                    "n_clusters", "null_mean", "null_q95", "p_perm", "n_perm"])
        for r in res:
            for clf in ("slda", "lr"):
                c = r[clf]
                w.writerow([r["subject"], clf, r["n_trials"], c["info_nuis"], c["info_nuis_eeg"], c["diff"], c["ci_low"],
                            c["ci_high"], c["n_clusters"], c.get("null_mean", ""), c.get("null_q95", ""), c.get("p_perm", ""),
                            c.get("n_perm", "")])
    with open(out / "nested_eta2.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subject", "n_trials", "eta2_length_by_category"])
        for r in res:
            w.writerow([r["subject"], r["n_trials"], r["eta2_length_by_category"]])
    G = list(gfp.map(SUBJECTS))
    with open(out / "nested_gfp.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subject", "time_s", "gfp_uV", "n_trials"])
        for g in G:
            for t, v in zip(g["times"], g["gfp"]):
                w.writerow([g["subject"], round(t, 4), v, g["n_trials"]])
    print("wrote", out)
