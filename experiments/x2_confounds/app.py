"""X2 confound and leakage audit (ds003626, FEIS): Modal app.

Run from the project root (always --detach for long runs):
    PYTHONPATH=. .venv/bin/modal run experiments/x2_confounds/app.py::probe            # timing probe (permuted labels)
    PYTHONPATH=. .venv/bin/modal run --detach experiments/x2_confounds/app.py::main    # all jobs + aggregation
    PYTHONPATH=. .venv/bin/modal run experiments/x2_confounds/app.py::aggregate        # re-aggregate only
    .venv/bin/modal volume get --force speech-decoding /results/x2_confounds/summary experiments/x2_confounds/results

Outputs: /vol/results/x2_confounds/{rows,measures,preds,perm,summary}/ ; summary CSVs are copied to
experiments/x2_confounds/results/. Analysis code: x2lib.py (workers), x2agg.py (aggregation).
"""

from __future__ import annotations

import os

import modal

from cloud.common import CPU_S, VOL, app_tags, base_image, vol, with_local

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{VOL}/results/x2_confounds"
image = with_local(base_image).add_local_dir(HERE, "/root/x2", ignore=["results", "figures", "__pycache__", "*.md", "*.png", "*.csv"])
app = modal.App("sd-x2-confounds", tags=app_tags("x2"))

DS_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 11)]
FEIS_SUBJECTS = [f"{i:02d}" for i in range(1, 22)]
KARA_SUBJECTS = ["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18", "MM19", "MM20", "MM21", "P02"]
W_LIGHT = dict(CPU_S, memory=6144, timeout=5400)
W_DENSE = dict(CPU_S, memory=6144, timeout=7200)
W_FEIS = dict(CPU_S, memory=4096, timeout=5400)
W_PERM = dict(CPU_S, memory=4096, timeout=7200)


def _lib():
    import sys

    if "/root/x2" not in sys.path:
        sys.path.insert(0, "/root/x2")
    import x2lib

    return x2lib


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_S, memory=8192, timeout=1800))
def probe_fn() -> dict:
    import json

    out = _lib().probe()
    print("PROBE", json.dumps(out, default=str), flush=True)
    return out


@app.function(image=image, volumes={VOL: vol}, **W_LIGHT)
def ds_light_fn(subject: str) -> dict:
    vol.reload()
    return _lib().ds_light(subject)


@app.function(image=image, volumes={VOL: vol}, **W_DENSE)
def ds_dense_fn(args: tuple) -> dict:
    vol.reload()
    subject, part = args
    return _lib().ds_dense(subject, part)


@app.function(image=image, volumes={VOL: vol}, **W_FEIS)
def feis_fn(subject: str) -> dict:
    vol.reload()
    return _lib().feis_subject(subject)


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_S, memory=8192, timeout=5400))
def kara_fn(subject: str) -> dict:
    vol.reload()
    return _lib().kara_subject(subject)


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_S, memory=12288, timeout=5400))
def ugr_fn(subject: str) -> dict:
    vol.reload()
    return _lib().ugr_subject(subject)


@app.local_entrypoint()
def ugr(subjects: str = ""):
    subs = subjects.split(",") if subjects else [f"sub-{i:02d}" for i in range(1, 16)]
    print(list(ugr_fn.map(subs, return_exceptions=True)))
    print(aggregate_fn.remote())


@app.function(image=image, volumes={VOL: vol}, **W_FEIS)
def feisfix_fn(subject: str) -> dict:
    vol.reload()
    return _lib().feis_stage_leak(subject)


@app.local_entrypoint()
def feisfix():
    print(list(feisfix_fn.map(FEIS_SUBJECTS, return_exceptions=True)))
    print(aggregate_fn.remote())


@app.function(image=image, volumes={VOL: vol}, **W_PERM)
def perm_fn(args: tuple) -> dict:
    vol.reload()
    claim, subject, n_perm, seed = args
    return _lib().perm_claim(claim, subject, int(n_perm), int(seed))


