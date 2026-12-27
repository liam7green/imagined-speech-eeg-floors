"""Summarise X6 evaluation rows (local; numpy/pandas only).

.venv/bin/python experiments/x6_foundation/summarize.py
Writes experiments/x6_foundation/results_summary.csv and results_tables.md.
Subject-level 95% CIs: percentile bootstrap over subjects (10,000 resamples). Paired
differences use the per-subject difference against the better spectral baseline
(log band power or tangent space, chosen per montage x task x split; this choice favours
the baseline) and against the time-locked control 'wave' (5-Hz low-passed waveforms).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
B = 10_000
RNG = np.random.default_rng(0)


def boot_ci(x: np.ndarray) -> tuple[float, float, float]:
    x = np.asarray(x, float)
    idx = RNG.integers(0, len(x), size=(B, len(x)))
    m = x[idx].mean(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def main() -> None:
    rows = pd.DataFrame(json.loads((HERE / "eval_rows.json").read_text()))
    ft = HERE / "eval_rows_finetune.json"
    if ft.exists():  # cross-subject light fine-tuning rows (kind "finetune")
        rows = pd.concat([rows, pd.DataFrame(json.loads(ft.read_text()))], ignore_index=True)
    rows = rows[rows["permute"] == 0]
    out = []
    keys = ["montage", "task", "split"]
    for (mont, task, split), g in rows.groupby(keys):
        cls = g[g["kind"] == "classical"]
        best_name = cls.groupby("feature")["acc"].mean().idxmax() if len(cls) else None
        best = cls[cls["feature"] == best_name].set_index("subject") if best_name else None
        for feat, h in g.groupby("feature"):
            h = h.set_index("subject").sort_index()
            a, alo, ahi = boot_ci(h["acc"].to_numpy())
            b, blo, bhi = boot_ci(h["bits"].to_numpy())
            rec = dict(montage=mont, task=task, split=split, feature=feat, kind=h["kind"].iloc[0],
                       dim=int(h["dim"].iloc[0]), n_subj=len(h), acc=a, acc_lo=alo, acc_hi=ahi, bits=b,
                       bits_lo=blo, bits_hi=bhi, frac_subj_above_chance=float((h["acc"] > 0.5).mean()))
            if best is not None and feat != best_name:
                common = h.index.intersection(best.index)
                da = h.loc[common, "acc"] - best.loc[common, "acc"]
                db = h.loc[common, "bits"] - best.loc[common, "bits"]
                rec.update(ref=best_name, d_acc=boot_ci(da)[0], d_acc_lo=boot_ci(da)[1], d_acc_hi=boot_ci(da)[2],
                           d_bits=boot_ci(db)[0], d_bits_lo=boot_ci(db)[1], d_bits_hi=boot_ci(db)[2])
            wave = g[g["feature"] == "wave"].set_index("subject")
            if len(wave) and feat != "wave":  # time-locked (ERP/EOG-like) control baseline
                common = h.index.intersection(wave.index)
                dw = h.loc[common, "acc"] - wave.loc[common, "acc"]
                rec.update(d_acc_wave=boot_ci(dw)[0], d_acc_wave_lo=boot_ci(dw)[1], d_acc_wave_hi=boot_ci(dw)[2])
            out.append(rec)
    df = pd.DataFrame(out)
    df.to_csv(HERE / "results_summary.csv", index=False, float_format="%.4f")

    lines = []
    for (task, split), g in df.groupby(["task", "split"]):
        lines.append(f"\n### {task} / {split}\n")
        lines.append("| montage | feature | dim | acc [95% CI] | bits/trial [95% CI] | Δacc vs best spectral "
                     "baseline [95% CI] | Δacc vs wave [95% CI] |")
        lines.append("|---|---|---:|---|---|---|---|")
        order = {"m8": 0, "m8c": 1, "m5": 2, "m62": 3}
        g = g.assign(_o=g["montage"].map(order)).sort_values(["_o", "acc"], ascending=[True, False])
        for _, r in g.iterrows():
            d = (f"{r['d_acc']:+.3f} [{r['d_acc_lo']:+.3f}, {r['d_acc_hi']:+.3f}] vs {r['ref']}"
                 if isinstance(r.get("ref"), str) else "(reference)" if r["kind"] == "classical" else "")
            w = (f"{r['d_acc_wave']:+.3f} [{r['d_acc_wave_lo']:+.3f}, {r['d_acc_wave_hi']:+.3f}]"
                 if "d_acc_wave" in r and pd.notna(r.get("d_acc_wave")) else "")
            lines.append(f"| {r['montage']} | {r['feature']} | {r['dim']} | {r['acc']:.3f} [{r['acc_lo']:.3f}, "
                         f"{r['acc_hi']:.3f}] | {r['bits']:+.3f} [{r['bits_lo']:+.3f}, {r['bits_hi']:+.3f}] | {d} | {w} |")
    (HERE / "results_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    # compact pivots: acc [95% CI] (and bits) per feature x task/split, one table per montage
    comp = []
    cols = [("eoec", "within"), ("eoec", "cross"), ("mi", "within"), ("mi", "cross")]
    for mont in ["m8", "m8c", "m5", "m62"]:
        g = df[df["montage"] == mont]
        if not len(g):
            continue
        comp.append(f"\n#### {mont}\n")
        comp.append("| feature | dim | EO/EC within | EO/EC cross | MI within | MI cross | MI cross bits | "
                    "MI cross Δ vs best spectral |")
        comp.append("|---|---:|---|---|---|---|---|---|")
        feats = g.groupby("feature")["acc"].mean().sort_values(ascending=False).index
        kinds = {"classical": 0, "time": 1, "fm": 2, "finetune": 3}
        feats = sorted(feats, key=lambda f: (kinds.get(g[g.feature == f]["kind"].iloc[0], 9),
                                             -g[(g.feature == f) & (g.task == "mi") & (g.split == "cross")]["acc"].sum()))
        for f in feats:
            h = g[g["feature"] == f]
            cells = []
            for t, sp in cols:
                r = h[(h.task == t) & (h.split == sp)]
                cells.append(f"{r.acc.iloc[0]:.3f} [{r.acc_lo.iloc[0]:.2f}, {r.acc_hi.iloc[0]:.2f}]" if len(r) else "–")
            r = h[(h.task == "mi") & (h.split == "cross")]
            bits = f"{r.bits.iloc[0]:+.3f}" if len(r) else "–"
            dd = (f"{r.d_acc.iloc[0]:+.3f} [{r.d_acc_lo.iloc[0]:+.3f}, {r.d_acc_hi.iloc[0]:+.3f}]"
                  if len(r) and pd.notna(r.d_acc.iloc[0]) else "ref" if len(r) and r.kind.iloc[0] == "classical" else "–")
            comp.append(f"| {f} | {int(h.dim.iloc[0])} | " + " | ".join(cells) + f" | {bits} | {dd} |")
    (HERE / "report_tables.md").write_text("\n".join(comp) + "\n")

    perm = HERE / "eval_rows_perm1.json"
    if perm.exists():
        p = pd.DataFrame(json.loads(perm.read_text()))
        print("\nLabel-permutation control (labels shuffled within subject x block):")
        for (feat, mont, task, split), g in p.groupby(["feature", "montage", "task", "split"]):
            a, alo, ahi = boot_ci(g["acc"].to_numpy())
            b, blo, bhi = boot_ci(g["bits"].to_numpy())
            print(f"  {mont} {task:5s} {split:6s} {feat:28s} acc {a:.3f} [{alo:.3f},{ahi:.3f}]  "
                  f"bits {b:+.3f} [{blo:+.3f},{bhi:+.3f}]")


if __name__ == "__main__":
    main()
