"""X5 simulations: neural channel x interface policy x language prior (pure numpy, runs locally).

    modal volume get speech-decoding /results/x5_info_budget/tables <dir>
    .venv/bin/python experiments/x5_info_budget/run_sims.py --tables <dir> [--only E1,E3]

Writes results/sim_*.csv. Every interface is also run with the two context-only controls:
null (same timing, zero information) and shuffled (the evidence is generated for another item
drawn from the slot's prior, as if EEG trials were shuffled across intentions). See sim.py for
the session model and the information accounting.
"""

from __future__ import annotations

import argparse
import math
import os
import time

import numpy as np
import pandas as pd

import sim

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
WPM_TARGETS = [1, 5, 10, 20, 40, 150]
CONTROLS = ("real", "null", "shuffled")

# Realistic channels (assumptions; sources cited in the manuscript). T = seconds per channel use, including
# inter-trial time.
REALISTIC = [
    ("eeg4_27", "Current project decoder: 4-class inner speech, 27% (chance 25%), ~4.5 s/trial", lambda: sim.Symmetric(4, 0.27, 4.5)),
    ("bin70_5s", "Binary imagery 70%, 5 s/decision (research report illustration)", lambda: sim.Symmetric(2, 0.70, 5.0)),
    ("bin80_4s", "Binary motor imagery 80%, 4 s/decision (good MI user)", lambda: sim.Symmetric(2, 0.80, 4.0)),
    ("switch", "Brain switch: hit 0.80, false alarm 0.05 per 2 s window", lambda: sim.Switch(0.80, 0.05, 2.0)),
    ("p300", "P300 grid, 36 options, 90%, 10 s/selection", lambda: sim.Symmetric(36, 0.90, 10.0)),
    ("ssvep", "SSVEP, 40 options, 90%, 1.0 s/selection (cue-guided best case)", lambda: sim.Symmetric(40, 0.90, 1.0)),
]
EFF_CHANNELS = ([("sym2", lambda a=a: sim.Symmetric(2, a, 1.0), a) for a in (0.6, 0.7, 0.8, 0.9, 0.95, 0.99)]
                + [("sym4", lambda a=a: sim.Symmetric(4, a, 1.0), a) for a in (0.5, 0.7, 0.9)]
                + [("sym36", lambda: sim.Symmetric(36, 0.9, 1.0), 0.9)]
                + [("switch", lambda: sim.Switch(0.8, 0.05, 1.0), 0.8), ("switch", lambda: sim.Switch(0.9, 0.02, 1.0), 0.9)])
MAIN_TABLES = ["smollm2-135m__dd__full", "qwen2.5-1.5b__dd__full", "smollm2-135m__dd__noctx", "qwen2.5-0.5b__pc__persona",
               "smollm2-135m__aac__noctx", "kn3cache__dd__full", "unigram__dd__noctx"]


def load_tables(d: str) -> dict:
    return {f[:-4]: sim.Table.load(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".npz")}


def meta(name: str) -> dict:
    p, c, r = name.split("__")
    return dict(table=name, prior=p, corpus=c, regime=r)


def patience_cfg(T: float, base: sim.Config | None = None, **kw) -> sim.Config:
    """Episodes give up (commit argmax) after 10 min per word attempt / 5 min per letter."""
    base = base or sim.Config()
    d = {**base.__dict__, "max_uses_word": max(1, math.ceil(600 / T)), "max_uses_char": max(1, math.ceil(300 / T))}
    d.update(kw)
    return sim.Config(**d)


def run_policy(tab, ch, pol: str, cfg: sim.Config):
    if pol == "words":
        return sim.policy_search_words(tab, ch, cfg)
    c2 = sim.Config(**{**cfg.__dict__, "chars": pol.split("_")[1]})
    return sim.policy_letters(tab, ch, c2)


def h_lm(tab) -> float:
    return float(-tab.l2p.mean())


def save(rows, name):
    df = pd.DataFrame(rows)
    if "control" in df:  # "null" would be read back as NaN by pandas
        df["control"] = df["control"].replace({"null": "null_evidence", "shuffled": "shuffled_evidence"})
    df.to_csv(os.path.join(RES, name), index=False)
    print(f"wrote {name}: {len(df)} rows", flush=True)
    return df


