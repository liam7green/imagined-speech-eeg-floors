"""Information-budget simulators: noisy neural channels x interface policies x language priors.

Pure numpy; runs locally or in Modal. Plug a measured decoder in with
    simulate_from_confusion(C, trial_s, table)        # K x K confusion matrix (rows = intended)
    simulate_from_posteriors(P, y, trial_s, table)    # held-out posterior vectors + labels

Model of an interface session (all policies)
--------------------------------------------
Text is entered word by word. For every *slot* (a word, or a character when spelling) the system
holds a prior over items (from the language prior table) plus a special UNDO item with prior
`eps_undo`. Neural evidence arrives one channel use at a time (T seconds each) and is fused by
Bayes' rule; the slot is committed when the posterior of one item reaches `theta` (or after
`max_uses` uses, argmax). If the committed item is wrong the simulated user notices and must
select UNDO through the same channel (errors on top of errors stack); after a successful UNDO
the wrongly committed item is excluded and the slot is re-entered. A false UNDO deletes the
previous slot, which must be re-entered. Words outside the top-N candidate list are entered by
selecting SPELL (prior = tail mass) and then spelling letter by letter. A slot that is still
unresolved after `max_rounds` episodes is abandoned and counts as a residual error.

Information accounting (per target word w, context C, neural evidence X):
    bits_from_brain(w) = log2 q(w | C, X) - log2 q(w | C)
with q(.|C) the policy's prior and q(.|C,X) its posterior at the final commit of w. Neural bits
used also counts UNDO / failed episodes (overhead). Text bits = -log2 q(w|C) of correct words.

Policies
    search   (a) top-N word list + SPELL + UNDO, adaptive K-ary partitions of the current
             posterior (posterior matching / noisy K-ary search); (b) the same over characters.
    decode   (c) direct imagined-word decoder (hard symmetric over a V-word vocabulary) fused
             with the prior; argmax commit; spelling fallback through an equal-capacity channel.
    features (d) independent noisy binary phonological features of the intended word (cmudict)
             fused with the prior; spelling fallback through an equal-capacity channel.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

LOG2E = 1.0 / math.log(2.0)
N_SYM = 40  # a-z 0-9 ' - . + end-of-word (see textlm.SYMBOLS)


# ============================================================================ information theory
def h2(p):
    p = np.clip(np.asarray(p, float), 1e-15, 1 - 1e-15)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def symmetric_bits(K: int, acc: float) -> float:
    """Wolpaw bits per selection B(K, acc) = capacity of the K-ary symmetric channel."""
    if acc <= 1.0 / K:
        return 0.0
    b = math.log2(K) + acc * math.log2(acc)
    if acc < 1:
        b += (1 - acc) * math.log2((1 - acc) / (K - 1))
    return b


def mutual_info(r, C) -> float:
    r = np.asarray(r, float)
    C = np.asarray(C, float)
    q = r @ C
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(C > 0, C * np.log2(C / q[None, :]), 0.0)
    return float((r[:, None] * t).sum())


def blahut_arimoto(C, iters: int = 2000, tol: float = 1e-12):
    """Capacity (bits/use) and capacity-achieving input distribution of channel C [K_in, K_out]."""
    C = np.asarray(C, float)
    K = C.shape[0]
    r = np.full(K, 1.0 / K)
    for _ in range(iters):
        q = r @ C
        with np.errstate(divide="ignore", invalid="ignore"):
            d = np.exp(np.where(C > 0, C * np.log(C / q[None, :]), 0.0).sum(1))
        r_new = r * d
        r_new /= r_new.sum()
        if np.abs(r_new - r).max() < tol:
            r = r_new
            break
        r = r_new
    return mutual_info(r, C), r


def accuracy_for_bits(K: int, bits: float) -> float:
    """Inverse of symmetric_bits in accuracy (bisection)."""
    lo, hi = 1.0 / K, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if symmetric_bits(K, mid) < bits:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ============================================================================ class channels
class ClassChannel:
    """A channel whose input is one of K classes the user can deliberately produce (an imagined
    word/feature/rhythm, an SSVEP target, a P300 row...). `lik(obs)` is the decoder's model
    P(obs | class), used by the interface for Bayesian updates."""

    K: int
    T: float
    name: str = "channel"

    def sample(self, g: np.ndarray, rng) -> np.ndarray:
        raise NotImplementedError

    def lik(self, obs) -> np.ndarray:
        raise NotImplementedError

    @property
    def bits_per_use(self) -> float:
        return self.capacity

    @property
    def bits_per_s(self) -> float:
        return self.capacity / self.T


class Symmetric(ClassChannel):
    def __init__(self, K: int, acc: float, T: float, name: str | None = None):
        self.K, self.acc, self.T = int(K), float(acc), float(T)
        self.name = name or f"sym{K}_a{acc:.3f}_T{T:g}"
        self.capacity = symmetric_bits(self.K, self.acc)
        self.r = np.full(self.K, 1.0 / self.K)
        off = (1 - self.acc) / (self.K - 1)
        self._L = np.full((self.K, self.K), off)
        np.fill_diagonal(self._L, self.acc)

    def sample(self, g, rng):
        g = np.asarray(g)
        err = rng.random(g.shape) >= self.acc
        shift = rng.integers(1, self.K, size=g.shape)
        return np.where(err, (g + shift) % self.K, g)

    def lik(self, obs):
        return self._L[:, obs].T  # [n, K]: P(obs_i | class k)


class Confusion(ClassChannel):
    """Arbitrary confusion matrix C[intended, output]; `C_model` is what the decoder believes
    (defaults to the truth; pass a different matrix to model miscalibration)."""

    def __init__(self, C, T: float, C_model=None, name: str = "confusion"):
        C = np.asarray(C, float)
        self.C = C / C.sum(1, keepdims=True)
        Cm = self.C if C_model is None else np.asarray(C_model, float)
        self.Cm = np.clip(Cm / Cm.sum(1, keepdims=True), 1e-6, None)
        self.K, self.T, self.name = C.shape[0], float(T), name
        self.capacity, self.r = blahut_arimoto(self.C)
        self._cum = np.cumsum(self.C, 1)

    def sample(self, g, rng):
        u = rng.random(np.shape(g))
        return (u[..., None] > self._cum[np.asarray(g)]).sum(-1).clip(0, self.C.shape[1] - 1)

    def lik(self, obs):
        return self.Cm[:, obs].T


class Posterior(ClassChannel):
    """Bootstraps held-out decoder outputs: when the user intends class g a random held-out trial
    with label g is drawn and its posterior vector is the evidence. The interface converts it to
    a likelihood P(x | k) proportional to P(k | x)^(1/temperature) / prior_train(k)."""

    def __init__(self, P, y, T: float, prior_train=None, temperature: float = 1.0, name: str = "posteriors"):
        P = np.asarray(P, float)
        y = np.asarray(y, int)
        self.K, self.T, self.name = P.shape[1], float(T), name
        P = np.clip(P, 1e-9, None)
        P = P / P.sum(1, keepdims=True)
        pt = np.bincount(y, minlength=self.K) / len(y) if prior_train is None else np.asarray(prior_train, float)
        L = P ** (1.0 / temperature) / pt[None, :]
        self.L = L / L.sum(1, keepdims=True)
        self.by_class = [np.flatnonzero(y == k) for k in range(self.K)]
        # information estimates: held-out log score (lower bound on I under calibration) and argmax confusion
        self.log_score_bits = float(np.log2(self.K) + np.mean(np.log2(P[np.arange(len(y)), y]))) if np.allclose(pt, 1 / self.K) else float(
            -np.sum(pt * np.log2(pt)) + np.mean(np.log2(P[np.arange(len(y)), y])))
        Cm = np.zeros((self.K, self.K))
        for t, k in zip(P.argmax(1), y):
            Cm[k, t] += 1
        Cm = (Cm + 0.5) / (Cm + 0.5).sum(1, keepdims=True)
        self.argmax_confusion = Cm
        self.capacity = max(self.log_score_bits, 0.0)
        self.r = np.full(self.K, 1.0 / self.K)

    def sample(self, g, rng):
        g = np.asarray(g)
        out = np.empty(g.shape, int)
        for k in range(self.K):
            m = g == k
            if m.any():
                out[m] = rng.choice(self.by_class[k], size=int(m.sum()))
        return out

    def lik(self, obs):
        return self.L[obs]


class Switch(ClassChannel):
    """Binary 'brain switch': class 1 = activate ("my target is in the highlighted group").
    P(detect | activate) = hit, P(detect | rest) = fa; one query window lasts T seconds
    (window >= detection latency + dwell)."""

    def __init__(self, hit: float, fa: float, T: float, name: str | None = None):
        self.K, self.hit, self.fa, self.T = 2, float(hit), float(fa), float(T)
        self.name = name or f"switch_h{hit:.2f}_f{fa:.2f}_T{T:g}"
        self.C = np.array([[1 - fa, fa], [1 - hit, hit]])
        self.capacity, self.r = blahut_arimoto(self.C)

    def sample(self, g, rng):
        p = np.where(np.asarray(g) == 1, self.hit, self.fa)
        return (rng.random(p.shape) < p).astype(int)

    def lik(self, obs):
        return self.C[:, obs].T


class Null(Symmetric):
    """Uninformative channel (the context-only control): same timing, zero information."""

    def __init__(self, K: int, T: float):
        super().__init__(K, 1.0 / K, T, name=f"null{K}_T{T:g}")


def equivalent_symmetric(bits_per_s: float, K: int = 2, acc: float = 0.95) -> Symmetric:
    """K-ary symmetric channel (fixed accuracy) whose use time is scaled to deliver `bits_per_s`
    (spelling fallback of the fixed-basis decoders: assumes the user can also make K-way
    selections at the same information rate)."""
    b = symmetric_bits(K, acc)
    return Symmetric(K, acc, b / max(bits_per_s, 1e-12), name=f"equiv{K}_{bits_per_s:.4g}bps")


# ============================================================================ partitions
def assign_groups(post: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Partition items into len(r) groups whose posterior masses approximate r.
    Binary: midpoint rule on the probability-sorted list (top item alone once it exceeds r0).
    K > 2: greedy largest-deficit (LPT) assignment in decreasing-probability order."""
    n, M = post.shape
    K = len(r)
    idx = np.argsort(-post, axis=1, kind="stable")
    ps = np.take_along_axis(post, idx, 1)
    if K == 2:
        mid = np.cumsum(ps, 1) - ps / 2
        g_sorted = (mid > r[0]).astype(np.int64)
        # guarantee both groups non-empty when possible
        g_sorted[:, 0] = np.where(g_sorted.min(1) == 1, 0, g_sorted[:, 0])
        g_sorted[:, -1] = np.where(g_sorted.max(1) == 0, 1, g_sorted[:, -1])
    else:
        mass = np.zeros((n, K))
        g_sorted = np.zeros((n, M), np.int64)
        rr = np.asarray(r)[None, :]
        rows = np.arange(n)
        for j in range(M):
            k = np.argmax(rr - mass, 1)
            g_sorted[:, j] = k
            mass[rows, k] += ps[:, j]
    groups = np.empty_like(g_sorted)
    np.put_along_axis(groups, idx, g_sorted, 1)
    return groups


