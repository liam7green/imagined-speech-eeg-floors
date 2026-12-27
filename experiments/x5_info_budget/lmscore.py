"""Causal-LM scoring for the information budget (runs inside Modal CPU containers).

Word probability (Pimentel & Meister 2024, "How to compute the probability of a word"):
for space-prefixed (byte-level BPE) tokenisers,

    p(w | ctx) = p(" w" tokens | ctx) * B_end(ctx + " w") / W_start(ctx)

where W_start(ctx) is the probability that the next token starts a new word (" " + alphanumeric,
or a lone space token, which these tokenisers emit before digits) and B_end is the probability
that the token after the word does not continue it (anything except alphanumerics and ' ’ -).
Words are therefore normalised over "a new word starts here"; punctuation and case are free
formatting (their cost is reported separately as message bits minus word bits).

Candidate enumeration (top-k coverage and candidate lists): threshold-exhaustive search over
word continuations up to 3 tokens. Every word-start token with p >= tau1, every 2-token prefix
with p >= tau2 and every 3-token prefix with p >= tau3 (subject to caps) is expanded with a
batched forward pass on the cached context, giving exact (canonical-tokenisation) probabilities
for the enumerated words. `max_unexp` upper-bounds the probability of any word that was not
enumerated, so the rank of the true word is exact whenever p(true) >= max_unexp; otherwise only
a lower bound on its rank is known and coverage is reported as an interval.
"""

from __future__ import annotations

import math
import time

import numpy as np
import torch

from textlm import norm_word, words_in

LN2 = math.log(2.0)


def token_classes(tok, n_logits: int, device) -> dict:
    n = len(tok)
    strs = [tok.decode([i], clean_up_tokenization_spaces=False) for i in range(n)]
    ws = np.zeros(n_logits, bool)
    lone = np.zeros(n_logits, bool)
    cont = np.zeros(n_logits, bool)
    nl = np.zeros(n_logits, bool)
    for i, s in enumerate(strs):
        if not s:
            continue
        if s[0] == " " and (len(s) == 1 or s[1].isalnum()):
            ws[i] = True
            lone[i] = len(s) == 1
        if s[0].isalnum() or s[0] in "'\u2019-":
            cont[i] = True
        if "\n" in s:
            nl[i] = True
    be = ~cont
    t = lambda a: torch.tensor(a, device=device)  # noqa: E731
    return dict(strs=strs, ws=t(ws), lone=t(lone), cont=t(cont), be=t(be), nl_ids=np.where(nl)[0].tolist(),
                ws_f=t(ws).float(), be_f=t(be).float(), cont_f=t(cont).float())


def _align(offs: list[tuple[int, int]], a: int, b: int, clean: bool, m0: int) -> tuple[int, int] | None:
    """Token range [i0, i1) covering the word span [a, b) plus its leading space."""
    s0 = a - 1 if clean else a
    i0 = next((i for i in range(m0, len(offs)) if offs[i][0] == s0), None)
    if i0 is None:
        return None
    i = i0
    while i < len(offs) and offs[i][1] <= b:
        if i > i0 and offs[i][0] != offs[i - 1][1]:
            return None
        if offs[i][1] == b:
            return (i0, i + 1)
        i += 1
    return None


