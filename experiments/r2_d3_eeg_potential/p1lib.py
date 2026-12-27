"""P1: positive control on perceived natural speech (OpenNeuro ds004408). Runs inside the Modal image.

Downloads are raw float32 BrainVision (.eeg, read with numpy.fromfile), .wav (scipy) and TextGrid (text).
Nothing is unpickled; arrays are saved with np.savez (allow_pickle=False on load).
"""

from __future__ import annotations

import io
import os
import re
import time

import numpy as np

BASE = "https://s3.amazonaws.com/openneuro.org/ds004408"
ROOT = "/vol/r2_d3/ds004408"
OUT = "/vol/results/r2_d3_eeg_potential/p1"
N_RUNS = 20
FS_EEG = 512.0
FS = 64.0  # backward model rate
FS_F = 32.0  # forward model rate
SPEECH8 = ["D7", "D10", "D23", "D19", "D26", "B29", "B22", "A1"]  # F7 FC5 T7 C3 CP5 FC6 C4 Cz (sdx mapping)
EAR_PROXY = "D24"
CH = [f"{b}{i}" for b in "ABCD" for i in range(1, 33)]

FEATS = ["plosive", "fricative", "affricate", "nasal", "approximant", "bilabial", "labiodental", "dental",
         "alveolar", "postalveolar", "velar", "glottal", "voiced", "front", "central", "back", "high", "low", "diphthong"]
PHON = {
    "P": "plosive bilabial", "B": "plosive bilabial voiced", "T": "plosive alveolar", "D": "plosive alveolar voiced",
    "K": "plosive velar", "G": "plosive velar voiced", "CH": "affricate postalveolar", "JH": "affricate postalveolar voiced",
    "F": "fricative labiodental", "V": "fricative labiodental voiced", "TH": "fricative dental", "DH": "fricative dental voiced",
    "S": "fricative alveolar", "Z": "fricative alveolar voiced", "SH": "fricative postalveolar", "ZH": "fricative postalveolar voiced",
    "HH": "fricative glottal", "M": "nasal bilabial voiced", "N": "nasal alveolar voiced", "NG": "nasal velar voiced",
    "L": "approximant alveolar voiced", "R": "approximant postalveolar voiced", "W": "approximant bilabial voiced",
    "Y": "approximant voiced", "IY": "front high", "IH": "front high", "EH": "front", "AE": "front low", "AA": "back low",
    "AH": "central", "AO": "back", "UH": "back high", "UW": "back high", "ER": "central", "AY": "diphthong low",
    "AW": "diphthong low", "EY": "diphthong front", "OW": "diphthong back", "OY": "diphthong back",
}
STOP = set("""a an the and or but if then so of to in on at by for with from as is are was were be been being am do does did
have has had having i you he she it we they me him her us them my your his its our their this that these those there here
not no nor what which who whom whose when where why how all any both each few more most other some such only own same than
too very s t can will just don should now up down out off over under again further once into through during before after
above below would could shall may might must o oh said""".split())


# ----------------------------------------------------------------------------- download / parse
def _get(url: str, retries: int = 4) -> bytes:
    import requests

    for k in range(retries):
        try:
            r = requests.get(url, timeout=300)
            r.raise_for_status()
            return r.content
        except Exception:  # noqa: BLE001
            if k == retries - 1:
                raise
            time.sleep(3 * (k + 1))
    raise RuntimeError("unreachable")


def parse_textgrid(txt: str) -> dict[str, list[tuple[float, float, str]]]:
    tiers = {}
    for m in re.finditer(r'name = "(\w+)"(.*?)(?=item \[\d+\]:|\Z)', txt, flags=re.S):
        ivs = re.findall(r'xmin = ([\d.]+)\s*xmax = ([\d.]+)\s*text = "(.*?)"', m.group(2), flags=re.S)
        tiers[m.group(1)] = [(float(a), float(b), t.strip()) for a, b, t in ivs]
    return tiers


