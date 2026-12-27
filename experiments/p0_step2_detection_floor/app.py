"""Phase 0 Step 2: detection-floor map (see the manuscript, Methods).

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run experiments/p0_step2_detection_floor/app.py::prep          # UGR forward + channels
    PYTHONPATH=. .venv/bin/modal run --detach experiments/p0_step2_detection_floor/app.py::prep_all
    PYTHONPATH=. .venv/bin/modal run experiments/p0_step2_detection_floor/app.py::quick --mk ds8 --sub 3
    PYTHONPATH=. .venv/bin/modal run --detach experiments/p0_step2_detection_floor/app.py::launch --mks ds8,ds64,...
    PYTHONPATH=. .venv/bin/modal run experiments/p0_step2_detection_floor/app.py::fetch
Outputs: /vol/results/p0_step2/
"""
from __future__ import annotations

from pathlib import Path

import modal

from cloud.common import CPU_S, VOL, app_tags, base_image, vol, with_local

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
image = (
    with_local(base_image)
    .add_local_file(str(HERE / "s2lib.py"), "/root/s2lib.py")
    .add_local_file(str(EXP / "r2_d5_forward_ceiling" / "d5lib.py"), "/root/d5lib.py")
    .add_local_file(str(EXP / "r2_d3_eeg_potential" / "p234lib.py"), "/root/p234lib.py")
)
app = modal.App("sd-p0-step2", tags=app_tags("p0_step2"))
OUT = "/vol/results/p0_step2"


def _lib():
    import sys
    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    import s2lib
    return s2lib


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=3600)
def fwd_ugr() -> dict:
    L = _lib()
    r = {"fwd": L.safe(L.build_forward_ugr), "ch": L.safe(L.ugr_channels)}
    vol.commit()
    return r


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=12288, timeout=3600, max_containers=12)
def srcprep(sub: str) -> dict:
    vol.reload()
    r = _lib().safe(_lib().srcprep, sub)
    vol.commit()
    return r


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=12288, timeout=3600, max_containers=25)
def noiseprep(dataset: str, subject: str) -> dict:
    import json
    vol.reload()
    extra = json.load(open(f"{OUT}/fwd/ugr_channels.json")) if dataset == "ugr_mindvoice" else None
    r = _lib().safe(_lib().noiseprep, dataset, subject, extra)
    vol.commit()
    return r


@app.local_entrypoint()
def prep():
    print(fwd_ugr.remote())


@app.function(image=image, volumes={VOL: vol}, **{**CPU_S, "cpu": 0.25, "memory": 1024, "timeout": 3 * 3600})
def prep_orch() -> list:
    L = _lib()
    out = []
    specs = [("ds003626", s) for s in L.NOISE_SUBJ["ds003626"]] + [("ugr_mindvoice", s) for s in L.NOISE_SUBJ["ugr_mindvoice"]]
    fs = [srcprep.spawn(s) for s in L.SEEG_SUBS]
    for r in noiseprep.starmap(specs, return_exceptions=True):
        print(r, flush=True)
        out.append(r if isinstance(r, dict) else {"error": repr(r)})
    for f in fs:
        r = f.get()
        print(r, flush=True)
        out.append(r)
    return out


@app.local_entrypoint()
def prep_all():
    import json
    print(json.dumps(prep_orch.remote(), default=str)[:20000])


def _run(mk, sub_idx, quick, parts, split="chrono"):
    vol.reload()
    L = _lib()
    r = L.safe(L.run_job, mk, sub_idx, quick, tuple(parts.split(",")), split)
    vol.commit()
    return r


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=4 * 3600, max_containers=40)
def job(mk: str, sub_idx: int, quick: bool = False, parts: str = "main,place,hg,ceiling,d3dec", split: str = "chrono") -> dict:
    return _run(mk, sub_idx, quick, parts, split)


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=3072, timeout=4 * 3600, max_containers=40)
def job_s(mk: str, sub_idx: int, quick: bool = False, parts: str = "main,place,hg,ceiling,d3dec", split: str = "chrono") -> dict:
    return _run(mk, sub_idx, quick, parts, split)


@app.local_entrypoint()
def quick(mk: str = "ds8", sub: int = 3, parts: str = "main,place,hg,ceiling,d3dec"):
    print(job.remote(mk, sub, True, parts))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=6144, timeout=2 * 3600, max_containers=5)
