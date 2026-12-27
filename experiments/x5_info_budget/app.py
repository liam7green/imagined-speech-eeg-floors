"""X5 information budget: Modal jobs (data prep, n-gram/LM scoring, simulation tables, sweeps).

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/app.py::prep          # CPU: corpora, n-grams
    PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/app.py::fetch         # CPU: model weights -> volume
    PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/app.py::lm --models smollm2-135m,...   # CPU shards
    PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/app.py::tables        # CPU: sim tables + summaries
    PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/app.py::sims          # CPU: simulation sweeps
Outputs: /vol/results/x5_info_budget/... (volume); small CSVs are copied to experiments/x5_info_budget/results.
"""

from __future__ import annotations

import os

import modal

from cloud.common import CPU_L, CPU_M, CPU_S, VOL, app_tags, base_image, vol, with_local

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{VOL}/results/x5_info_budget"

image = with_local(base_image).add_local_dir(
    HERE, "/root/x5", ignore=["results", "figures", "__pycache__", "*.md", "*.png", "probe_app.py"]
)
app = modal.App("sd-x5-info-budget", tags=app_tags("x5"))

MODELS = {
    "smollm2-135m": ("HuggingFaceTB/SmolLM2-135M", "float32"),
    "smollm2-360m": ("HuggingFaceTB/SmolLM2-360M", "float32"),
    "qwen2.5-0.5b": ("Qwen/Qwen2.5-0.5B", "float32"),
    "qwen2.5-1.5b": ("Qwen/Qwen2.5-1.5B", "float32"),
    "qwen3-1.7b": ("Qwen/Qwen3-1.7B-Base", "float32"),
}
# corpus/regime pairs with candidate enumeration, and how many messages per corpus to enumerate
ENUM_REGIMES = {("dd", "noctx"), ("dd", "prev1"), ("dd", "full"), ("dd", "self"), ("pc", "noctx"), ("pc", "full"), ("pc", "persona"), ("aac", "noctx")}
SAMPLE_REGIMES = {("dd", "full"), ("pc", "persona")}


def _path():
    import sys

    if "/root/x5" not in sys.path:
        sys.path.insert(0, "/root/x5")


