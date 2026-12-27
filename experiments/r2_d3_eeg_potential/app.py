"""R2-D3 pilots (see the manuscript, Methods).

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run experiments/r2_d3_eeg_potential/app.py::p1_prep
    PYTHONPATH=. .venv/bin/modal run --detach experiments/r2_d3_eeg_potential/app.py::p1_launch
    PYTHONPATH=. .venv/bin/modal run --detach experiments/r2_d3_eeg_potential/app.py::p234_launch
    PYTHONPATH=. .venv/bin/modal run experiments/r2_d3_eeg_potential/app.py::fetch
Outputs: /vol/results/r2_d3_eeg_potential/{p1,p2,p3}/
"""

from __future__ import annotations

from pathlib import Path

import modal

from cloud.common import CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

HERE = Path(__file__).resolve().parent
image = (
    with_local(base_image)
    .add_local_file(str(HERE / "p1lib.py"), "/root/p1lib.py")
    .add_local_file(str(HERE / "p234lib.py"), "/root/p234lib.py")
    .add_local_file(str(HERE.parent / "x2_confounds" / "x2lib.py"), "/root/x2lib.py")
)
app = modal.App("sd-r2-d3", tags=app_tags("r2_d3"))
P1_SUBJECTS = [f"{i:03d}" for i in range(1, 20)]
OUTROOT = "/vol/results/r2_d3_eeg_potential"


def _imp(name):
    import importlib
    import sys

    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    return importlib.import_module(name)


@app.function(image=image, volumes={VOL: vol}, **{**CPU_M, "timeout": 3600})
def p1_prep() -> dict:
    out = _imp("p1lib").prep_stimuli()
    vol.commit()
    return out


@app.function(image=image, volumes={VOL: vol}, max_containers=19, cpu=2.0, memory=14336, timeout=3 * 3600)
def p1_subject(subject: str, n_null: int = 20) -> dict:
    vol.reload()
    res = _imp("p1lib").run_subject(subject, n_null=n_null)
    vol.commit()
    keep = {k: res[k] for k in ("subject", "n_bad", "seconds")}
    keep.update({k: res[k]["mm_acc"] for k in ("bw_all", "bw_sp8_avg", "bw_sp8_ear")})
    keep.update({k: res["fw"][k] for k in ("d_phon", "d_lex")})
    return keep


@app.local_entrypoint()
def p1_one(subject: str = "001", n_null: int = 2):
    print(p1_subject.remote(subject, n_null))


@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "timeout": 4 * 3600})
def p1_orchestrate() -> list:
    out = []
    for r in p1_subject.map(P1_SUBJECTS, return_exceptions=True):
        print(r, flush=True)
        out.append(r if isinstance(r, dict) else {"error": repr(r)})
    return out


@app.local_entrypoint()
def p1_launch():
    print(p1_orchestrate.remote())


# ----------------------------------------------------------------------------- P2-P4
@app.function(image=image, volumes={VOL: vol}, max_containers=30, cpu=2.0, memory=12288, timeout=3 * 3600)
def p234_job(spec: dict) -> dict:
    vol.reload()
    res = _imp("p234lib").run(spec)
    vol.commit()
    return res


@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "timeout": 5 * 3600})
def p234_orchestrate(which: str = "all") -> list:
    specs = _imp("p234lib").all_specs(which)
    out = []
    for r in p234_job.map(specs, return_exceptions=True):
        print(r, flush=True)
        out.append(r if isinstance(r, dict) else {"error": repr(r)})
    return out


@app.local_entrypoint()
def p234_launch(which: str = "all"):
    print(p234_orchestrate.remote(which))


@app.local_entrypoint()
def p234_one(kind: str = "p34", dataset: str = "feis", subject: str = "01"):
    print(p234_job.remote({"kind": kind, "dataset": dataset, "subject": subject, "test": True}))


@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "timeout": 600})
def _collect() -> dict:
    import glob
    import os

    vol.reload()
    files = {}
    for p in glob.glob(f"{OUTROOT}/**/*.json", recursive=True) + glob.glob(f"{OUTROOT}/**/*.csv", recursive=True):
        rel = os.path.relpath(p, OUTROOT)
        with open(p, "rb") as f:
            files[rel] = f.read()
    return files


@app.local_entrypoint()
def fetch():
    import os

    files = _collect.remote()
    dest = HERE / "results" / "raw"
    for rel, b in files.items():
        p = dest / rel
        os.makedirs(p.parent, exist_ok=True)
        p.write_bytes(b)
    print(len(files), "files ->", dest)