@app.function(image=image, volumes={VOL: vol}, **dict(CPU_S, memory=8192, timeout=1800))
def aggregate_fn() -> dict:
    import sys

    vol.reload()
    if "/root/x2" not in sys.path:
        sys.path.insert(0, "/root/x2")
    import x2agg

    out = x2agg.aggregate()
    vol.commit()
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=4 * 3600)
def orchestrate(groups: list[str], n_perm_ds: int = 200, n_perm_feis: int = 100) -> dict:
    """Launch worker groups concurrently, wait, then aggregate (survives a local disconnect)."""
    import time

    t0 = time.time()
    handles = {}
    if "dense" in groups:
        handles["dense"] = ds_dense_fn.spawn_map([(s, p) for p in ("tr", "misc") for s in DS_SUBJECTS])
    if "light" in groups:
        handles["light"] = ds_light_fn.spawn_map(DS_SUBJECTS)
    if "feis" in groups:
        handles["feis"] = feis_fn.spawn_map(FEIS_SUBJECTS)
    if "kara" in groups:
        handles["kara"] = kara_fn.spawn_map(KARA_SUBJECTS)
    if "perm" in groups:
        jobs = [(k, s, n_perm_ds, 1000 * i + j) for i, k in enumerate(("K1", "K2", "K3")) for j, s in enumerate(DS_SUBJECTS)]
        jobs += [("K4", s, n_perm_feis, 4000 + j) for j, s in enumerate(FEIS_SUBJECTS)]
        handles["perm"] = perm_fn.spawn_map(jobs)
    print(f"spawned {list(handles)}", flush=True)
    # spawn_map returns None in some client versions; poll the volume for completion markers instead.
    expected = {
        "dense": [f"{OUT}/rows/ds003626_{s}_dense_{p}_{'trend' if p == 'tr' else 'm4'}.parquet" for p in ("tr", "misc") for s in DS_SUBJECTS],
        "light": [f"{OUT}/rows/ds003626_{s}_light_f.parquet" for s in DS_SUBJECTS],
        "feis": [f"{OUT}/rows/feis_{s}_feis_leak.parquet" for s in FEIS_SUBJECTS],
        "kara": [f"{OUT}/rows/karaone_{s}_kara_imagined.parquet" for s in KARA_SUBJECTS],
        "perm": [f"{OUT}/perm/{k}_{s}.parquet" for k in ("K1", "K2", "K3") for s in DS_SUBJECTS] + [f"{OUT}/perm/K4_{s}.parquet" for s in FEIS_SUBJECTS],
    }
    want = [p for g in groups for p in expected.get(g, [])]
    deadline = t0 + 4 * 3600 - 900
    while time.time() < deadline:
        vol.reload()
        done = [p for p in want if os.path.exists(p)]
        print(f"[{(time.time() - t0) / 60:.1f} min] {len(done)}/{len(want)} done", flush=True)
        if len(done) == len(want):
            break
        time.sleep(120)
    agg = aggregate_fn.remote()
    return {"minutes": (time.time() - t0) / 60, "aggregate": agg}


@app.local_entrypoint()
def probe():
    import json

    print(json.dumps(probe_fn.remote(), indent=1, default=str))


@app.local_entrypoint()
def main(groups: str = "dense,light,feis,kara,perm", n_perm_ds: int = 200, n_perm_feis: int = 100):
    import json

    res = orchestrate.remote([g for g in groups.split(",") if g], n_perm_ds, n_perm_feis)
    print(json.dumps(res, indent=1, default=str))


@app.local_entrypoint()
def kara_probe(subject: str = "MM05"):
    print(kara_fn.remote(subject))


@app.local_entrypoint()
def aggregate():
    import json

    print(json.dumps(aggregate_fn.remote(), indent=1, default=str))