# ============================================================================ data + n-grams
@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def prep() -> dict:
    _path()
    import collections
    import json
    import math
    import pickle
    import time

    import numpy as np
    import pandas as pd

    import textlm as T

    t0 = time.time()
    os.makedirs(f"{OUT}/data", exist_ok=True)
    c = T.load_corpora(f"{VOL}/raw/x5_text")
    items = T.build_eval_sets(c)
    json.dump(items, open(f"{OUT}/data/eval_items.json", "w"))
    tr = T.training_messages(c)
    conv_words = [T.word_tokens(m) for m in tr["conv"]]
    dev_words = [T.word_tokens(m) for m in tr["conv_dev"]]
    wiki_words = [T.word_tokens(m) for m in tr["wiki"]]
    cnt = collections.Counter(w for s in conv_words + wiki_words for w in s)
    vocab50 = [w for w, _ in cnt.most_common(50000)]
    vocab20 = vocab50[:20000]
    v20, v50 = set(vocab20), set(vocab50)
    json.dump({"vocab": vocab50, "counts": [cnt[w] for w in vocab50]}, open(f"{OUT}/data/vocab.json", "w"))
    dev_tok = [w for s in dev_words for w in s]
    oov20 = float(np.mean([w not in v20 for w in dev_tok]))
    oov50 = float(np.mean([w not in v50 for w in dev_tok]))
    log = {"n_items": len(items), "n_train_conv_msgs": len(conv_words), "n_train_words_conv": sum(map(len, conv_words)),
           "n_train_words_wiki": sum(map(len, wiki_words)), "oov20_dev": oov20, "oov50_dev": oov50}
    print(log, flush=True)

    # character model (Witten-Bell 5-gram) on conversational training text
    char = T.CharWB(conv_words, order=5)
    pickle.dump(char.counts, open(f"{OUT}/data/charwb_counts.pkl", "wb"))
    print("char model", time.time() - t0, flush=True)

    # word n-grams
    kn_conv = T.KNTrigram(conv_words, vocab50)
    kn_wiki = T.KNTrigram(wiki_words, vocab50)
    print("kn models", time.time() - t0, flush=True)
    uni_c = np.array([cnt[w] for w in vocab50], float)
    conv_cnt = collections.Counter(w for s in conv_words for w in s)
    uni_conv = np.array([conv_cnt[w] for w in vocab50], float) + 0.1
    uni_conv /= uni_conv.sum()

    # cache-LM weight tuned on DailyDialog validation dialogues (full history as cache)
    lams = [0.0, 0.05, 0.1, 0.15, 0.2, 0.3]
    tot = np.zeros(len(lams))
    n = 0
    for d in c["dd_validation"][:150]:
        for i in range(1, len(d)):
            ctx = collections.Counter(w for t in d[:i] for w in T.word_tokens(t) if w in kn_conv.idx)
            h = ["<s>", "<s>"]
            for w in T.word_tokens(d[i]):
                p = kn_conv.dist(tuple(h[-2:]))
                pk = p[kn_conv.idx.get(w, kn_conv.UNK)] / (1 - p[kn_conv.EOS] - p[kn_conv.BOS])
                pc = ctx.get(w, 0) / max(1, sum(ctx.values()))
                tot += -np.log2([(1 - l) * pk + l * pc for l in lams])
                n += 1
                h.append(w)
                if w in kn_conv.idx:
                    ctx[w] += 1
    grid = {l: float(b / n) for l, b in zip(lams, tot)}
    lam = min(grid, key=grid.get)
    log["cache_lambda_grid"] = grid
    log["cache_lambda"] = lam
    print("lambda", grid, flush=True)

    # phonological features for the vocabulary (+ special items)
    import cmudict

    cmu = cmudict.dict()
    feat_rows = []
    for w in vocab50 + ["undo", "spell"]:
        pr = cmu.get(w)
        if pr:
            feat_rows.append([w, "cmudict"] + T.phon_features(pr[0]))
        else:
            feat_rows.append([w, "grapheme"] + T.grapheme_features(w))
    pd.DataFrame(feat_rows, columns=["word", "source"] + T.FEATURE_NAMES).drop_duplicates("word").to_parquet(f"{OUT}/data/features.parquet")

    # ---------------- per-position scoring for non-neural priors
    rank_of_uni = {w: r + 1 for r, w in enumerate(vocab50)}
    words_rows, cand_rows = [], []
    uni_sorted = np.argsort(-uni_conv)
    for it in items:
        msg = it["message"]
        ws = T.words_in(msg)
        kn = kn_wiki if it["corpus"] == "wiki" else kn_conv
        ctx_words = [] if it["regime"] == "noctx" else T.context_words(it["prompt"])
        h = ["<s>", "<s>"]
        cache = collections.Counter(x for x in ctx_words if x in kn.idx)
        for j, w in enumerate(ws):
            norm = w["norm"]
            cat = T.word_category(msg, w, j)
            spl = char.word_logprob(norm, "")
            p = kn.dist(tuple(h[-2:]))
            eos = p[kn.EOS]
            pw = p.copy()
            pw[kn.EOS] = 0
            pw[kn.BOS] = 0
            pw /= pw.sum()
            if cache:
                tot = sum(cache.values())
                pcache = np.zeros_like(pw)
                for x, n_ in cache.items():
                    pcache[kn.idx[x]] = n_ / tot
                pwc = (1 - lam) * pw + lam * pcache
            else:
                pwc = pw
            wid = kn.idx.get(norm, kn.UNK)
            inv = norm in kn.idx and wid not in (kn.UNK, kn.EOS, kn.BOS)
            l_kn = math.log2(pw[wid]) + (0 if inv else spl)
            l_knc = math.log2(pwc[wid]) + (0 if inv else spl)
            r_kn = int((pw[: len(vocab50)] > pw[wid]).sum()) + 1 if inv else 10**9
            r_knc = int((pwc[: len(vocab50)] > pwc[wid]).sum()) + 1 if inv else 10**9
            in20, in50 = norm in v20, norm in v50
            l_u20 = math.log2((1 - oov20) / 20000) if in20 else math.log2(oov20) + spl
            l_u50 = math.log2((1 - oov50) / 50000) if in50 else math.log2(oov50) + spl
            l_uni = math.log2((1 - oov50) * uni_conv[kn.idx[norm]]) if in50 else math.log2(oov50) + spl
            words_rows.append(dict(corpus=it["corpus"], regime=it["regime"], msg_id=it["msg_id"], word_idx=j, norm=norm,
                                   surface=w["surface"], clean=w["clean"], is_number=cat["is_number"], is_name=cat["is_name"],
                                   oov20=not in20, oov50=not in50, freq_rank=rank_of_uni.get(norm, 10**9),
                                   l2p_uniform20k=l_u20, l2p_uniform50k=l_u50, l2p_unigram=l_uni, l2p_kn3=l_kn, l2p_kn3cache=l_knc,
                                   rank_unigram=(rank_of_uni.get(norm, 10**9) if in50 else 10**9), rank_kn3=r_kn, rank_kn3cache=r_knc,
                                   l2p_spell=spl, eos_kn3=float(eos)))
            if (it["corpus"], it["regime"]) in ENUM_REGIMES:
                for prior, dist in (("kn3", pw), ("kn3cache", pwc), ("unigram", None)):
                    if prior == "kn3cache" and it["regime"] == "noctx":
                        continue
                    if prior == "unigram":
                        if it["regime"] != "noctx":
                            continue
                        top = uni_sorted[:100]
                        vals = (1 - oov50) * uni_conv[top]
                    else:
                        d = dist[: len(vocab50)]
                        top = np.argpartition(-d, 100)[:100]
                        top = top[np.argsort(-d[top])]
                        vals = d[top]
                    for r, (ti, pv) in enumerate(zip(top, vals)):
                        cand_rows.append(dict(prior=prior, corpus=it["corpus"], regime=it["regime"], msg_id=it["msg_id"], word_idx=j,
                                              rank=r, cand=vocab50[ti], l2p=float(math.log2(pv))))
            h.append(norm)
            if norm in kn.idx:
                cache[norm] += 1
    os.makedirs(f"{OUT}/ngram", exist_ok=True)
    pd.DataFrame(words_rows).to_parquet(f"{OUT}/ngram/words.parquet")
    pd.DataFrame(cand_rows).to_parquet(f"{OUT}/ngram/cands.parquet")
    log["n_word_rows"] = len(words_rows)
    log["seconds"] = time.time() - t0
    json.dump(log, open(f"{OUT}/data/prep_log.json", "w"), indent=1, default=str)
    vol.commit()
    return log