# ============================================================================ E1 efficiency vs capacity
def e1_efficiency(T: dict):
    rows = []
    letter_tabs = {"smollm2-135m__dd__full", "smollm2-135m__dd__noctx", "kn3cache__dd__full", "unigram__dd__noctx", "qwen2.5-1.5b__dd__full"}
    for name, tab in T.items():
        H = h_lm(tab)
        for fam, mk, acc in EFF_CHANNELS:
            ch = mk()
            pols = ["words"] + (["letters_lm", "letters_ng"] if name in letter_tabs else [])
            for pol in pols:
                t0 = time.time()
                s, _ = run_policy(tab, ch, pol, sim.Config())
                bound = float(sim.bound_wpm(ch.bits_per_s, H))
                rows.append(dict(**meta(name), family=fam, acc=acc, policy=pol, control="real", **sim.channel_row(ch), H_lm=H, bound_wpm=bound,
                                 efficiency=s["wpm"] / bound if bound > 0 else np.nan, secs=time.time() - t0, **s))
        print("E1", name, flush=True)
    return save(rows, "sim_efficiency.csv")


# ============================================================================ E2 required capacity
def e2_required(eff: pd.DataFrame, text_bits: pd.DataFrame | None):
    rows = []
    # simulated: C needed = W * C0 / WPM0 (WPM is proportional to 1/T at fixed accuracy)
    for (tname, fam, acc, pol), g in eff.groupby(["table", "family", "acc", "policy"]):
        r = g.iloc[0]
        if r.wpm <= 0 or r.residual_cer > 0.02:
            continue
        for W in WPM_TARGETS:
            rows.append(dict(table=tname, prior=r.prior, corpus=r.corpus, regime=r.regime, basis=f"sim:{pol}:{fam}@{acc}", H_lm=r.H_lm, wpm_target=W,
                             bits_per_s_needed=W * r.bits_per_s / r.wpm, efficiency=r.efficiency, residual_cer=r.residual_cer))
    for tname, g in eff.groupby("table"):
        r = g.iloc[0]
        for W in WPM_TARGETS:
            rows.append(dict(table=tname, prior=r.prior, corpus=r.corpus, regime=r.regime, basis="bound", H_lm=r.H_lm, wpm_target=W,
                             bits_per_s_needed=W * r.H_lm / 60.0, efficiency=1.0, residual_cer=0.0))
    # bound for every text regime (all priors), words only and words + formatting
    if text_bits is not None:
        for _, r in text_bits.iterrows():
            for W in WPM_TARGETS:
                rows.append(dict(table=f"text:{r.prior}__{r.corpus}__{r.regime}", prior=r.prior, corpus=r.corpus, regime=r.regime, basis="bound_text",
                                 H_lm=r.bits_per_word, wpm_target=W, bits_per_s_needed=W * r.bits_per_word / 60.0, efficiency=1.0, residual_cer=0.0))
    return save(rows, "sim_required_capacity.csv")


# ============================================================================ E3 realistic channels + controls
def e3_realistic(T: dict, n_msgs: int = 60):
    rows = []
    for name in MAIN_TABLES:
        tab = T[name].subset(n_msgs, seed=1)
        H = h_lm(tab)
        auto = sim.lm_only_autocommit(tab)
        for key, desc, mk in REALISTIC:
            ch = mk()
            for control in CONTROLS:
                cfg = patience_cfg(ch.T, control=control)
                for pol in ("words", "letters_lm", "letters_ng"):
                    t0 = time.time()
                    s, _ = run_policy(tab, ch, pol, cfg)
                    rows.append(dict(**meta(name), channel_key=key, description=desc, policy=pol, control=control, **sim.channel_row(ch), H_lm=H,
                                     bound_wpm=float(sim.bound_wpm(ch.bits_per_s, H)), lm_only_top1=auto["top1_acc"], secs=time.time() - t0, **s))
            print("E3", name, key, round(time.time() - t0, 1), flush=True)
    return save(rows, "sim_realistic.csv")