# ----------------------------------------------------------------------------- P1 debug (layout + alignment)
@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=900)
def p1_dbg(subject: str = "001", runs: int = 4):
    import sys; sys.path.insert(0, "/root")
    import numpy as np, p1lib as L
    from scipy.signal import butter, sosfiltfilt
    b = L._get(f"{L.BASE}/sub-{subject}/eeg/sub-{subject}_task-listening_run-01_eeg.eeg")
    raw = np.frombuffer(b, dtype="<f4")
    for name, x in (("multiplexed", raw.reshape(-1, 128)), ("vectorized", raw.reshape(128, -1).T)):
        x = x[:512*60].astype(np.float64); x = x - x.mean(0)
        c = np.corrcoef(x[:, :8].T)
        print(name, "adjacent-channel corr A1..A8:", np.round(np.diag(c, 1), 3).tolist(), "sd", np.round(x[:, :4].std(0), 2).tolist())
        print(name, "lag-1 autocorr ch0:", float(np.corrcoef(x[1:, 0], x[:-1, 0])[0, 1]))
    sos = butter(4, [1, 8], "bandpass", fs=512, output="sos")
    for r in range(1, runs + 1):
        st = L.load_stim(r)
        b = L._get(f"{L.BASE}/sub-{subject}/eeg/sub-{subject}_task-listening_run-{r:02d}_eeg.eeg")
        x = np.frombuffer(b, dtype="<f4").reshape(-1, 128).astype(np.float64)
        x = sosfiltfilt(sos, x - x.mean(0), axis=0)
        x = x - x.mean(1, keepdims=True)
        x = x[::8]
        out = []
        for rr in range(1, runs + 1):
            env = L.load_stim(rr)["env_64"].astype(np.float64)
            T = min(len(env), len(x)); e = (env[:T] - env[:T].mean()) / env[:T].std(); y = (x[:T] - x[:T].mean(0)) / x[:T].std(0)
            n = 1 << int(np.ceil(np.log2(2 * T)))
            F = np.fft.irfft(np.fft.rfft(y, n, axis=0) * np.conj(np.fft.rfft(e, n))[:, None], n, axis=0) / T
            lags = np.r_[np.arange(0, 33), np.arange(-32, 0)]
            cc = np.r_[F[:33], F[-32:]]
            g = np.sqrt((cc ** 2).mean(1))
            out.append((rr, int(lags[np.argmax(g)]), round(float(g.max()), 4), round(float(np.median(g)), 4)))
        print("EEG run", r, "vs env runs (run, best lag @64Hz, peak rms corr, median):", out, flush=True)

@app.local_entrypoint()
def p1_dbg_main(subject: str = "001"):
    p1_dbg.remote(subject)


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=900)
def p1_dbg_wide(subject: str = "001", runs: int = 3, maxlag_s: float = 60.0):
    import sys; sys.path.insert(0, "/root")
    import numpy as np, p1lib as L
    from scipy.signal import butter, sosfiltfilt
    sos = butter(4, [1, 8], "bandpass", fs=512, output="sos")
    envs = {rr: L.load_stim(rr)["env_64"].astype(np.float64) for rr in range(1, 21)}
    for r in range(1, runs + 1):
        b = L._get(f"{L.BASE}/sub-{subject}/eeg/sub-{subject}_task-listening_run-{r:02d}_eeg.eeg")
        x = np.frombuffer(b, dtype="<f4").reshape(-1, 128).astype(np.float64)
        x = x - x.mean(0)
        mad = np.median(np.abs(x - np.median(x, 0)), 0); bad = (mad > 3 * np.median(mad)) | (mad < 0.1 * np.median(mad))
        x = sosfiltfilt(sos, x, axis=0)
        x = x - x[:, ~bad].mean(1, keepdims=True)
        x = x[::8, ~bad]
        y = (x - x.mean(0)) / x.std(0)
        res = []
        for rr in range(1, 21):
            env = envs[rr]; e = (env - env.mean()) / env.std()
            n = 1 << int(np.ceil(np.log2(len(y) + len(e))))
            F = np.fft.irfft(np.fft.rfft(y, n, axis=0) * np.conj(np.fft.rfft(e, n))[:, None], n, axis=0) / len(e)
            L_ = int(maxlag_s * 64)
            cc = np.r_[F[-L_:], F[: L_ + 1]]  # lags -L..L: EEG at t+lag vs env at t
            g = np.sqrt((cc ** 2).mean(1))
            k = int(np.argmax(g))
            res.append((rr, round((k - L_) / 64, 3), round(float(g[k]), 4), round(float(np.median(g)), 4)))
        res.sort(key=lambda t: -t[2])
        print("EEG run", r, "n_bad", int(bad.sum()), "len_s", round(len(y) / 64, 1), "top matches (env run, lag s, peak, median):", res[:4], flush=True)


