"""Tabulate collected cell results (local, results/*.json -> results/cells_table.csv)."""
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from sdx.stats import holm  # noqa: E402

c = json.load(open("experiments/p0_step4_chisco/results/cells.json"))
rows = []
for r in c:
    if r["name"].startswith("SMOKE"):
        continue
    o = r["observed"]
    rows.append(dict(sub=r["subject"][-2:], name=r["name"], fam=r["fam"], n=r["n_trials"], acc=o["acc"] * 100,
                     bal=o["bal_acc"] * 100, prior_acc=o["prior_acc"] * 100, bits=o["info_bits"], p=r.get("p"),
                     p_bal=r.get("p_bal"), p_acc=r.get("p_acc"), null_bits=r.get("null_mean"),
                     null_bal=(r.get("null_bal_mean") or np.nan) * 100, null_acc=(r.get("null_acc_mean") or np.nan) * 100))
d = pd.DataFrame(rows)
for col, src in (("p_holm", "p"), ("pb_holm", "p_bal"), ("pa_holm", "p_acc")):
    d[col] = np.nan
    for (s, f), g in d[d.fam.isin(["F2", "F3", "F4"])].groupby(["sub", "fam"]):
        d.loc[g.index, col] = holm(g[src].to_numpy())
    g = d[d.fam == "F1"]
    d.loc[g.index, col] = holm(g[src].to_numpy())
d.to_csv("experiments/p0_step4_chisco/results/cells_table.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 260)
    pd.set_option("display.max_rows", 300)
    for fam in ["F1", "F2", "F3", "F4", "D"]:
        x = d[d.fam == fam].sort_values(["name", "sub"])
        cols = ["name", "sub", "n", "acc", "bal", "prior_acc", "bits", "null_bits", "p", "p_holm", "null_bal", "p_bal",
                "pb_holm", "null_acc", "p_acc", "pa_holm"]
        print(x[cols].round(4).to_string(index=False))
