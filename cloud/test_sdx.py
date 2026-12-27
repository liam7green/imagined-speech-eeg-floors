"""Run the sdx test-suite (and an API probe) inside the shared Modal image.

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py                 # full suite
    PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --k "splits"    # pytest -k filter
    PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --probe-only    # library API probe
    PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --snippet f.py  # run a dev script remotely
    PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --smoke ds003626  # read-only check on real data

The tests use synthetic data only (no volume access); they write to pytest tmp dirs.
"""

from __future__ import annotations

import modal

from cloud.common import CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

image = with_local(base_image.uv_pip_install("pytest"))
app = modal.App("sd-core-tests", tags=app_tags("core"))


@app.function(image=image, **{**CPU_M, "timeout": 1200})
def run_tests(k: str = "", extra: str = "") -> dict:
    import os
    import shlex
    import subprocess
    import sys
    import time

    import sdx

    tests = os.path.join(os.path.dirname(sdx.__file__), "tests")
    cmd = [sys.executable, "-m", "pytest", tests, "-q", "-rfE", "-p", "no:cacheprovider",
           "--durations=15", "-W", "ignore::DeprecationWarning"]
    if k:
        cmd += ["-k", k]
    cmd += shlex.split(extra)
    t0 = time.time()
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd="/tmp")
    print(proc.stdout[-30000:])  # also lands in `modal app logs` for detached runs
    print(f"returncode={proc.returncode} seconds={time.time() - t0:.1f}")
    return {
        "returncode": proc.returncode,
        "seconds": round(time.time() - t0, 1),
        "stdout": proc.stdout[-30000:],
        "stderr": "",
    }


@app.function(image=image, **{**CPU_M, "timeout": 900})
def run_snippet(code: str) -> str:
    """Execute a development snippet (sdx importable) and return its stdout+stderr."""
    import contextlib
    import io
    import traceback

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile(code, "<snippet>", "exec"), {"__name__": "__snippet__"})
        except Exception:  # noqa: BLE001
            traceback.print_exc()
    return buf.getvalue()[-30000:]


@app.function(image=image, volumes={VOL: vol.read_only()}, **{**CPU_M, "timeout": 900})
def smoke_real(dataset_id: str = "ds003626", n_trials: int = 24, ref: str = "ear") -> dict:
    """Read-only check of sdx.data / sdx.montage on a real std dataset (never writes)."""
    import numpy as np

    from sdx import data, montage, schema
    from sdx.splits import natural_key

    meta = schema.load_meta(dataset_id)
    types = meta["ch_types"]
    out: dict = {
        "sfreq": meta["sfreq"], "tmin": meta["tmin"], "n_times": meta["n_times"], "windows": meta.get("windows"),
        "n_channels": len(types), "ch_type_counts": {t: types.count(t) for t in sorted(set(types))},
        "has_ch_pos": bool(meta.get("ch_pos")), "conditions": meta.get("conditions"),
    }
    allt = data.select(dataset_id)
    out["n_trials_good"] = int(len(allt))
    out["trials_by_condition"] = allt["condition"].value_counts().to_dict()
    subj = sorted(allt["subject"].unique(), key=natural_key)[0]
    cond = "imagined" if "imagined" in set(allt["condition"]) else allt["condition"].iloc[0]
    sel = data.select(dataset_id, subjects=[subj], conditions=[cond])
    sub = sel.iloc[:n_trials]
    win = "imagery" if "imagery" in (meta.get("windows") or {}) else None
    X, info = data.load_epochs(dataset_id, sub, picks="eeg", window=win, band=(1, 40), sfreq=125)
    out["subject"], out["condition"], out["window"] = subj, cond, win
    out["eeg_epochs"] = {"shape": list(X.shape), "sfreq": info["sfreq"], "t0": float(info["times"][0]),
                         "t_last": float(info["times"][-1]), "median_sd_uV": float(np.median(X.std(-1))),
                         "finite": bool(np.isfinite(X).all())}
    idx, dist = montage.pick_std(meta, montage.EEG8_PILOT5)
    out["pilot5"] = {lab: [meta["ch_names"][i], meta["ch_std"][i], round(d, 1)] for lab, i, d in zip(montage.EEG8_PILOT5, idx, dist)}
    idx8, dist8 = montage.pick_std(meta, montage.EEG8_SPEECH8)
    out["speech8"] = {lab: [meta["ch_names"][i], round(d, 1)] for lab, i, d in zip(montage.EEG8_SPEECH8, idx8, dist8)}
    Xp, ip = data.load_epochs(dataset_id, sub, picks=[f"std:{s}" for s in montage.EEG8_PILOT5], window=win)
    out["pilot5_epochs"] = {"shape": list(Xp.shape), "ch_names": ip["ch_names"]}
    for t in ("eog", "emg"):
        if t in types:
            Xa, ia = data.load_epochs(dataset_id, sub, picks=t, window=win)
            out[f"{t}_epochs"] = {"shape": list(Xa.shape), "ch_names": ia["ch_names"]}
    Xe, ie = montage.load_emulated(dataset_id, sub, window=win, ref=ref)
    out["emulated"] = {"shape": list(Xe.shape), "sfreq": ie["sfreq"], "ref_channels": ie.get("ref_channels"),
                       "ref_proxy_for": ie.get("ref_proxy_for"), "ref_dist_mm": ie.get("ref_dist_mm"),
                       "pick_dist_mm": ie.get("pick_dist_mm"), "ch_names": ie["ch_names"],
                       "clip_fraction": ie["clip_fraction"],
                       "on_lsb_grid": bool(np.allclose(Xe / 0.128, np.round(Xe / 0.128), atol=1e-3))}
    return out