@app.local_entrypoint()
def p1_dbg_wide_main(subject: str = "001"):
    p1_dbg_wide.remote(subject)


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=14336, timeout=1500)
def p1_dbg_erp(subject: str = "001", nruns: int = 20):
    """Onset ERP after pauses >= 0.3 s, averaged over runs; scan offsets -10..+30 s (0.05 s step)."""
    import sys; sys.path.insert(0, "/root")
    import numpy as np, p1lib as L
    eeg, _, info = L.load_eeg_subject(subject)  # 64 Hz, 1-8 Hz, avg ref, z-scored
    good = [i for i, c in enumerate(L.CH) if c not in set(info["bad"])]
    fc = [L.CH.index(c) for c in ("A1", "A2", "B1", "C1", "D1", "A3", "C21", "C22", "C23")]  # around Cz / fronto-central
    onsets = []
    for r in range(nruns):
        st = L.load_stim(r + 1)
        w = st["w_on"]
        gap = np.r_[10.0, np.diff(w)]  # crude: word-onset gaps (pauses inflate them)
        onsets.append(w[gap > 0.6])
    print("n onsets", sum(len(o) for o in onsets), flush=True)
    offs = np.arange(-10, 30.0001, 0.05)
    pre, post = int(0.1 * 64), int(0.5 * 64)
    res = []
    for off in offs:
        acc, n = 0, 0
        for r in range(nruns):
            idx = np.round((onsets[r] + off) * 64).astype(int)
            idx = idx[(idx - pre >= 0) & (idx + post < len(eeg[r]))]
            if len(idx) == 0:
                continue
            ep = np.stack([eeg[r][i - pre : i + post][:, good] for i in idx])
            acc = acc + ep.sum(0); n += len(idx)
        erp = acc / n
        erp = erp - erp[:pre].mean(0)
        gfp = np.sqrt((erp[pre + 5 : pre + 14] ** 2).mean())  # 80-220 ms window GFP (z units)
        res.append((round(float(off), 2), float(gfp), n))
    res = np.array([(a, b) for a, b, _ in res])
    k = np.argsort(-res[:, 1])[:8]
    print("top offsets (s, gfp):", [(float(res[i, 0]), round(float(res[i, 1]), 4)) for i in k], "median gfp", round(float(np.median(res[:, 1])), 4), "at 0:", round(float(res[np.argmin(np.abs(res[:, 0])), 1]), 4), flush=True)


@app.local_entrypoint()
def p1_dbg_erp_main(subject: str = "001"):
    p1_dbg_erp.remote(subject)


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=600)
def p1_dbg_wav(r: int = 1):
    import sys, io; sys.path.insert(0, "/root")
    import numpy as np, p1lib as L
    from scipy.io import wavfile
    sr, w = wavfile.read(io.BytesIO(L._get(f"{L.BASE}/stimuli/audio{r:02d}.wav")))
    print("sr", sr, "shape", w.shape, "dtype", w.dtype, flush=True)
    if w.ndim > 1:
        w = w.astype(np.float64)
        print("ch rms", np.sqrt((w ** 2).mean(0)).round(1).tolist(), "corr", float(np.corrcoef(w[:, 0], w[:, 1])[0, 1]))
        for c in range(w.shape[1]):
            x = w[: sr * 20, c]
            nz = np.abs(x) > 0.05 * np.abs(x).max()
            print("ch", c, "fraction of samples > 5% max in first 20 s:", round(float(nz.mean()), 4), "max", float(np.abs(x).max()))


@app.local_entrypoint()
def p1_dbg_wav_main():
    p1_dbg_wav.remote(1)


@app.local_entrypoint()
def p1_dbg_erp_many(subjects: str = "002,005,010,015"):
    for _ in p1_dbg_erp.map(subjects.split(","), return_exceptions=True):
        pass
