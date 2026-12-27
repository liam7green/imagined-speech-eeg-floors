"""Plug measured EEG channels into the X5 simulators.

Two sources, both optional (the script skips whatever does not exist yet):

* X1 held-out predictions: parquet files under /vol/results/x1_capacity/preds/ with columns
  y_true, p_0..p_{K-1} (decoder posterior), prior_0..prior_{K-1} (fold training prior). Download:
      .venv/bin/modal volume get speech-decoding /results/x1_capacity/preds <local_dir>
* X7 switch channels: experiments/x7_intent/results/switch_channels.csv with columns hit_rate,
  false_alarm_rate, decision_s (window incl. the 1 s query offset), latency_s, bits_per_s.

Usage (from experiments/x5_info_budget):
    ../../.venv/bin/python plugins.py --tables <tables_dir> [--preds <dir>] [--switch <csv>] [--trial-s 4.5]
writes results/sim_measured.csv. From Python:
    import sim, plugins
    tab = sim.Table.load("<tables_dir>/smollm2-135m__dd__full.npz").subset(60, seed=1)
    rows = plugins.simulate_preds_file("x.parquet", trial_s=4.5, table=tab)
    rows = plugins.simulate_switch(hit=0.8, fa=0.05, window_s=2.0, table=tab)
Every call returns one dict per (control in real/null/shuffled) x (policy) with wpm, residual
error, neural bits used per word, etc. (see sim._summarise).
"""

from __future__ import annotations

import argparse
import glob
import math
import os

import numpy as np
import pandas as pd

import sim

HERE = os.path.dirname(os.path.abspath(__file__))
SWITCH_CSV = os.path.join(HERE, "..", "x7_intent", "results", "switch_channels.csv")


def load_preds(src) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(P [n,K], y [n], mean training prior [K]) from an X1 predictions parquet/csv or DataFrame."""
    df = src if isinstance(src, pd.DataFrame) else (pd.read_parquet(src) if str(src).endswith(".parquet") else pd.read_csv(src))

    def mat(prefix):
        cols = sorted((c for c in df.columns if c.startswith(prefix) and c[len(prefix):].isdigit()), key=lambda c: int(c[len(prefix):]))
        return df[cols].to_numpy(float)

    P, y = mat("p_"), df["y_true"].to_numpy(int)
    PR = mat("prior_")
    prior = PR.mean(0) if PR.size else np.bincount(y, minlength=P.shape[1]) / len(y)
    return P, y, prior / prior.sum()


def simulate_preds_file(path, trial_s: float, table: sim.Table, cfg: sim.Config | None = None, temperature: float = 1.0,
                        policies=("words", "letters_lm"), **kw) -> list[dict]:
    P, y, prior = load_preds(path)
    ch = sim.Posterior(P, y, trial_s, prior_train=prior, temperature=temperature, name=os.path.basename(str(path)))
    rows = sim.run_class_channel(table, ch, cfg or patience(trial_s), policies=policies, **kw)
    for r in rows:
        r.update(source=str(path), n_trials=len(y), K=P.shape[1], acc_argmax=float(np.mean(P.argmax(1) == y)),
                 log_score_bits_per_trial=ch.log_score_bits)
    return rows


def simulate_switch(hit: float, fa: float, window_s: float, table: sim.Table, cfg: sim.Config | None = None,
                    policies=("words", "letters_lm"), **kw) -> list[dict]:
    """Binary brain switch scanned over LM-ranked groups: one query per window_s seconds."""
    ch = sim.Switch(hit, fa, window_s)
    rows = sim.run_class_channel(table, ch, cfg or patience(window_s), policies=policies, **kw)
    for r in rows:
        r.update(hit=hit, fa=fa, window_s=window_s)
    return rows


def patience(T: float) -> sim.Config:
    """Same session model as run_sims.patience_cfg: give up after 10 min per word / 5 min per letter."""
    return sim.Config(max_uses_word=max(1, math.ceil(600 / T)), max_uses_char=max(1, math.ceil(300 / T)))


def switch_rows(path: str = SWITCH_CSV) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame()
    d = pd.read_csv(path)
    d = d[np.isfinite(d.get("hit_rate", np.nan)) & np.isfinite(d.get("false_alarm_rate", np.nan))]
    win = d["decision_s"] if "decision_s" in d else d["latency_s"]
    return d.assign(window_s=win)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", required=True)
    ap.add_argument("--table", default="smollm2-135m__dd__full")
    ap.add_argument("--n-msgs", type=int, default=40)
    ap.add_argument("--preds", default=None, help="directory of X1 prediction parquet files")
    ap.add_argument("--switch", default=SWITCH_CSV)
    ap.add_argument("--trial-s", type=float, default=4.5, help="seconds per imagined-speech trial incl. inter-trial time")
    ap.add_argument("--max-switch-rows", type=int, default=12)
    a = ap.parse_args()
    tab = sim.Table.load(os.path.join(a.tables, a.table + ".npz")).subset(a.n_msgs, seed=1)
    rows = []
    for f in sorted(glob.glob(os.path.join(a.preds, "**", "*.parquet"), recursive=True)) if a.preds else []:
        rows += [dict(kind="x1_posteriors", **r) for r in simulate_preds_file(f, a.trial_s, tab)]
        print("x1", f, flush=True)
    sw = switch_rows(a.switch)
    if len(sw):
        sw = sw.sort_values("bits_per_s", ascending=False).head(a.max_switch_rows) if "bits_per_s" in sw else sw.head(a.max_switch_rows)
        for _, s in sw.iterrows():
            extra = {k: s[k] for k in ("dataset", "subject", "rule", "T_int", "bits_per_s", "latency_s") if k in s}
            rows += [dict(kind="x7_switch", **{f"x7_{k}": v for k, v in extra.items()}, **r)
                     for r in simulate_switch(float(s.hit_rate), float(s.false_alarm_rate), float(s.window_s), tab)]
    if not rows:
        print("no measured inputs found (X1 preds dir / X7 switch_channels.csv); nothing written")
        return
    out = os.path.join(HERE, "results", "sim_measured.csv")
    pd.DataFrame(rows).to_csv(out, index=False)
    print("wrote", out, len(rows))


if __name__ == "__main__":
    main()
