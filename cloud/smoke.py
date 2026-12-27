"""Smoke test: builds the shared image, checks packages, volume writes and outbound network.

PYTHONPATH=. .venv/bin/modal run cloud/smoke.py
"""

import modal

from cloud.common import CPU_S, VOL, app_tags, image, vol

app = modal.App("sd-smoke", tags=app_tags("smoke"))


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def check() -> dict:
    import importlib
    import json
    import os
    from pathlib import Path

    import requests

    out: dict = {}
    for m in ["numpy", "scipy", "pandas", "pyarrow", "sklearn", "mne", "pyriemann", "torch",
              "braindecode", "transformers", "remotezip", "cmudict", "statsmodels", "h5py", "boto3"]:
        try:
            out[m] = str(getattr(importlib.import_module(m), "__version__", "ok"))
        except Exception as e:  # noqa: BLE001
            out[m] = f"ERR {e!r}"
    import torch

    import sdx.schema  # noqa: F401  (local package shipped into the image)

    out["cuda"] = bool(torch.cuda.is_available())
    out["cpu_count"] = os.cpu_count()
    urls = {
        "openneuro_s3": "https://s3.amazonaws.com/openneuro.org/ds003626/dataset_description.json",
        "osf_api": "https://api.osf.io/v2/nodes/6sh5d/",
        "zenodo": "https://zenodo.org/api/records/3554128",
        "huggingface": "https://huggingface.co/api/models/gpt2",
    }
    for k, u in urls.items():
        try:
            out[f"net_{k}"] = requests.get(u, timeout=20).status_code
        except Exception as e:  # noqa: BLE001
            out[f"net_{k}"] = f"ERR {e!r}"
    p = Path(VOL) / "_smoke"
    p.mkdir(parents=True, exist_ok=True)
    (p / "ok.json").write_text(json.dumps(out, indent=1, default=str))
    vol.commit()
    return out


@app.local_entrypoint()
def main():
    import json

    print(json.dumps(check.remote(), indent=1, default=str))
