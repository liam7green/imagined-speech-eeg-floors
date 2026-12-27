"""Corpus loading, text normalisation, word segmentation, n-gram and character models.

Pure python + numpy so it runs both in Modal containers and locally. Used by app.py.

Word definition (shared by every prior so bits are comparable)
--------------------------------------------------------------
A *word* is a whitespace-delimited chunk of the natural (cased, punctuated) message with
leading/trailing non-alphanumeric characters stripped; internal punctuation (apostrophes,
hyphens, periods) is kept ("I'm", "well-known", "p.m"). Word identity is case-insensitive
(``norm_word``). Case and punctuation are treated as free formatting: their cost is reported
separately (message bits minus word bits). For spelling, words are folded to the alphabet
``ALPHABET`` (a-z, 0-9, ' - .) plus an end-of-word symbol.
"""

from __future__ import annotations

import collections
import math
import random
import re
import unicodedata

import numpy as np

# ----------------------------------------------------------------------------- text utils

ALPHABET = list("abcdefghijklmnopqrstuvwxyz0123456789'-.")
EOW = "_"  # end of word (= space)
SYMBOLS = ALPHABET + [EOW]  # 40 symbols used by the spelling / letter-level policies
SYM_INDEX = {c: i for i, c in enumerate(SYMBOLS)}
START = "^"

NUMBER_WORDS = {
    "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
    "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty",
    "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand",
    "million", "billion", "dozen",
}
TITLES = {"mr", "mrs", "ms", "dr", "st", "jr", "sr", "prof"}
NOT_NAMES = {"i", "i'm", "i'll", "i've", "i'd", "ok", "okay", "tv", "mr", "mrs", "ms", "dr"}


def norm_word(w: str) -> str:
    return w.replace("\u2019", "'").replace("\u2018", "'").lower()


def spell(w: str) -> str:
    """Fold a word to the spelling alphabet (lowercase ascii letters, digits, ' - .)."""
    w = unicodedata.normalize("NFKD", norm_word(w))
    return "".join(c for c in w if c in SYM_INDEX and c != EOW)


