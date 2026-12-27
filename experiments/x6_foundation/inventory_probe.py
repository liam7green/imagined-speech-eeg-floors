"""X6 step 1: inventory of loadable pretrained EEG foundation models (run inside Modal).

PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/inventory_probe.py::main    # braindecode/HF/GitHub listing
PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/inventory_probe.py::cards   # docstrings + model cards
"""

import modal

from cloud.common import CPU_S, VOL, app_tags, image, vol

app = modal.App("sd-x6-inventory", tags=app_tags("x6"))

CANDIDATE_CLASSES = [
    "Labram", "CBraMod", "EEGPT", "BIOT", "REVE", "ZUNA", "LUNA", "CodeBrain", "EEGDINO", "CSBrain", "DIVER1",
    "STEEGFormer", "MIRepNet", "SignalJEPA", "BENDR", "BrainOmni", "NeuroRVQ", "AXON", "Pratibha2",
    "Guetschel2026", "CORTEG", "SAMBA", "EpiNT", "PBT",
]
CANDIDATE_REPOS = [
    "braindecode/labram-pretrained", "braindecode/Labram-Braindecode", "braindecode/InterpolatedLaBraM",
    "braindecode/cbramod-pretrained", "braindecode/eegpt-pretrained", "braindecode/biot-pretrained-prest-16chs",
    "braindecode/biot-pretrained-shhs-prest-18chs", "braindecode/biot-pretrained-six-datasets-18chs",
    "braindecode/braindecode-bendr", "braindecode/signal-jepa", "braindecode/signal-jepa_without-chans",
    "braindecode/SignalJEPA-pretrained", "braindecode/codebrain-pretrained", "braindecode/eegdino-small-pretrained",
    "braindecode/eegdino-medium-pretrained", "braindecode/DIVER-1-1s-small", "braindecode/STEEGFormer-base",
    "braindecode/STEEGFormer-small", "braindecode/mirepnet-pretrained", "braindecode/brainomni-base-pretrained",
    "braindecode/brainomni-tiny-pretrained", "braindecode/neurorvq-eeg-pretrained", "braindecode/ZUNA",
    "Zyphra/ZUNA1.1", "Zyphra/ZUNA", "brain-bzh/reve-base", "brain-bzh/reve-small", "brain-bzh/reve-large",
    "brain-bzh/reve-positions", "PulpBio/LUNA", "braindecode/corteg-small-pretrained",
    "braindecode/pratibha2-pretrained", "MannasAI/axon-eeg", "braindecode/universal-brain-base-eeg",
    "braindecode/EEGX", "braindecode/brainof-base-pretrained", "PierreGtch/eeg-fm-masking_jepa_r9cm_L2",
    "Pan-Junyu/LaBraM-at-Scale", "braindecode/samba-2s-pretrained", "PulpBio/FEMBA", "PulpBio/S-CEReBrO",
    "Neuralace-AI/eeg-encoder-41ch-120hz",
]