# ============================================================================ evidence models
class SearchEvidence:
    """Policies (a)/(b): each channel use asks 'which group contains your item?' for an adaptive
    partition of the current posterior; the user produces that group's class through the channel."""

    def __init__(self, ch: ClassChannel):
        self.ch = ch

    def likelihood(self, post, etarget, rows, rng):
        groups = assign_groups(post, self.ch.r)
        tg = groups[np.arange(len(etarget)), etarget]
        obs = self.ch.sample(tg, rng)
        lk = self.ch.lik(obs)
        return np.take_along_axis(lk, groups, 1)

    def reset(self, n):
        pass


class WordDecoderEvidence:
    """Policy (c): hard symmetric imagined-word decoder over a V-word vocabulary. Items are the N
    listed words, SPELL (the intended word is outside the list) and UNDO (the keyword 'undo').
    `listed` marks valid list items per row. rho = probability that a repeated attempt reproduces
    the previous output (correlated errors; the fusion still assumes independence)."""

    def __init__(self, V: int, acc: float, listed: np.ndarray, rho: float = 0.0):
        self.V, self.acc, self.listed, self.rho = int(V), float(acc), listed, float(rho)
        self.prev = np.full(len(listed), -2)

    def reset(self, n):
        self.prev[:] = -2

    def likelihood(self, post, etarget, rows, rng):
        n, M = post.shape
        SPELL, UNDO = M - 2, M - 1
        a, V = self.acc, self.V
        off = (1 - a) / (V - 1)
        listed = self.listed[rows]
        n_list = listed.sum(1)
        hit = rng.random(n) < a
        # wrong outputs are uniform over the other V-1 words: a listed word w.p. n_list/(V-1)
        u = rng.random(n)
        wrong_listed = u < n_list / (V - 1)
        wrong_undo = (~wrong_listed) & (u < (n_list + 1) / (V - 1))
        # decoded item index: 0..N-1 listed, SPELL = some unlisted word, UNDO
        dec = np.full(n, SPELL)
        dec[hit] = etarget[hit]
        wl = (~hit) & wrong_listed
        if wl.any():
            # random listed item different from the target
            cum = np.cumsum(listed[wl], 1)
            pick = (rng.random(wl.sum()) * n_list[wl])[:, None] < cum
            dec[wl] = pick.argmax(1)
        dec[(~hit) & wrong_undo] = UNDO
        if self.rho > 0 and self.prev is not None:
            rep = (rng.random(n) < self.rho) & (self.prev[rows] >= 0)
            dec = np.where(rep, self.prev[rows], dec)
            self.prev[rows] = dec
        L = np.full((n, M), off)
        r = np.arange(n)
        is_item = dec < SPELL
        L[r[is_item], dec[is_item]] = a
        L[r[dec == UNDO], UNDO] = a
        # an unlisted decode d supports SPELL: P(d | target uniform over the V-N unlisted words)
        # = (a + off (V-N-1)) / (V-N)  (equals off = 1/V for a chance-level decoder)
        sp = dec == SPELL
        nu = np.maximum(V - n_list[sp], 1)
        L[r[sp], SPELL] = (a + off * (nu - 1)) / nu
        return L