def detok_dd(s: str) -> str:
    """Undo DailyDialog's tokenisation ("I ’ ll go , ok ?" -> "I'll go, ok?")."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"\s*'\s*(s|m|re|ve|ll|d|t|S|M|RE|VE|LL|D|T)\b", r"'\1", s)
    s = re.sub(r"\b(\w+)n\s*'\s*t\b", r"\1n't", s)
    s = re.sub(r"\b([oO])\s*'\s*clock\b", r"\1'clock", s)
    s = re.sub(r"\s+([,.!?;:%)\]])", r"\1", s)
    s = re.sub(r"([(\[$])\s+", r"\1", s)
    s = re.sub(r'"\s+(.*?)\s+"', r'"\1"', s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def detok_wiki(s: str) -> str:
    s = s.replace(" @-@ ", "-").replace(" @,@ ", ",").replace(" @.@ ", ".")
    s = re.sub(r" (\'s|\'re|\'ve|\'ll|\'d|\'m|n\'t)\b", r"\1", s)
    s = re.sub(r"\s+([,.!?;:%)\]])", r"\1", s)
    s = re.sub(r"([(\[$])\s+", r"\1", s)
    s = re.sub(r'" (.*?) "', r'"\1"', s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def words_in(text: str) -> list[dict]:
    """Word chunks of `text` with character spans; see module docstring."""
    out = []
    for m in re.finditer(r"\S+", text):
        chunk, s0 = m.group(0), m.start()
        i, j = 0, len(chunk)
        while i < j and not chunk[i].isalnum():
            i += 1
        while j > i and not chunk[j - 1].isalnum():
            j -= 1
        if i >= j:
            continue
        surf = chunk[i:j]
        out.append(dict(surface=surf, norm=norm_word(surf), start=s0 + i, end=s0 + j, clean=(i == 0)))
    return out


def word_category(text: str, w: dict, idx: int) -> dict:
    """Flags for low-prior target analysis (names, numbers)."""
    surf, norm = w["surface"], w["norm"]
    is_number = bool(re.search(r"\d", surf)) or norm in NUMBER_WORDS
    before = text[: w["start"]].rstrip()
    prev = before.split()[-1].lower().strip(".") if before.split() else ""
    sent_initial = idx == 0 or before == "" or (before[-1] in ".!?\"\n:" and prev not in TITLES)
    is_name = (surf[:1].isupper() and not sent_initial and norm not in NOT_NAMES and not surf.isupper())
    return dict(is_number=is_number, is_name=is_name)


def word_tokens(text: str) -> list[str]:
    return [w["norm"] for w in words_in(text)]


LABEL_RE = re.compile(r"^(?:A|B|About A|Text|Earlier messages by A)\s*:\s*|^-\s+")


def context_words(prompt: str) -> list[str]:
    """Words of an evaluation prompt with speaker labels / headers removed (for cache models)."""
    out = []
    for line in prompt.split("\n"):
        out += word_tokens(LABEL_RE.sub("", line.strip()))
    return out


# ----------------------------------------------------------------------------- corpora


def load_corpora(cache_dir: str) -> dict:
    """Download (once, into cache_dir on the volume) and return raw corpora as python lists."""
    import io
    import json
    import os
    import zipfile

    import pandas as pd
    import requests

    os.makedirs(cache_dir, exist_ok=True)

    def get(url: str, name: str) -> bytes:
        p = os.path.join(cache_dir, name)
        if not os.path.exists(p):
            r = requests.get(url, timeout=600)
            r.raise_for_status()
            with open(p, "wb") as f:
                f.write(r.content)
        with open(p, "rb") as f:
            return f.read()

    hf = "https://huggingface.co/datasets"
    out: dict = {}
    # DailyDialog (Li et al. 2017), parquet mirror with the original dialog/act/emotion fields
    for split in ["train", "validation", "test"]:
        b = get(f"{hf}/OpenRL/daily_dialog/resolve/refs%2Fconvert%2Fparquet/default/{split}/0000.parquet", f"dd_{split}.parquet")
        df = pd.read_parquet(io.BytesIO(b))
        out[f"dd_{split}"] = [[detok_dd(t) for t in d if detok_dd(t)] for d in df["dialog"]]
    # PersonaChat truecased (Zhang et al. 2018; truecased by bavard)
    for split in ["valid", "train"]:
        b = get(f"{hf}/bavard/personachat_truecased/resolve/main/personachat_truecased_full_{split}.json", f"pc_{split}.json")
        data = json.loads(b)
        dialogs = []
        seen = set()
        for d in data:
            last = d["utterances"][-1]
            turns = list(last["history"]) + [last["candidates"][-1]]
            key = turns[0] + "|" + turns[1] if len(turns) > 1 else turns[0]
            if key in seen:
                continue
            seen.add(key)
            dialogs.append({"persona": list(d["personality"]), "turns": [re.sub(r"\s+", " ", t).strip() for t in turns]})
        out[f"pc_{split}"] = dialogs
        del data
    # AAC crowdsourced communications (Vertanen & Kristensson 2011), CC BY 4.0
    z = zipfile.ZipFile(io.BytesIO(get("http://www.aactext.org/imagine/aac_comm.zip", "aac_comm.zip")))
    for split in ["train", "dev", "test"]:
        lines = z.read(f"aac_comm/sent_{split}_aac.txt").decode("utf-8", "replace").splitlines()
        out[f"aac_{split}"] = [re.sub(r"\s+", " ", l).strip() for l in lines if l.strip()]
    # WikiText (Merity et al. 2016): 103 test for evaluation, 2 train for the prose n-gram
    for cfg, split, name in [("wikitext-103-raw-v1", "test", "wiki_test"), ("wikitext-2-raw-v1", "train", "wiki_train")]:
        b = get(f"{hf}/Salesforce/wikitext/resolve/refs%2Fconvert%2Fparquet/{cfg}/{split}/0000.parquet", f"{name}.parquet")
        df = pd.read_parquet(io.BytesIO(b))
        paras, cur_title = [], ""
        for line in df["text"]:
            t = line.strip()
            if not t:
                continue
            if t.startswith("="):
                cur_title = t.strip("= ").strip()
                continue
            paras.append({"title": cur_title, "text": detok_wiki(t)})
        out[name] = paras
    return out


SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"(])")


def build_eval_sets(c: dict, seed: int = 0, n_dd: int = 300, n_pc: int = 300, n_aac: int = 400, n_wiki: int = 150) -> list[dict]:
    """Evaluation items. Each item: corpus, regime, msg_id, prompt (context ending with the speaker
    label), message (target text). The target speaker is always labelled "A"."""
    rng = random.Random(seed)
    items: list[dict] = []

    def lab(i_turn: int, i_target: int) -> str:
        return "A" if (i_target - i_turn) % 2 == 0 else "B"

    # DailyDialog test: target turn index >= 2 so the speaker has an earlier turn
    dd = [d for d in c["dd_test"] if len(d) >= 3]
    rng.shuffle(dd)
    for k, d in enumerate(dd[:n_dd]):
        i = rng.randrange(2, len(d))
        tgt = d[i]
        mid = f"dd{k:04d}"
        full = "\n".join(f"{lab(j, i)}: {d[j]}" for j in range(i))
        own = "\n".join(f"- {d[j]}" for j in range(i) if lab(j, i) == "A")
        items += [
            dict(corpus="dd", regime="noctx", msg_id=mid, prompt="A:", message=tgt),
            dict(corpus="dd", regime="prev1", msg_id=mid, prompt=f"B: {d[i - 1]}\nA:", message=tgt),
            dict(corpus="dd", regime="full", msg_id=mid, prompt=f"{full}\nA:", message=tgt),
            dict(corpus="dd", regime="self", msg_id=mid, prompt=f"Earlier messages by A:\n{own}\n\nA:", message=tgt),
        ]
    # PersonaChat valid: persona owner speaks the odd turns (1, 3, ...); target an owner turn >= 3
    pc = [d for d in c["pc_valid"] if len(d["turns"]) >= 6]
    rng.shuffle(pc)
    for k, d in enumerate(pc[:n_pc]):
        owner_turns = [j for j in range(len(d["turns"])) if j % 2 == 1 and j >= 3]
        i = rng.choice(owner_turns)
        t = d["turns"]
        tgt = t[i]
        mid = f"pc{k:04d}"
        full = "\n".join(f"{lab(j, i)}: {t[j]}" for j in range(i))
        persona = "About A: " + " ".join(d["persona"])
        items += [
            dict(corpus="pc", regime="noctx", msg_id=mid, prompt="A:", message=tgt),
            dict(corpus="pc", regime="full", msg_id=mid, prompt=f"{full}\nA:", message=tgt),
            dict(corpus="pc", regime="persona", msg_id=mid, prompt=f"{persona}\n\n{full}\nA:", message=tgt),
            dict(corpus="pc", regime="persona_only", msg_id=mid, prompt=f"{persona}\n\nA:", message=tgt),
        ]
    # AAC crowdsourced test messages: blank page only
    aac = list(c["aac_test"])
    rng.shuffle(aac)
    for k, m in enumerate(aac[:n_aac]):
        items.append(dict(corpus="aac", regime="noctx", msg_id=f"aac{k:04d}", prompt="A:", message=m))
    # WikiText-103 test: a sentence alone vs. with up to ~120 preceding words of its paragraph
    paras = [p for p in c["wiki_test"] if len(p["text"].split()) > 60]
    rng.shuffle(paras)
    k = 0
    for p in paras:
        sents = [s for s in SENT_SPLIT.split(p["text"]) if s]
        if len(sents) < 3:
            continue
        j = rng.randrange(1, len(sents))
        s = sents[j]
        if not (6 <= len(s.split()) <= 45):
            continue
        prev = " ".join(sents[:j]).split()[-120:]
        mid = f"wk{k:04d}"
        items += [
            dict(corpus="wiki", regime="noctx", msg_id=mid, prompt="Text:", message=s),
            dict(corpus="wiki", regime="doc", msg_id=mid, prompt="Text: " + " ".join(prev), message=s),
        ]
        k += 1
        if k >= n_wiki:
            break
    return items


def training_messages(c: dict) -> dict[str, list[str]]:
    """Training text (disjoint from all evaluation items)."""
    conv = []
    for d in c["dd_train"]:
        conv += d
    for d in c["pc_train"]:
        conv += d["turns"]
    conv += c["aac_train"]
    dev = []
    for d in c["dd_validation"]:
        dev += d
    dev += c["aac_dev"]
    wiki = []
    for p in c["wiki_train"]:
        wiki += [s for s in SENT_SPLIT.split(p["text"]) if s]
    return {"conv": conv, "conv_dev": dev, "wiki": wiki}


# ----------------------------------------------------------------------------- word n-gram


class KNTrigram:
    """Interpolated Kneser-Ney trigram over a closed vocabulary with <unk> (Chen & Goodman 1998,
    one discount per order, D = n1 / (n1 + 2 n2)). Messages are sentences: <s> <s> w1..wn </s>."""

    def __init__(self, sents: list[list[str]], vocab: list[str]):
        self.vocab = list(vocab) + ["<unk>", "</s>", "<s>"]
        self.idx = {w: i for i, w in enumerate(self.vocab)}
        self.V = len(self.vocab)
        self.UNK, self.EOS, self.BOS = self.idx["<unk>"], self.idx["</s>"], self.idx["<s>"]
        c3: collections.Counter = collections.Counter()
        for s in sents:
            ids = [self.BOS, self.BOS] + [self.idx.get(w, self.UNK) for w in s] + [self.EOS]
            for a, b, x in zip(ids, ids[1:], ids[2:]):
                c3[(a, b, x)] += 1
        # continuation counts for the bigram level and unigram level
        n1p_bw: collections.Counter = collections.Counter()  # N1+(. b w)
        for (a, b, x) in c3:
            n1p_bw[(b, x)] += 1
        n1p_w = np.zeros(self.V)  # N1+(. w) computed from bigram types
        for (b, x) in n1p_bw:
            n1p_w[x] += 1

        def disc(counts):
            cc = collections.Counter(counts)
            n1, n2 = cc.get(1, 0), cc.get(2, 0)
            return n1 / (n1 + 2 * n2) if n1 + n2 > 0 else 0.5

        self.D3 = disc(c3.values())
        self.D2 = disc(n1p_bw.values())
        self.D1 = disc([int(v) for v in n1p_w if v > 0])
        tot = n1p_w.sum()
        nz = (n1p_w > 0).sum()
        self.p1 = np.maximum(n1p_w - self.D1, 0) / tot + self.D1 * nz / tot / self.V
        self.p1[self.BOS] = 0
        self.p1 /= self.p1.sum()
        # bigram level tables: b -> (ws, counts)
        big: dict = collections.defaultdict(list)
        for (b, x), n in n1p_bw.items():
            big[b].append((x, n))
        self.big = {b: (np.array([x for x, _ in v]), np.array([n for _, n in v], float)) for b, v in big.items()}
        tri: dict = collections.defaultdict(list)
        for (a, b, x), n in c3.items():
            tri[(a, b)].append((x, n))
        self.tri = {k: (np.array([x for x, _ in v]), np.array([n for _, n in v], float)) for k, v in tri.items()}

    def dist(self, h: tuple[str, str]) -> np.ndarray:
        """Full next-word distribution given the two previous words (strings, '<s>' for start)."""
        a = self.idx.get(h[0], self.UNK) if h[0] != "<s>" else self.BOS
        b = self.idx.get(h[1], self.UNK) if h[1] != "<s>" else self.BOS
        p = self.p1.copy()
        if b in self.big:
            ws, n = self.big[b]
            tot = n.sum()
            p = p * (self.D2 * len(ws) / tot)
            p[ws] += np.maximum(n - self.D2, 0) / tot
        if (a, b) in self.tri:
            ws, n = self.tri[(a, b)]
            tot = n.sum()
            p = p * (self.D3 * len(ws) / tot)
            p[ws] += np.maximum(n - self.D3, 0) / tot
        return p


# ----------------------------------------------------------------------------- character model


class CharWB:
    """Witten-Bell interpolated character n-gram over SYMBOLS (order = history length + 1).
    Running text: each message is START*order + words separated by EOW, ending with EOW."""

    def __init__(self, messages_words: list[list[str]], order: int = 5):
        self.order = order
        self.K = len(SYMBOLS)
        counts = [collections.defaultdict(lambda: np.zeros(self.K, np.float32)) for _ in range(order)]
        for ws in messages_words:
            s = START * (order - 1) + "".join(spell(w) + EOW for w in ws if spell(w))
            for i in range(order - 1, len(s)):
                c = SYM_INDEX[s[i]]
                for k in range(order):  # history length k
                    counts[k][s[i - k : i]][c] += 1
        self.counts = [dict(cnt) for cnt in counts]
        self._cache: dict = {}

    @classmethod
    def from_counts(cls, counts: list, order: int) -> "CharWB":
        obj = cls.__new__(cls)
        obj.order, obj.K, obj.counts, obj._cache = order, len(SYMBOLS), counts, {}
        return obj

    def dist(self, hist: str) -> np.ndarray:
        hist = (START * (self.order - 1) + hist)[-(self.order - 1) :] if self.order > 1 else ""
        if hist in self._cache:
            return self._cache[hist]
        p = np.full(self.K, 1.0 / self.K)
        for k in range(0, self.order):
            h = hist[len(hist) - k :] if k > 0 else ""
            cnt = self.counts[k].get(h)
            if cnt is None:
                continue
            tot = cnt.sum()
            types = (cnt > 0).sum()
            p = (cnt + types * p) / (tot + types)
        if len(self._cache) < 2_000_000:
            self._cache[hist] = p
        return p

    def word_logprob(self, w: str, hist: str = "") -> float:
        """log2 p(spelling of w followed by EOW | history)."""
        s = spell(w)
        lp = 0.0
        h = hist
        for ch in s + EOW:
            lp += math.log2(self.dist(h)[SYM_INDEX[ch]])
            h += ch
        return lp

    def path_dists(self, w: str, hist: str = "") -> np.ndarray:
        """Distributions over SYMBOLS at each character of spell(w)+EOW given history."""
        s = spell(w)
        out = np.zeros((len(s) + 1, self.K), np.float32)
        h = hist
        for i, ch in enumerate(s + EOW):
            out[i] = self.dist(h)
            h += ch
        return out


def lm_char_mixture(cands: dict[str, float], target: str, char: CharWB, hist: str) -> np.ndarray:
    """Next-symbol distributions along the spelling of `target` implied by a word distribution.

    p(c | prefix) is proportional to the mass of listed words that continue with c plus the
    unlisted (tail) mass spread by the character model:  sum_{w in list, w = prefix+c...} p(w)
    + R(prefix) * p_char(c | prefix), where R(prefix) = (1 - listed mass) * p_char(prefix).
    `cands` maps spelled candidate words to probabilities. Returns [len(target)+1, 40]."""
    s = spell(target)
    listed = sum(cands.values())
    tail = max(1.0 - listed, 1e-12)
    out = np.zeros((len(s) + 1, len(SYMBOLS)), np.float64)
    pref_char = 1.0  # p_char(prefix) under the character model (word-start history)
    items = list(cands.items())
    for i in range(len(s) + 1):
        pre = s[:i]
        pc = char.dist(hist + pre).astype(np.float64)
        v = tail * pref_char * pc
        for w, p in items:
            if w.startswith(pre):
                if len(w) == i:
                    v[SYM_INDEX[EOW]] += p
                else:
                    v[SYM_INDEX.get(w[i], SYM_INDEX["-"])] += p
        out[i] = v / v.sum()
        if i < len(s):
            pref_char *= pc[SYM_INDEX[s[i]]]
            items = [(w, p) for w, p in items if w.startswith(s[: i + 1])]
    return out.astype(np.float32)


# ----------------------------------------------------------------------------- phonology

ARPA_VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}
LABIAL = {"P", "B", "M", "F", "V", "W"}
CORONAL = {"T", "D", "N", "S", "Z", "SH", "ZH", "CH", "JH", "TH", "DH", "L", "R", "Y"}
STOPS = {"P", "B", "T", "D", "K", "G"}
VOICELESS = {"P", "T", "K", "F", "TH", "S", "SH", "CH", "HH"}
FRONT = {"IY", "IH", "EH", "AE", "EY"}
FEATURE_NAMES = ["onset_labial", "onset_coronal", "onset_voiced", "onset_stop", "multisyllabic", "stressed_front", "final_consonant", "has_nasal"]


def phon_features(phones: list[str]) -> list[int]:
    base = [re.sub(r"\d", "", p) for p in phones]
    on = base[0]
    vowels = [p for p in phones if re.sub(r"\d", "", p) in ARPA_VOWELS]
    stressed = next((re.sub(r"\d", "", p) for p in phones if p.endswith("1")), re.sub(r"\d", "", vowels[0]) if vowels else "AH")
    return [
        int(on in LABIAL),
        int(on in CORONAL),
        int(on not in VOICELESS),
        int(on in STOPS),
        int(len(vowels) >= 2),
        int(stressed in FRONT),
        int(base[-1] not in ARPA_VOWELS),
        int(any(p in {"M", "N", "NG"} for p in base)),
    ]


def grapheme_features(w: str) -> list[int]:
    """Crude fallback for words without a cmudict entry (flagged as such)."""
    s = spell(w) or "a"
    on = s[0]
    groups = re.findall(r"[aeiouy]+", s)
    return [
        int(on in "pbmfvw"),
        int(on in "tdnszlrjy" or s.startswith(("ch", "sh", "th"))),
        int(on not in "ptkfsch" and not on.isdigit()),
        int(on in "pbtdkg"),
        int(len(groups) >= 2),
        int(bool(groups) and groups[0][0] in "ie"),
        int(s[-1] not in "aeiouy"),
        int("m" in s or "n" in s),
    ]