# ============================================================================ E4 direct word decoding (c) and feature fusion (d)
def e4_decoders(T: dict, n_msgs: int = 60):
    rows = []
    for name in ["smollm2-135m__dd__full", "qwen2.5-1.5b__dd__full", "smollm2-135m__dd__noctx", "kn3cache__dd__full"]:
        tab = T[name].subset(n_msgs, seed=1)
        H = h_lm(tab)
        for control in CONTROLS:
            cfg = sim.Config(control=control)
            for acc in (0.01, 0.05, 0.25, 0.5, 0.9):
                for attempts, label in ((1, "single_shot"), (6, "repeat_until_confident")):
                    for rho in ((0.0, 0.5) if attempts > 1 else (0.0,)):
                        s, _ = sim.policy_decode(tab, 20000, acc, 3.0, cfg, rho=rho, max_attempts=attempts)
                        b = s["bits_per_use"] / 3.0
                        rows.append(dict(**meta(name), policy=f"decode_{label}", V=20000, acc=acc, rho=rho, T=3.0, control=control, bits_per_s=b, H_lm=H,
                                         bound_wpm=float(sim.bound_wpm(b, H)), **s))
            for acc in (0.6, 0.7, 0.8, 0.9, 0.95):
                for rho in (0.0, 0.5):
                    s, _ = sim.policy_features(tab, acc, 2.0, cfg, rho=rho, max_attempts=6)
                    b = s["bits_per_use"] / 2.0
                    rows.append(dict(**meta(name), policy="features", V=np.nan, acc=acc, rho=rho, T=2.0, control=control, bits_per_s=b, H_lm=H,
                                     bound_wpm=float(sim.bound_wpm(b, H)), **s))
        print("E4", name, flush=True)
    return save(rows, "sim_decoders.csv")


# ============================================================================ E5 prior-only baselines
def e5_lm_only(T: dict):
    rows = []
    for name, tab in T.items():
        a = sim.lm_only_autocommit(tab)
        pri, tgt, _ = sim.word_priors(tab, 100)
        rows.append(dict(**meta(name), n_words=tab.P, H_lm=h_lm(tab), route_bits=float(-sim.intended_prior(tab, pri, tgt).mean()),
                         in_top100=float(np.mean(tgt < 100)), top1_acc=a["top1_acc"],
                         top5_acc=float(np.mean(tgt < 5)), top20_acc=float(np.mean(tgt < 20)),
                         spell_bits_charlm=float(-sim.char_logprior(tab, "lm").mean()), spell_bits_charng=float(-sim.char_logprior(tab, "ng").mean())))
    return save(rows, "sim_lm_only.csv")


# ============================================================================ E6 low-prior targets
def category(tab) -> np.ndarray:
    f = tab.flags
    return np.select([f["oov20"], f["is_number"], f["is_name"], tab.l2p < -10], ["oov_20k", "number", "name", "low_prior_gt10bits"], "other")


def e6_low_prior(T: dict):
    rows = []
    for key in ("bin80_4s", "ssvep"):
        desc, mk = next((d, m) for k, d, m in REALISTIC if k == key)
        ch = mk()
        for name in ["smollm2-135m__dd__full", "smollm2-135m__pc__persona", "smollm2-135m__aac__noctx", "smollm2-135m__dd__noctx"]:
            tab = T[name]
            cat = category(tab)
            for control in ("real", "null"):
                for pol in ("words", "letters_lm"):
                    s, per = run_policy(tab, ch, pol, patience_cfg(ch.T, control=control))
                    df = pd.DataFrame(dict(cat=cat, t=per["time_s"], ok=per["correct"], bb=per["bits_brain"], sp=per["spelled"], pb=-tab.l2p))
                    for k, g in df.groupby("cat"):
                        rows.append(dict(**meta(name), channel_key=key, policy=pol, control=control, category=k, n=len(g), prior_bits=g.pb.mean(),
                                         sec_per_word=g.t.mean(), word_acc=g.ok.mean(), brain_bits_per_word=g.bb.mean(), frac_spelled=g.sp.mean()))
        print("E6", key, flush=True)
    return save(rows, "sim_low_prior.csv")