def _jsonable(o):
    import json

    return json.loads(json.dumps(o, default=str))


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def probe() -> dict:
    import inspect
    import json
    import re
    from pathlib import Path

    import braindecode
    import braindecode.models as bm
    import torch

    out: dict = {"braindecode": str(braindecode.__version__), "torch": str(torch.__version__)}
    names = sorted(n for n in dir(bm) if not n.startswith("_"))
    classes = {}
    for n in names:
        obj = getattr(bm, n)
        if inspect.isclass(obj) and issubclass(obj, torch.nn.Module):
            doc = (obj.__doc__ or "").strip().splitlines()
            try:
                sig = str(inspect.signature(obj.__init__))
            except Exception as e:  # noqa: BLE001
                sig = f"ERR {e!r}"
            classes[n] = {
                "module": obj.__module__,
                "has_from_pretrained": hasattr(obj, "from_pretrained"),
                "mro": [c.__name__ for c in obj.__mro__[1:6]],
                "doc0": doc[0] if doc else "",
                "sig": sig[:600],
            }
    out["classes"] = classes

    root = Path(braindecode.__file__).parent
    hits = []
    pat = re.compile(r"(hf_hub|huggingface|from_pretrained|load_state_dict_from_url|pretrained_weights|"
                     r"\.ckpt|\.pth|\.safetensors|zenodo|figshare|github\.com/[^\s\"']+)", re.I)
    for f in sorted(root.rglob("*.py")):
        try:
            for i, line in enumerate(f.read_text().splitlines()):
                if pat.search(line):
                    hits.append(f"{f.relative_to(root)}:{i+1}: {line.strip()[:220]}")
        except Exception:  # noqa: BLE001
            pass
    out["source_hits"] = hits[:400]
    out["n_source_hits"] = len(hits)

    from huggingface_hub import HfApi

    api = HfApi()
    hub = {}
    hub["author_braindecode"] = [
        {"id": m.id, "downloads": getattr(m, "downloads", None), "tags": (m.tags or [])[:12],
         "gated": getattr(m, "gated", None)}
        for m in api.list_models(author="braindecode", limit=200, full=True)
    ]
    out["hub"] = hub
    p = Path(VOL) / "results" / "x6_foundation"
    p.mkdir(parents=True, exist_ok=True)
    (p / "inventory_raw.json").write_text(json.dumps(out, indent=1, default=str))
    vol.commit()
    return _jsonable(out)


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def model_cards() -> dict:
    import inspect
    import json
    from pathlib import Path

    import braindecode
    import braindecode.models as bm
    import requests
    from huggingface_hub import HfApi, hf_hub_download

    out: dict = {"docs": {}, "cards": {}, "files": {}, "configs": {}}
    root = Path(braindecode.__file__).parent
    out["summary_csv"] = (root / "models" / "summary.csv").read_text()
    for n in CANDIDATE_CLASSES:
        out["docs"][n] = inspect.getdoc(getattr(bm, n)) or ""
    # channel-strategy machinery
    import braindecode.modules.channels as chm

    out["channels_module_doc"] = inspect.getdoc(chm) or ""
    out["channels_module_names"] = [n for n in dir(chm) if not n.startswith("__")]
    src = (root / "models" / "base.py").read_text().splitlines()
    out["base_channel_strategy_lines"] = [f"{i+1}: {l}" for i, l in enumerate(src) if "channel_strategy" in l][:120]

    api = HfApi()
    for r in CANDIDATE_REPOS:
        try:
            info = api.model_info(r, files_metadata=True)
            out["files"][r] = {
                "license": next((t.split(":", 1)[1] for t in (info.tags or []) if t.startswith("license:")), None),
                "gated": getattr(info, "gated", None),
                "tags": info.tags,
                "sha": info.sha,
                "siblings": [(s.rfilename, getattr(s, "size", None)) for s in (info.siblings or [])][:60],
            }
        except Exception as e:  # noqa: BLE001
            out["files"][r] = f"ERR {e!r}"
            continue
        for fn, key in (("README.md", "cards"), ("config.json", "configs")):
            try:
                path = hf_hub_download(r, fn)
                out[key][r] = Path(path).read_text()[:60000]
            except Exception as e:  # noqa: BLE001
                out[key][r] = f"ERR {type(e).__name__}"
    gh = {}
    for k, r in {"ZUNA": "Zyphra/zuna", "CodeBrain": "jingyingma01/CodeBrain", "MIRepNet": "staraink/MIRepNet",
                 "STEEGFormer": "LiuyinYang1101/STEEGFormer", "CSBrain": "yuchen2199/CSBrain",
                 "EEG-DINO": "eegdino/EEG-DINO", "DIVER": "DIVER-Project/DIVER-1", "NeuroRVQ": "KonstantinosBarmpas/NeuroRVQ",
                 "SignalJEPA": "PierreGtch/signal-jepa", "eeg-fm-masking": "PierreGtch/eeg-fm-masking"}.items():
        try:
            j = requests.get(f"https://api.github.com/repos/{r}", timeout=20).json()
            gh[k] = {"repo": r, "license": (j.get("license") or {}).get("spdx_id"), "msg": j.get("message")}
        except Exception as e:  # noqa: BLE001
            gh[k] = f"ERR {e!r}"
    out["github"] = gh
    p = Path(VOL) / "results" / "x6_foundation"
    p.mkdir(parents=True, exist_ok=True)
    (p / "model_cards.json").write_text(json.dumps(out, indent=1, default=str))
    vol.commit()
    return {"ok": True, "n_cards": len(out["cards"]), "bytes": len(json.dumps(out, default=str))}


@app.local_entrypoint()
def main():
    import json
    from pathlib import Path

    out = probe.remote()
    Path("experiments/x6_foundation/inventory_raw.json").write_text(json.dumps(out, indent=1, default=str))
    print("braindecode", out["braindecode"], "torch", out["torch"])


@app.local_entrypoint()
def cards():
    print(model_cards.remote())
