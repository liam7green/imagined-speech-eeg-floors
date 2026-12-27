"""X6 step 1b: which pretrained EEG foundation models actually load and run on 8 and 5 scalp channels?

PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/load_probe.py
"""

import modal

from cloud.common import CPU_M, VOL, app_tags, image, vol

app = modal.App("sd-x6-loadprobe", tags=app_tags("x6"))

MONT8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
MONT5 = ["FC5", "FC6", "C3", "C4", "Cz"]

# name: (class, repo, from_pretrained kwargs builder key, sfreq, n_times, forward-kwargs key)
SPECS = {
    "labram": ("Labram", "braindecode/labram-pretrained", {}, 200, 800, "ch_names"),
    "cbramod": ("CBraMod", "braindecode/cbramod-pretrained", {"n_chans": None}, 200, 800, None),
    "eegpt": ("EEGPT", "braindecode/eegpt-pretrained", {"chs_info": None, "chan_proj_type": "none"}, 256, 1024, None),
    "biot_prest16": ("BIOT", "braindecode/biot-pretrained-prest-16chs", {"chs_info": None, "channel_strategy": "spline"}, 200, 800, None),
    "biot_six18": ("BIOT", "braindecode/biot-pretrained-six-datasets-18chs", {"chs_info": None, "channel_strategy": "spline"}, 200, 800, None),
    "biot_prest16_slots": ("BIOT", "braindecode/biot-pretrained-prest-16chs", {"n_chans": None}, 200, 800, None),
    "reve_base": ("REVE", "brain-bzh/reve-base", {"chs_info": None, "on_non_divisible": "pad"}, 200, 800, None),
    "zuna": ("ZUNA", "braindecode/ZUNA", {"chs_info": None}, 256, 1024, None),
    "luna_base": ("LUNA", "PulpBio/LUNA", {"chs_info": None, "filename": "LUNA_base.safetensors", "embed_dim": 64,
                                            "num_queries": 4, "depth": 8}, 256, 1024, None),
    "eegdino_small": ("EEGDINO", "braindecode/eegdino-small-pretrained", {"n_chans": None}, 200, 800, None),
    "signaljepa": ("SignalJEPA", "braindecode/signal-jepa", {"chs_info": None}, 128, 512, None),
    "steegformer_small": ("STEEGFormer", "braindecode/STEEGFormer-small", {"chs_info": None}, 128, 512, None),
    "axon": ("AXON", "MannasAI/axon-eeg", {"chs_info": None}, 200, 800, None),
    "pratibha2": ("Pratibha2", "braindecode/pratibha2-pretrained", {"chs_info": None}, 200, 800, None),
    "guetschel2026": ("Guetschel2026", "PierreGtch/eeg-fm-masking_jepa_r9cm_L2", {"chs_info": None}, 200, 800, None),
    "codebrain": ("CodeBrain", "braindecode/codebrain-pretrained", {"n_chans": None}, 200, 800, None),
    "neurorvq": ("NeuroRVQ", "braindecode/neurorvq-eeg-pretrained", {"chs_info": None}, 200, 800, None),
    "brainomni_tiny": ("BrainOmni", "braindecode/brainomni-tiny-pretrained", {"chs_info": None}, 256, 1024, None),
    "mirepnet": ("MIRepNet", "braindecode/mirepnet-pretrained", {"chs_info": None}, 250, 1000, None),
    "bendr": ("BENDR", "braindecode/braindecode-bendr", {"chs_info": None, "channel_strategy": "spline"}, 250, 1000, None),
}


def _chs_info(names, sfreq):
    import mne

    info = mne.create_info(names, sfreq, "eeg")
    info.set_montage(mne.channels.make_standard_montage("standard_1005"), match_case=False)
    return info["chs"]


