"""X6: T4 timing for the frozen encoders (separate app so a GPU-less workspace cannot break app.py).

  PYTHONPATH=. .venv/bin/modal run experiments/x6_foundation/t4_timing.py

Times fm.embed on m8 / 4-s EEGBCI epochs (batch 32) in fp32 and with autocast fp16, and records peak
CUDA memory. Hard cap: one T4 container, 15 min.
"""

from __future__ import annotations

import modal

from cloud.common import GPU_T4, VOL, app_tags, base_image, vol, with_local

image = with_local(base_image.env({"HF_XET_CACHE": "/tmp/hf_xet", "HF_HUB_DISABLE_XET": "1"}))
app = modal.App("sd-x6-t4", tags=app_tags("x6"))
EXP = f"{VOL}/results/x6_foundation"
M8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]


@app.function(image=image, volumes={VOL: vol}, **{**GPU_T4, "timeout": 900})
def t4(models: list[str], n: int = 1024) -> list[dict]:
    import json
    import time
    from pathlib import Path

    import numpy as np
    import torch

    from sdx import foundation as fm

    vol.reload()
    Xs = []
    for s in range(1, 31):
        d = np.load(Path(EXP) / "epochs" / f"S{s:03d}.npz")
        names = [str(c) for c in d["ch_names"]]
        Xs.append(np.concatenate([d["X_eoec"], d["X_mi"]])[:, [names.index(c) for c in M8]])
        if sum(len(x) for x in Xs) >= n:
            break
    X = np.concatenate(Xs)[:n].astype(np.float32)
    out = []
    for m in models:
        r = {"model": m, "n": int(len(X)), "gpu": torch.cuda.get_device_name(0)}
        try:
            chs = fm.supported_channels(m, M8)
            Xm = X[:, [M8.index(c) for c in chs]]
            Xp, _ = fm.prepare(m, Xm[:32], 125.0, chs)
            fm.load(m, chs, Xp.shape[-1], "cuda")
            for amp in (False, True):
                key = "fp16" if amp else "fp32"
                try:
                    fm.embed(m, Xm[:64], 125.0, chs, device="cuda", batch_size=32, amp=amp)  # warm-up
                    torch.cuda.synchronize()
                    torch.cuda.reset_peak_memory_stats()
                    t0 = time.perf_counter()
                    fm.embed(m, Xm, 125.0, chs, device="cuda", batch_size=32, amp=amp, pooling=("mean", "concat"))
                    torch.cuda.synchronize()
                    dt = time.perf_counter() - t0
                    r[f"s_per_1000_{key}"] = round(dt / len(Xm) * 1000, 3)
                    r[f"peak_mb_{key}"] = round(torch.cuda.max_memory_allocated() / 2**20)
                except Exception as e:  # noqa: BLE001
                    r[f"error_{key}"] = f"{type(e).__name__}: {e}"[:300]
        except Exception as e:  # noqa: BLE001
            r["error"] = f"{type(e).__name__}: {e}"[:300]
        print(r, flush=True)
        out.append(r)
        p = Path(EXP) / "runs"
        p.mkdir(parents=True, exist_ok=True)
        (p / "t4_timing.json").write_text(json.dumps(out, indent=1))
        vol.commit()
    return out


@app.local_entrypoint()
def main(models: str = ""):
    import json
    from pathlib import Path

    from sdx.foundation import SPECS

    names = [m for m in models.split(",") if m] or list(SPECS)
    res = t4.remote(names)
    Path("experiments/x6_foundation/timing_t4.json").write_text(json.dumps(res, indent=1))
