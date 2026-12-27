"""Text-side information budget: bits per word / character by prior and context regime.

Runs locally (numpy + pandas) on the small summary files produced by `app.py::build`:
    modal volume get speech-decoding /results/x5_info_budget/summary <dir>
    modal volume get speech-decoding /results/x5_info_budget/lm/<model>/msgs_sNN.parquet <dir>/msgs/<model>/
    .venv/bin/python experiments/x5_info_budget/analyze_text.py --summary <dir>

All priors are compared on exactly the same word positions: words scored by every causal LM
whose chunk has no leading punctuation ("clean"; 112 of 28,379 scored words are dropped, e.g.
"$20", whose LM word probability is ill-defined under the leading-space convention).
Writes results/text_*.csv.
"""

from __future__ import annotations

import argparse
import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
LMS = ["smollm2-135m", "smollm2-360m", "qwen2.5-0.5b", "qwen2.5-1.5b"]
PRIORS = ["uniform50k", "uniform20k", "unigram", "kn3", "kn3cache"] + LMS
KEY = ["corpus", "regime", "msg_id", "word_idx"]


def boot_ci(sums: np.ndarray, counts: np.ndarray, rng, n: int = 2000) -> tuple[float, float]:
    """95% bootstrap CI of a ratio of sums, resampling whole messages."""
    bi = rng.integers(0, len(sums), size=(n, len(sums)))
    b = sums[bi].sum(1) / counts[bi].sum(1)
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def mixture_cv(g: pd.DataFrame, a: str, b: str, grid=np.linspace(0, 1, 21)) -> tuple[float, float, float]:
    """Linear interpolation p = lam p_a + (1 - lam) p_b of two word priors; lam chosen on one half
    of the messages and evaluated on the other (2-fold over messages). Returns (bits, lam_A, lam_B)."""
    msgs = np.array(sorted(g["msg_id"].unique()))
    fold = {m: i % 2 for i, m in enumerate(msgs)}
    f = g["msg_id"].map(fold).to_numpy()
    pa, pb = np.exp2(g[a].to_numpy()), np.exp2(g[b].to_numpy())
    bits = np.zeros(len(g))
    lams = []
    for k in (0, 1):
        tr, te = f != k, f == k
        loss = [-np.log2(l * pa[tr] + (1 - l) * pb[tr]).mean() for l in grid]
        lam = float(grid[int(np.argmin(loss))])
        lams.append(lam)
        bits[te] = -np.log2(lam * pa[te] + (1 - lam) * pb[te])
    return float(bits.mean()), lams[0], lams[1]