class FeatureEvidence:
    """Policy (d): each attempt yields J independent noisy binary phonological features of the
    intended word (accuracy acc[j]). F_items [n, M, J] are the items' features (SPELL row unused),
    F_target [n, J] the features of the word the user actually imagines (for SPELL targets: the
    unlisted word itself), tail_patterns [P, J] with weights tail_w [P] the feature-pattern
    distribution of unlisted words (likelihood of SPELL)."""

    def __init__(self, acc, F_items, F_target, tail_patterns, tail_w, rho: float = 0.0):
        self.acc = np.asarray(acc, float)
        self.F_items, self.F_target = F_items, F_target
        self.tp, self.tw = tail_patterns, tail_w
        self.rho = rho
        self.prev = None

    def reset(self, n):
        self.prev = None

    def likelihood(self, post, etarget_unused, rows, rng):
        n, M = post.shape
        a = self.acc
        Ft = self.F_target[rows]
        flip = rng.random(Ft.shape) >= a
        obs = np.where(flip, 1 - Ft, Ft)
        if self.rho > 0:
            if self.prev is None:
                self.prev = np.full(self.F_target.shape, -1)
            rep = (rng.random(n) < self.rho)[:, None] & (self.prev[rows] >= 0)
            obs = np.where(rep, self.prev[rows], obs)
            self.prev[rows] = obs
        la, lb = np.log(a), np.log(1 - a)
        match = self.F_items[rows] == obs[:, None, :]
        L = np.exp(np.where(match, la, lb).sum(-1))
        mt = self.tp[None, :, :] == obs[:, None, :]
        Lt = np.exp(np.where(mt, la, lb).sum(-1)) @ self.tw
        L[:, M - 2] = Lt
        return L


class Shuffled:
    """Control: evidence generated for a different intended item (as if EEG trials were shuffled
    across targets) while the interface interprets it normally."""

    def __init__(self, inner, rng, mode: str = "prior"):
        self.inner, self.rng, self.mode = inner, rng, mode
        self.alt: dict = {}

    def reset(self, n):
        self.alt = {}
        self.inner.reset(n)

    def likelihood(self, post, etarget, rows, rng):
        # a fake intended item per slot, drawn once from the slot's prior at its first use
        new = np.array([r not in self.alt for r in rows.tolist()])
        if new.any():
            c = np.cumsum(post[new], 1)
            draw = (rng.random(int(new.sum()))[:, None] > c).sum(1).clip(0, post.shape[1] - 1)
            for r, d in zip(rows[new].tolist(), draw.tolist()):
                self.alt[r] = d
        alt = np.array([self.alt[r] for r in rows.tolist()])
        return self.inner.likelihood(post, alt, rows, rng)


