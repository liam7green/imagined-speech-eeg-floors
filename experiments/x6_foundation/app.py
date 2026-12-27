"""X6 (preparation): frozen EEG foundation-model embeddings vs classical decoders at 8 channels.

Sanity benchmark on PhysioNet EEGMMIDB (mne.datasets.eegbci), subjects 1-30:
  (a) eyes open (run 1) vs eyes closed (run 2): 4-s windows;
  (b) left vs right fist motor imagery (runs 4, 8, 12): 0-4 s after cue.
Device emulation: linked T9/T10 reference (ear-clip proxy), 60 Hz notch, 1 Hz high-pass, 125 Hz.
Montages: m8 = F7 FC5 T7 C3 CP5 FC6 C4 Cz (candidate speech montage), m5 = pilot FC5 FC6 C3 C4 Cz,
m62 = all channels except the T9/T10 reference pair (dense reference).
Features: frozen embeddings (sdx.foundation, pooling mean|concat), log band power, Riemannian
tangent space (8-30 Hz OAS covariances). Classifier: standardised L2 logistic regression, C chosen
by inner blocked CV on log-loss. Splits: within-subject blocked (EO/EC: temporal halves;
MI: leave-one-run-out) and cross-subject (5-fold GroupKFold over subjects, per-subject
label-free feature standardisation / Riemannian re-centring).

Run from the project root:
  PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/app.py::prep
  PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/app.py::features
  PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/app.py::evaluate
  .venv/bin/python experiments/x6_foundation/summarize.py
"""

from __future__ import annotations

import modal

from cloud.common import CPU_L, CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

# hf_xet keeps a log file open under $HF_HOME/xet/logs, which makes vol.commit() fail
# ("open files preventing the operation"); keep xet state off the volume and use plain HTTP.
image = with_local(base_image.env({"HF_XET_CACHE": "/tmp/hf_xet", "HF_HUB_DISABLE_XET": "1"}))
app = modal.App("sd-x6-foundation", tags=app_tags("x6"))

SUBJECTS = list(range(1, 31))
RUNS = {"eo": 1, "ec": 2, "mi": [4, 8, 12]}
SFREQ = 125.0
WIN = 500  # 4 s at 125 Hz
M8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
M5 = ["FC5", "FC6", "C3", "C4", "Cz"]
REF = ["T9", "T10"]
EXP = f"{VOL}/results/x6_foundation"

# (model, montage) pairs embedded on CPU (2 physical cores). GPU functions are unavailable in this
# workspace (Modal: "add a payment method to use T4"), so the slow encoders run at m8 only.
CPU_JOBS = [(m, "m8") for m in ["labram", "cbramod", "eegpt", "biot", "reve_base", "luna_base", "eegdino_small",
                                 "signaljepa", "guetschel2026", "axon", "steegformer_small"]]
CPU_JOBS += [(m, "m5") for m in ["labram", "cbramod", "biot", "luna_base", "eegdino_small", "signaljepa",
                                 "guetschel2026", "reve_base"]]
CPU_JOBS += [(m, "m62") for m in ["labram", "cbramod", "biot", "luna_base", "signaljepa", "guetschel2026"]]
CPU_JOBS += [("zuna", "m8")]  # ~1.3 s/epoch on 2 cores


def _save_json(rel: str, obj) -> None:
    """Persist a result on the volume (survives local-client disconnects)."""
    import json
    from pathlib import Path

    p = Path(EXP) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, default=str))
    vol.commit()


def _montage(name: str, ch_names: list[str]) -> list[str]:
    name = name[:-1] if name.endswith("c") else name  # "m8c" = m8 after EOG-proxy regression
    if name == "m8":
        return M8
    if name == "m5":
        return M5
    if name == "m62":
        return [c for c in ch_names if c not in REF]
    raise ValueError(name)