# ============================================================================ model weights
@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def fetch(names: str) -> dict:
    from huggingface_hub import snapshot_download

    out = {}
    for n in names.split(","):
        rid = MODELS[n][0]
        p = snapshot_download(rid, allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "merges.txt", "vocab.json"])
        out[n] = p
        vol.commit()
    return out


# ============================================================================ LM scoring (CPU)
# GPUs are unavailable on this workspace (Modal: "add a payment method to use T4/L4"), so all
# language-model work runs on CPU containers, sharded across messages.
LM_CPU = dict(cpu=4.0, memory=16384, timeout=7200)


def _threads() -> int:
    """Use as many threads as reserved vCPUs (Modal may let a container burst above its
    reservation and bill the excess, so do not use os.cpu_count())."""
    import torch

    n = int(2 * LM_CPU["cpu"])
    torch.set_num_threads(n)
    return n


def _load(name: str, dtype: str | None = None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    rid, dt = MODELS[name]
    tok = AutoTokenizer.from_pretrained(rid)
    model = AutoModelForCausalLM.from_pretrained(rid, dtype=getattr(torch, dtype or dt)).eval()
    return tok, model


@app.function(image=image, volumes={VOL: vol}, **LM_CPU)
def bench(name: str, dtype: str = "float32", threads: int = 8) -> dict:
    _path()
    import subprocess
    import time

    import torch

    from lmscore import Scorer

    torch.set_num_threads(threads)
    out = {"threads": threads, "cpu_count": os.cpu_count()}
    flags = subprocess.run(["bash", "-c", "grep -m1 flags /proc/cpuinfo"], capture_output=True, text=True).stdout
    out["avx512"] = "avx512f" in flags
    out["amx"] = "amx_bf16" in flags
    tok, model = _load(name, dtype)
    sc = Scorer(model, tok, "cpu", kv_budget_gb=4.0)
    ids = torch.randint(100, 5000, (1, 200))
    with torch.no_grad():
        model(input_ids=ids[:, :20])
        t = time.time()
        o = model(input_ids=ids, use_cache=True, logits_to_keep=30)
        out["fwd_200tok_s"] = time.time() - t
        base = [(l.keys, l.values) for l in o.cache.layers]
        for L, B in ((1, 64), (2, 32), (3, 16)):
            seqs = torch.randint(100, 5000, (B, L))
            sc.tree = False
            t = time.time()
            ref = sc._expand(base, 200, seqs)
            out[f"batch_{B}x{L}_s"] = time.time() - t
            sc.tree = True
            for mk in ("float", "bool"):
                sc.mask_kind = mk
                try:
                    t = time.time()
                    tr = sc._expand(base, 200, seqs)
                    out[f"tree_{mk}_{B}x{L}_s"] = time.time() - t
                    out[f"tree_{mk}_{B}x{L}_maxdiff"] = float((tr - ref).abs().max())
                except Exception as e:  # noqa: BLE001
                    out[f"tree_{mk}_err"] = repr(e)[:300]
    sc.tree, sc.mask_kind = True, "float"
    item = {"prompt": "B: Do you want to grab lunch tomorrow?\nA:", "message": "Sure, I'd love to. How about noon at the cafe on Main Street?"}
    t = time.time()
    rows, cands, m = sc.score_item(item, enumerate_words=False)
    out["item_noenum_s"] = time.time() - t
    t = time.time()
    rows, cands, m = sc.score_item(item, enumerate_words=True, tau=(2e-4, 1e-3, 2e-3), caps=(64, 32, 16))
    out["item_enum_s"] = time.time() - t
    out["n_words"] = len(rows)
    out["rows"] = [{k: r.get(k) for k in ("surface", "l2p_exact", "l2p_merged", "enum_true_l2p", "rank_lo", "rank_exact", "max_unexp", "listed_mass", "n_enum")} for r in rows[:4]]
    t = time.time()
    res = sc.sample_replies(item["prompt"], n=20, beams=0)
    out["sample20_s"] = time.time() - t
    return out


@app.function(image=image, volumes={VOL: vol}, **LM_CPU)
def score_shard(name: str, shard: int, n_shards: int, plan: dict) -> dict:
    """Score one shard of the evaluation messages with one model (CPU)."""
    _path()
    import json
    import time

    import pandas as pd

    from lmscore import Scorer, words_in

    t0 = time.time()
    nthreads = _threads()
    vol.reload()
    tok, model = _load(name)
    sc = Scorer(model, tok, "cpu", kv_budget_gb=4.0)
    items = json.load(open(f"{OUT}/data/eval_items.json"))
    order: dict = {}
    for it in items:
        order.setdefault(it["corpus"], [])
        if it["msg_id"] not in order[it["corpus"]]:
            order[it["corpus"]].append(it["msg_id"])
    rank = {c: {m: i for i, m in enumerate(sorted(v))} for c, v in order.items()}
    sel = []
    for it in items:
        r = rank[it["corpus"]][it["msg_id"]]
        if r >= plan["items"].get(it["corpus"], 0) or it["regime"] not in plan["regimes"].get(it["corpus"], []):
            continue
        if r % n_shards != shard:
            continue
        enum_regimes = {tuple(x) for x in plan.get("enum_regimes", ENUM_REGIMES)}
        it = dict(it, enum=(it["corpus"], it["regime"]) in enum_regimes and r < plan["enum"].get(it["corpus"], 0),
                  sample=(it["corpus"], it["regime"]) in SAMPLE_REGIMES and r < plan["sample"].get(it["corpus"], 0))
        sel.append(it)
    wrows, crows, mrows, srows = [], [], [], []
    for n_it, it in enumerate(sel):
        rows, cands, mrow = sc.score_item(it, it["enum"], tau=tuple(plan["tau"]), caps=tuple(plan["caps"]), topn=plan["topn"])
        meta = dict(corpus=it["corpus"], regime=it["regime"], msg_id=it["msg_id"], enumerated=it["enum"])
        wrows += [dict(meta, **r) for r in rows]
        crows += [dict(meta, **r) for r in cands]
        mrows.append(dict(meta, **mrow))
        if it["sample"]:
            res = sc.sample_replies(it["prompt"], n=plan["n_samples"], beams=plan["beams"], seed=rank[it["corpus"]][it["msg_id"]])
            tgt = " ".join(w["norm"] for w in words_in(it["message"]))
            for kind in ("samples", "beams"):
                for r_, s_ in enumerate(res.get(kind, [])):
                    srows.append(dict(meta, kind=kind, rank=r_, text=s_, match=(" ".join(w["norm"] for w in words_in(s_)) == tgt)))
        if n_it % 50 == 0:
            print(name, shard, n_it, len(sel), f"{time.time() - t0:.0f}s", {k: round(v, 1) for k, v in sc.timing.items()}, flush=True)
    d = f"{OUT}/lm/{name}"
    os.makedirs(d, exist_ok=True)
    for nm, rows in (("words", wrows), ("cands", crows), ("msgs", mrows), ("samples", srows)):
        if rows:
            pd.DataFrame(rows).to_parquet(f"{d}/{nm}_s{shard:02d}.parquet")
    info = dict(name=name, shard=shard, n_items=len(sel), n_words=len(wrows), seconds=time.time() - t0, threads=nthreads, timing=sc.timing)
    json.dump(info, open(f"{d}/info_s{shard:02d}.json", "w"), indent=1)
    vol.commit()
    return info


PLAN = {
    "items": {"dd": 250, "pc": 250, "aac": 300, "wiki": 120},
    "regimes": {"dd": ["noctx", "prev1", "full", "self"], "pc": ["noctx", "full", "persona", "persona_only"], "aac": ["noctx"], "wiki": ["noctx", "doc"]},
    "enum": {"dd": 100, "pc": 100, "aac": 150},
    "sample": {"dd": 100, "pc": 100},
    "n_samples": 20,
    "beams": 0,
    "tau": [2e-4, 1e-3, 2e-3],
    "caps": [64, 32, 16],
    "topn": 100,
}


MAIN_SIM_REGIMES = [["dd", "noctx"], ["dd", "full"], ["pc", "persona"], ["aac", "noctx"]]
MODEL_PLANS = {
    # model: (n_shards, overrides of PLAN)
    "smollm2-135m": (8, {}),
    "smollm2-360m": (8, {"enum": {}, "sample": {}}),
    "qwen2.5-0.5b": (12, {"enum_regimes": MAIN_SIM_REGIMES}),
    "qwen2.5-1.5b": (16, {"enum": {"dd": 50}, "enum_regimes": [["dd", "noctx"], ["dd", "full"]], "sample": {}}),
    "qwen3-1.7b": (16, {"items": {"dd": 250, "pc": 250, "aac": 300, "wiki": 0}, "enum": {}, "sample": {}}),
}


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=6 * 3600)
def drive(models: list) -> list:
    """Remote fan-out so a detached run survives a local network drop (a detached local entrypoint
    only keeps the last-triggered function alive)."""
    import json

    calls = []
    for m in models:
        n_shards, over = MODEL_PLANS[m]
        plan = json.loads(json.dumps(PLAN))
        plan.update(json.loads(json.dumps(over)))
        calls += [score_shard.spawn(m, sh, n_shards, plan) for sh in range(n_shards)]
    out = []
    for c in calls:
        try:
            r = c.get()
            out.append({k: r[k] for k in ("name", "shard", "n_items", "n_words", "seconds")})
        except Exception as e:  # noqa: BLE001
            out.append({"error": repr(e)[:500]})
        print(out[-1], flush=True)
    return out