# ============================================================================ episode engine
def run_episodes(prior, target, ev, theta: float, max_uses: int, rng, rows=None, eps_floor=1e-300):
    """Vectorised noisy selection episodes. Returns committed item, uses, final posterior."""
    post = prior.astype(np.float64).copy()
    n = len(post)
    rows = np.arange(n) if rows is None else rows
    uses = np.zeros(n, np.int64)
    active = np.ones(n, bool)
    ev.reset(len(rows) if rows is not None else n)
    for _ in range(max_uses):
        active &= post.max(1) < theta
        if not active.any():
            break
        ia = np.flatnonzero(active)
        L = ev.likelihood(post[ia], target[ia], rows[ia], rng)
        p = post[ia] * L
        p /= np.maximum(p.sum(1, keepdims=True), eps_floor)
        post[ia] = p
        uses[ia] += 1
    return post.argmax(1), uses, post


@dataclass
class SlotResult:
    uses: np.ndarray
    correct: np.ndarray
    first_ok: np.ndarray
    spelled: np.ndarray
    spell_uses: np.ndarray
    q_final: np.ndarray  # posterior of the target at its final correct commit (0 if never)
    info_used: np.ndarray  # sum over episodes of log2 post(target_ep) - log2 prior(target_ep)
    n_episodes: np.ndarray
    extra: dict = field(default_factory=dict)


def correct_slots(priors, targets, prev, make_ev, theta, max_uses, eps_undo, max_rounds, rng, spell_cb=None, spell_item=None):
    """Error-correcting entry of S slots. priors [S, M0] (rows sum to 1, no UNDO column).
    make_ev(rows) -> evidence object for those slots (rows index into the S slots).
    spell_cb(slot_ids) -> (uses_in_spell_channel, success) for slots that committed SPELL."""
    S, M0 = priors.shape
    UNDO = M0
    need = np.ones(S, bool)
    pend = np.zeros(S, np.int64)
    excl = np.zeros((S, M0), bool)
    uses = np.zeros(S)
    spell_uses = np.zeros(S)
    done = np.zeros(S, bool)
    spelled = np.zeros(S, bool)
    gave_up = np.zeros(S, bool)
    first_ok = np.zeros(S, bool)
    first_seen = np.zeros(S, bool)
    q_final = np.zeros(S)
    q_last = np.zeros(S)
    info = np.zeros(S)
    n_ep = np.zeros(S, np.int64)
    for _ in range(max_rounds):
        act = (need | (pend > 0)) & ~gave_up
        if not act.any():
            break
        ia = np.flatnonzero(act)
        undo_ep = pend[ia] > 0
        P = priors[ia].copy()
        P[excl[ia]] = 0.0
        s = P.sum(1, keepdims=True)
        P = np.where(s > 0, P / np.maximum(s, 1e-300), 1.0 / M0)
        P = np.concatenate([P * (1 - eps_undo), np.full((len(ia), 1), eps_undo)], 1)
        tgt = np.where(undo_ep, UNDO, targets[ia])
        ev = make_ev(ia)
        com, u, post = run_episodes(P, tgt, ev, theta, max_uses, rng, rows=ia)
        uses[ia] += u
        n_ep[ia] += 1
        r = np.arange(len(ia))
        info[ia] += np.log2(np.maximum(post[r, tgt], 1e-300)) - np.log2(np.maximum(P[r, tgt], 1e-300))
        new = ~first_seen[ia] & ~undo_ep
        first_ok[ia[new]] = com[new] == tgt[new]
        first_seen[ia[new]] = True
        ok = com == tgt
        enter = ~undo_ep
        q_last[ia[enter]] = post[r[enter], tgt[enter]]
        # correct entries
        sel = enter & ok
        need[ia[sel]] = False
        done[ia[sel]] = True
        q_final[ia[sel]] = post[r[sel], tgt[sel]]
        # SPELL committed (correctly or by mistake) -> spelling sub-task
        if spell_item is not None:
            sp = enter & (com == spell_item)
            if sp.any():
                need[ia[sp]] = False
                spelled[ia[sp]] = True
                q_final[ia[sp]] = post[r[sp], spell_item]
        # false UNDO deletes the previous slot
        fu = enter & (com == UNDO)
        if fu.any():
            pv = prev[ia[fu]]
            pv = pv[pv >= 0]
            need[pv] = True
            done[pv] = False
        # wrong item committed
        wr = enter & ~ok & (com != UNDO)
        if spell_item is not None:
            wr &= com != spell_item
        if wr.any():
            pend[ia[wr]] += 1
            excl[ia[wr], com[wr]] = True
        # undo episodes
        pend[ia[undo_ep & ok]] -= 1
        pend[ia[undo_ep & ~ok]] += 1
    gave_up |= need | (pend > 0)
    correct = done & ~gave_up
    if spell_cb is not None and spelled.any():
        ids = np.flatnonzero(spelled & ~gave_up)
        if len(ids):
            su, succ, qchars = spell_cb(ids)
            spell_uses[ids] = su
            correct[ids] = succ
            q_final[ids] = q_final[ids] * qchars
            q_last[ids] = q_final[ids]
    q_final = np.where(correct, q_final, q_last)
    return SlotResult(uses, correct, first_ok, spelled, spell_uses, q_final, info, n_ep)


