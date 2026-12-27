"""X5 figures + headline tables from results/*.csv (local, matplotlib only).

    ../../.venv/bin/python make_figs.py
writes figures/*.png and results/summary_*.csv (the numbers used in the manuscript).
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import sim

HERE = os.path.dirname(os.path.abspath(__file__))
RES, FIG = os.path.join(HERE, "results"), os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
W_TARGETS = [1, 5, 10, 20, 40, 150]


def rd(name):
    p = os.path.join(RES, name)
    return pd.read_csv(p, keep_default_na=False, na_values=[""]) if os.path.exists(p) else None


def ctl(s):
    return s.replace("_evidence", "")


# ------------------------------------------------------------------ reference points (sources cited in the manuscript)
def ref_points():
    b = lambda K, a, T: sim.symmetric_bits(K, a) / T
    return [  # label, bits/s (measured or implied), WPM achieved (or None), kind
        ("This project: EEG inner speech\n4-class 27%, 4.5 s", b(4, 0.27, 4.5), None, "eeg"),
        ("EEG imagined words, best review\nentry 4-class 49% (4 s assumed)", b(4, 0.49, 4.0), None, "eeg"),
        ("P300 checkerboard\n23 bits/min (Townsend 2010)", 23 / 60, None, "eeg"),
        ("SSVEP free spelling\n199 bits/min (Nakanishi 2018)", 198.67 / 60, None, "eeg"),
        ("SSVEP cued 325 bits/min\n75 char/min (Nakanishi 2018)", 325.33 / 60, 15.0, "eeg"),
        ("Card 2024 intracortical\n32 WPM, 97.5% acc", None, 32.0, "implant"),
        ("Willett 2023 intracortical\n62 WPM, 23.8% WER", None, 62.0, "implant"),
        ("Conversational speech\n~150 WPM, ~39 bits/s (Coupé 2019)", 39.0, 150.0, "speech"),
    ]


def fig_bits(tb):
    pri = ["unigram", "kn3cache", "smollm2-135m", "smollm2-360m", "qwen2.5-0.5b", "qwen2.5-1.5b"]
    regs = [("dd", "noctx", "blank page"), ("dd", "prev1", "+ previous turn"), ("dd", "self", "+ own earlier turns"), ("dd", "full", "+ full conversation"),
            ("pc", "noctx", "PC blank"), ("pc", "persona_only", "PC persona only"), ("pc", "persona", "PC persona + conv."), ("aac", "noctx", "AAC blank")]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    w = 0.8 / len(pri)
    for i, p in enumerate(pri):
        ys = [tb[(tb.corpus == c) & (tb.regime == r) & (tb.prior == p)].bits_per_word.mean() for c, r, _ in regs]
        ax.bar(np.arange(len(regs)) + (i - len(pri) / 2 + 0.5) * w, ys, w, label=p)
    ax.set_xticks(range(len(regs)), [l for *_, l in regs], rotation=20, ha="right")
    ax.set_ylabel("bits per word  −log2 p(w | context)")
    ax.set_title("Information the user must supply per word, by prior and context (DailyDialog / PersonaChat / AAC)")
    ax.legend(ncol=3, fontsize=8)
    ax.axhline(np.log2(20000), color="grey", ls=":", lw=1)
    ax.text(len(regs) - 0.5, np.log2(20000) - 0.8, "uniform 20k = 14.3", ha="right", fontsize=8, color="grey")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig1_bits_by_regime.png"), dpi=130)
    plt.close(fig)
    # summary table: words + first/later + chars, best small LM and mixture
    keep = tb[tb.prior.isin(["uniform20k", "unigram", "kn3cache", "smollm2-135m", "qwen2.5-0.5b", "qwen2.5-1.5b", "mix:qwen2.5-1.5b+kn3cache"])]
    keep = keep[["corpus", "regime", "prior", "n_words", "bits_per_word", "ci_lo", "ci_hi", "bits_first_word", "bits_later_words", "bits_per_char"]]
    keep.round(3).to_csv(os.path.join(RES, "summary_bits.csv"), index=False)


def fig_topk(tk):
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ks = [1, 3, 5, 10, 20, 50]
    for (p, c, r), st in [(("unigram", "dd", "noctx"), ":"), (("kn3cache", "dd", "full"), "--"), (("smollm2-135m", "dd", "noctx"), "-"),
                          (("smollm2-135m", "dd", "full"), "-"), (("qwen2.5-1.5b", "dd", "full"), "-"), (("smollm2-135m", "aac", "noctx"), "-."),
                          (("qwen2.5-0.5b", "pc", "persona"), "-")]:
        g = tk[(tk.prior == p) & (tk.corpus == c) & (tk.regime == r) & (tk.subset == "all")]
        if len(g):
            ax.plot(ks, [g[f"top{k}_lo"].iloc[0] for k in ks], st, marker="o", ms=3, label=f"{p} {c}/{r}")
    ax.set_xscale("log")
    ax.set_xticks(ks, ks)
    ax.set_xlabel("N candidates shown")
    ax.set_ylabel("P(intended next word in top N)")
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)
    ax.set_title("Next-word top-N coverage")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig2_topk_coverage.png"), dpi=130)
    plt.close(fig)


def fig_requirement(tb, eff):
    fig, ax = plt.subplots(figsize=(9, 6))
    x = np.logspace(-4, 2, 200)
    lines = [("uniform20k", "dd", "noctx", "uniform 20k words"), ("unigram", "dd", "noctx", "unigram"), ("kn3cache", "dd", "full", "trigram+cache"),
             ("smollm2-135m", "dd", "noctx", "135M LM, blank page"), ("qwen2.5-1.5b", "dd", "full", "1.5B LM + conversation")]
    for p, c, r, lab in lines:
        H = tb[(tb.prior == p) & (tb.corpus == c) & (tb.regime == r)].bits_per_word.iloc[0]
        ax.plot(x, 60 * x / H, lw=1.2, label=f"bound 60·C/H, {lab} (H={H:.1f})")
    if eff is not None:
        for (tname, pol), g in eff[(eff.control == "real")].groupby(["table", "policy"]):
            if tname not in ("smollm2-135m__dd__full", "unigram__dd__noctx") or pol == "letters_ng":
                continue
            ax.scatter(g.bits_per_s, g.wpm, s=14, marker="o" if pol == "words" else "^",
                       label=f"simulated: {pol} / {tname.split('__')[0]} {tname.split('__')[2]}")
    for lab, bps, wpm, kind in ref_points():
        col = {"eeg": "tab:red", "implant": "tab:purple", "speech": "black"}[kind]
        if bps is not None:
            yy = wpm if wpm is not None else 60 * bps / 4.48 * 0.78  # EEG points placed on the realistic (78% efficient) 135M+conversation curve
            ax.scatter([bps], [yy], marker="*", s=90, color=col, zorder=5)
            ax.annotate(lab, (bps, yy), fontsize=6.5, xytext=(4, -10), textcoords="offset points", color=col)
        else:
            ax.axhline(wpm, color=col, ls="--", lw=0.7)
            ax.text(1.3e-4, wpm * 1.05, lab.replace("\n", ", "), fontsize=6.5, color=col)
    for W in W_TARGETS:
        ax.axhline(W, color="grey", lw=0.3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-4, 100)
    ax.set_ylim(0.001, 400)
    ax.set_xlabel("neural channel capacity C (bits/s)")
    ax.set_ylabel("correct words per minute")
    ax.set_title("Requirement curve: WPM vs neural bits/s (lines = bound; dots = simulated interfaces)")
    ax.legend(fontsize=6.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig3_requirement_curve.png"), dpi=130)
    plt.close(fig)
    # capacity table: bound and best simulated policy (binary channels, ~0.8 efficiency) per regime
    rows = []
    for p, c, r in [("uniform20k", "dd", "noctx"), ("unigram", "dd", "noctx"), ("kn3cache", "dd", "full"), ("smollm2-135m", "dd", "noctx"), ("smollm2-135m", "dd", "self"),
                    ("smollm2-135m", "dd", "full"), ("qwen2.5-1.5b", "dd", "noctx"), ("qwen2.5-1.5b", "dd", "full"), ("qwen2.5-1.5b", "pc", "persona"),
                    ("qwen2.5-1.5b", "aac", "noctx")]:
        H = tb[(tb.prior == p) & (tb.corpus == c) & (tb.regime == r)].bits_per_word.iloc[0]
        row = dict(prior=p, corpus=c, regime=r, H_bits_per_word=round(H, 2))
        for W in W_TARGETS:
            row[f"bound_{W}wpm"] = round(W * H / 60, 3)
        rows.append(row)
    cap = pd.DataFrame(rows)
    if eff is not None:
        e = eff[(eff.control == "real") & (eff.family == "sym2") & (eff.policy == "words")]
        cap["sim_eff_binary_words"] = [e[e.table == f"{p}__{c}__{r}"].efficiency.mean() if (e.table == f"{p}__{c}__{r}").any() else np.nan
                                       for p, c, r in zip(cap.prior, cap.corpus, cap.regime)]
    cap.to_csv(os.path.join(RES, "summary_capacity_needed.csv"), index=False)
    return cap


def fig_realistic(rl):
    if rl is None:
        return None
    rl = rl.assign(control=rl.control.map(ctl))
    t = rl[rl.table == "smollm2-135m__dd__full"]
    keys = list(dict.fromkeys(t.channel_key))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, metric, lab in ((axs[0], "wpm", "correct words / min"), (axs[1], "residual_cer", "residual character error")):
        w = 0.8 / 6
        i = 0
        for pol in ("words", "letters_lm"):
            for control, hatch in (("real", None), ("null", "//"), ("shuffled", "..")):
                ys = [t[(t.channel_key == k) & (t.policy == pol) & (t.control == control)][metric].mean() for k in keys]
                ax.bar(np.arange(len(keys)) + (i - 2.5) * w, ys, w, hatch=hatch, label=f"{pol} / {control}", color="C0" if pol == "words" else "C1",
                       alpha=1 if control == "real" else 0.5, edgecolor="k", lw=0.3)
                i += 1
        ax.set_xticks(range(len(keys)), keys, rotation=15)
        ax.set_ylabel(lab)
        if metric == "wpm":
            ax.set_yscale("log")
    axs[0].legend(fontsize=7)
    fig.suptitle("Realistic channels x interface (135M LM + conversation context), with context-only controls")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig4_realistic_channels.png"), dpi=130)
    plt.close(fig)
    cols = ["table", "channel_key", "policy", "control", "bits_per_s", "bound_wpm", "wpm", "word_acc", "residual_cer", "frac_spelled", "sec_per_word",
            "brain_bits_per_word", "prior_bits_per_word", "neural_bits_used_per_min", "lm_only_top1"]
    s = rl[[c for c in cols if c in rl]].round(4)
    s.to_csv(os.path.join(RES, "summary_realistic.csv"), index=False)
    return s


def fig_decoders(dc):
    if dc is None:
        return None
    dc = dc.assign(control=dc.control.map(ctl))
    t = dc[(dc.table == "smollm2-135m__dd__full")]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for pol, ax in (("decode", axs[0]), ("features", axs[1])):
        g = t[t.policy.str.startswith(pol)]
        for (p, rho, control), h in g.groupby(["policy", "rho", "control"]):
            if control == "shuffled":
                continue
            ax.plot(h.acc, h.wpm, marker="o", ms=3, ls="-" if control == "real" else ":", label=f"{p} rho={rho} {control}")
        ax.set_xlabel("per-attempt accuracy (word decoder, 20k vocab)" if pol == "decode" else "per-feature accuracy (articulatory features)")
        ax.set_ylabel("correct WPM")
        ax.set_yscale("log")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=6.5)
    fig.suptitle("Direct word decoding x LM prior (left) and articulatory-feature fusion (right); 135M LM + conversation")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig5_decoders.png"), dpi=130)
    plt.close(fig)
    cols = ["table", "policy", "acc", "rho", "control", "bits_per_s", "bound_wpm", "wpm", "word_acc", "residual_cer", "frac_spelled", "brain_bits_per_word"]
    s = dc[[c for c in cols if c in dc]].round(4)
    s.to_csv(os.path.join(RES, "summary_decoders.csv"), index=False)
    return s


def main():
    tb, tk, eff = rd("text_bits_by_regime.csv"), rd("text_topk_coverage.csv"), rd("sim_efficiency.csv")
    fig_bits(tb)
    fig_topk(tk)
    cap = fig_requirement(tb, eff)
    print(cap.to_string())
    fig_realistic(rd("sim_realistic.csv"))
    fig_decoders(rd("sim_decoders.csv"))
    pd.DataFrame([dict(label=l.replace("\n", " "), bits_per_s=b, wpm=w, kind=k) for l, b, w, k in ref_points()]).round(4).to_csv(
        os.path.join(RES, "summary_reference_points.csv"), index=False)
    print("figures:", sorted(os.listdir(FIG)))


if __name__ == "__main__":
    main()