# ----------------------------------------------------------------------------------------
# 1. data
# ----------------------------------------------------------------------------------------
@app.function(image=image, volumes={VOL: vol}, max_containers=6, **CPU_S)
def prep_subject(subject: int) -> dict:
    import json
    from pathlib import Path

    import mne
    import numpy as np
    from mne.datasets import eegbci

    from sdx.foundation import standardize_ch_names

    raw_dir = Path(VOL) / "raw" / "eegbci"
    raw_dir.mkdir(parents=True, exist_ok=True)
    runs = [RUNS["eo"], RUNS["ec"], *RUNS["mi"]]
    files = eegbci.load_data(subject, runs, path=str(raw_dir), update_path=False, verbose=False)
    vol.commit()
    out: dict = {}
    notes = []
    for run, f in zip(runs, files):
        raw = mne.io.read_raw_edf(f, preload=True, verbose=False)
        eegbci.standardize(raw)
        raw.rename_channels(dict(zip(raw.ch_names, standardize_ch_names(raw.ch_names))))
        assert abs(raw.info["sfreq"] - 160.0) < 1e-6, raw.info["sfreq"]
        raw.set_eeg_reference(REF, verbose=False)  # linked T9/T10 ~ ear-clip reference
        raw.notch_filter(60.0, verbose=False)
        raw.filter(1.0, None, verbose=False)  # zero-phase FIR high-pass (device passband 1-62.5 Hz)
        raw.resample(SFREQ, verbose=False)  # anti-aliased to the consumer board rate
        data = raw.get_data(units="uV").astype(np.float32)
        ch_names = list(raw.ch_names)
        if run in (RUNS["eo"], RUNS["ec"]):
            start = int(0.5 * SFREQ)  # skip filter edge
            n_win = min(15, (data.shape[1] - start) // WIN)
            X = np.stack([data[:, start + k * WIN: start + (k + 1) * WIN] for k in range(n_win)])
            out.setdefault("eoec", []).append(
                dict(X=X, y=np.full(n_win, int(run == RUNS["ec"])), block=np.arange(n_win) // 4,
                     run=np.full(n_win, run), onset=(start + np.arange(n_win) * WIN) / SFREQ))
        else:
            ev, _ = mne.events_from_annotations(raw, event_id={"T1": 1, "T2": 2}, verbose=False)
            ev[:, 2] -= 1  # left fist = 0, right fist = 1
            keep = ev[:, 0] + WIN <= data.shape[1]
            if (~keep).any():
                notes.append(f"run {run}: dropped {int((~keep).sum())} truncated trial(s)")
            ev = ev[keep]
            X = np.stack([data[:, s: s + WIN] for s in ev[:, 0]])
            out.setdefault("mi", []).append(
                dict(X=X, y=ev[:, 2], block=np.full(len(ev), RUNS["mi"].index(run)), run=np.full(len(ev), run),
                     onset=ev[:, 0] / SFREQ))
    save = {"ch_names": np.array(ch_names), "sfreq": SFREQ}
    summ = {"subject": subject, "notes": notes}
    for task, parts in out.items():
        for k in ("X", "y", "block", "run", "onset"):
            save[f"{k}_{task}"] = np.concatenate([p[k] for p in parts])
        summ[f"n_{task}"] = int(len(save[f"y_{task}"]))
        summ[f"y_{task}"] = np.bincount(save[f"y_{task}"]).tolist()
        summ[f"median_sd_uV_{task}"] = float(np.median(save[f"X_{task}"].std(-1)))
    p = Path(EXP) / "epochs"
    p.mkdir(parents=True, exist_ok=True)
    np.savez(p / f"S{subject:03d}.npz", **save)
    (p / f"S{subject:03d}.json").write_text(json.dumps(summ))
    vol.commit()
    return summ


def _load_all(montage: str):
    """Concatenate all subjects: X [n, c, 500] uV, plus index arrays."""
    from pathlib import Path

    import numpy as np

    vol.reload()
    Xs, idx = [], {k: [] for k in ("subject", "task", "y", "block", "run")}
    chs = None
    for s in SUBJECTS:
        d = np.load(Path(EXP) / ("epochs_clean" if montage.endswith("c") else "epochs") / f"S{s:03d}.npz")
        names = [str(c) for c in d["ch_names"]]
        chs = _montage(montage, names)
        pick = [names.index(c) for c in chs]
        for task in ("eoec", "mi"):
            X = d[f"X_{task}"][:, pick]
            Xs.append(X)
            idx["subject"].append(np.full(len(X), s))
            idx["task"].append(np.full(len(X), task))
            for k in ("y", "block", "run"):
                idx[k].append(d[f"{k}_{task}"])
    return np.concatenate(Xs), {k: np.concatenate(v) for k, v in idx.items()}, chs


# ----------------------------------------------------------------------------------------
# 2. features
# ----------------------------------------------------------------------------------------
def _embed_core(model: str, montage: str, device: str) -> dict:
    import os
    import resource
    import time
    from pathlib import Path

    import numpy as np
    import torch

    from sdx import foundation as fm

    torch.set_num_threads(int(os.environ.get("SDX_THREADS", "2")))
    X, idx, chs = _load_all(montage)
    ok = fm.supported_channels(model, chs)  # e.g. EEGPT has no trained embedding for AF7/AF8/AFz/Iz
    if ok != chs:
        X = X[:, [chs.index(c) for c in ok]]
        chs = ok
    t0 = time.perf_counter()
    Xp, _ = fm.prepare(model, X[:64], SFREQ, chs)
    model_obj = fm.load(model, chs, Xp.shape[-1], device)  # download/build outside the timed section
    t_load = time.perf_counter() - t0
    fm.embed(model, X[:8], SFREQ, chs, device=device, batch_size=8)  # warm-up
    if device.startswith("cuda"):
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    t1 = time.perf_counter()
    Z = fm.embed(model, X, SFREQ, chs, device=device, batch_size=32, pooling=("mean", "concat"))
    if device.startswith("cuda"):
        torch.cuda.synchronize()
    dt = time.perf_counter() - t1
    t2 = time.perf_counter()
    fm.prepare(model, X, SFREQ, chs)
    dt_prep = time.perf_counter() - t2
    p = Path(EXP) / "emb"
    p.mkdir(parents=True, exist_ok=True)
    np.savez(p / f"{model}__{montage}.npz", Z_mean=Z["mean"], Z_concat=Z["concat"], **idx)
    vol.commit()
    return {
        "model": model, "montage": montage, "device": device, "n_epochs": int(len(X)), "n_chans": len(chs),
        "n_times_model": int(Xp.shape[-1]), "load_s": round(t_load, 1), "embed_s": round(dt, 2),
        "s_per_1000": round(dt / len(X) * 1000, 2), "prep_s_per_1000": round(dt_prep / len(X) * 1000, 2),
        "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 0),
        "gpu_peak_mb": round(torch.cuda.max_memory_allocated() / 2**20, 0) if device.startswith("cuda") else None,
        "params_m": round(sum(q.numel() for q in model_obj.parameters()) / 1e6, 2),
        "loaded_pct": getattr(model_obj, "_sdx_loaded_pct", None),
        "dim_mean": int(Z["mean"].shape[1]), "dim_concat": int(Z["concat"].shape[1]),
        "torch_threads": torch.get_num_threads(),
    }


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def embed_cpu(model: str, montage: str) -> dict:
    try:
        r = _embed_core(model, montage, "cpu")
    except Exception as e:  # noqa: BLE001
        import traceback

        r = {"model": model, "montage": montage, "error": f"{type(e).__name__}: {e}"[:800],
             "tb": traceback.format_exc()[-2000:]}
    _save_json(f"runs/embed__{model}__{montage}.json", r)
    return r


@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def embed_cpu4(model: str, montage: str) -> dict:
    """Same as embed_cpu on 4 physical cores (wall-clock only; timing table uses timing_mem)."""
    import os

    os.environ["SDX_THREADS"] = "4"
    try:
        r = _embed_core(model, montage, "cpu")
    except Exception as e:  # noqa: BLE001
        import traceback

        r = {"model": model, "montage": montage, "error": f"{type(e).__name__}: {e}"[:800],
             "tb": traceback.format_exc()[-2000:]}
    _save_json(f"runs/embed__{model}__{montage}.json", r)
    return r


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def classical(montage: str) -> dict:
    import time
    from pathlib import Path

    import numpy as np
    from pyriemann.estimation import Covariances
    from scipy.signal import butter, sosfiltfilt, welch

    X, idx, chs = _load_all(montage)
    t0 = time.perf_counter()
    f, P = welch(X, fs=SFREQ, nperseg=int(SFREQ), noverlap=int(SFREQ) // 2, axis=-1)
    bands = [(1, 4), (4, 8), (8, 13), (13, 30), (30, 45)]
    bp = np.stack([P[..., (f >= lo) & (f < hi)].mean(-1) for lo, hi in bands], axis=-1)  # [n, c, 5]
    logbp = np.log10(bp + 1e-12).reshape(len(X), -1).astype(np.float32)
    t_bp = time.perf_counter() - t0
    t0 = time.perf_counter()
    sos = butter(4, [8, 30], btype="band", fs=SFREQ, output="sos")
    Xf = sosfiltfilt(sos, X, axis=-1)
    C = Covariances(estimator="oas").fit_transform(Xf.astype(np.float64))
    t_cov = time.perf_counter() - t0
    p = Path(EXP) / "feat"
    p.mkdir(parents=True, exist_ok=True)
    np.savez(p / f"classical__{montage}.npz", logbp=logbp, cov=C.astype(np.float64), **idx)
    vol.commit()
    return {"montage": montage, "n": int(len(X)), "logbp_dim": int(logbp.shape[1]), "cov_shape": list(C.shape[1:]),
            "logbp_s_per_1000": round(t_bp / len(X) * 1000, 3), "cov_s_per_1000": round(t_cov / len(X) * 1000, 3)}


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def classical_time(montage: str) -> dict:
    """Time-locked (ERP-like) control features that the spectral baselines exclude by design:
    'wave' = every channel low-passed at 5 Hz (zero-phase, within epoch) and decimated to 10.4 Hz
    (40 samples / channel / 4 s); 'heog' (m62 only) = the same for the horizontal-EOG proxies
    F7-F8, AF7-AF8, FT7-FT8 (lateral eye movements toward the left/right MI target)."""
    from pathlib import Path

    import numpy as np
    from scipy.signal import butter, sosfiltfilt

    X, idx, chs = _load_all(montage)
    sos = butter(4, 5.0, btype="low", fs=SFREQ, output="sos")

    def dec(A):
        return sosfiltfilt(sos, A, axis=-1)[..., ::12][..., :40].reshape(len(A), -1).astype(np.float32)

    out = {"wave": dec(X)}
    if montage == "m62":
        pairs = [("F7", "F8"), ("AF7", "AF8"), ("FT7", "FT8")]
        out["heog"] = dec(np.stack([X[:, chs.index(a)] - X[:, chs.index(b)] for a, b in pairs], 1))
    p = Path(EXP) / "feat"
    p.mkdir(parents=True, exist_ok=True)
    np.savez(p / f"time__{montage}.npz", **out, **idx)
    vol.commit()
    return {"montage": montage, **{k: int(v.shape[1]) for k, v in out.items()}}


EOG_PROXIES = [("AF7", "AF8"), ("FT7", "FT8"), ("Fp1", "Fp2")]  # none is in m8 / m5


@app.function(image=image, volumes={VOL: vol}, max_containers=6, **CPU_S)
def clean_subject(subject: int) -> dict:
    """Ocular-confound control: regress 4 EOG proxies built from channels outside the montage
    (AF7-AF8, FT7-FT8, Fp1-Fp2 ~ horizontal; (Fp1+Fp2)/2 ~ vertical/blinks) out of every channel.
    Least squares per subject over all of that subject's samples (label-free)."""
    from pathlib import Path

    import numpy as np

    vol.reload()
    d = dict(np.load(Path(EXP) / "epochs" / f"S{subject:03d}.npz"))
    names = [str(c) for c in d["ch_names"]]

    def prox(X):
        g = lambda c: X[:, names.index(c)]  # noqa: E731
        P = [g(a) - g(b) for a, b in EOG_PROXIES] + [(g("Fp1") + g("Fp2")) / 2]
        return np.stack(P, 1)  # [n, 4, t]

    A = np.concatenate([d[k].transpose(1, 0, 2).reshape(len(names), -1) for k in ("X_eoec", "X_mi")], 1)
    R = np.concatenate([prox(d[k]).transpose(1, 0, 2).reshape(4, -1) for k in ("X_eoec", "X_mi")], 1)
    Bc = np.linalg.lstsq(R.T, A.T, rcond=None)[0].T  # [c, 4]
    out = dict(d)
    frac = {}
    for k in ("X_eoec", "X_mi"):
        X = d[k].astype(np.float64)
        Xc = X - np.einsum("ck,nkt->nct", Bc, prox(X))
        out[k] = Xc.astype(np.float32)
        frac[k] = {c: round(float(1 - Xc[:, names.index(c)].var() / X[:, names.index(c)].var()), 3) for c in M8}
    p = Path(EXP) / "epochs_clean"
    p.mkdir(parents=True, exist_ok=True)
    np.savez(p / f"S{subject:03d}.npz", **out)
    vol.commit()
    return {"subject": subject, "var_removed": frac}


def _rss_mb() -> float:
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return float(line.split()[1]) / 1024
    return float("nan")


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def timing_mem(model: str, n: int = 256) -> dict:
    """CPU (2 physical cores) wall time and resident memory for m8, 4-s windows, batch 32."""
    import os
    import resource
    import time

    import torch

    from sdx import foundation as fm

    torch.set_num_threads(int(os.environ.get("SDX_THREADS", "2")))
    X, _, chs = _load_all("m8")
    X = X[:n].copy()
    rss0 = _rss_mb()
    Xp, _ = fm.prepare(model, X[:32], SFREQ, chs)
    m = fm.load(model, chs, Xp.shape[-1], "cpu")
    rss1 = _rss_mb()
    fm.embed(model, X[:32], SFREQ, chs, batch_size=32)  # warm-up
    t0 = time.perf_counter()
    fm.embed(model, X, SFREQ, chs, batch_size=32, pooling=("mean", "concat"))
    dt = time.perf_counter() - t0
    t1 = time.perf_counter()
    for i in range(0, 32):
        fm.embed(model, X[i: i + 1], SFREQ, chs, batch_size=1)
    dt1 = (time.perf_counter() - t1) / 32
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    r = {"model": model, "n": n, "s_per_1000_batch32": round(dt / n * 1000, 2),
            "ms_single_epoch_latency": round(dt1 * 1000, 1), "rss_base_mb": round(rss0),
            "rss_model_mb": round(rss1 - rss0), "rss_peak_minus_base_mb": round(peak - rss0),
            "params_m": round(sum(p.numel() for p in m.parameters()) / 1e6, 2),
            "param_mb_fp32": round(sum(p.numel() for p in m.parameters()) * 4 / 2**20, 1)}
    _save_json(f"runs/timing__{model}.json", r)
    return r


# ----------------------------------------------------------------------------------------
# 3. evaluation
# ----------------------------------------------------------------------------------------
CS = [1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0]
EPS = 0.01  # probability floor: q' = (1-EPS) q + EPS/K


def _lr_fit_predict(Ftr, ytr, Fte, inner_groups, cov=False):
    """Inner blocked CV over C (log-loss), refit, predict_proba on test."""
    import warnings

    import numpy as np
    from pyriemann.tangentspace import TangentSpace
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import log_loss
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    def mk(C):
        steps = [TangentSpace(metric="riemann")] if cov else []
        return make_pipeline(*steps, StandardScaler(), LogisticRegression(C=C, max_iter=3000))

    ug = np.unique(inner_groups)
    best_C, best = CS[len(CS) // 2], np.inf
    if len(ug) >= 2:
        for C in CS:
            losses = []
            for g in ug:
                tr, va = inner_groups != g, inner_groups == g
                if len(np.unique(ytr[tr])) < 2:
                    continue
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    m = mk(C).fit(Ftr[tr], ytr[tr])
                q = m.predict_proba(Ftr[va])
                losses.append(log_loss(ytr[va], q, labels=[0, 1]) * va.sum())
            if losses and sum(losses) < best:
                best, best_C = sum(losses), C
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mk(best_C).fit(Ftr, ytr)
    return m.predict_proba(Fte), best_C


def _score(q, y, prior):
    import numpy as np

    q = (1 - EPS) * q + EPS / q.shape[1]
    p = q[np.arange(len(y)), y]
    return (q.argmax(1) == y).astype(float), np.log2(p) - np.log2(prior[y])


def _subject_center(F, subj, cov):
    """Label-free per-subject alignment: Riemannian re-centring (cov) or feature z-scoring."""
    import numpy as np

    out = np.empty((len(F), F.shape[1] * (F.shape[1] + 1) // 2) if cov else F.shape, dtype=np.float64)
    for s in np.unique(subj):
        m = subj == s
        if cov:
            from pyriemann.tangentspace import TangentSpace

            out[m] = TangentSpace(metric="riemann").fit_transform(F[m])
        else:
            mu, sd = F[m].mean(0), F[m].std(0) + 1e-8
            out[m] = (F[m] - mu) / sd
    return out


def _evaluate_matrix(F, idx, name: str, cov: bool, permute: int = 0) -> list[dict]:
    import numpy as np

    rows = []
    rng = np.random.default_rng(permute)
    for task in ("eoec", "mi"):
        tm = idx["task"] == task
        Ft, y, subj, block = F[tm], idx["y"][tm].astype(int), idx["subject"][tm], idx["block"][tm]
        if permute:  # label shuffle within subject x block (keeps block structure)
            y = y.copy()
            for s in np.unique(subj):
                for b in np.unique(block[subj == s]):
                    m = (subj == s) & (block == b)
                    y[m] = rng.permutation(y[m])
        # within-subject, blocked
        for s in np.unique(subj):
            ms = subj == s
            Fs, ys, bs = Ft[ms], y[ms], block[ms]
            if task == "eoec":
                outer = [(np.isin(bs, [0, 1]), np.isin(bs, [2, 3])), (np.isin(bs, [2, 3]), np.isin(bs, [0, 1]))]
            else:
                outer = [(bs != b, bs == b) for b in np.unique(bs)]
            acc, bits, Cs = [], [], []
            for tr, te in outer:
                if len(np.unique(ys[tr])) < 2 or te.sum() == 0:
                    continue
                q, C = _lr_fit_predict(Fs[tr], ys[tr], Fs[te], bs[tr], cov=cov)
                prior = np.bincount(ys[tr], minlength=2) / tr.sum()
                a, b_ = _score(q, ys[te], prior)
                acc.append(a), bits.append(b_), Cs.append(C)
            a, b_ = np.concatenate(acc), np.concatenate(bits)
            rows.append(dict(feature=name, task=task, split="within", subject=int(s), n_test=int(len(a)),
                             acc=float(a.mean()), bits=float(b_.mean()), C=float(np.median(Cs)), permute=permute))
        # cross-subject: 5-fold over subjects, label-free per-subject alignment
        Fc = _subject_center(Ft, subj, cov)
        us = np.unique(subj)
        folds = np.array_split(us, 5)
        res = {}
        for k, test_s in enumerate(folds):
            te = np.isin(subj, test_s)
            tr = ~te
            tr_s = np.unique(subj[tr])
            inner = np.searchsorted(tr_s, subj[tr]) % 3
            q, C = _lr_fit_predict(Fc[tr], y[tr], Fc[te], inner, cov=False)
            prior = np.bincount(y[tr], minlength=2) / tr.sum()
            a, b_ = _score(q, y[te], prior)
            for s in test_s:
                m = subj[te] == s
                res[int(s)] = (a[m], b_[m], C)
        for s, (a, b_, C) in res.items():
            rows.append(dict(feature=name, task=task, split="cross", subject=s, n_test=int(len(a)),
                             acc=float(a.mean()), bits=float(b_.mean()), C=float(C), permute=permute))
    return rows


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def evaluate_set(kind: str, model: str, montage: str, pooling: str, permute: int = 0) -> list[dict]:
    from pathlib import Path

    import numpy as np

    vol.reload()
    if kind == "fm":
        d = np.load(Path(EXP) / "emb" / f"{model}__{montage}.npz")
        F = d[f"Z_{pooling}"].astype(np.float64)
        name, cov = f"{model}:{pooling}", False
    elif kind == "time":
        d = np.load(Path(EXP) / "feat" / f"time__{montage}.npz")
        F = d[model].astype(np.float64)
        name, cov = model, False
    else:
        d = np.load(Path(EXP) / "feat" / f"classical__{montage}.npz")
        F = d[model]
        name, cov = model, model == "cov"
        if cov:
            name = "tangent_space"
    idx = {k: d[k] for k in ("subject", "task", "y", "block")}
    rows = _evaluate_matrix(F, idx, name, cov, permute=permute)
    for r in rows:
        r.update(montage=montage, kind=kind, dim=int(F.shape[1]) if not cov else int(F.shape[1] * (F.shape[1] + 1) / 2))
    _save_json(f"eval/{name.replace(':', '__')}__{montage}__perm{permute}.json", rows)
    return rows


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def finetune_fold(model: str, fold: int, mode: str, pooling: str = "concat", task: str = "mi",
                  montage: str = "m8", epochs: int = 20) -> list[dict]:
    """Cross-subject light fine-tuning (sdx.foundation.finetune) on the same 5 subject folds as the
    frozen probe; 4 of the 24 training subjects are held out for early stopping."""
    import os
    import time

    import numpy as np
    import torch

    from sdx import foundation as fm

    torch.set_num_threads(int(os.environ.get("SDX_THREADS", "2")))
    X, idx, chs = _load_all(montage)
    tm = idx["task"] == task
    X, y, subj = X[tm], idx["y"][tm].astype(int), idx["subject"][tm]
    folds = np.array_split(np.unique(subj), 5)
    test_s = folds[fold]
    train_s = np.setdiff1d(np.unique(subj), test_s)
    val_s = train_s[::6]
    tr = np.isin(subj, np.setdiff1d(train_s, val_s))
    va = np.isin(subj, val_s)
    te = np.isin(subj, test_s)
    t0 = time.perf_counter()
    ft = fm.finetune(model, X[tr], y[tr], SFREQ, chs, X_val=X[va], y_val=y[va], mode=mode, pooling=pooling,
                     epochs=epochs, lr=1e-3, encoder_lr_scale=0.1, patience=5, seed=fold)
    q = ft.predict_proba(X[te])
    prior = np.bincount(y[tr | va], minlength=2) / (tr | va).sum()
    a, b_ = _score(q, y[te], prior)
    rows = []
    for s_ in test_s:
        m = subj[te] == s_
        rows.append(dict(feature=f"{model}:ft-{mode}-{pooling}", task=task, split="cross", subject=int(s_),
                         n_test=int(m.sum()), acc=float(a[m].mean()), bits=float(b_[m].mean()), C=float("nan"),
                         permute=0, montage=montage, kind="finetune", dim=-1,
                         train_s=round(time.perf_counter() - t0, 1)))
    _save_json(f"eval_ft/{model}__{mode}__{pooling}__{montage}__fold{fold}.json", rows)
    return rows


# ----------------------------------------------------------------------------------------
# entrypoints
# ----------------------------------------------------------------------------------------
@app.local_entrypoint()
def prep():
    import json
    from pathlib import Path

    res = list(prep_subject.map(SUBJECTS))
    Path("experiments/x6_foundation/prep_summary.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(r)


@app.local_entrypoint()
def features(only: str = "", skip: str = "", cls: bool = True, montages: str = "", out: str = "embed_runs.json",
             big: str = "zuna"):
    import json
    from pathlib import Path

    jobs = [j for j in CPU_JOBS if (not only or j[0] in only.split(",")) and j[0] not in skip.split(",")
            and (not montages or j[1] in montages.split(","))]
    out_p = Path("experiments/x6_foundation") / out
    prev = json.loads(out_p.read_text()) if out_p.exists() else []
    if cls:
        for r in classical.map(["m8", "m5", "m62"]):
            print(r)
            prev.append({"classical": r})
    # spawn everything up front: remote functions persist results under runs/, so a local
    # disconnect (detached app) cannot lose work. Slow encoders get 4 cores (wall-clock only).
    calls = [(embed_cpu4 if m in big.split(",") else embed_cpu).spawn(m, mont) for m, mont in jobs]
    for c in calls:
        r = c.get()
        print({k: v for k, v in r.items() if k != "tb"})
        prev.append(r)
    out_p.write_text(json.dumps(prev, indent=1))


@app.local_entrypoint()
def finetune(models: str = "labram,cbramod", modes: str = "head,full", pooling: str = "concat", montage: str = "m8",
             epochs: int = 20):
    import json
    from pathlib import Path

    args = [[m, k, mode, pooling, "mi", montage, epochs] for m in models.split(",") for mode in modes.split(",")
            for k in range(5)]
    print("driver finished", drive.remote("finetune", args), "folds")
    rows = collect.remote("eval_ft")
    Path("experiments/x6_foundation/eval_rows_finetune.json").write_text(json.dumps(rows))
    print(len(rows), "fine-tune rows")


@app.local_entrypoint()
def timing(models: str = ""):
    import json
    from pathlib import Path

    from sdx.foundation import SPECS

    names = [m for m in models.split(",") if m] or list(SPECS)
    calls = [timing_mem.spawn(m) for m in names]
    res = []
    for c in calls:
        try:
            res.append(c.get())
        except Exception as e:  # noqa: BLE001
            res.append({"error": repr(e)[:500]})
    Path("experiments/x6_foundation/timing_cpu.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(r)


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=600)
def collect(sub: str) -> list:
    """All JSON results under /vol/results/x6_foundation/<sub>/ (list of decoded objects)."""
    import json
    from pathlib import Path

    vol.reload()
    out = []
    for f in sorted((Path(EXP) / sub).glob("*.json")):
        o = json.loads(f.read_text())
        out += o if isinstance(o, list) else [o]
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=600)
def list_emb() -> list[dict]:
    from pathlib import Path

    import numpy as np

    vol.reload()
    out = []
    for f in sorted((Path(EXP) / "emb").glob("*.npz")):
        d = np.load(f)
        model, montage = f.stem.split("__")
        out.append({"model": model, "montage": montage, "dim_mean": int(d["Z_mean"].shape[1]),
                    "dim_concat": int(d["Z_concat"].shape[1]), "n": int(d["Z_mean"].shape[0])})
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=7200)
def drive(kind: str, args: list) -> int:
    """Remote fan-out (survives a local disconnect: in detached mode Modal keeps only the last
    triggered function alive). Each worker persists its own result on the volume."""
    fn = {"evaluate": evaluate_set, "finetune": finetune_fold, "embed": embed_cpu, "embed4": embed_cpu4,
          "timing": timing_mem}[kind]
    n = 0
    for r in fn.starmap([tuple(a) for a in args], return_exceptions=True):
        n += 1
        print(kind, n, "/", len(args), ("ERR " + repr(r)[:300]) if isinstance(r, Exception) else "ok", flush=True)
    return n


@app.local_entrypoint()
def evaluate(only: str = "", permute: int = 0, montages: str = "", poolings: str = ""):
    import json
    from pathlib import Path

    runs = list_emb.remote()
    sets = []
    for mont in ("m8", "m5", "m62"):
        sets += [("classical", "logbp", mont, ""), ("classical", "cov", mont, "")]
    seen = set()
    for r in runs:
        if (r["model"], r["montage"]) not in seen:
            seen.add((r["model"], r["montage"]))
            sets.append(("fm", r["model"], r["montage"], "mean"))
            if r["dim_concat"] != r["dim_mean"]:
                sets.append(("fm", r["model"], r["montage"], "concat"))
    if only:
        sets = [s for s in sets if s[1] in only.split(",")]
    if montages:
        sets = [s for s in sets if s[2] in montages.split(",")]
    if poolings:
        sets = [s for s in sets if s[0] == "classical" or s[3] in poolings.split(",")]
    print(len(sets), "feature sets:", sets)
    print("driver finished", drive.remote("evaluate", [[*s, permute] for s in sets]), "sets")
    rows = [r for r in collect.remote("eval") if int(r.get("permute", 0)) == permute
            and any(r["feature"] == (s[1] if s[0] == "classical" and s[1] != "cov" else
                                     "tangent_space" if s[1] == "cov" else f"{s[1]}:{s[3]}") and r["montage"] == s[2]
                    for s in sets)]
    out = Path(f"experiments/x6_foundation/eval_rows{'_perm' + str(permute) if permute else ''}.json")
    prev = json.loads(out.read_text()) if out.exists() and only else []
    keyf = lambda r: (r["feature"], r["montage"], r["task"], r["split"], r["subject"])  # noqa: E731
    merged = {keyf(r): r for r in prev}
    merged.update({keyf(r): r for r in rows})
    out.write_text(json.dumps(list(merged.values())))
    print("rows", len(merged))


@app.local_entrypoint()
def pull():
    """Copy the small per-job JSON results from the volume (runs/, eval/, eval_ft/) to local files."""
    import json
    from pathlib import Path

    loc = Path("experiments/x6_foundation")
    runs = collect.remote("runs")
    (loc / "runs_volume.json").write_text(json.dumps(runs, indent=1))
    ev = collect.remote("eval")
    ft = collect.remote("eval_ft")
    print(len(runs), "run records;", len(ev), "eval rows;", len(ft), "fine-tune rows")
    if ft:
        (loc / "eval_rows_finetune.json").write_text(json.dumps(ft))
    for perm in (0, 1):
        rows = [r for r in ev if int(r.get("permute", 0)) == perm]
        if not rows:
            continue
        out = loc / f"eval_rows{'_perm1' if perm else ''}.json"
        prev = json.loads(out.read_text()) if out.exists() else []
        keyf = lambda r: (r["feature"], r["montage"], r["task"], r["split"], r["subject"])  # noqa: E731
        merged = {keyf(r): r for r in prev}
        merged.update({keyf(r): r for r in rows})
        out.write_text(json.dumps(list(merged.values())))
        print(out, len(merged))


@app.local_entrypoint()
def timefeat(permute: int = 0):
    """Time-locked control features (wave, heog) + their evaluation (results persisted under eval/)."""
    import json
    from pathlib import Path

    if not permute:
        for r in classical_time.map(["m8", "m5", "m62"]):
            print(r)
    sets = [["time", "wave", m, "", permute] for m in ("m8", "m5", "m62")] + [["time", "heog", "m62", "", permute]]
    print("driver finished", drive.remote("evaluate", sets), "sets")
    rows = [r for r in collect.remote("eval") if r["feature"] in ("wave", "heog") and int(r.get("permute", 0)) == permute]
    out = Path(f"experiments/x6_foundation/eval_rows{'_perm' + str(permute) if permute else ''}.json")
    prev = json.loads(out.read_text()) if out.exists() else []
    keyf = lambda r: (r["feature"], r["montage"], r["task"], r["split"], r["subject"])  # noqa: E731
    merged = {keyf(r): r for r in prev}
    merged.update({keyf(r): r for r in rows})
    out.write_text(json.dumps(list(merged.values())))
    print("rows", len(merged))


@app.local_entrypoint()
def eogcontrol(models: str = "reve_base,axon,guetschel2026,eegpt,labram,cbramod,eegdino_small,signaljepa",
               montages: str = "m8c", skip_prep: bool = False):
    """Re-run classical, time-locked and FM features after EOG-proxy regression (montage 'm8c')."""
    import json
    from pathlib import Path

    if not skip_prep:
        res = list(clean_subject.map(SUBJECTS))
        Path("experiments/x6_foundation/eog_clean_summary.json").write_text(json.dumps(res, indent=1))
        for mont in montages.split(","):
            print(classical.remote(mont), classical_time.remote(mont))
    jobs = [[m, mont] for mont in montages.split(",") for m in models.split(",") if m]
    print("embed driver", drive.remote("embed", jobs))
    sets = []
    for mont in montages.split(","):
        sets += [["classical", "logbp", mont, "", 0], ["classical", "cov", mont, "", 0], ["time", "wave", mont, "", 0]]
        sets += [["fm", m, mont, "concat", 0] for m in models.split(",") if m]
    print("eval driver", drive.remote("evaluate", sets))
    ev = [r for r in collect.remote("eval") if r["montage"] in montages.split(",")]
    out = Path("experiments/x6_foundation/eval_rows.json")
    prev = json.loads(out.read_text()) if out.exists() else []
    keyf = lambda r: (r["feature"], r["montage"], r["task"], r["split"], r["subject"])  # noqa: E731
    merged = {keyf(r): r for r in prev}
    merged.update({keyf(r): r for r in ev if int(r.get("permute", 0)) == 0})
    out.write_text(json.dumps(list(merged.values())))
    print("rows", len(merged))