@app.function(image=image, **CPU_S)
def probe() -> dict:
    """Report library versions and the exact APIs the sdx code relies on."""
    import importlib
    import inspect

    import numpy as np

    out: dict = {}
    for m in ["numpy", "scipy", "pandas", "sklearn", "mne", "pyriemann", "torch", "braindecode", "pytest", "joblib"]:
        try:
            out[f"v_{m}"] = str(getattr(importlib.import_module(m), "__version__", "ok"))
        except Exception as e:  # noqa: BLE001
            out[f"v_{m}"] = f"ERR {e!r}"

    import os

    import torch

    out["cpu_count"] = os.cpu_count()
    out["torch_threads"] = torch.get_num_threads()

    # --- braindecode model names / signatures / output semantics
    import braindecode.models as bm

    out["bd_models_eegnet_shallow"] = sorted(n for n in dir(bm) if "eegnet" in n.lower() or "shallow" in n.lower())
    for name in ["ShallowFBCSPNet", "EEGNet", "EEGNetv4"]:
        cls = getattr(bm, name, None)
        if cls is None:
            out[f"bd_{name}"] = "missing"
            continue
        sig = inspect.signature(cls.__init__)
        out[f"bd_{name}_sig"] = str(sig)[:1500]
        try:
            torch.manual_seed(0)
            model = cls(n_chans=8, n_outputs=4, n_times=250, sfreq=125.0)
            model.eval()
            with torch.no_grad():
                y = model(torch.randn(3, 8, 250))
            out[f"bd_{name}_out_shape"] = list(y.shape)
            out[f"bd_{name}_rows_exp_sum"] = [float(v) for v in torch.exp(y).sum(-1).flatten()[:3]]
            out[f"bd_{name}_last_modules"] = [type(m).__name__ for m in list(model.modules())[-4:]]
        except Exception as e:  # noqa: BLE001
            out[f"bd_{name}_err"] = repr(e)[:800]

    # --- sklearn
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.linear_model import LogisticRegression

    out["sk_LR_sig"] = str(inspect.signature(LogisticRegression.__init__))
    out["sk_LDA_sig"] = str(inspect.signature(LinearDiscriminantAnalysis.__init__))
    import warnings

    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        rng = np.random.default_rng(0)
        Xf = rng.normal(size=(60, 5))
        yf = rng.integers(0, 3, 60)
        LogisticRegression(C=1.0, max_iter=500).fit(Xf, yf).predict_proba(Xf)
        out["sk_LR_warnings"] = [str(x.message)[:300] for x in w]

    # --- pyriemann
    import pyriemann
    from pyriemann.estimation import Covariances, XdawnCovariances
    from pyriemann.spatialfilters import CSP
    from pyriemann.tangentspace import TangentSpace

    out["pr_Cov_sig"] = str(inspect.signature(Covariances.__init__))
    out["pr_Xdawn_sig"] = str(inspect.signature(XdawnCovariances.__init__))
    out["pr_CSP_sig"] = str(inspect.signature(CSP.__init__))
    out["pr_TS_sig"] = str(inspect.signature(TangentSpace.__init__))
    out["pr_channelselection"] = [n for n in dir(importlib.import_module("pyriemann.channelselection")) if not n.startswith("_")]
    out["pr_mean"] = [n for n in dir(importlib.import_module("pyriemann.utils.mean")) if n.startswith("mean")]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        Xe = rng.normal(size=(40, 6, 200))
        ye = np.repeat([0, 1, 2, 3], 10)
        C = Covariances(estimator="oas").fit_transform(Xe)
        T = TangentSpace(metric="riemann").fit_transform(C)
        out["pr_ts_shape"] = list(T.shape)
        Cs = CSP(nfilter=4, log=True).fit(C, ye).transform(C)
        out["pr_csp_shape"] = list(Cs.shape)
        Xd = XdawnCovariances(nfilter=2, estimator="oas").fit_transform(Xe, ye)
        out["pr_xdawn_shape"] = list(Xd.shape)
        out["pr_warnings"] = [str(x.message)[:300] for x in w][:5]

    # --- mne montage geometry
    import mne

    def head_pos(kind: str) -> dict:
        mont = mne.channels.make_standard_montage(kind)
        info = mne.create_info(mont.ch_names, 1000.0, "eeg")
        info.set_montage(mont)
        return {ch["ch_name"]: np.array(ch["loc"][:3]) for ch in info["chs"]}

    std = head_pos("standard_1005")
    bio = head_pos("biosemi128")
    out["std_n"] = len(std)
    for lab in ["A1", "A2", "M1", "M2", "TP9", "TP10", "Cz", "Nz", "Iz", "T7", "FC5", "C3"]:
        out[f"std_pos_{lab}"] = [round(float(v), 4) for v in std[lab]] if lab in std else None
    out["std_has_lowercase"] = [n for n in std if n != n.upper() and n not in ("Cz",)][:20]

    def sphere_fit(P: np.ndarray):
        A = np.c_[2 * P, np.ones(len(P))]
        b = (P**2).sum(1)
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        c = sol[:3]
        r = float(np.sqrt(sol[3] + c @ c))
        return c, r

    S = np.array(list(std.values()))
    B = np.array(list(bio.values()))
    cs, rs = sphere_fit(S)
    cb, rb = sphere_fit(B)
    out["std_sphere"] = [round(float(v), 4) for v in cs] + [round(rs, 4)]
    out["bio_sphere"] = [round(float(v), 4) for v in cb] + [round(rb, 4)]
    bnames = list(bio)
    res = {}
    for lab in ["FC5", "FC6", "C3", "C4", "Cz", "F7", "T7", "CP5", "TP9", "A1", "M1", "Fp1", "O1", "Iz"]:
        d = np.linalg.norm(B - std[lab], axis=1)
        i = int(np.argmin(d))
        # direction-only (angular) distance about each set's own sphere centre
        ub = (B - cb) / np.linalg.norm(B - cb, axis=1, keepdims=True)
        us = (std[lab] - cs) / np.linalg.norm(std[lab] - cs)
        ang = np.arccos(np.clip(ub @ us, -1, 1)) * 0.095
        j = int(np.argmin(ang))
        res[lab] = dict(eucl_ch=bnames[i], eucl_mm=round(float(d[i]) * 1000, 1), ang_ch=bnames[j], ang_mm=round(float(ang[j]) * 1000, 1))
    out["bio_nearest"] = res
    out["mne_coord_frame_std"] = str(mne.channels.make_standard_montage("standard_1005").get_positions()["coord_frame"])
    return out


@app.local_entrypoint()
def main(k: str = "", extra: str = "", probe_only: bool = False, snippet: str = "", smoke: str = "", ref: str = "ear"):
    import json

    if smoke:
        print(json.dumps(smoke_real.remote(smoke, ref=ref), indent=1, default=str))
        return
    if snippet:
        from pathlib import Path

        print(run_snippet.remote(Path(snippet).read_text()))
        return
    if probe_only:
        print(json.dumps(probe.remote(), indent=1, default=str))
        return
    res = run_tests.remote(k=k, extra=extra)
    print(res["stdout"])
    if res["stderr"].strip():
        print("--- stderr ---")
        print(res["stderr"])
    print(f"returncode={res['returncode']} seconds={res['seconds']}")
    if res["returncode"] != 0:
        raise SystemExit(res["returncode"])