class Scorer:
    def __init__(self, model, tok, device, kv_budget_gb: float = 5.0, max_len: int = 768):
        self.model, self.tok, self.device = model, tok, device
        self.cfg = model.config
        n_logits = model.get_output_embeddings().weight.shape[0]
        self.cls = token_classes(tok, n_logits, device)
        self.start_id = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
        self.max_len = max_len
        c = self.cfg
        n_kv = getattr(c, "num_key_value_heads", None) or c.num_attention_heads
        hd = getattr(c, "head_dim", None) or c.hidden_size // c.num_attention_heads
        bytes_el = 2 if model.dtype in (torch.float16, torch.bfloat16) else 4
        self.kv_per_tok = c.num_hidden_layers * 2 * n_kv * hd * bytes_el
        self.kv_budget = kv_budget_gb * 1e9
        self.timing = {"forward": 0.0, "enum": 0.0, "n_enum": 0, "n_fwd_enum": 0}
        self.tree = True
        self.mask_kind = "float"

    # ------------------------------------------------------------------ helpers
    def _cache(self, base_kv, t: int, B: int):
        from transformers import DynamicCache

        c = DynamicCache(config=self.cfg)
        for li, (k, v) in enumerate(base_kv):
            c.update(k[:, :, :t].expand(B, -1, -1, -1), v[:, :, :t].expand(B, -1, -1, -1), li)
        return c

    @torch.no_grad()
    def _expand(self, base_kv, t: int, seqs: torch.Tensor) -> torch.Tensor:
        return self._expand_tree(base_kv, t, seqs) if self.tree else self._expand_batch(base_kv, t, seqs)

    @torch.no_grad()
    def _expand_tree(self, base_kv, t: int, seqs: torch.Tensor) -> torch.Tensor:
        """Same as _expand_batch, but all continuations are packed into ONE sequence that attends to a
        single shared copy of the context cache through a block-causal 4D mask ("tree attention"),
        so the context keys/values are never duplicated per candidate."""
        import inspect

        from transformers import DynamicCache

        B, L = seqs.shape
        N = B * L
        dev = seqs.device
        cache = DynamicCache(config=self.cfg)
        for li, (k, v) in enumerate(base_kv):
            cache.update(k[:, :, :t], v[:, :, :t], li)
        ids = seqs.reshape(1, N)
        pos = (t + torch.arange(L, device=dev)).repeat(B)[None]
        sid = torch.arange(B, device=dev).repeat_interleave(L)
        off = torch.arange(L, device=dev).repeat(B)
        allow_new = (sid[:, None] == sid[None, :]) & (off[None, :] <= off[:, None])
        allow = torch.cat([torch.ones(N, t, dtype=torch.bool, device=dev), allow_new], 1)
        if self.mask_kind == "bool":
            mask = allow[None, None]
        else:
            mask = torch.zeros(1, 1, N, t + N, dtype=self.model.dtype, device=dev)
            mask.masked_fill_(~allow[None, None], torch.finfo(self.model.dtype).min)
        base = self.model.model
        if not hasattr(self, "_cache_kw"):
            params = inspect.signature(base.forward).parameters
            self._cache_kw = "cache" if "cache" in params else "past_key_values"
        out = base(input_ids=ids, attention_mask=mask, position_ids=pos, use_cache=False, **{self._cache_kw: cache})
        h = out.last_hidden_state[0].view(B, L, -1)[:, -1]
        self.timing["n_fwd_enum"] += 1
        return torch.softmax(self.model.lm_head(h).float(), -1)

    @torch.no_grad()
    def _expand_batch(self, base_kv, t: int, seqs: torch.Tensor) -> torch.Tensor:
        """Next-token probabilities after each continuation in `seqs` [B, L] given context[:t]."""
        B = seqs.shape[0]
        bmax = max(1, int(self.kv_budget // max(1, (t + seqs.shape[1]) * self.kv_per_tok)))
        outs = []
        for s in range(0, B, bmax):
            chunk = seqs[s : s + bmax]
            cache = self._cache(base_kv, t, chunk.shape[0])
            o = self.model(input_ids=chunk, cache=cache, use_cache=False, logits_to_keep=1)
            outs.append(torch.softmax(o.logits[:, -1].float(), -1))
            self.timing["n_fwd_enum"] += 1
        return torch.cat(outs, 0)

    # ------------------------------------------------------------------ main entry
    @torch.no_grad()
    def score_item(self, it: dict, enumerate_words: bool, tau=(1e-4, 5e-4, 1e-3), caps=(256, 128, 64), topn: int = 100):
        tok, cls, dev = self.tok, self.cls, self.device
        t0 = time.time()
        prompt, msg = it["prompt"], it["message"]
        text = prompt + " " + msg + "\n"
        enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
        ids = [self.start_id] + list(enc["input_ids"])
        offs = [(-1, -1)] + [tuple(o) for o in enc["offset_mapping"]]
        c_msg = len(prompt) + 1  # char index of message start
        m0 = next(i for i in range(1, len(offs)) if offs[i][1] > c_msg - 1)  # token holding the leading space
        # left-truncate long contexts (keep the start token)
        if len(ids) > self.max_len:
            cut = len(ids) - self.max_len
            if m0 - cut < 2:
                cut = max(0, m0 - 2)
            ids = [ids[0]] + ids[1 + cut :]
            offs = [offs[0]] + offs[1 + cut :]
            m0 -= cut
        L = len(ids)
        inp = torch.tensor([ids], device=dev)
        o = self.model(input_ids=inp, use_cache=enumerate_words, logits_to_keep=L - m0 + 1)
        logp = torch.log_softmax(o.logits[0].float(), -1)  # rows: positions m0-1 .. L-1
        probs = logp.exp()
        p0 = m0 - 1
        ws_mass = (probs @ cls["ws_f"]).clamp_min(1e-30)
        be_mass = (probs @ cls["be_f"]).clamp_min(1e-30)
        tgt = torch.tensor(ids[m0:], device=dev)
        tok_lp = logp[torch.arange(L - m0, device=dev), tgt]  # log p(ids[k] | <k) for k = m0..L-1
        tok_lp_np = tok_lp.cpu().numpy().astype(np.float64)
        ws_np = ws_mass.log().cpu().numpy().astype(np.float64)
        be_np = be_mass.log().cpu().numpy().astype(np.float64)
        msg_lp = float(tok_lp_np.sum()) / LN2
        base_kv = None
        if enumerate_words:
            cache = o.cache
            base_kv = [(l.keys, l.values) for l in cache.layers]
        self.timing["forward"] += time.time() - t0

        words = words_in(msg)
        rows, cands = [], []
        for j, w in enumerate(words):
            a, b = w["start"] + c_msg, w["end"] + c_msg
            rng = _align(offs, a, b, w["clean"], m0)
            row = dict(word_idx=j, surface=w["surface"], norm=w["norm"], clean=w["clean"], aligned=rng is not None)
            if rng is None:
                rows.append(row)
                continue
            i0, i1 = rng
            lp_tok = tok_lp_np[i0 - m0 : i1 - m0].sum()
            lp_ws = ws_np[i0 - 1 - p0]
            lp_be = be_np[i1 - 1 - p0]
            l2p = (lp_tok + lp_be - lp_ws) / LN2
            row.update(n_tok=i1 - i0, l2p_exact=float(l2p), l2_ws=float(lp_ws / LN2), l2_be=float(lp_be / LN2))
            if enumerate_words and w["clean"]:
                te = time.time()
                info, merged = self._enumerate(base_kv, probs[i0 - 1 - p0], float(ws_mass[i0 - 1 - p0]), i0, tau, caps)
                # merged probability of the true word: add enumerated case variants of the surface
                surf_p = info.pop("surf")
                p_exact = 2.0 ** l2p
                p_var = sum(p for s, p in surf_p.items() if norm_word(s) == w["norm"] and s != w["surface"])
                p_true = p_exact + p_var
                enum_true = surf_p.get(w["surface"])
                top = sorted(merged.items(), key=lambda kv: -kv[1])
                comp = [p for n_, p in top if n_ != w["norm"]]
                rank_lo = 1 + sum(1 for p in comp if p > p_true)
                row.update(l2p_merged=float(math.log2(max(p_true, 1e-300))), enum_true_l2p=(float(math.log2(enum_true)) if enum_true else None),
                           rank_lo=rank_lo, rank_exact=bool(p_true >= info["max_unexp"]), **info)
                for r, (n_, p) in enumerate(top[:topn]):
                    cands.append(dict(word_idx=j, rank=r, cand=n_, l2p=float(math.log2(p))))
                self.timing["enum"] += time.time() - te
                self.timing["n_enum"] += 1
            rows.append(row)
        msg_row = dict(n_words=len(words), msg_l2p=msg_lp, n_tokens_msg=L - m0, ctx_tokens=m0)
        return rows, cands, msg_row

    def _enumerate(self, base_kv, P1: torch.Tensor, W: float, t: int, tau, caps):
        cls, dev = self.cls, self.device
        surf: dict[str, float] = {}
        merged: dict[str, float] = {}
        max_unexp = 0.0

        def add(seq_ids: list[int], p: float):
            s = "".join(cls["strs"][i] for i in seq_ids).lstrip(" ")
            if not s or any(ch.isspace() for ch in s) or not s[-1].isalnum():
                return
            surf[s] = surf.get(s, 0.0) + p
            n = norm_word(s)
            merged[n] = merged.get(n, 0.0) + p

        # level 1: word-start tokens
        p1 = P1 * cls["ws_f"]
        k1 = min(caps[0] + 1, int(cls["ws"].sum()))
        v1, i1 = torch.topk(p1, k1)
        sel = (v1[: caps[0]] >= tau[0]).nonzero().flatten()
        n1 = int(sel.numel())
        if n1 < k1:
            max_unexp = max(max_unexp, float(v1[n1]))
        if n1 == 0:
            return dict(W=W, max_unexp=max_unexp / W, listed_mass=0.0, n_enum=0, surf=surf), merged
        ids1, pr1 = i1[:n1], v1[:n1]
        P2 = self._expand(base_kv, t, ids1[:, None])
        be2 = (P2 @ cls["be_f"])
        lone = cls["lone"][ids1]
        for k in range(n1):
            if not bool(lone[k]):
                add([int(ids1[k])], float(pr1[k] * be2[k]))
        # level 2
        J = pr1[:, None] * P2 * cls["cont_f"][None, :]
        k2 = min(caps[1] + 1, J.numel())
        v2, f2 = torch.topk(J.flatten(), k2)
        sel2 = (v2[: caps[1]] >= tau[1]).nonzero().flatten()
        n2 = int(sel2.numel())
        if n2 < k2:
            max_unexp = max(max_unexp, float(v2[n2]))
        if n2 > 0:
            V = J.shape[1]
            a2, u2 = f2[:n2] // V, f2[:n2] % V
            seq2 = torch.stack([ids1[a2], u2], 1)
            pr2 = v2[:n2]
            P3 = self._expand(base_kv, t, seq2)
            be3 = P3 @ cls["be_f"]
            for k in range(n2):
                add([int(seq2[k, 0]), int(seq2[k, 1])], float(pr2[k] * be3[k]))
            # level 3
            K = pr2[:, None] * P3 * cls["cont_f"][None, :]
            k3 = min(caps[2] + 1, K.numel())
            v3, f3 = torch.topk(K.flatten(), k3)
            sel3 = (v3[: caps[2]] >= tau[2]).nonzero().flatten()
            n3 = int(sel3.numel())
            if n3 < k3:
                max_unexp = max(max_unexp, float(v3[n3]))
            if n3 > 0:
                a3, u3 = f3[:n3] // V, f3[:n3] % V
                seq3 = torch.cat([seq2[a3], u3[:, None]], 1)
                pr3 = v3[:n3]
                P4 = self._expand(base_kv, t, seq3)
                be4 = P4 @ cls["be_f"]
                cont4 = P4 @ cls["cont_f"]
                for k in range(n3):
                    add([int(x) for x in seq3[k]], float(pr3[k] * be4[k]))
                max_unexp = max(max_unexp, float((pr3 * cont4).max()))
        for d in (surf, merged):
            for k in d:
                d[k] /= W
        return dict(W=W, max_unexp=max_unexp / W, listed_mass=float(sum(merged.values())), n_enum=len(merged), surf=surf), merged

    # ------------------------------------------------------------------ reply sampling
    @torch.no_grad()
    def sample_replies(self, prompt: str, n: int = 20, beams: int = 0, max_new: int = 40, seed: int = 0) -> dict:
        tok = self.tok
        ids = [self.start_id] + tok(prompt, add_special_tokens=False)["input_ids"]
        ids = [ids[0]] + ids[-(self.max_len - max_new - 1):]
        inp = torch.tensor([ids] * n, device=self.device)
        torch.manual_seed(seed)
        eos = self.cls["nl_ids"] + [tok.eos_token_id]
        out = self.model.generate(input_ids=inp, attention_mask=torch.ones_like(inp), do_sample=True, temperature=1.0,
                                  top_k=0, top_p=1.0, max_new_tokens=max_new, eos_token_id=eos, pad_token_id=tok.eos_token_id)
        samples = [s.split("\n")[0].strip() for s in tok.batch_decode(out[:, len(ids):], skip_special_tokens=True)]
        res = {"samples": samples}
        if beams:
            inp1 = torch.tensor([ids], device=self.device)
            out = self.model.generate(input_ids=inp1, attention_mask=torch.ones_like(inp1), do_sample=False, num_beams=beams,
                                      num_return_sequences=beams, max_new_tokens=max_new, eos_token_id=eos,
                                      pad_token_id=tok.eos_token_id, early_stopping=True, length_penalty=0.0)
            res["beams"] = [s.split("\n")[0].strip() for s in tok.batch_decode(out[:, len(ids):], skip_special_tokens=True)]
        return res