# ============================================================================ E7 exact per-word accounting example
def e7_per_word(T: dict):
    tab = T["smollm2-135m__dd__full"].subset(25, seed=1)
    ch = sim.Symmetric(2, 0.9, 1.0)
    out = []
    pri, tgt, _ = sim.word_priors(tab, 100)
    for control in CONTROLS:
        s, per = sim.policy_search_words(tab, ch, sim.Config(control=control))
        l2route = sim.intended_prior(tab, pri, tgt, "lm", per["spelled"], 0.02)[1]
        for i in range(tab.P):
            out.append(dict(control=control, msg=int(tab.msg[i]), word=str(tab.vocab[tab.tgt[i]]), lm_bits=float(-tab.l2p[i]),
                            route_prior_bits=float(-l2route[i]), bits_from_brain=float(per["bits_brain"][i]),
                            posterior_bits=float(-(per["bits_brain"][i] + l2route[i])), seconds=float(per["time_s"][i]),
                            correct=bool(per["correct"][i]), spelled=bool(per["spelled"][i])))
    return save(out, "sim_per_word_example.csv")


# ============================================================================ E8 plug-in APIs
def e8_plugins(T: dict):
    tab = T["smollm2-135m__dd__full"].subset(40, seed=2)
    rows = []
    # an asymmetric 4-class confusion at ~27% accuracy (illustrative; the project has not exported its matrix)
    C27 = np.array([[0.30, 0.26, 0.22, 0.22], [0.25, 0.27, 0.24, 0.24], [0.24, 0.24, 0.26, 0.26], [0.23, 0.25, 0.27, 0.25]])
    C60 = np.array([[0.60, 0.20, 0.10, 0.10], [0.15, 0.60, 0.15, 0.10], [0.10, 0.15, 0.60, 0.15], [0.10, 0.10, 0.20, 0.60]])
    for label, C in (("confusion_4class_27pct", C27), ("confusion_4class_60pct", C60)):
        for r in sim.simulate_from_confusion(C, 4.5, tab, patience_cfg(4.5), policies=("words",)):
            rows.append(dict(source=label, **r))
    # synthetic held-out posteriors from a calibrated 4-class decoder (Dirichlet), plugged in directly
    rng = np.random.default_rng(0)
    y = rng.integers(0, 4, 400)
    alpha = np.ones((400, 4))
    alpha[np.arange(400), y] += 1.5
    P = np.array([rng.dirichlet(a) for a in alpha])
    for r in sim.simulate_from_posteriors(P, y, 4.5, tab, patience_cfg(4.5), policies=("words",)):
        rows.append(dict(source="posteriors_synthetic_4class", **r))
    return save(rows, "sim_plugins.csv")


# ============================================================================ E9 interface-parameter sensitivity
def e9_sensitivity(T: dict):
    tab = T["smollm2-135m__dd__full"]
    ch = sim.Symmetric(2, 0.9, 1.0)
    rows = []
    for theta in (0.8, 0.9, 0.95, 0.99, 0.999):
        s, _ = sim.policy_search_words(tab, ch, sim.Config(theta=theta))
        rows.append(dict(param="theta", value=theta, **s))
    for n in (5, 10, 20, 50, 100):
        s, _ = sim.policy_search_words(tab, ch, sim.Config(list_n=n))
        rows.append(dict(param="list_n", value=n, **s))
    for e in (0.005, 0.02, 0.05, 0.1):
        s, _ = sim.policy_search_words(tab, ch, sim.Config(eps_undo=e))
        rows.append(dict(param="eps_undo", value=e, **s))
    for seed in range(5):
        s, _ = sim.policy_search_words(tab, ch, sim.Config(seed=seed))
        rows.append(dict(param="seed", value=seed, **s))
    return save(rows, "sim_sensitivity.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", required=True)
    ap.add_argument("--only", default="E1,E2,E3,E4,E5,E6,E7,E8,E9")
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    T = load_tables(a.tables)
    print("tables:", {k: v.P for k, v in T.items()}, flush=True)
    todo = set(a.only.split(","))
    t0 = time.time()
    eff = None
    if "E1" in todo:
        eff = e1_efficiency(T)
    if "E2" in todo:
        eff = eff if eff is not None else pd.read_csv(os.path.join(RES, "sim_efficiency.csv"))
        tb = os.path.join(RES, "text_bits_by_regime.csv")
        e2_required(eff, pd.read_csv(tb) if os.path.exists(tb) else None)
    for k, f in (("E5", e5_lm_only), ("E7", e7_per_word), ("E8", e8_plugins), ("E9", e9_sensitivity), ("E4", e4_decoders), ("E6", e6_low_prior), ("E3", e3_realistic)):
        if k in todo:
            f(T)
            print(k, "done", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