# ============================================================================ prior tables
@dataclass
class Table:
    """Language-prior table for one (prior, corpus, context regime). Positions are word targets
    in message order. cand_p [P, N] are candidate probabilities (sorted), cand_w [P, N] candidate
    word ids into `vocab` (-1 = padding), tgt [P] target word id, l2p [P] log2 prior of the target
    under the full prior, chars_lm / chars_ng [sum(n_chars), 40] next-symbol priors along each
    target's spelling (LM-derived mixture / character n-gram), char_off [P+1]."""

    name: str
    vocab: np.ndarray
    cand_w: np.ndarray
    cand_p: np.ndarray
    tgt: np.ndarray
    l2p: np.ndarray
    msg: np.ndarray
    char_off: np.ndarray
    chars_lm: np.ndarray
    chars_ng: np.ndarray
    sym_tgt: np.ndarray  # [sum(n_chars)] target symbol index along each spelling
    flags: dict
    feats: np.ndarray | None = None  # [len(vocab), J] binary features of vocab words
    tail_patterns: np.ndarray | None = None
    tail_w: np.ndarray | None = None
    undo_feat: np.ndarray | None = None

    @property
    def P(self):
        return len(self.tgt)

    @staticmethod
    def load(path: str) -> "Table":
        z = np.load(path, allow_pickle=False)
        flags = {k[5:]: z[k] for k in z.files if k.startswith("flag_")}
        get = lambda k: z[k] if k in z.files else None  # noqa: E731
        return Table(str(z["name"]), z["vocab"], z["cand_w"], z["cand_p"].astype(np.float64), z["tgt"], z["l2p"].astype(np.float64),
                     z["msg"], z["char_off"], z["chars_lm"].astype(np.float64), z["chars_ng"].astype(np.float64), z["sym_tgt"], flags,
                     get("feats"), get("tail_patterns"), get("tail_w"), get("undo_feat"))

    def subset(self, n_msgs: int | None = None, seed: int = 0) -> "Table":
        if n_msgs is None:
            return self
        msgs = np.unique(self.msg)
        rng = np.random.default_rng(seed)
        keep_m = set(rng.choice(msgs, size=min(n_msgs, len(msgs)), replace=False).tolist())
        keep = np.array([m in keep_m for m in self.msg])
        idx = np.flatnonzero(keep)
        offs = self.char_off
        ch_idx = np.concatenate([np.arange(offs[i], offs[i + 1]) for i in idx])
        lens = offs[idx + 1] - offs[idx]
        new_off = np.concatenate([[0], np.cumsum(lens)])
        return Table(self.name, self.vocab, self.cand_w[idx], self.cand_p[idx], self.tgt[idx], self.l2p[idx], self.msg[idx], new_off,
                     self.chars_lm[ch_idx], self.chars_ng[ch_idx], self.sym_tgt[ch_idx], {k: v[idx] for k, v in self.flags.items()},
                     self.feats, self.tail_patterns, self.tail_w, self.undo_feat)


def word_priors(tab: Table, list_n: int):
    """[P, list_n + 1] = listed candidate probabilities + SPELL (tail), and target item index."""
    cp = tab.cand_p[:, :list_n].copy()
    cw = tab.cand_w[:, :list_n]
    cp[cw < 0] = 0.0
    tail = np.clip(1.0 - cp.sum(1), 1e-6, None)
    pri = np.concatenate([cp, tail[:, None]], 1)
    pri /= pri.sum(1, keepdims=True)
    hit = cw == tab.tgt[:, None]
    tgt = np.where(hit.any(1), hit.argmax(1), list_n)
    return pri, tgt, cw >= 0


def char_logprior(tab: Table, chars: str = "lm") -> np.ndarray:
    """log2 prior of each target's spelling (incl. end-of-word) under the letter prior."""
    C = tab.chars_lm if chars == "lm" else tab.chars_ng
    lp = np.log2(np.maximum(C[np.arange(len(tab.sym_tgt)), tab.sym_tgt], 1e-12))
    owner = np.repeat(np.arange(tab.P), np.diff(tab.char_off))
    return np.bincount(owner, weights=lp, minlength=tab.P)


def intended_prior(tab: Table, pri: np.ndarray, tgt: np.ndarray, chars: str = "lm", spelled=None, eps_undo: float = 0.0):
    """log2 prior of the target along its intended route (list item, or SPELL + spelling) and,
    if `spelled` is given, along the route actually taken (so that zero evidence gives zero bits).
    Every slot (word or letter) reserves eps_undo prior mass for UNDO, which is included."""
    spell_item = pri.shape[1] - 1
    le = math.log2(1.0 - eps_undo)
    n_chars = np.diff(tab.char_off)
    l2_list = np.log2(np.maximum(pri[np.arange(tab.P), tgt], 1e-300)) + le
    l2_spell = np.log2(np.maximum(pri[:, spell_item], 1e-300)) + char_logprior(tab, chars) + le * (1 + n_chars)
    intended = np.where(tgt == spell_item, l2_spell, l2_list)
    if spelled is None:
        return intended
    return intended, np.where(spelled, l2_spell, intended)


def word_l2q(tab: Table, res: "SlotResult", tgt: np.ndarray, spell_item: int, chars: str, eps_undo: float) -> np.ndarray:
    """log2 posterior of the target word at the end of its entry. For an out-of-list target whose
    spelling never started, the unobserved letters keep their prior (so the comparison with the
    spelling-route prior stays at the same level)."""
    l2q = np.log2(np.maximum(res.q_final, 1e-300))
    m = (tgt == spell_item) & ~res.spelled
    if m.any():
        n_chars = np.diff(tab.char_off)
        l2q[m] += char_logprior(tab, chars)[m] + math.log2(1.0 - eps_undo) * n_chars[m]
    return l2q