def spectrogram8(wav: np.ndarray, sr: int, fs_out: float) -> np.ndarray:
    """8-band log-spaced (100-8000 Hz) band magnitude^0.6 at 100 Hz, resampled to fs_out. -> [T, 8]."""
    from scipy.signal import resample_poly, stft

    if wav.ndim > 1:
        wav = wav.mean(1)
    wav = wav.astype(np.float64)
    wav /= np.max(np.abs(wav)) + 1e-12
    hop = sr // 100
    f, _, Z = stft(wav, fs=sr, nperseg=4 * hop, noverlap=3 * hop, boundary=None, padded=False)
    P = np.abs(Z) ** 2
    edges = np.geomspace(100, 8000, 9)
    B = np.stack([np.sqrt(P[(f >= lo) & (f < hi)].sum(0)) for lo, hi in zip(edges[:-1], edges[1:])], 1) ** 0.6
    from fractions import Fraction

    fr = Fraction(fs_out / 100.0).limit_denominator(100)
    B = resample_poly(B, fr.numerator, fr.denominator, axis=0)
    return np.maximum(B, 0)


def prep_stimuli() -> dict:
    """Compute per-run stimulus features once; save /vol/r2_d3/ds004408/stim_runXX.npz."""
    import torch
    from scipy.io import wavfile
    from transformers import GPT2LMHeadModel, GPT2TokenizerFast

    os.makedirs(ROOT, exist_ok=True)
    tok = GPT2TokenizerFast.from_pretrained("openai-community/gpt2")
    lm = GPT2LMHeadModel.from_pretrained("openai-community/gpt2", use_safetensors=True).eval()
    wte = lm.transformer.wte.weight.detach().numpy().astype(np.float64)
    wte_c = wte - wte.mean(0)
    summ = {}
    for r in range(1, N_RUNS + 1):
        sr, wav = wavfile.read(io.BytesIO(_get(f"{BASE}/stimuli/audio{r:02d}.wav")))
        tg = parse_textgrid(_get(f"{BASE}/stimuli/audio{r:02d}.TextGrid").decode("utf-8", "replace"))
        dur = len(wav) / sr
        out = {}
        for fs in (FS, FS_F):
            S = spectrogram8(wav, sr, fs)
            T = int(np.floor(dur * fs))
            S = np.pad(S, ((0, max(0, T - len(S))), (0, 0)))[:T]
            env = S.sum(1)
            onset = np.maximum(np.diff(env, prepend=env[0]), 0)
            out[f"spec8_{int(fs)}"] = S.astype(np.float32)
            out[f"env_{int(fs)}"] = env.astype(np.float32)
            out[f"onset_{int(fs)}"] = onset.astype(np.float32)
        phones = [(a, b, re.sub(r"\d", "", t).upper()) for a, b, t in tg["phones"] if t.strip().lower() not in ("sil", "sp", "")]
        words = [(a, b, t.lower()) for a, b, t in tg["words"] if t.strip().lower() not in ("sil", "sp", "")]
        out["ph_on"] = np.array([a for a, _, _ in phones], np.float64)
        out["ph_off"] = np.array([b for _, b, _ in phones], np.float64)
        F = np.zeros((len(phones), len(FEATS)), np.float32)
        unk = set()
        for i, (_, _, p) in enumerate(phones):
            if p not in PHON:
                unk.add(p)
                continue
            for name in PHON[p].split():
                F[i, FEATS.index(name)] = 1
        out["ph_feat"] = F
        out["w_on"] = np.array([a for a, _, _ in words], np.float64)
        # GPT-2 surprisal (bits), whole run as one lower-case, unpunctuated text
        text = " ".join(w for _, _, w in words)
        enc = tok(text, return_offsets_mapping=True)
        ids = [tok.bos_token_id] + enc["input_ids"]
        with torch.no_grad():
            logits = lm(torch.tensor([ids[:1024]])).logits[0].double()
        lp = torch.log_softmax(logits, -1).numpy()
        tok_s = np.array([-lp[i, ids[i + 1]] / np.log(2) for i in range(len(ids[:1024]) - 1)])
        starts, pos = [], 0
        for _, _, w in words:
            starts.append(pos)
            pos += len(w) + 1
        starts = np.array(starts)
        widx = np.searchsorted(starts, np.array([o[0] for o in enc["offset_mapping"]]), side="right") - 1
        surp = np.zeros(len(words))
        vec = np.zeros((len(words), wte.shape[1]))
        cnt = np.zeros(len(words))
        for j, (wi, tid) in enumerate(zip(widx, enc["input_ids"])):
            if j < len(tok_s):
                surp[wi] += tok_s[j]
            vec[wi] += wte_c[tid]
            cnt[wi] += 1
        vec /= np.maximum(cnt, 1)[:, None]
        content = np.array([w not in STOP for _, _, w in words])
        semdis = np.zeros(len(words))
        hist: list[int] = []
        for i in range(len(words)):
            if content[i]:
                if hist:
                    ctx = vec[hist[-10:]].mean(0)
                    semdis[i] = 1 - np.corrcoef(vec[i], ctx)[0, 1]
                hist.append(i)
        badw = ~np.isfinite(semdis) | (cnt == 0)
        semdis[badw] = 0.0
        content = content & ~badw
        out["n_bad_words"] = np.array([int(badw.sum())])
        out["w_surp"] = surp
        out["w_semdis"] = semdis
        out["w_content"] = content
        out["dur"] = np.array([dur])
        np.savez(f"{ROOT}/stim_run{r:02d}.npz", **out)
        summ[r] = {"dur": dur, "sr": int(sr), "n_phones": len(phones), "n_words": len(words), "unk_phones": sorted(unk),
                   "surp_mean": float(surp.mean()), "n_bad_words": int(badw.sum()), "semdis_mean": float(semdis[content].mean()), "n_tokens": len(ids)}
        print(r, summ[r], flush=True)
    return summ