@app.local_entrypoint()
def lm(models: str = "smollm2-360m"):
    """Use with `modal run --detach ...::lm --models a,b` and follow with `modal app logs`."""
    for r in drive.remote(models.split(",")):
        print(r, flush=True)


# ============================================================================ tables + summaries
LM_NAMES = ["smollm2-135m", "smollm2-360m", "qwen2.5-0.5b", "qwen2.5-1.5b"]
SIM_TABLES = [
    ("smollm2-135m", "dd", "noctx"), ("smollm2-135m", "dd", "prev1"), ("smollm2-135m", "dd", "full"), ("smollm2-135m", "dd", "self"),
    ("smollm2-135m", "pc", "noctx"), ("smollm2-135m", "pc", "full"), ("smollm2-135m", "pc", "persona"), ("smollm2-135m", "aac", "noctx"),
    ("qwen2.5-0.5b", "dd", "noctx"), ("qwen2.5-0.5b", "dd", "full"), ("qwen2.5-0.5b", "pc", "persona"), ("qwen2.5-0.5b", "aac", "noctx"),
    ("qwen2.5-1.5b", "dd", "noctx"), ("qwen2.5-1.5b", "dd", "full"),
    ("unigram", "dd", "noctx"), ("kn3", "dd", "noctx"), ("kn3cache", "dd", "full"), ("kn3cache", "pc", "persona"), ("kn3", "aac", "noctx"),
]


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=3600)
def tables() -> dict:
    _path()
    import glob
    import json
    import math
    import pickle

    import cmudict
    import numpy as np
    import pandas as pd

    import textlm as T

    vol.reload()
    D = f"{OUT}/data"
    items = json.load(open(f"{D}/eval_items.json"))
    voc = json.load(open(f"{D}/vocab.json"))
    vocab50, counts50 = voc["vocab"], np.array(voc["counts"], float)
    char = T.CharWB.from_counts(pickle.load(open(f"{D}/charwb_counts.pkl", "rb")), 5)
    feat = pd.read_parquet(f"{D}/features.parquet").set_index("word")
    fcols = T.FEATURE_NAMES
    cmu = cmudict.dict()
    ng = pd.read_parquet(f"{OUT}/ngram/words.parquet")
    ngc = pd.read_parquet(f"{OUT}/ngram/cands.parquet")
    key = ["corpus", "regime", "msg_id", "word_idx"]
    lm = {}
    for m in LM_NAMES:
        d = f"{OUT}/lm/{m}"
        rd = lambda nm: pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{d}/{nm}_s*.parquet"))], ignore_index=True) if glob.glob(f"{d}/{nm}_s*.parquet") else pd.DataFrame()  # noqa: E731
        lm[m] = {nm: rd(nm) for nm in ("words", "cands", "msgs", "samples")}
    S = f"{OUT}/summary"
    os.makedirs(S, exist_ok=True)

    # ---------------------------------------------------------------- per-word bits for every prior
    W = ng[key + ["norm", "surface", "clean", "is_number", "is_name", "oov20", "oov50", "freq_rank", "l2p_uniform20k", "l2p_uniform50k",
                  "l2p_unigram", "l2p_kn3", "l2p_kn3cache"]].copy()
    W["n_chars"] = W["norm"].map(lambda w: len(T.spell(w)) + 1)
    for m in LM_NAMES:
        x = lm[m]["words"]
        if x.empty:
            continue
        x = x[key + ["l2p_exact"] + (["l2p_merged"] if "l2p_merged" in x else [])].rename(columns={"l2p_exact": f"l2p_{m}", "l2p_merged": f"l2pm_{m}"})
        W = W.merge(x, on=key, how="left")
    W.to_parquet(f"{S}/words_bits.parquet")
    priors = ["uniform20k", "uniform50k", "unigram", "kn3", "kn3cache"] + LM_NAMES
    rng = np.random.default_rng(0)
    rows = []
    for (c, r), g in W.groupby(["corpus", "regime"]):
        msgs = g["msg_id"].unique()
        for p in priors:
            col = f"l2p_{p}"
            if col not in g or g[col].isna().all():
                continue
            gg = g[g[col].notna()]
            bits = -gg[col].to_numpy()
            # bootstrap over messages (resample whole messages)
            per_msg = gg.assign(b=bits).groupby("msg_id")["b"].agg(["sum", "count"])
            sm, cn = per_msg["sum"].to_numpy(), per_msg["count"].to_numpy()
            bi = rng.integers(0, len(sm), size=(1000, len(sm)))
            bs = sm[bi].sum(1) / cn[bi].sum(1)
            first = gg[gg.word_idx == 0]
            later = gg[gg.word_idx > 0]
            rows.append(dict(corpus=c, regime=r, prior=p, n_words=len(gg), n_msgs=len(per_msg), bits_per_word=bits.mean(),
                             ci_lo=float(np.percentile(bs, 2.5)), ci_hi=float(np.percentile(bs, 97.5)), median=float(np.median(bits)),
                             bits_first_word=float(-first[col].mean()), bits_later_words=float(-later[col].mean()),
                             chars_per_word=float(gg["n_chars"].mean()), bits_per_char=float(bits.sum() / gg["n_chars"].sum())))
    bits_df = pd.DataFrame(rows)
    # case-merge correction on enumerated positions
    corr = []
    for m in LM_NAMES:
        x = lm[m]["words"]
        if "l2p_merged" in x:
            e = x[x["l2p_merged"].notna()]
            corr.append(dict(prior=m, n=len(e), mean_merge_gain_bits=float((e["l2p_merged"] - e["l2p_exact"]).mean())))
    pd.DataFrame(corr).to_csv(f"{S}/case_merge_correction.csv", index=False)
    # formatting bits (punctuation, case, end of message) = message bits - word bits
    fmt = []
    for m in LM_NAMES:
        ms, ws = lm[m]["msgs"], lm[m]["words"]
        if ms.empty:
            continue
        wsum = ws.groupby(["corpus", "regime", "msg_id"])["l2p_exact"].sum().rename("wsum")
        mm = ms.set_index(["corpus", "regime", "msg_id"]).join(wsum)
        mm["fmt_bits"] = -(mm["msg_l2p"] - mm["wsum"])
        f = mm.groupby(["corpus", "regime"]).agg(fmt_bits_per_msg=("fmt_bits", "mean"), words_per_msg=("n_words", "mean"),
                                                 msg_bits=("msg_l2p", lambda v: -np.mean(v))).reset_index()
        f["prior"] = m
        f["fmt_bits_per_word"] = f["fmt_bits_per_msg"] / f["words_per_msg"]
        fmt.append(f)
    fmt_df = pd.concat(fmt, ignore_index=True)
    bits_df = bits_df.merge(fmt_df[["corpus", "regime", "prior", "fmt_bits_per_word"]], on=["corpus", "regime", "prior"], how="left")
    bits_df.to_csv(f"{S}/bits_by_regime.csv", index=False)
    fmt_df.to_csv(f"{S}/message_bits.csv", index=False)

    # ---------------------------------------------------------------- category bits (low-prior targets)
    W["cat"] = np.select([W.is_number, W.is_name, W.oov20, W.freq_rank > 5000], ["number", "name", "oov20k", "rare(rank>5k)"], "common")
    cat_rows = []
    for (c, r, cat), g in W.groupby(["corpus", "regime", "cat"]):
        for p in priors:
            col = f"l2p_{p}"
            if col in g and g[col].notna().any():
                cat_rows.append(dict(corpus=c, regime=r, category=cat, prior=p, n=int(g[col].notna().sum()), bits_per_word=float(-g[col].mean())))
    pd.DataFrame(cat_rows).to_csv(f"{S}/bits_by_category.csv", index=False)

    # ---------------------------------------------------------------- top-k coverage
    ks = [1, 3, 5, 10, 20, 50]
    cov = []
    for m in LM_NAMES:
        x = lm[m]["words"]
        if "rank_lo" not in x:
            continue
        e = x[x["rank_lo"].notna()]
        for sub, ee in (("all", e), ("first_word", e[e.word_idx == 0]), ("later_words", e[e.word_idx > 0])):
            for (c, r), g in ee.groupby(["corpus", "regime"]):
                row = dict(prior=m, corpus=c, regime=r, subset=sub, n=len(g), frac_rank_exact=float(g.rank_exact.mean()))
                for k in ks:
                    row[f"top{k}_lo"] = float(((g.rank_lo <= k) & g.rank_exact.astype(bool)).mean())
                    row[f"top{k}_hi"] = float((g.rank_lo <= k).mean())
                cov.append(row)
    # n-gram ranks on the same positions as the SmolLM2-135M enumeration (unigram rank from its own
    # top-100 list, i.e. under the conversational unigram used for l2p_unigram)
    ref_pos = lm["smollm2-135m"]["words"]
    ref_pos = ref_pos[ref_pos["rank_lo"].notna()][key]
    u = ngc[ngc.prior == "unigram"]
    u0 = u[(u.msg_id == u.msg_id.iloc[0]) & (u.word_idx == u.word_idx.iloc[0]) & (u.corpus == u.corpus.iloc[0]) & (u.regime == u.regime.iloc[0])]
    urank = {w_: int(r_) + 1 for w_, r_ in zip(u0.cand, u0["rank"])}
    ngr = ng[key + ["norm", "rank_kn3", "rank_kn3cache"]].copy()
    ngr["rank_unigram"] = ngr["norm"].map(lambda w_: urank.get(w_, 10**9))
    for p in ["unigram", "kn3", "kn3cache"]:
        rk = ref_pos.merge(ngr[key + [f"rank_{p}"]], on=key)
        for sub, ee in (("all", rk), ("first_word", rk[rk.word_idx == 0]), ("later_words", rk[rk.word_idx > 0])):
            for (c, r), g in ee.groupby(["corpus", "regime"]):
                row = dict(prior=p, corpus=c, regime=r, subset=sub, n=len(g), frac_rank_exact=1.0)
                for k in ks:
                    row[f"top{k}_lo"] = row[f"top{k}_hi"] = float((g[f"rank_{p}"] <= k).mean())
                cov.append(row)
    pd.DataFrame(cov).to_csv(f"{S}/topk_coverage.csv", index=False)

    # ---------------------------------------------------------------- whole-message match in N candidates (reply setting)
    rep = []
    for m in LM_NAMES:
        smp, ms = lm[m]["samples"], lm[m]["msgs"]
        for (c, r), g in ms.groupby(["corpus", "regime"]):
            if (c, r) not in {("dd", "full"), ("pc", "persona"), ("dd", "noctx"), ("pc", "noctx"), ("aac", "noctx")}:
                continue
            pm = np.exp2(g["msg_l2p"].to_numpy())
            short = g["n_words"].to_numpy() <= 3
            row = dict(prior=m, corpus=c, regime=r, n_msgs=len(g), kind="analytic_exact_surface")
            for N in (1, 5, 20):
                row[f"match@{N}"] = float(np.mean(1 - (1 - pm) ** N))
                row[f"match@{N}_short"] = float(np.mean(1 - (1 - pm[short]) ** N)) if short.any() else float("nan")
            rep.append(row)
        if smp.empty:
            continue
        for (c, r, kind), g in smp.groupby(["corpus", "regime", "kind"]):
            per = g.sort_values("rank").groupby("msg_id")["match"].apply(list)
            row = dict(prior=m, corpus=c, regime=r, n_msgs=len(per), kind=f"sampled_normalised_{kind}")
            for N in (1, 5, 20):
                row[f"match@{N}"] = float(np.mean([any(v[:N]) for v in per]))
            rep.append(row)
    pd.DataFrame(rep).to_csv(f"{S}/reply_match.csv", index=False)
    ex = []
    for m in ("smollm2-135m", "qwen2.5-0.5b"):
        smp = lm[m]["samples"]
        if not smp.empty:
            g = smp[(smp["rank"] < 3)].groupby(["corpus", "msg_id"]).head(3).head(24)
            tgt = {(it["corpus"], it["msg_id"]): it["message"] for it in items if it["regime"] in ("full", "persona")}
            for _, rr in g.iterrows():
                ex.append(dict(model=m, corpus=rr.corpus, msg_id=rr.msg_id, target=tgt.get((rr.corpus, rr.msg_id)), sample=rr.text, match=rr.match))
    pd.DataFrame(ex).to_csv(f"{S}/reply_examples.csv", index=False)

    # ---------------------------------------------------------------- simulation tables
    def feats_of(w: str) -> list[int]:
        if w in feat.index:
            return feat.loc[w, fcols].astype(int).tolist()
        pr = cmu.get(w)
        return T.phon_features(pr[0]) if pr else T.grapheme_features(w)

    vfe = np.array([feats_of(w) for w in vocab50[:20000]], np.int8)
    pat_id = (vfe * (1 << np.arange(vfe.shape[1]))).sum(1)
    w_uni = counts50[:20000] / counts50[:20000].sum()
    upat, inv = np.unique(pat_id, return_inverse=True)
    tail_w = np.bincount(inv, weights=w_uni)
    tail_patterns = np.array([[(p >> j) & 1 for j in range(len(fcols))] for p in upat], np.int8)
    item_text = {(it["corpus"], it["regime"], it["msg_id"]): it for it in items}
    TD = f"{OUT}/tables"
    os.makedirs(TD, exist_ok=True)
    tinfo = []
    for prior, c, r in SIM_TABLES:
        if prior in LM_NAMES:
            x = lm[prior]["words"]
            pos = x[(x.corpus == c) & (x.regime == r) & x["rank_lo"].notna()].copy()
            cd = lm[prior]["cands"]
            cd = cd[(cd.corpus == c) & (cd.regime == r)]
            pos["l2p"] = pos["l2p_merged"].fillna(pos["l2p_exact"])
        else:
            base = "dd" if prior == "unigram" else c
            ref = lm["smollm2-135m"]["words"]
            ref = ref[(ref.corpus == c) & (ref.regime == r) & ref["rank_lo"].notna()][key]
            if ref.empty:  # e.g. kn3cache on pc persona uses the 135m enumeration set of that regime
                ref = lm["qwen2.5-0.5b"]["words"]
                ref = ref[(ref.corpus == c) & (ref.regime == r) & ref["rank_lo"].notna()][key]
            pos = ref.merge(ng, on=key, how="left")
            pos["l2p"] = pos[f"l2p_{prior}"]
            reg_c = "noctx" if prior == "unigram" else r
            cd = ngc[(ngc.prior == prior) & (ngc.corpus == c) & (ngc.regime == reg_c)]
            del base
        if pos.empty:
            continue
        pos = pos.sort_values(["msg_id", "word_idx"]).reset_index(drop=True)
        cgrp = {k: g.sort_values("rank") for k, g in cd.groupby(["msg_id", "word_idx"])}
        P_, N_ = len(pos), 100
        vocab_t: dict = {}
        vid = lambda w: vocab_t.setdefault(w, len(vocab_t))  # noqa: E731
        cand_w = np.full((P_, N_), -1, np.int32)
        cand_p = np.zeros((P_, N_), np.float32)
        tgt = np.zeros(P_, np.int32)
        chars_lm, chars_ng, sym_tgt, off = [], [], [], [0]
        msg_ids = pos["msg_id"].to_numpy()
        for i, row in pos.iterrows():
            g = cgrp.get((row.msg_id, row.word_idx))
            cands = {}
            if g is not None:
                gw = g["cand"].tolist()[:N_]
                gp = np.exp2(g["l2p"].to_numpy()[:N_])
                for j, (w_, p_) in enumerate(zip(gw, gp)):
                    cand_w[i, j] = vid(w_)
                    cand_p[i, j] = p_
                    sw = T.spell(w_)
                    if sw:
                        cands[sw] = cands.get(sw, 0.0) + float(p_)
            tgt[i] = vid(row.norm)
            it = item_text[(c, r, row.msg_id)]
            prev_words = [w["norm"] for w in T.words_in(it["message"])][: row.word_idx]
            hist = "".join(T.spell(w) + T.EOW for w in prev_words if T.spell(w))
            mix = T.lm_char_mixture(cands, row.norm, char, hist)
            chars_lm.append(mix)
            chars_ng.append(char.path_dists(row.norm, hist))
            sym_tgt += [T.SYM_INDEX[ch] for ch in T.spell(row.norm) + T.EOW]
            off.append(off[-1] + len(mix))
        vocab_arr = np.array(sorted(vocab_t, key=vocab_t.get))
        feats = np.array([feats_of(w) for w in vocab_arr], np.int8)
        msg_index = {m_: k for k, m_ in enumerate(dict.fromkeys(msg_ids))}
        flags = {f"flag_{k}": pos[k].fillna(False).to_numpy().astype(bool) if k in pos else np.zeros(P_, bool) for k in ("is_name", "is_number", "oov20")}
        if "is_name" not in pos:
            meta = pos[key].merge(ng[key + ["is_name", "is_number", "oov20"]], on=key, how="left")
            flags = {f"flag_{k}": meta[k].fillna(False).to_numpy().astype(bool) for k in ("is_name", "is_number", "oov20")}
        name = f"{prior}__{c}__{r}"
        np.savez_compressed(f"{TD}/{name}.npz", name=np.array(name), vocab=vocab_arr, cand_w=cand_w, cand_p=cand_p, tgt=tgt,
                            l2p=pos["l2p"].to_numpy().astype(np.float32), msg=np.array([msg_index[m_] for m_ in msg_ids], np.int32),
                            char_off=np.array(off, np.int32), chars_lm=np.concatenate(chars_lm).astype(np.float16),
                            chars_ng=np.concatenate(chars_ng).astype(np.float16), sym_tgt=np.array(sym_tgt, np.int8), feats=feats,
                            tail_patterns=tail_patterns, tail_w=tail_w, undo_feat=np.array(feats_of("undo"), np.int8), **flags)
        tinfo.append(dict(table=name, positions=P_, msgs=len(msg_index), mean_bits=float(-pos["l2p"].mean()),
                          in_list=float((cand_w == tgt[:, None]).any(1).mean()), listed_mass=float(cand_p.sum(1).mean())))
        print(tinfo[-1], flush=True)
    pd.DataFrame(tinfo).to_csv(f"{S}/sim_tables.csv", index=False)
    vol.commit()
    return {"bits_rows": len(bits_df), "tables": tinfo}


@app.local_entrypoint()
def build():
    import json

    print(json.dumps(tables.remote(), indent=1, default=str))


@app.local_entrypoint()
def run_bench(name: str = "smollm2-135m", dtype: str = "float32", threads: int = 8):
    import json

    print(json.dumps(bench.remote(name, dtype, threads), indent=1, default=str))