def prev_index(msg: np.ndarray) -> np.ndarray:
    prev = np.arange(len(msg)) - 1
    prev[0] = -1
    prev[1:][msg[1:] != msg[:-1]] = -1
    return prev


# ============================================================================ policies
@dataclass
class Config:
    theta: float = 0.95
    eps_undo: float = 0.02
    list_n: int = 100
    max_uses_word: int = 4000
    max_uses_char: int = 2000
    max_rounds: int = 8
    control: str = "real"  # real | null | shuffled
    chars: str = "lm"  # letter prior: lm (LM-derived mixture) or ng (character n-gram)
    seed: int = 0


def _class_evidence(ch: ClassChannel, control: str, rng):
    if control == "null":
        return SearchEvidence(Null(ch.K, ch.T))
    ev = SearchEvidence(ch)
    return Shuffled(ev, rng) if control == "shuffled" else ev


def spell_words(tab: Table, word_ids: np.ndarray, ch: ClassChannel, cfg: Config, rng, chars: str | None = None):
    """Letter-level noisy search over the next-symbol prior for the given positions.
    Returns per-word (uses, success, product of final char posteriors), and char-level details."""
    chars = chars or cfg.chars
    C = tab.chars_lm if chars == "lm" else tab.chars_ng
    offs = tab.char_off
    ci = np.concatenate([np.arange(offs[i], offs[i + 1]) for i in word_ids])
    owner = np.concatenate([np.full(offs[i + 1] - offs[i], k) for k, i in enumerate(word_ids)])
    pri = np.clip(C[ci], 1e-9, None)
    pri /= pri.sum(1, keepdims=True)
    tg = tab.sym_tgt[ci]
    prev = np.arange(len(ci)) - 1
    prev[0] = -1
    prev[1:][owner[1:] != owner[:-1]] = -1

    def mk(rows):
        return _class_evidence(ch, cfg.control, rng)

    res = correct_slots(pri, tg, prev, mk, cfg.theta, cfg.max_uses_char, cfg.eps_undo, cfg.max_rounds, rng)
    n = len(word_ids)
    uses = np.bincount(owner, weights=res.uses, minlength=n)
    succ = np.bincount(owner, weights=(~res.correct).astype(float), minlength=n) == 0
    lq = np.bincount(owner, weights=np.log2(np.maximum(res.q_final, 1e-300)), minlength=n)
    lp = np.bincount(owner, weights=np.log2(pri[np.arange(len(ci)), tg]) + math.log2(1.0 - cfg.eps_undo), minlength=n)
    info = np.bincount(owner, weights=res.info_used, minlength=n)
    return uses, succ, lq, lp, info, res


def _summarise(tab: Table, T: float, uses, correct, first_ok, l2q, l2prior, info_used, spelled, extra_time=None, l2route=None):
    """Session-level metrics; T seconds per channel use. l2prior: intended-route prior;
    l2route: prior of the route actually taken (reference for bits from the brain)."""
    t = uses * T + (0 if extra_time is None else extra_time)
    total_min = t.sum() / 60.0
    nw = len(correct)
    lens = np.diff(tab.char_off)  # spelled length + 1 (space)
    bits_brain = l2q - (l2prior if l2route is None else l2route)
    out = dict(
        n_words=nw,
        wpm=correct.sum() / total_min if total_min > 0 else 0.0,
        wpm_5char=(lens * correct).sum() / 5.0 / total_min if total_min > 0 else 0.0,
        sec_per_word=t.mean(),
        word_acc=correct.mean(),
        residual_cer=(lens * ~correct).sum() / lens.sum(),
        first_pass_wer=1.0 - first_ok.mean(),
        frac_spelled=spelled.mean(),
        prior_bits_per_word=float(-l2prior.mean()),
        lm_bits_per_word=float(-tab.l2p.mean()),
        brain_bits_per_word=float(np.mean(bits_brain)),
        brain_bits_per_min=float(np.where(correct, bits_brain, 0).sum() / total_min) if total_min > 0 else 0.0,
        neural_bits_used_per_min=float(info_used.sum() / total_min) if total_min > 0 else 0.0,
        text_bits_per_min=float((-tab.l2p * correct).sum() / total_min) if total_min > 0 else 0.0,
    )
    return out, dict(time_s=t, correct=correct, bits_brain=bits_brain, spelled=spelled, first_ok=first_ok)


def policy_search_words(tab: Table, ch: ClassChannel, cfg: Config, spell_ch: ClassChannel | None = None):
    """(a) Top-N word list + SPELL + UNDO with adaptive K-ary partitions; spelling fallback."""
    rng = np.random.default_rng(cfg.seed)
    pri, tgt, _ = word_priors(tab, cfg.list_n)
    spell_item = pri.shape[1] - 1
    prev = prev_index(tab.msg)
    sc = spell_ch or ch
    spell_store = {}

    def mk(rows):
        return _class_evidence(ch, cfg.control, rng)

    def spell_cb(ids):
        u, succ, lq, lp, info, _ = spell_words(tab, ids, sc, cfg, rng)
        spell_store.update(dict(ids=ids, lp=lp, info=info, uses=u))
        return u, succ, 2.0 ** lq

    res = correct_slots(pri, tgt, prev, mk, cfg.theta, cfg.max_uses_word, cfg.eps_undo, cfg.max_rounds, rng, spell_cb, spell_item)
    l2prior, l2route = intended_prior(tab, pri, tgt, cfg.chars, res.spelled, cfg.eps_undo)
    info = res.info_used.copy()
    extra = np.zeros(tab.P)
    if spell_store:
        ids = spell_store["ids"]
        info[ids] += spell_store["info"]
        extra[ids] = spell_store["uses"] * sc.T - spell_store["uses"] * ch.T
    l2q = word_l2q(tab, res, tgt, spell_item, cfg.chars, cfg.eps_undo)
    summ, per = _summarise(tab, ch.T, res.uses + res.spell_uses, res.correct, res.first_ok, l2q, l2prior, info, res.spelled, extra, l2route)
    return summ, per


