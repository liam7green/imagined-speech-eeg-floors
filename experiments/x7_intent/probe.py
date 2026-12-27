"""X7 probe: read-only metadata / design facts for the datasets used by X7 (small JSON output).

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run experiments/x7_intent/probe.py
"""

import json

import modal

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-x7-probe", tags=app_tags("x7"))


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=900)
def probe() -> dict:
    from pathlib import Path

    import numpy as np
    import pandas as pd

    from sdx import schema

    vol.reload()
    out = {}
    for ds in ("ds003626", "feis", "karaone", "ugr_mindvoice"):
        d = Path(VOL) / "std" / ds
        if not (d / "meta.json").exists():
            out[ds] = {"ready": False, "files": sorted(p.name for p in d.glob("*"))[:20] if d.exists() else []}
            continue
        try:
            meta = schema.load_meta(ds)
            tr = schema.load_trials(ds)
        except Exception as e:  # noqa: BLE001
            out[ds] = {"ready": False, "error": repr(e)}
            continue
        info = {
            "ready": True,
            "keys": sorted(meta),
            "sfreq": meta.get("sfreq"),
            "tmin": meta.get("tmin"),
            "n_times": meta.get("n_times"),
            "time_zero": meta.get("time_zero"),
            "windows": meta.get("windows"),
            "conditions": meta.get("conditions"),
            "reference": meta.get("reference"),
            "filters_applied": meta.get("filters_applied"),
            "design": meta.get("design"),
            "notes": meta.get("notes"),
            "n_ch": len(meta["ch_names"]),
            "non_eeg": [(n, t) for n, t, in zip(meta["ch_names"], meta["ch_types"]) if t != "eeg"],
            "eeg_names_head": [n for n, t in zip(meta["ch_names"], meta["ch_types"]) if t == "eeg"][:70],
            "ch_std_head": meta.get("ch_std", [])[:70],
            "has_ch_pos": bool(meta.get("ch_pos")),
            "trial_cols": list(tr.columns),
            "n_trials": int(len(tr)),
            "subjects": sorted(tr["subject"].astype(str).unique().tolist()),
            "by_condition": tr.groupby("condition").size().to_dict(),
            "bad_by_condition": tr.groupby("condition")["bad"].mean().round(4).to_dict(),
            "head_rows": tr.head(12).astype(str).to_dict(orient="records"),
        }
        s0 = info["subjects"][0]
        g = tr[tr["subject"].astype(str) == s0].sort_values(["session", "order_in_session"])
        runs = (
            g.groupby(["session", "run", "condition"], sort=False)
            .agg(n=("trial_uid", "size"), first_order=("order_in_session", "min"), last_order=("order_in_session", "max"),
                 onset_min=("onset_s", "min"), onset_max=("onset_s", "max"))
            .reset_index()
        )
        info["runs_first_subject"] = runs.astype(str).to_dict(orient="records")
        info["per_subject_condition"] = tr.groupby(["subject", "condition"]).size().unstack(fill_value=0).astype(int).to_dict(orient="index")
        if "session" in tr:
            info["sessions_per_subject"] = tr.groupby("subject")["session"].nunique().astype(int).to_dict()
        if ds == "ds003626":
            rest = tr[tr["condition"] == "rest"]
            info["rest_rows"] = rest.head(12).astype(str).to_dict(orient="records")
            info["rest_cols_nonnull"] = {c: rest[c].astype(str).unique()[:6].tolist() for c in rest.columns}
        X = schema.load_X(ds, s0)
        info["X_shape_first_subject"] = list(X.shape)
        out[ds] = info
    for ds in ("feis", "ds003626", "karaone"):
        p = Path(VOL) / "std" / ds / "verification.json"
        if p.exists():
            v = json.loads(p.read_text())
            out[ds + "_verification_keys"] = sorted(v)[:40]
    res = Path(VOL) / "results"
    out["results_dirs"] = sorted(p.name for p in res.glob("*")) if res.exists() else []
    return json.loads(json.dumps(out, default=str))


@app.local_entrypoint()
def main(out: str = "experiments/x7_intent/probe.json"):
    res = probe.remote()
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    for ds, v in res.items():
        if isinstance(v, dict):
            print(ds, "ready" if v.get("ready") else v)