def _shapes(o, prefix=""):
    import torch

    out = {}
    if isinstance(o, torch.Tensor):
        out[prefix or "out"] = list(o.shape)
    elif isinstance(o, dict):
        for k, v in o.items():
            out.update(_shapes(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o[:4]):
            out.update(_shapes(v, f"{prefix}[{i}]"))
    elif o is None:
        out[prefix] = None
    return out


@app.function(image=image, volumes={VOL: vol}, timeout=3600, cpu=2.0, memory=12288)
def probe(names: list[str]) -> dict:
    import json
    import time
    import traceback
    import warnings
    from pathlib import Path

    import braindecode.models as bm
    import torch

    torch.set_num_threads(2)
    res = {}
    for name in names:
        cls_name, repo, kw0, sfreq, n_times, fwd = SPECS[name]
        for mont_name, mont in (("m8", MONT8), ("m5", MONT5)):
            key = f"{name}/{mont_name}"
            r: dict = {"repo": repo}
            t0 = time.time()
            try:
                kw = dict(kw0)
                if "chs_info" in kw:
                    kw["chs_info"] = _chs_info(mont, sfreq)
                if "n_chans" in kw:
                    kw["n_chans"] = len(mont)
                kw.setdefault("n_times", n_times)
                kw.setdefault("sfreq", sfreq)
                with warnings.catch_warnings(record=True) as wl:
                    warnings.simplefilter("always")
                    model = getattr(bm, cls_name).from_pretrained(repo, **kw)
                r["load_warnings"] = list({str(w.message)[:240] for w in wl})[:6]
                model.eval()
                r["load_s"] = round(time.time() - t0, 1)
                summ = model._pretrained_summary()
                r["loaded_pct"] = round(float(summ["percent"]), 1)
                r["new_modules"] = summ["new"][:8]
                r["n_params"] = int(sum(p.numel() for p in model.parameters()))
                r["card_datasets"] = list(getattr(model.card_data, "datasets", None) or [])[:30] if model.card_data else None
                x = torch.randn(4, len(mont), n_times) * 20.0  # ~20 uV-scale noise (scale-free check only)
                fk = {"ch_names": mont} if fwd == "ch_names" else {}
                with torch.inference_mode():
                    out = model(x, return_features=True, **fk)
                    t1 = time.time()
                    for _ in range(2):
                        out = model(x, return_features=True, **fk)
                    r["fwd_ms_per_epoch"] = round((time.time() - t1) / 8 * 1000, 1)
                r["out_shapes"] = _shapes(out)
                emb = out.get("embedding") if isinstance(out, dict) else None
                if emb is not None:
                    r["emb_std_across_batch"] = float(emb.std(0).mean())
                r["ok"] = True
            except Exception as e:  # noqa: BLE001
                r["ok"] = False
                r["error"] = f"{type(e).__name__}: {str(e)[:600]}"
                r["tb"] = traceback.format_exc()[-1500:]
            res[key] = r
            print(key, "OK" if r.get("ok") else r.get("error", "")[:300], flush=True)
    p = Path(VOL) / "results" / "x6_foundation"
    p.mkdir(parents=True, exist_ok=True)
    (p / f"load_probe_{names[0]}.json").write_text(json.dumps(res, indent=1, default=str))
    vol.commit()
    return json.loads(json.dumps(res, default=str))


@app.function(image=image, timeout=600, cpu=1.0)
def readmes() -> dict:
    """Unit/normalisation statements in the official repos (raw README text), REVE license head."""
    import re

    import requests

    out = {}
    urls = {
        "LaBraM": "https://raw.githubusercontent.com/935963004/LaBraM/main/README.md",
        "CBraMod": "https://raw.githubusercontent.com/wjq-learning/CBraMod/main/README.md",
        "EEGPT": "https://raw.githubusercontent.com/BINE022/EEGPT/main/README.md",
        "BIOT": "https://raw.githubusercontent.com/ycq091044/BIOT/main/README.md",
        "LaBraM_finetune_engine": "https://raw.githubusercontent.com/935963004/LaBraM/main/engine_for_finetuning.py",
        "CBraMod_finetune": "https://raw.githubusercontent.com/wjq-learning/CBraMod/main/finetune_main.py",
        "EEGPT_bci2a_probe": "https://raw.githubusercontent.com/BINE022/EEGPT/main/downstream/linear_probe_EEGPT_BCIC2A.py",
        "BIOT_tuab_run": "https://raw.githubusercontent.com/ycq091044/BIOT/main/run_binary_supervised.py",
        "REVE_LICENSE": "https://huggingface.co/brain-bzh/reve-base/raw/main/LICENSE",
        "LUNA_card": "https://huggingface.co/PulpBio/LUNA/raw/main/README.md",
    }
    pat = re.compile(r"(uV|µV|μV|mV|micro|milli|unit|/ ?100|\* ?1e|1e-?\d|normaliz|scale|quantile|percentile|resampl|Hz|commercial|prohibit)", re.I)
    for k, u in urls.items():
        try:
            t = requests.get(u, timeout=30).text
            lines = [ln.strip()[:220] for ln in t.splitlines() if pat.search(ln)]
            out[k] = {"n_chars": len(t), "hits": lines[:60]}
            if k == "REVE_LICENSE":
                out[k]["head"] = t[:4000]
        except Exception as e:  # noqa: BLE001
            out[k] = f"ERR {e!r}"
    return out


@app.local_entrypoint()
def main(models: str = "", docs: bool = False):
    import json
    from pathlib import Path

    names = [m for m in models.split(",") if m] or list(SPECS)
    # spread over a few containers (download + CPU forward); each returns a dict
    chunks = [names[i::4] for i in range(4)]
    allres = {}
    for r in probe.map([c for c in chunks if c]):
        allres.update(r)
    out = Path("experiments/x6_foundation/load_probe.json")
    prev = json.loads(out.read_text()) if out.exists() else {}
    prev.update(allres)
    out.write_text(json.dumps(prev, indent=1))
    for k, r in allres.items():
        if r.get("ok"):
            print(f"{k:28s} OK loaded={r['loaded_pct']}% params={r['n_params']/1e6:.1f}M "
                  f"fwd={r['fwd_ms_per_epoch']}ms shapes={r['out_shapes']}")
        else:
            print(f"{k:28s} FAIL {r['error'][:400]}")
    if docs:
        Path("experiments/x6_foundation/readme_hits.json").write_text(json.dumps(readmes.remote(), indent=1))


@app.function(image=image, timeout=900, cpu=1.0)
def unit_grep() -> dict:
    """Grep the official preprocessing code for amplitude scaling and sampling rates."""
    import re

    import requests

    repos = {"CBraMod": ("wjq-learning/CBraMod", "main"), "EEGPT": ("BINE022/EEGPT", "main"),
             "LUNA": ("pulp-bio/BioFoundation", "main"), "STEEGFormer": ("LiuyinYang1101/STEEGFormer", "main"),
             "LaBraM": ("935963004/LaBraM", "main")}
    pat = re.compile(r"(/ ?100\b|\* ?100\b|/ ?1000\b|\* ?1e-?\d|\*\s*1000|units\s*=|'uV'|\"uV\"|µV|uV|mV|resample\(|sfreq\s*=|"
                     r"\b(128|200|250|256|512)\b\s*(Hz|#)|z-?score|normali[sz]e|quantile|percentile|clip\()", re.I)
    out = {}
    for k, (r, br) in repos.items():
        try:
            tree = requests.get(f"https://api.github.com/repos/{r}/git/trees/{br}?recursive=1", timeout=30).json()
            files = [t["path"] for t in tree.get("tree", []) if t["path"].endswith(".py")
                     and re.search(r"(prepro|process|prepare|dataset|data_module|make_|loader)", t["path"], re.I)]
            res = {"n_files": len(files), "files": files[:80], "hits": {}}
            for f in files[:40]:
                t = requests.get(f"https://raw.githubusercontent.com/{r}/{br}/{f}", timeout=30).text
                h = [ln.strip()[:200] for ln in t.splitlines() if pat.search(ln)]
                if h:
                    res["hits"][f] = h[:25]
            out[k] = res
        except Exception as e:  # noqa: BLE001
            out[k] = f"ERR {e!r}"
    return out


@app.local_entrypoint()
def units():
    import json
    from pathlib import Path

    Path("experiments/x6_foundation/unit_grep.json").write_text(json.dumps(unit_grep.remote(), indent=1))