def policy_letters(tab: Table, ch: ClassChannel, cfg: Config):
    """(b) Dasher-like: every word spelled with noisy posterior-matching search over the
    next-symbol prior (LM-derived or character n-gram)."""
    rng = np.random.default_rng(cfg.seed)
    ids = np.arange(tab.P)
    uses, succ, lq, lp, info, res = spell_words(tab, ids, ch, cfg, rng)
    first_ok = np.bincount(np.concatenate([np.full(tab.char_off[i + 1] - tab.char_off[i], i) for i in ids]),
                           weights=(~res.first_ok).astype(float), minlength=tab.P) == 0
    summ, per = _summarise(tab, ch.T, uses, succ, first_ok, lq, lp, info, np.ones(tab.P, bool))
    return summ, per


def policy_decode(tab: Table, V: int, acc: float, T: float, cfg: Config, rho: float = 0.0, max_attempts: int = 1):
    """(c) Direct imagined-word decoding fused with the prior (argmax of prior x likelihood).
    max_attempts=1 is pure single-shot argmax; >1 repeats until posterior >= theta."""
    rng = np.random.default_rng(cfg.seed)
    pri, tgt, listed = word_priors(tab, cfg.list_n)
    spell_item = pri.shape[1] - 1
    prev = prev_index(tab.msg)
    bits_use = symmetric_bits(V, acc)
    spell_ch = equivalent_symmetric(max(bits_use / T, 1e-6))
    listed_full = np.concatenate([listed, np.zeros((tab.P, 2), bool)], 1)
    a_eff = 1.0 / V if cfg.control == "null" else acc

    def mk(rows):
        ev = WordDecoderEvidence(V, a_eff, listed_full, rho)
        return Shuffled(ev, rng) if cfg.control == "shuffled" else ev

    spell_store = {}
    sub = Config(**{**cfg.__dict__})

    def spell_cb(ids):
        u, succ, lq, lp, info, _ = spell_words(tab, ids, spell_ch, sub, rng)
        spell_store.update(dict(ids=ids, lp=lp, info=info, uses=u))
        return u, succ, 2.0 ** lq

    theta = cfg.theta if max_attempts > 1 else 1.1  # single shot: always use exactly one attempt
    res = correct_slots(pri, tgt, prev, mk, theta, max_attempts, cfg.eps_undo, cfg.max_rounds, rng, spell_cb, spell_item)
    l2prior, l2route = intended_prior(tab, pri, tgt, cfg.chars, res.spelled, cfg.eps_undo)
    info = res.info_used.copy()
    extra = np.zeros(tab.P)
    if spell_store:
        ids = spell_store["ids"]
        info[ids] += spell_store["info"]
        extra[ids] = spell_store["uses"] * spell_ch.T
    l2q = word_l2q(tab, res, tgt, spell_item, cfg.chars, cfg.eps_undo)
    summ, per = _summarise(tab, T, res.uses, res.correct, res.first_ok, l2q, l2prior, info, res.spelled, extra, l2route)
    summ["bits_per_use"] = bits_use
    return summ, per


def policy_features(tab: Table, acc, T: float, cfg: Config, rho: float = 0.0, max_attempts: int = 6):
    """(d) Articulatory-feature fusion: each attempt observes all J features of the imagined
    word through independent binary symmetric channels; posterior over list + SPELL + UNDO."""
    rng = np.random.default_rng(cfg.seed)
    acc = np.asarray(acc, float)
    pri, tgt, listed = word_priors(tab, cfg.list_n)
    spell_item = pri.shape[1] - 1
    prev = prev_index(tab.msg)
    J = tab.feats.shape[1]
    acc = np.broadcast_to(acc, (J,)).copy()
    cw = tab.cand_w[:, : cfg.list_n]
    F = np.where((cw >= 0)[..., None], tab.feats[np.maximum(cw, 0)], 0).astype(np.int8)
    F_items = np.concatenate([F, np.zeros((tab.P, 1, J), np.int8), np.broadcast_to(tab.undo_feat.astype(np.int8), (tab.P, 1, J))], 1)
    F_tgt_word = tab.feats[tab.tgt].astype(np.int8)
    a_eff = np.full(J, 0.5) if cfg.control == "null" else acc
    bits_use = float(np.sum(1 - h2(acc)))
    spell_ch = equivalent_symmetric(max(bits_use / T, 1e-6))
    undo_f = tab.undo_feat.astype(np.int8)

    class _FE(FeatureEvidence):
        def likelihood(self, post, etarget, rows, rng_):
            # the imagined word: the target word, or 'undo' during UNDO episodes, or (shuffled) another item
            Ft = np.where((etarget == post.shape[1] - 1)[:, None], undo_f[None, :], F_tgt_word[rows])
            lst = etarget < post.shape[1] - 2
            if self.alt_items:
                Ft = np.where(lst[:, None], F_items[rows, np.minimum(etarget, post.shape[1] - 1)], Ft)
            self.F_target = np.zeros((tab.P, J), np.int8)
            self.F_target[rows] = Ft
            return super().likelihood(post, etarget, rows, rng_)

    def mk(rows):
        ev = _FE(a_eff, F_items, None, tab.tail_patterns, tab.tail_w, rho)
        ev.alt_items = cfg.control == "shuffled"
        return Shuffled(ev, rng) if cfg.control == "shuffled" else ev

    spell_store = {}
    sub = Config(**{**cfg.__dict__})

    def spell_cb(ids):
        u, succ, lq, lp, info, _ = spell_words(tab, ids, spell_ch, sub, rng)
        spell_store.update(dict(ids=ids, lp=lp, info=info, uses=u))
        return u, succ, 2.0 ** lq

    res = correct_slots(pri, tgt, prev, mk, cfg.theta, max_attempts, cfg.eps_undo, cfg.max_rounds, rng, spell_cb, spell_item)
    l2prior, l2route = intended_prior(tab, pri, tgt, cfg.chars, res.spelled, cfg.eps_undo)
    info = res.info_used.copy()
    extra = np.zeros(tab.P)
    if spell_store:
        ids = spell_store["ids"]
        info[ids] += spell_store["info"]
        extra[ids] = spell_store["uses"] * spell_ch.T
    l2q = word_l2q(tab, res, tgt, spell_item, cfg.chars, cfg.eps_undo)
    summ, per = _summarise(tab, T, res.uses, res.correct, res.first_ok, l2q, l2prior, info, res.spelled, extra, l2route)
    summ["bits_per_use"] = bits_use
    return summ, per