def c3(subject: str) -> dict:
    vol.reload()
    r = _lib().safe(_lib().c3_d3_repro, subject)
    vol.commit()
    return r


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=6 * 3600)
def orch(mks: str, subs: str = "", with_c3: bool = False, split: str = "chrono", parts: str = "main,place,hg,ceiling,d3dec") -> list:
    args = [(m, int(s), False, parts, split) for m in mks.split(",") for s in (subs.split(",") if subs else range(1, 11))]
    fc3 = [c3.spawn(f"sub-{i:02d}") for i in (1, 2, 3)] if with_c3 else []
    out = []
    small = [a for a in args if a[0].endswith("8")]
    big = [a for a in args if not a[0].endswith("8")]
    fb = [job.spawn(*a) for a in big]
    for a, r in zip(small, job_s.starmap(small, return_exceptions=True)):
        print(a, r, flush=True)
        out.append(r if isinstance(r, dict) else {"args": a, "error": repr(r)})
    for a, f in zip(big, fb):
        try:
            r = f.get()
        except Exception as e:  # noqa: BLE001
            r = {"args": a, "error": repr(e)}
        print(a, r, flush=True)
        out.append(r)
    for f in fc3:
        try:
            out.append(f.get())
        except Exception as e:  # noqa: BLE001
            out.append({"c3_error": repr(e)})
    return out


@app.local_entrypoint()
def launch(mks: str = "ds8,ds64,ds128,ugr8,ugr64", subs: str = "", with_c3: bool = False, split: str = "chrono",
           parts: str = "main,place,hg,ceiling,d3dec"):
    import json
    print(json.dumps(orch.remote(mks, subs, with_c3, split, parts), default=str)[:20000])


@app.local_entrypoint()
def c3_one(subject: str = "sub-01"):
    print(c3.remote(subject))


@app.function(image=image, volumes={VOL: vol}, cpu=0.5, memory=2048, timeout=900)
def _collect(sub: str = "") -> dict:
    import glob
    import os
    vol.reload()
    files = {}
    import gzip
    for pat in ("rows/*.csv", "c3/*.csv", "src/*.json", "fwd/ugr_channels.json"):
        for p in glob.glob(f"{OUT}/{pat}"):
            if "_quick" in p:
                continue
            with open(p, "rb") as f:
                b = f.read()
            rel = os.path.relpath(p, OUT)
            if p.endswith(".csv"):      # gzip server-side: laptop disk budget
                files[rel + ".gz"] = gzip.compress(b)
            else:
                files[rel] = b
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
    print(len(files), "files ->", dest, sum(len(b) for b in files.values()) / 1e6, "MB")


@app.function(image=image, cpu=0.25, memory=1024, timeout=300)
def _ear_pair(names: list) -> list:
    import s2lib
    return s2lib.ugr_ear_pair(names)


@app.local_entrypoint()
def ear():
    import json
    names = json.load(open(HERE / "results" / "raw" / "fwd" / "ugr_channels.json"))["common"]
    print("UGR linked-ear proxy:", _ear_pair.remote(names))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=3600)
def quick_summary(mk: str, sub: int, parts: str, split: str = "chrono") -> str:
    import pandas as pd
    r = _run(mk, sub, True, parts, split)
    d = pd.read_csv(f"{OUT}/rows/{r['file']}")
    d = d[d.decoder.isin(["stlda", "oracle", "oracle_smear", "oracle_testtpl"]) & d["info"].notna()]
    d["band"] = d["band"].fillna("lf") if "band" in d else "lf"
    d["design"] = d["design"].fillna("exemplar")
    return str(r) + "\n" + d.pivot_table(index=["band", "design", "K", "jitter", "amp"], columns=["decoder", "n"], values="info").round(3).to_string()