def main(summary: str):
    os.makedirs(RES, exist_ok=True)
    rng = np.random.default_rng(0)
    W = pd.read_parquet(f"{summary}/words_bits.parquet")
    ok = W["clean"].astype(bool)
    for m in LMS:
        ok &= W[f"l2p_{m}"].notna()
    W = W[ok].copy()
    print("common clean positions:", len(W), "messages:", W.groupby(["corpus", "regime"])["msg_id"].nunique().to_dict())

    # ------------------------------------------------------------------ bits by regime x prior
    rows = []
    for (c, r), g in W.groupby(["corpus", "regime"]):
        first, later = g["word_idx"] == 0, g["word_idx"] > 0
        nch = g["n_chars"].to_numpy()
        for p in PRIORS:
            bits = -g[f"l2p_{p}"].to_numpy()
            pm = pd.DataFrame({"m": g["msg_id"].to_numpy(), "b": bits}).groupby("m")["b"].agg(["sum", "count"])
            lo, hi = boot_ci(pm["sum"].to_numpy(), pm["count"].to_numpy().astype(float), rng)
            rows.append(dict(corpus=c, regime=r, prior=p, n_words=len(g), n_msgs=len(pm), bits_per_word=bits.mean(), ci_lo=lo, ci_hi=hi,
                             bits_first_word=bits[first.to_numpy()].mean(), bits_later_words=bits[later.to_numpy()].mean(),
                             chars_per_word=nch.mean(), bits_per_char=bits.sum() / nch.sum()))
        # best non-neural prior: KN(+cache) interpolated with each LM, lambda cross-validated over messages
        for m in LMS:
            b, la, lb = mixture_cv(g, f"l2p_{m}", "l2p_kn3cache")
            gm = g.copy()
            bits_mix = -np.log2(((la + lb) / 2) * np.exp2(g[f"l2p_{m}"]) + (1 - (la + lb) / 2) * np.exp2(g["l2p_kn3cache"])).to_numpy()
            rows.append(dict(corpus=c, regime=r, prior=f"mix:{m}+kn3cache", n_words=len(g), n_msgs=g["msg_id"].nunique(), bits_per_word=b,
                             ci_lo=np.nan, ci_hi=np.nan, bits_first_word=bits_mix[first.to_numpy()].mean(),
                             bits_later_words=bits_mix[later.to_numpy()].mean(), chars_per_word=nch.mean(),
                             bits_per_char=b * len(g) / nch.sum(), lam_lm=(la + lb) / 2))
            del gm
    bits = pd.DataFrame(rows)
    bits.to_csv(f"{RES}/text_bits_by_regime.csv", index=False)

    # ------------------------------------------------------------------ case-merging correction (enumerated positions)
    cm = []
    for m in ["smollm2-135m", "qwen2.5-0.5b", "qwen2.5-1.5b"]:
        e = W[W[f"l2pm_{m}"].notna()]
        for sub, ee in (("all", e), ("first_word", e[e.word_idx == 0]), ("later_words", e[e.word_idx > 0])):
            cm.append(dict(prior=m, subset=sub, n=len(ee), merge_gain_bits=float((ee[f"l2pm_{m}"] - ee[f"l2p_{m}"]).mean())))
    pd.DataFrame(cm).to_csv(f"{RES}/text_case_merge_gain.csv", index=False)

    # ------------------------------------------------------------------ low-prior categories
    W["category"] = np.select([W.is_number.astype(bool), W.is_name.astype(bool), W.oov20.astype(bool), W.freq_rank > 5000],
                              ["number", "name", "oov_20k", "rare_rank_gt_5k"], "common")
    cat = []
    for (c, r, k), g in W.groupby(["corpus", "regime", "category"]):
        for p in PRIORS:
            cat.append(dict(corpus=c, regime=r, category=k, prior=p, n=len(g), bits_per_word=float(-g[f"l2p_{p}"].mean())))
    pd.DataFrame(cat).to_csv(f"{RES}/text_bits_by_category.csv", index=False)
    print(W.groupby("category").size().to_dict())

    # ------------------------------------------------------------------ message level: formatting bits (punctuation, case, end)
    fm = []
    for m in LMS:
        files = sorted(glob.glob(f"{summary}/msgs/{m}/msgs_s*.parquet"))
        if not files:
            continue
        ms = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
        allw = pd.read_parquet(f"{summary}/words_bits.parquet")
        allw = allw[allw[f"l2p_{m}"].notna()]
        agg = allw.groupby(["corpus", "regime", "msg_id"]).agg(wsum=(f"l2p_{m}", "sum"), all_clean=("clean", "all"), nw=("clean", "size"))
        mm = ms.set_index(["corpus", "regime", "msg_id"]).join(agg, how="inner")
        mm = mm[mm["all_clean"]]
        mm["fmt_bits"] = -(mm["msg_l2p"] - mm["wsum"])
        f = mm.groupby(["corpus", "regime"]).agg(n_msgs=("fmt_bits", "size"), words_per_msg=("nw", "mean"), msg_bits=("msg_l2p", lambda v: -np.mean(v)),
                                                 word_bits=("wsum", lambda v: -np.mean(v)), fmt_bits_per_msg=("fmt_bits", "mean")).reset_index()
        f["fmt_bits_per_word"] = f["fmt_bits_per_msg"] / f["words_per_msg"]
        f["prior"] = m
        fm.append(f)
    if fm:
        pd.concat(fm).to_csv(f"{RES}/text_message_bits.csv", index=False)

    # ------------------------------------------------------------------ copies of coverage / reply tables
    for nm in ("topk_coverage", "reply_match", "reply_examples", "sim_tables"):
        if os.path.exists(f"{summary}/{nm}.csv"):
            pd.read_csv(f"{summary}/{nm}.csv").to_csv(f"{RES}/text_{nm}.csv", index=False)

    # ------------------------------------------------------------------ console summary
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    order = PRIORS + [f"mix:{m}+kn3cache" for m in LMS]
    for col in ("bits_per_word", "bits_first_word", "bits_later_words", "bits_per_char"):
        piv = bits.pivot_table(index=["corpus", "regime"], columns="prior", values=col)
        print(f"\n{col}\n", piv[[o for o in order if o in piv]].round(2))
    print(bits[bits.prior.str.startswith("mix")][["corpus", "regime", "prior", "lam_lm"]].pivot_table(index=["corpus", "regime"], columns="prior", values="lam_lm"))
    print(pd.DataFrame(cm))
    if fm:
        print(pd.concat(fm).round(2).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True)
    main(ap.parse_args().summary)