# ============================================================================ convenience APIs
def channel_row(ch: ClassChannel) -> dict:
    return dict(channel=ch.name, K=ch.K, T=ch.T, bits_per_use=ch.capacity, bits_per_s=ch.capacity / ch.T)


def run_class_channel(tab: Table, ch: ClassChannel, cfg: Config | None = None, controls=("real", "null", "shuffled"), policies=("words", "letters_lm", "letters_ng")):
    """All search-type policies for one class channel, with context-only controls."""
    cfg = cfg or Config()
    rows = []
    for control in controls:
        c = Config(**{**cfg.__dict__, "control": control})
        for pol in policies:
            if pol == "words":
                s, _ = policy_search_words(tab, ch, c)
            else:
                c2 = Config(**{**c.__dict__, "chars": pol.split("_")[1]})
                s, _ = policy_letters(tab, ch, c2)
            rows.append(dict(table=tab.name, policy=pol, control=control, **channel_row(ch), **s))
    return rows


def simulate_from_confusion(C, trial_s: float, table: Table, cfg: Config | None = None, **kw):
    """Plug in a measured K x K confusion matrix (rows = intended class) with trial length."""
    return run_class_channel(table, Confusion(C, trial_s), cfg, **kw)


def simulate_from_posteriors(P, y, trial_s: float, table: Table, cfg: Config | None = None, temperature: float = 1.0, **kw):
    """Plug in held-out per-trial posterior vectors P [n, K] and labels y [n]."""
    return run_class_channel(table, Posterior(P, y, trial_s, temperature=temperature), cfg, **kw)


def lm_only_autocommit(tab: Table, list_n: int = 100) -> dict:
    """What the prior alone achieves if the interface simply commits its top candidate."""
    pri, tgt, _ = word_priors(tab, list_n)
    top = pri[:, :-1].argmax(1)
    acc = float(np.mean(top == tgt))
    return dict(top1_acc=acc, wer=1 - acc)


def bound_wpm(bits_per_s, bits_per_word):
    """Upper bound WPM <= 60 C / H(word | context)."""
    return 60.0 * np.asarray(bits_per_s) / bits_per_word


# ============================================================================ synthetic table (tests)
def synthetic_table(P: int = 400, N: int = 50, V: int = 2000, words_per_msg: int = 8, zipf: float = 1.1, conc: float = 2.0, seed: int = 0, J: int = 8) -> Table:
    """Random table for unit tests: Zipfian candidate lists of varying sharpness."""
    rng = np.random.default_rng(seed)
    vocab = np.array([f"w{i}" for i in range(V)])
    cand_w = np.zeros((P, N), np.int64)
    cand_p = np.zeros((P, N))
    tgt = np.zeros(P, np.int64)
    l2p = np.zeros(P)
    for i in range(P):
        ids = rng.choice(V, size=N, replace=False)
        w = (np.arange(1, N + 1) ** -(zipf * rng.uniform(0.5, conc)))
        w = w / w.sum() * rng.uniform(0.6, 0.98)
        cand_w[i], cand_p[i] = ids, w
        if rng.random() < w.sum():
            k = rng.choice(N, p=w / w.sum())
            tgt[i], l2p[i] = ids[k], np.log2(w[k])
        else:
            tgt[i] = rng.choice(np.setdiff1d(np.arange(V), ids))
            l2p[i] = np.log2((1 - w.sum()) / (V - N))
    lens = rng.integers(2, 8, size=P) + 1
    off = np.concatenate([[0], np.cumsum(lens)])
    nc = off[-1]
    sym = rng.integers(0, N_SYM - 1, size=nc)
    for i in range(P):
        sym[off[i + 1] - 1] = N_SYM - 1
    ch = rng.dirichlet(np.full(N_SYM, 0.3), size=nc)
    ch[np.arange(nc), sym] += rng.uniform(0, 1, size=nc)
    ch /= ch.sum(1, keepdims=True)
    feats = rng.integers(0, 2, size=(V, J))
    pats = np.array([[(p >> j) & 1 for j in range(J)] for p in range(2**J)])
    tw = np.full(2**J, 1 / 2**J)
    return Table("synthetic", vocab, cand_w, cand_p, tgt, l2p, np.arange(P) // words_per_msg, off, ch, ch.copy(), sym,
                 {"is_name": np.zeros(P, bool), "is_number": np.zeros(P, bool), "oov20": np.zeros(P, bool)}, feats, pats, tw, rng.integers(0, 2, size=J))