@app.local_entrypoint()
def qsum(mk: str = "ds128", sub: int = 3, parts: str = "main,hg", split: str = "chrono"):
    print(quick_summary.remote(mk, sub, parts, split))


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=900)
def _noise_diag(specs: list) -> list:
    import numpy as np
    out = []
    for ds, sub, mk in specs:
        z = np.load(f"{OUT}/noise/{ds}/{sub}_{mk}.npz", allow_pickle=False)
        lf, te = z["lf"].astype(np.float64), z["is_test"]
        r = np.sqrt((lf ** 2).mean((1, 2)))
        med = np.median(r[~te])
        out.append(dict(ds=ds, sub=sub, mk=mk, n_tr=int((~te).sum()), n_te=int(te.sum()), med_tr=float(med),
                        med_te=float(np.median(r[te])), q99_tr=float(np.quantile(r[~te], .99) / med),
                        max_tr=float(r[~te].max() / med), max_te=float(r[te].max() / med),
                        n_te_gt3=int((r[te] > 3 * med).sum()), n_tr_gt3=int((r[~te] > 3 * med).sum()),
                        n_te_gt2=int((r[te] > 2 * med).sum()), n_tr_gt2=int((r[~te] > 2 * med).sum())))
    return out


@app.local_entrypoint()
def ndiag():
    import pandas as pd
    specs = [("ds003626", f"sub-{i:02d}", m) for i in range(1, 11) for m in ("ds128", "ds8")] + \
            [("ugr_mindvoice", f"sub-{i:02d}", m) for i in range(1, 11) for m in ("ugr64", "ugr8")]
    print(pd.DataFrame(_noise_diag.remote(specs)).round(2).to_string())


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=900)
def _orc_diag(mk: str, sub_idx: int, K: int, s: float) -> str:
    import numpy as np
    from scipy.special import logsumexp
    L = _lib()
    ctx = L.Ctx()
    L.load_noise_ctx(mk, sub_idx, ctx)
    sub = L.SEEG_SUBS[sub_idx - 1]
    L.make_sensor_sources(mk, sub, ctx)
    y_src = L.classes_for(ctx.words, "length", K)
    pool = L.split_pools(y_src)
    Esrc, lam, R, E = L.reliable_templates(ctx.Es, y_src, pool, K)
    nwi = ctx.n_within
    n_te = (len(ctx.Fn_test) // K) * K
    lab_tr = np.arange(nwi) % K
    lab_te = np.arange(n_te) % K
    z = np.zeros(nwi, int)
    Fs_tr = L._sig_feats(Esrc, lab_tr, z)
    Fs_te = L._sig_feats(Esrc, lab_te, np.zeros(n_te, int))
    Fn_tr, Fn_te = ctx.Fn_train[:nwi], ctx.Fn_test[:n_te]
    M = Fs_tr[:K]
    out = [f"lam={lam:.3f} nwi={nwi} n_te={n_te}"]
    fl = lambda X: X.reshape(len(X), -1)
    for tag, Wsrc in (("halfA", Fn_tr[0::2]), ("all_train", Fn_tr), ("test_noise(peek)", Fn_te)):
        W = L.kron_whitener(Wsrc)
        PM = L._prewhite(M, W).reshape(K, -1)
        c = 0.5 * (fl(M) * PM).sum(1)
        S_cal = s * fl(Fn_tr[1::2]) @ PM.T + s * s * fl(Fs_tr[1::2]) @ PM.T - s * s * c
        S_te = s * fl(Fn_te) @ PM.T + s * s * fl(Fs_te) @ PM.T - s * s * c
        b = L._temp_fit(S_cal, lab_tr[1::2])
        P = L._temp_proba(b, S_te)
        inf, lp = L.info_bits(P, lab_te, K)
        dn_cal = (fl(Fn_tr[1::2]) @ PM.T).std(0)
        dn_te = (fl(Fn_te) @ PM.T).std(0)
        dmu = (fl(M) @ PM.T)
        out.append(f"{tag}: info={inf:.3f} beta*sd={b*S_cal.std():.3f} lp q01={np.quantile(lp,.01):.2f} q10={np.quantile(lp,.1):.2f} "
                   f"med={np.median(lp):.2f} frac<-4={np.mean(lp<-4):.3f} noise-proj sd cal={dn_cal.round(3)} te={dn_te.round(3)} "
                   f"sep={np.sqrt(2*c).round(3)} bal={L.bal_acc(P, lab_te, K):.3f}")
    return "\n".join(out)


@app.local_entrypoint()
def odiag(mk: str = "ds128", sub: int = 1, k: int = 4, s: float = 0.5):
    print(_orc_diag.remote(mk, sub, k, s))