def load_stim(r: int) -> dict:
    with np.load(f"{ROOT}/stim_run{r:02d}.npz", allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------- EEG
def load_eeg_subject(subject: str) -> tuple[list[np.ndarray], list[np.ndarray], dict]:
    """-> (runs at 64 Hz [T, 128] avg-ref'd 1-8 Hz, runs D24-referenced (for SPEECH8), info)."""
    from scipy.signal import butter, sosfiltfilt

    sos_hp = butter(2, 0.5, "highpass", fs=FS_EEG, output="sos")
    sos_bp = butter(4, [1.0, 8.0], "bandpass", fs=FS_EEG, output="sos")
    raw_runs = []
    sds = []
    for r in range(1, N_RUNS + 1):
        b = _get(f"{BASE}/sub-{subject}/eeg/sub-{subject}_task-listening_run-{r:02d}_eeg.eeg")
        x = np.frombuffer(b, dtype="<f4").reshape(-1, 128).astype(np.float64)
        x -= x.mean(0)
        x = sosfiltfilt(sos_hp, x, axis=0)
        raw_runs.append(x)
        sds.append(np.median(np.abs(x - np.median(x, 0)), 0))
    sd = np.median(np.stack(sds), 0)
    med = np.median(sd)
    bad = (sd > 3 * med) | (sd < 0.1 * med)
    out_avg, out_ear = [], []
    for r, x in enumerate(raw_runs, start=1):
        dur = float(load_stim(r)["dur"][0])
        xa = x - x[:, ~bad].mean(1, keepdims=True)
        xe = x - x[:, [CH.index(EAR_PROXY)]]
        for xx, lst in ((xa, out_avg), (xe, out_ear)):
            y = sosfiltfilt(sos_bp, xx, axis=0)[:: int(FS_EEG / FS)]
            T = int(np.floor(dur * FS))
            if len(y) < T:
                y = np.pad(y, ((0, T - len(y)), (0, 0)))
            lst.append(y[:T].astype(np.float32))
    for lst in (out_avg, out_ear):
        Z = np.concatenate(lst)
        mu, s = Z.mean(0), Z.std(0) + 1e-9
        for i in range(len(lst)):
            lst[i] = (lst[i] - mu) / s
    return out_avg, out_ear, {"bad": [CH[i] for i in np.flatnonzero(bad)], "n_bad": int(bad.sum())}


# ----------------------------------------------------------------------------- ridge machinery
def lag(X: np.ndarray, lags: list[int]) -> np.ndarray:
    """X [T, F] -> [T, F*len(lags)]; lag k>0 means feature at t-k predicts t (zero padded)."""
    T, F = X.shape
    out = np.zeros((T, F * len(lags)), X.dtype)
    for j, k in enumerate(lags):
        sl = slice(j * F, (j + 1) * F)
        if k >= 0:
            out[k:, sl] = X[: T - k]
        else:
            out[:k, sl] = X[-k:]
    return out


def colcorr(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    A = A - A.mean(0)
    B = B - B.mean(0)
    return (A * B).sum(0) / (np.sqrt((A**2).sum(0) * (B**2).sum(0)) + 1e-12)


class RidgeCV:
    """Leave-one-run-out ridge with lambda chosen by inner contiguous 4-fold over training runs.
    designs: list of [T_r, P] (already lagged); targets: list of [T_r, C]."""

    def __init__(self, designs, targets, lam_rel=(1e-3, 1e-2, 1e-1, 1, 10, 100, 1000)):
        self.D, self.Y = designs, targets
        self.XtX = [d.T.astype(np.float64) @ d for d in designs]
        self.XtY = [d.T.astype(np.float64) @ y for d, y in zip(designs, targets)]
        self.lam_rel = lam_rel

    def _solve_all(self, idx):
        A = sum(self.XtX[i] for i in idx)
        B = sum(self.XtY[i] for i in idx)
        s, V = np.linalg.eigh(A)
        s = np.maximum(s, 0)
        VtB = V.T @ B
        base = s.mean()
        return [(lr, V @ (VtB / (s + lr * base)[:, None])) for lr in self.lam_rel]

    def predict_loro(self):
        """-> list of predicted targets per run (outer LORO) and chosen lambdas.
        Lambda is chosen by inner validation MSE computed from Gram matrices (no inner predictions)."""
        n = len(self.D)
        preds, lams = [], []
        for te in range(n):
            tr = [i for i in range(n) if i != te]
            folds = np.array_split(np.array(tr), 4)
            score = np.zeros(len(self.lam_rel))
            for f in folds:
                fs = set(f.tolist())
                inner = [i for i in tr if i not in fs]
                A = sum(self.XtX[i] for i in f)
                B = sum(self.XtY[i] for i in f)
                for k, (_, W) in enumerate(self._solve_all(inner)):
                    score[k] += float(np.einsum("pc,pc->", W, A @ W) - 2 * np.einsum("pc,pc->", W, B))
            kbest = int(np.argmin(score))
            W = self._solve_all(tr)[kbest][1]
            preds.append(self.D[te] @ W)
            lams.append(self.lam_rel[kbest])
        return preds, lams


# ----------------------------------------------------------------------------- analyses
def match_mismatch(rec: list[np.ndarray], env: list[np.ndarray], seg: int, n_imp: int = 10, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    segs = [(r, s) for r in range(len(env)) for s in range(0, len(env[r]) - seg + 1, seg)]
    hits = []
    for r, s in segs:
        a = rec[r][s : s + seg].ravel()
        true = env[r][s : s + seg]
        rt = np.corrcoef(a, true)[0, 1]
        others = [x for x in segs if x[0] != r]
        for j in rng.choice(len(others), n_imp, replace=False):
            r2, s2 = others[j]
            hits.append(rt > np.corrcoef(a, env[r2][s2 : s2 + seg])[0, 1])
    return float(np.mean(hits))


def h2(p):
    p = min(max(p, 1e-12), 1 - 1e-12)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def backward(eeg: list[np.ndarray], env: list[np.ndarray], picks: list[int]) -> dict:
    lags = list(range(0, int(0.25 * FS) + 1))
    # backward model: EEG at t..t+250 ms reconstructs env at t -> use negative lags on EEG
    D = [lag(e[:, picks], [-k for k in lags]) for e in eeg]
    Y = [v[:, None] for v in env]
    m = RidgeCV(D, Y)
    preds, lams = m.predict_loro()
    r = [float(colcorr(p, y)[0]) for p, y in zip(preds, Y)]
    seg = int(5 * FS)
    acc = match_mismatch([p[:, 0] for p in preds], env, seg)
    return {"r_mean": float(np.mean(r)), "r_runs": r, "mm_acc": acc, "mm_bits_per_decision": 1 - h2(acc),
            "mm_bits_per_s": (1 - h2(acc)) / 5.0, "lam_median": float(np.median(lams))}


def _impulses(times: np.ndarray, vals: np.ndarray, T: int, fs: float) -> np.ndarray:
    x = np.zeros(T, np.float32)
    idx = np.round(times * fs).astype(int)
    ok = (idx >= 0) & (idx < T)
    np.add.at(x, idx[ok], vals[ok])
    return x


def _steps(on, off, F, T, fs):
    X = np.zeros((T, F.shape[1]), np.float32)
    a = np.round(on * fs).astype(int)
    b = np.round(off * fs).astype(int)
    for i in range(len(a)):
        X[max(a[i], 0) : min(b[i], T)] += F[i]
    return X


def forward_r(designs_feat: list[np.ndarray], eeg: list[np.ndarray]) -> float:
    lags = list(range(int(-0.1 * FS_F), int(0.6 * FS_F) + 1))
    Z = np.concatenate(designs_feat)
    mu, sd = Z.mean(0), Z.std(0) + 1e-9
    D = [lag((d - mu) / sd, lags) for d in designs_feat]
    m = RidgeCV(D, eeg, lam_rel=(1e-2, 1e-1, 1, 10, 100, 1000))
    preds, _ = m.predict_loro()
    return float(np.mean([np.nanmean(colcorr(p, y)) for p, y in zip(preds, eeg)]))


def forward_tests(eeg64: list[np.ndarray], stims: list[dict], n_null: int = 20, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    step = int(FS / FS_F)
    eeg = [e[::step] for e in eeg64]  # already low-passed at 8 Hz
    T = [min(len(e), len(s["spec8_32"])) for e, s in zip(eeg, stims)]
    eeg = [e[:t] for e, t in zip(eeg, T)]
    ac = [np.concatenate([s["spec8_32"][: T[i]], s["onset_32"][: T[i], None]], 1) for i, s in enumerate(stims)]

    def phon(i, perm=False):
        s = stims[i]
        F = s["ph_feat"]
        if perm:
            F = F[rng.permutation(len(F))]
        return _steps(s["ph_on"], s["ph_off"], F, T[i], FS_F)

    def lex(i, perm=False, which=("surp", "semdis")):
        s = stims[i]
        cols = [_impulses(s["w_on"], np.ones(len(s["w_on"])), T[i], FS_F)]
        vals = {"surp": s["w_surp"].copy(), "semdis": s["w_semdis"].copy()}
        nz = {"surp": np.ones(len(s["w_on"]), bool), "semdis": s["w_content"].astype(bool)}
        for k in which:
            v = vals[k]
            m = nz[k]
            v[m] = (v[m] - v[m].mean()) / (v[m].std() + 1e-9)
            v[~m] = 0
            if perm:
                idx = np.flatnonzero(m)
                v[idx] = v[rng.permutation(idx)]
            cols.append(_impulses(s["w_on"], v, T[i], FS_F))
        return np.stack(cols, 1)

    n = len(stims)
    out = {}
    r_ac = forward_r(ac, eeg)
    r_acp = forward_r([np.concatenate([ac[i], phon(i)], 1) for i in range(n)], eeg)
    null_p = [forward_r([np.concatenate([ac[i], phon(i, True)], 1) for i in range(n)], eeg) - r_ac for _ in range(n_null)]
    out.update(r_ac=r_ac, r_ac_phon=r_acp, d_phon=r_acp - r_ac, d_phon_null=null_p)
    base = [np.concatenate([ac[i], lex(i, which=())], 1) for i in range(n)]
    r_base = forward_r(base, eeg)
    out["r_ac_wordon"] = r_base
    for name, which in (("lex", ("surp", "semdis")), ("surp", ("surp",)), ("semdis", ("semdis",))):
        r_full = forward_r([np.concatenate([ac[i], lex(i, which=which)], 1) for i in range(n)], eeg)
        nn = n_null if name == "lex" else max(5, n_null // 4)
        nulls = [forward_r([np.concatenate([ac[i], lex(i, True, which)], 1) for i in range(n)], eeg) - r_base for _ in range(nn)]
        out[f"r_{name}"] = r_full
        out[f"d_{name}"] = r_full - r_base
        out[f"d_{name}_null"] = nulls
    return out


def run_subject(subject: str, n_null: int = 20) -> dict:
    import json

    t0 = time.time()
    stims = [load_stim(r) for r in range(1, N_RUNS + 1)]
    eeg_avg, eeg_ear, info = load_eeg_subject(subject)
    t_load = time.time() - t0
    good = [i for i, c in enumerate(CH) if c not in set(info["bad"])]
    sp8 = [CH.index(c) for c in SPEECH8]
    env = [s["env_64"][: len(e)] for s, e in zip(stims, eeg_avg)]
    res = {"subject": subject, **info, "load_s": t_load}
    res["bw_all"] = backward(eeg_avg, env, good)
    res["bw_sp8_avg"] = backward(eeg_avg, env, sp8)
    res["bw_sp8_ear"] = backward(eeg_ear, env, sp8)
    print(subject, "backward done", round(time.time() - t0), "s", {k: res[k]["mm_acc"] for k in ("bw_all", "bw_sp8_avg", "bw_sp8_ear")}, flush=True)
    res["fw"] = forward_tests([e[:, good] for e in eeg_avg], stims, n_null=n_null)
    res["seconds"] = time.time() - t0
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/sub-{subject}.json", "w") as f:
        json.dump(res, f)
    return res
