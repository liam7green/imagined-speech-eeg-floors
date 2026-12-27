"""Phase 0 Step 2: physics-grounded detection-floor map. Runs inside the Modal image.

Pre-registration: see the manuscript, Methods. Physics (patches, forward gains, model noise) is D5's code
(`d5lib`, copied read-only into the image). Planted-signal reference code is D3's `p234lib` (C3 only).
Nothing is unpickled: .npy/.npz are read with allow_pickle=False.
"""
from __future__ import annotations

import json
import os
import re
import time
import traceback

import warnings

import numpy as np

warnings.filterwarnings("ignore", category=FutureWarning)
import scipy.signal as ss

OUT = "/vol/results/p0_step2"
D5 = "/vol/results/r2_d5"
FS = 512.0          # sEEG / D5 simulation rate
SF = 125.0          # common waveform rate
WIN = 2.0           # analysis window (s)
PRE = 0.5           # source window starts PRE s before speech onset
PAD = 0.7           # padding each side for jitter shifts (>= 2 * 300 ms)
NW = int(WIN * SF)                  # 250 samples
NP = int(round(PAD * SF))           # 88
NE = NW + 2 * NP                    # 426 samples per padded source epoch
SUB = 5                             # 125 Hz -> 25 Hz LF features
TF = NW // SUB                      # 50 LF time points
SPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
SEEG_SUBS = [f"sub-{i:02d}" for i in range(1, 11)]
AMPS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
JITS = [0.0, 0.025, 0.05, 0.1, 0.2, 0.3]
NS = [25, 50, 100, 200, 400, 800, 1600]
NOISE_WIN = {"ds003626": (0.75, 2.75), "ugr_mindvoice": (1.7, 3.7)}
HG_BAND = {"ds003626": (70.0, 100.0), "ugr_mindvoice": (70.0, 170.0)}
NOISE_SUBJ = {"ds003626": [f"sub-{i:02d}" for i in range(1, 11)], "ugr_mindvoice": [f"sub-{i:02d}" for i in range(1, 16)]}
# montage key -> (noise dataset or model, forward name)
MONTAGES = {"ds8": ("ds003626", "eeg8"), "ds64": ("ds003626", "eeg128"), "ds128": ("ds003626", "eeg128"),
            "ugr8": ("ugr_mindvoice", "ugr"), "ugr64": ("ugr_mindvoice", "ugr"),
            "opm128": ("model", "opm128"), "mdl128": ("model", "eeg128")}


def _imp(name):
    import importlib
    import sys
    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    return importlib.import_module(name)


def d5():
    return _imp("d5lib")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ============================================================================ words -> classes
DIGITS = {"1": "een", "2": "twee", "3": "drie", "4": "vier", "5": "vijf", "6": "zes", "7": "zeven", "8": "acht",
          "9": "negen", "10": "tien", "11": "elf", "12": "twaalf"}


def spoken(w: str) -> str:
    w = w.strip().lower()
    w = DIGITS.get(w, w)
    return re.sub(r"[^a-zäëïöüéèáóú]", "", w) or "s"


def syllables(w: str) -> int:
    s = spoken(w).replace("ij", "y")
    s = s.translate(str.maketrans("äëïöüéèáóú", "aeioueeaou"))
    return max(1, len(re.findall(r"[aeiouy]+", s)))


def onset_place(w: str) -> int:
    """0 labial, 1 coronal, 2 dorsal/glottal, 3 vowel-initial (pre-registered sets)."""
    s = spoken(w)
    if s.startswith(("ij", "ei")) or s[0] in "aeiouyäëïöüéèáóú":
        return 3
    c = s[0]
    if c in "bpmfvw":
        return 0
    if c in "dtnszlrj":
        return 1
    return 2  # k g c h q x and others


def classes_for(words, grouping: str, K: int) -> np.ndarray:
    words = list(words)
    if grouping == "length":
        key = sorted(range(len(words)), key=lambda i: (syllables(words[i]), len(spoken(words[i])), spoken(words[i]), i))
        rank = np.empty(len(words), int)
        rank[key] = np.arange(len(words))
        return (rank * K // len(words)).astype(int)
    if grouping == "place":
        return np.array([onset_place(w) for w in words], int)
    raise ValueError(grouping)


def split_pools(y: np.ndarray) -> np.ndarray:
    """Alternate chronological assignment within each class: True = train pool."""
    tr = np.zeros(len(y), bool)
    for k in np.unique(y):
        idx = np.flatnonzero(y == k)
        tr[idx[0::2]] = True
    return tr


# ============================================================================ speech onsets
def speech_onsets(mel: np.ndarray, cues: np.ndarray, fr: float = 100.0):
    e = mel.mean(1)
    base = np.percentile(e, 10)
    ons, peaks, valid = [], [], []
    for c in cues:
        a, b = int(round((c + 0.2) * fr)), int(round((c + 2.0) * fr))
        seg = e[a:b]
        pk = seg.max() if len(seg) else base
        peaks.append(pk - base)
        thr = base + 0.3 * (pk - base)
        j = int(np.argmax(seg >= thr)) if len(seg) else 0
        ons.append((a + j) / fr)
    peaks = np.array(peaks)
    valid = peaks >= 0.3 * np.median(peaks)
    ons = np.array(ons)
    rt = ons - cues
    med = float(np.median(rt[valid]))
    ons[~valid] = cues[~valid] + med
    return ons, valid, rt


# ============================================================================ forward for UGR channel set
def build_forward_ugr():
    import mne
    from sdx import schema
    L = d5()
    meta = schema.load_meta("ugr_mindvoice")
    names = [c for c, t in zip(meta["ch_names"], meta["ch_types"]) if t == "eeg"]
    mont = mne.channels.make_standard_montage("standard_1005")
    miss = [c for c in names if c not in mont.ch_names]
    if miss:
        raise ValueError(f"UGR channels without standard_1005 position: {miss}")
    info = mne.create_info(names, L.FS, "eeg")
    info.set_montage(mont, on_missing="raise")
    fs = L.fsaverage_dir()
    src = mne.read_source_spaces(f"{fs}/bem/fsaverage-ico-5-src.fif", verbose=False)
    bem = f"{fs}/bem/fsaverage-5120-5120-5120-bem-sol.fif"
    fwd = mne.make_forward_solution(info, trans="fsaverage", src=src, bem=bem, eeg=True, meg=False, mindist=0.0, n_jobs=2, verbose=False)
    fwd = mne.convert_forward_solution(fwd, surf_ori=True, force_fixed=True, use_cps=False, verbose=False)
    nv = [len(s["vertno"]) for s in src]
    G = np.zeros((fwd["sol"]["data"].shape[0], sum(nv)), np.float32)
    col = 0
    for h, s in enumerate(fwd["src"]):
        full_idx = np.searchsorted(src[h]["vertno"], s["vertno"]) + (0 if h == 0 else nv[0])
        G[:, full_idx] = fwd["sol"]["data"][:, col: col + len(s["vertno"])]
        col += len(s["vertno"])
    os.makedirs(f"{OUT}/fwd", exist_ok=True)
    np.save(f"{OUT}/fwd/G_ugr.npy", G)
    json.dump(dict(name="ugr", kind="eeg", ch_names=fwd["info"]["ch_names"]), open(f"{OUT}/fwd/G_ugr.json", "w"))
    return {"n_ch": int(G.shape[0]), "n_src": int(G.shape[1]), "absmax": float(np.abs(G).max())}


def load_G(name):
    if name == "ugr":
        return np.load(f"{OUT}/fwd/G_ugr.npy", allow_pickle=False), json.load(open(f"{OUT}/fwd/G_ugr.json"))
    return d5().load_forward(name)


# ============================================================================ source preparation (per sEEG participant)
def _epochs(x, centers_s, sf, pre, n):
    """x: ch x T (continuous at sf) -> [n_ep, ch, n] starting at center - pre (zero-padded at edges)."""
    out = np.zeros((len(centers_s), x.shape[0], n), np.float32)
    for i, c in enumerate(centers_s):
        a = int(round((c - pre) * sf))
        lo, hi = max(a, 0), min(a + n, x.shape[1])
        if hi > lo:
            out[i, :, lo - a: hi - a] = x[:, lo:hi]
    return out


def srcprep(sub: str) -> dict:
    L = d5()
    t0 = time.time()
    z = np.load(f"{D5}/prep/{sub}.npz", allow_pickle=False)
    v = z["v_ctx"].astype(np.float64)
    words = [str(w) for w in z["words"]]
    cues = z["onsets"].astype(float)
    ons, valid, rt = speech_onsets(z["mel"], cues)
    # contact-space waveforms
    lf = ss.sosfiltfilt(ss.butter(4, [0.5, 12.0], "bandpass", fs=FS, output="sos"), v, axis=1)
    b40 = ss.sosfiltfilt(ss.butter(4, [1.0, 40.0], "bandpass", fs=FS, output="sos"), v, axis=1)
    lf125 = ss.resample_poly(lf, 125, 512, axis=1)
    b125 = ss.resample_poly(b40, 125, 512, axis=1)
    E_lf = _epochs(lf125, ons, SF, PRE + PAD, NE)
    E_b40 = _epochs(b125, ons, SF, PRE + PAD, NE)
    lo, hi = L.split_bands(v.astype(np.float32))
    env = np.abs(ss.hilbert(hi, axis=1)).astype(np.float32)
    n512 = int(round(NE / SF * FS))
    E_hi = _epochs(hi, ons, FS, PRE + PAD, n512)
    E_env = _epochs(env, ons, FS, PRE + PAD, n512)
    # patches and gains (D5 central: A = 5 cm^2, incoherent HG above 40 Hz)
    src = L.load_src()
    for s in src:
        s["_graph"] = L.src_graph(s)
    vtx = list(zip(z["hemi"].tolist(), z["sidx"].tolist()))
    cells = L.patches_for_contacts(src, vtx, 5e-4)
    f_A = L.disk_factor(L.H_CONTACT, np.sqrt(5e-4 / np.pi))
    f_c = L.disk_factor(L.H_CONTACT, L.R_COH_HG)
    groups = [L.subpatches(src, h, idx, L.A_SUB_HG, vtx[i][1]) for i, (h, idx, _) in enumerate(cells)]
    gains = {}
    for fname in ("eeg8", "eeg128", "ugr", "opm128"):
        G, gm = load_G(fname)
        unit_g = 1.0 if gm.get("kind", "eeg") == "eeg" else 1e9
        Glo = L.contact_gains(G, src, cells, vtx, f_A, unit_g).astype(np.float32)
        g0, Wl, off = [], [], [0]
        for i, (h, idx, _) in enumerate(cells):
            gs = np.array([L.contact_gains(G, src, [(h, g, src[h]["src_area"][g])], None, f_c, unit_g)[:, 0] for g in groups[i]]).T
            g0.append(gs[:, 0])
            if gs.shape[1] > 1:
                U, sv, _ = np.linalg.svd(gs[:, 1:], full_matrices=False)
                r = int(min(8, (sv > sv[0] * 1e-3).sum()))
                Wl.append((U[:, :r] * sv[:r]).astype(np.float32))
                off.append(off[-1] + r)
            else:
                off.append(off[-1])
        gains[fname] = dict(Glo=Glo, G0=np.array(g0).T.astype(np.float32),
                            W=(np.concatenate(Wl, 1) if Wl else np.zeros((G.shape[0], 0), np.float32)), off=np.array(off))
        del G
    os.makedirs(f"{OUT}/src", exist_ok=True)
    np.savez(f"{OUT}/src/{sub}.npz", E_lf=E_lf, E_b40=E_b40, E_hi=E_hi.astype(np.float16), E_env=E_env.astype(np.float16),
             words=np.array(words), cues=cues, ons=ons, valid=valid, rt=rt,
             **{f"{f}__{k}": v_ for f, d in gains.items() for k, v_ in d.items()})
    summ = dict(sub=sub, n_ctx=int(v.shape[0]), n_words=len(words), rt_median=float(np.median(rt[valid])),
                rt_sd=float(np.std(rt[valid])), rt_iqr=np.percentile(rt[valid], [25, 75]).round(3).tolist(),
                n_valid=int(valid.sum()), syll=[syllables(w) for w in words],
                place_counts=np.bincount(classes_for(words, "place", 4), minlength=4).tolist(),
                s=round(time.time() - t0, 1))
    json.dump(summ, open(f"{OUT}/src/{sub}.json", "w"))
    return summ


# ============================================================================ noise preparation
def ugr_ear_pair(names):
    """UGR has no earlobe/mastoid channel: use the channels nearest A1 and A2 (standard_1005) as linked-ear proxy."""
    import mne
    P = mne.channels.make_standard_montage("standard_1005").get_positions()["ch_pos"]
    out = []
    for ear in ("A1", "A2"):
        d = {c: float(np.linalg.norm(P[c] - P[ear])) for c in names if c in P and c not in SPEECH8}
        out.append(min(d, key=d.get))
    return out


def _ugr_common_channels(meta, sds: dict):
    names = [c for c, t in zip(meta["ch_names"], meta["ch_types"]) if t == "eeg"]
    bad = {s: set(np.array(names)[sd > 5 * np.median(sd)]) for s, sd in sds.items()}
    nbad = {c: sum(c in b for b in bad.values()) for c in names}
    common = [c for c in names if nbad[c] <= 2]
    for c in SPEECH8 + ugr_ear_pair(names):
        if c not in common:
            common.append(c)  # forced in; interpolated where bad
    common = [c for c in names if c in common]
    return names, common, bad


def _interp_bad(X, names, bad_set, pos):
    """Replace bad channels by the mean of the 3 nearest good channels (label-free)."""
    if not bad_set:
        return X
    good = [i for i, c in enumerate(names) if c not in bad_set]
    for c in bad_set:
        i = names.index(c)
        d = np.linalg.norm(pos[good] - pos[i], axis=1)
        nn = [good[j] for j in np.argsort(d)[:3]]
        X[:, i] = X[:, nn].mean(1)
    return X


def noiseprep(dataset: str, subject: str, extra: dict | None = None) -> dict:
    """Per noise subject: LF features per montage, 1-40 Hz waveforms for 8-ch montages, HG-band crops.
    Train/test pools = first 70% / last 30% chronological trials."""
    from sdx import data, montage, schema
    t0 = time.time()
    meta = schema.load_meta(dataset)
    win = NOISE_WIN[dataset]
    if dataset == "ds003626":
        t = data.select(dataset, subjects=[subject], conditions=["imagined", "visual_imagery"], include_bad=False)
        eeg = [i for i, ty in enumerate(meta["ch_types"]) if ty == "eeg"]
        names = [meta["ch_names"][i] for i in eeg]
        idx8, d8 = montage.pick_std(meta, SPEECH8)
        import mne
        b64 = mne.channels.make_standard_montage("biosemi64").ch_names
        idx64, d64 = montage.pick_std(meta, b64)
        mont = {"ds8": [names.index(meta["ch_names"][i]) for i in idx8], "ds64": [names.index(meta["ch_names"][i]) for i in idx64],
                "ds128": list(range(len(names)))}
        refmode = {"ds8": "none", "ds64": "avg", "ds128": "avg"}
        Xraw, info = data.load_epochs(dataset, t, picks=eeg, meta=meta)
        sf0 = float(info["sfreq"])
        tm = np.asarray(info["times"])
        pos = None
    else:
        t = data.select(dataset, subjects=[subject], conditions=["imagined"], include_bad=False)
        names_all = [c for c, ty in zip(meta["ch_names"], meta["ch_types"]) if ty == "eeg"]
        eeg = [meta["ch_names"].index(c) for c in names_all]
        Xraw, info = data.load_epochs(dataset, t, picks=eeg, meta=meta)
        Xraw = Xraw - Xraw.mean(-1, keepdims=True)
        sf0 = float(info["sfreq"])
        tm = np.asarray(info["times"])
        common, bad_s = extra["common"], set(extra["bad"].get(subject, []))
        import mne
        m = mne.channels.make_standard_montage("standard_1005")
        P = m.get_positions()["ch_pos"]
        pos = np.array([P[c] for c in names_all])
        Xraw = _interp_bad(Xraw.astype(np.float32), names_all, bad_s & set(common), pos)
        ci = [names_all.index(c) for c in common]
        Xraw = Xraw[:, ci]
        names = common
        mont = {"ugr8": [names.index(c) for c in SPEECH8] + [names.index(c) for c in ugr_ear_pair(names)],
                "ugr64": list(range(len(names)))}
        refmode = {"ugr8": "tp", "ugr64": "avg"}
    n = len(t)
    order = np.arange(n)  # data.select returns chronological order
    is_test = order >= int(np.floor(0.7 * n))
    cond = t["condition"].astype(str).to_numpy()
    # LF 0.5-12 Hz and 1-40 Hz at 125 Hz, crop window
    def band125(band):
        Xf = data.filter_epochs(Xraw, sf0, band)
        Xr, _ = data.resample_epochs(Xf, sf0, SF)
        tt = tm[0] + np.arange(Xr.shape[-1]) / SF
        a = int(np.argmin(np.abs(tt - win[0])))
        return Xr[..., a: a + NW].astype(np.float32)
    LF = band125((0.5, 12.0))
    B40 = band125((1.0, 40.0))
    hgb = HG_BAND[dataset]
    Xh = data.filter_epochs(Xraw, sf0, hgb)
    a = int(np.argmin(np.abs(tm - win[0])))
    nh = int(round(WIN * sf0))
    HG = Xh[..., a: a + nh].astype(np.float32)
    del Xraw, Xh
    # extreme-artifact rejection (label-free, deviation D1): max |LF| > 10x subject median
    mx = np.abs(LF).max(axis=(1, 2))
    keep = mx <= 10 * np.median(mx)
    out = {}
    os.makedirs(f"{OUT}/noise/{dataset}", exist_ok=True)
    for mk, ch in mont.items():
        def ref(X):
            X = X[:, ch]
            if refmode[mk] == "avg":
                X = X - X.mean(1, keepdims=True)
            elif refmode[mk] == "tp":
                X = X[:, :8] - X[:, 8:10].mean(1, keepdims=True)
            return X
        lf, b4, hg = ref(LF)[keep], ref(B40)[keep], ref(HG)[keep]
        c_ = cond[keep]
        te = is_test[keep]
        # condition-mean removal within each pool separately
        for arr in (lf, b4, hg):
            for c in np.unique(c_):
                for pool in (te, ~te):
                    msk = (c_ == c) & pool
                    if msk.sum() > 1:
                        arr[msk] -= arr[msk].mean(0, keepdims=True)
        # retained signal subspace (ICA-cleaned data are rank deficient), from the train pool broadband
        Cb = np.einsum("nct,ndt->cd", b4[~te], b4[~te]) / (b4[~te].shape[0] * b4.shape[2])
        w, V = np.linalg.eigh(Cb)
        U = V[:, w > 1e-4 * w.max()]
        chn = [names[i] for i in ch[: (8 if refmode[mk] == "tp" else len(ch))]]
        save = dict(lf=lf[:, :, ::SUB].astype(np.float32), is_test=te, cond=c_, U=U.astype(np.float32),
                    ch=np.array(chn), sf_hg=sf0)
        if mk in ("ds8", "ugr8", "ds64", "ugr64"):
            save["b40"] = b4.astype(np.float32)
        if int(subject[-2:]) <= 10:
            save["hg"] = hg.astype(np.float16)
        np.savez(f"{OUT}/noise/{dataset}/{subject}_{mk}.npz", **save)
        out[mk] = dict(n=int(len(lf)), n_test=int(te.sum()), rank=int(U.shape[1]), n_ch=len(chn),
                       lf_sd=float(lf.std()), b40_sd=float(b4.std()), hg_sd=float(hg.std()))
    return dict(dataset=dataset, subject=subject, n_trials=n, n_rejected=int((~keep).sum()), montages=out,
                s=round(time.time() - t0, 1))


def ugr_channels() -> dict:
    """Common UGR channel set + per-subject bad channels (SD > 5x median, as D3)."""
    from sdx import data, schema
    meta = schema.load_meta("ugr_mindvoice")
    eeg = [i for i, ty in enumerate(meta["ch_types"]) if ty == "eeg"]
    sds = {}
    for s in NOISE_SUBJ["ugr_mindvoice"]:
        t = data.select("ugr_mindvoice", subjects=[s], conditions=["imagined"], include_bad=False)
        t = t.iloc[:: max(1, len(t) // 120)]
        X, info = data.load_epochs("ugr_mindvoice", t, picks=eeg, meta=meta)
        X = data.filter_epochs(X - X.mean(-1, keepdims=True), info["sfreq"], (0.5, 50.0))
        sds[s] = X.std(axis=(0, 2))
    names, common, bad = _ugr_common_channels(meta, sds)
    res = dict(names=names, common=common, bad={s: sorted(b) for s, b in bad.items()})
    os.makedirs(f"{OUT}/fwd", exist_ok=True)
    json.dump(res, open(f"{OUT}/fwd/ugr_channels.json", "w"))
    return res


# ============================================================================ decoders
def oas(C, n):
    p = C.shape[0]
    tr = np.trace(C)
    tr2 = float((C * C).sum())
    den = (n + 1 - 2 / p) * (tr2 - tr * tr / p)
    rho = 1.0 if den <= 0 else min(((1 - 2 / p) * tr2 + tr * tr) / den, 1.0)
    return (1 - rho) * C + rho * (tr / p) * np.eye(p)


def inv_sqrt(C):
    w, V = np.linalg.eigh((C + C.T) / 2)
    w = np.maximum(w, w.max() * 1e-8)
    return ((V / np.sqrt(w)) @ V.T).astype(np.float32)


def kron_whitener(R):
    """R: residuals [n, C, T]. Returns (Ws, Wt) with OAS-shrunk spatial / temporal factors."""
    n, C, T = R.shape
    R64 = R.astype(np.float32)
    Cs = np.einsum("nct,ndt->cd", R64, R64, optimize=True).astype(np.float64) / (n * T)
    Ct = np.einsum("nct,ncu->tu", R64, R64, optimize=True).astype(np.float64) / (n * C)
    Cs = oas(Cs, n * 10)
    Ct = oas(Ct / np.trace(Ct) * T, n * min(C, 10))
    return inv_sqrt(Cs), inv_sqrt(Ct)


def whiten(F, Ws, Wt):
    return np.matmul(np.matmul(Ws, F), Wt.T)


def _prewhite(T, W):
    """Q T with Q = W'W (Kronecker): <whiten(F), whiten(T)> = <F, _prewhite(T, W)>."""
    Ws, Wt = W
    return np.matmul(np.matmul(Ws.T @ Ws, T), Wt.T @ Wt).astype(np.float32)


def _lr_fit(S, y, K, C=1.0):
    from sklearn.linear_model import LogisticRegression
    mu, sd = S.mean(0), S.std(0) + 1e-9
    lr = LogisticRegression(C=C, max_iter=500)
    lr.fit((S - mu) / sd, y)
    return lr, mu, sd


BETA_MAX = 2.0   # D14: absolute-scale cap (scores are Gaussian log-likelihoods; natural beta ~ 1)


def _temp_fit(S, y):
    """Single inverse temperature 0 <= beta <= BETA_MAX for P = softmax(beta * S), S = class log-likelihood scores
    on their natural scale. D14: beta is searched on the absolute scale (it was relative to sd(S), which let
    calibration on few rows blow tiny spurious score differences up into confident predictions)."""
    from scipy.optimize import minimize_scalar
    S = S - S.max(1, keepdims=True)
    r = np.arange(len(y))
    def nll(lb):
        Z = np.exp(lb) * S
        Z = Z - Z.max(1, keepdims=True)
        return float(-(Z[r, y] - np.log(np.exp(Z).sum(1))).mean())
    lo = -25.0
    res = minimize_scalar(nll, bounds=(lo, np.log(BETA_MAX)), method="bounded")
    return float(np.exp(res.x)) if nll(res.x) < nll(lo) else 0.0


def _temp_proba(beta, S):
    Z = beta * (S - S.max(1, keepdims=True))
    P = np.exp(Z)
    return P / P.sum(1, keepdims=True)


def _lr_proba(model, S, K):
    lr, mu, sd = model
    P = np.full((len(S), K), 1e-9)
    P[:, lr.classes_] = lr.predict_proba((S - mu) / sd)
    return P / P.sum(1, keepdims=True)


def group_folds(groups, y, n_inner=5):
    """Inner folds that hold out whole source exemplars (round-robin within class), so out-of-fold
    scores come from means that never saw the held-out exemplars (exemplars repeat within a side)."""
    if groups is None:
        return np.array_split(np.arange(len(y)), n_inner)
    fold_of = {}
    for k in np.unique(y):
        for j, g in enumerate(np.unique(groups[y == k])):
            fold_of[g] = j % n_inner
    f = np.array([fold_of[g] for g in groups])
    return [np.flatnonzero(f == j) for j in range(n_inner) if (f == j).any()]


def stlda(Ftr, ytr, Fte, K, n_inner=5, groups=None):
    """Spatio-temporal Kronecker shrinkage LDA; one temperature fitted on out-of-fold scores (exemplar-grouped folds
    when `groups` is given). D12: class means AND the Kronecker whitener are re-estimated inside every inner fold, so
    out-of-fold scores never see their own rows; test probabilities = mean over the inner-fold models."""
    n = len(Ftr)
    folds = group_folds(groups, ytr, n_inner)
    oof = np.zeros((n, K))
    models, used_l = [], []
    for va in folds:
        trm = np.ones(n, bool)
        trm[va] = False
        if any(not (trm & (ytr == k)).any() for k in range(K)):
            continue
        means = np.stack([Ftr[trm & (ytr == k)].mean(0) for k in range(K)])
        W = kron_whitener(Ftr[trm] - means[ytr[trm]])
        PM = _prewhite(means, W).reshape(K, -1)
        c = 0.5 * (means.reshape(K, -1) * PM).sum(1)
        oof[va] = Ftr[va].reshape(len(va), -1) @ PM.T - c
        models.append((PM, c))
        used_l.append(va)
    used = np.concatenate(used_l)
    beta = _temp_fit(oof[used], ytr[used])
    Ft = Fte.reshape(len(Fte), -1)
    return np.mean([_temp_proba(beta, Ft @ PM.T - c) for PM, c in models], axis=0)


def info_bits(P, y, K):
    lp = np.log2(np.clip(P[np.arange(len(y)), y], 1e-6, 1))
    return float(lp.mean() + np.log2(K)), lp


def bal_acc(P, y, K):
    pr = P.argmax(1)
    return float(np.mean([(pr[y == k] == k).mean() for k in range(K) if (y == k).any()]))


# ============================================================================ main grid job
class Ctx:
    """Everything for one virtual participant x montage."""


def _shift_grid(sig):
    if sig <= 0:
        return np.array([0]), np.array([1.0])
    step = 1 if sig < 0.1 else 2
    m = int(round(2 * sig * SF))
    sh = np.arange(-m, m + 1, step)
    w = np.exp(-0.5 * (sh / SF / sig) ** 2)
    return sh, w / w.sum()


def make_sensor_sources(mk, sub, ctx):
    """Sensor-space padded source epochs for the montage: LF [n_ex, C, NE] (and B40 for 8-ch, HG at noise rate)."""
    z = np.load(f"{OUT}/src/{sub}.npz", allow_pickle=False)
    ds, fname = MONTAGES[mk]
    Glo = z[f"{fname}__Glo"]
    Rm, rows = ctx.R, ctx.rows
    Gc = (Rm @ Glo[rows]).astype(np.float32)          # n_out x n_ctx
    ctx.words = [str(w) for w in z["words"]]
    ctx.Es = np.einsum("oc,ect->eot", Gc, z["E_lf"], optimize=True).astype(np.float32)
    ctx.Es_b40 = np.einsum("oc,ect->eot", Gc, z["E_b40"], optimize=True).astype(np.float32) if mk in ("ds8", "ugr8", "ds64", "ugr64") else None
    if ctx.U is not None:
        P = ctx.U @ ctx.U.T
        ctx.Es = np.einsum("od,edt->eot", P, ctx.Es, optimize=True).astype(np.float32)
        if ctx.Es_b40 is not None:
            ctx.Es_b40 = np.einsum("od,edt->eot", P, ctx.Es_b40, optimize=True).astype(np.float32)
    ctx.E_ctx = z["E_lf"]
    ctx.hg_src = None
    if ctx.do_hg:
        G0 = (Rm @ z[f"{fname}__G0"][rows]).astype(np.float32)
        W = (Rm @ z[f"{fname}__W"][rows]).astype(np.float32)
        off = z[f"{fname}__off"]
        hi, env = z["E_hi"].astype(np.float32), z["E_env"].astype(np.float32)
        rng = np.random.default_rng(1000 + int(sub[-2:]))
        L = d5()
        n_ex, n_ctx, T = hi.shape
        lo_, hi_ = HG_BAND[ds]
        sf_n = ctx.sf_hg
        out = []
        sos = ss.butter(4, [lo_, min(hi_, FS / 2 - 10)], "bandpass", fs=FS, output="sos")
        for e in range(n_ex):
            S = G0 @ hi[e]
            if W.shape[1]:
                car = L.hg_carriers(W.shape[1], T, rng)
                envrep = np.concatenate([np.repeat(env[e, i][None], off[i + 1] - off[i], 0) for i in range(n_ctx)], 0)
                S = S + W @ (envrep * car)
            S = ss.sosfiltfilt(sos, S, axis=1)
            if abs(sf_n - 256) < 1:
                S = S[:, ::2]
            else:
                S = ss.resample_poly(S, 125, 128, axis=1)
            out.append(S.astype(np.float32))
        Tm = min(o.shape[1] for o in out)
        ctx.hg_src = np.stack([o[:, :Tm] for o in out])
        if ctx.U is not None:
            ctx.hg_src = np.einsum("od,edt->eot", ctx.U @ ctx.U.T, ctx.hg_src, optimize=True).astype(np.float32)
    # signal size at s = 1: rms over channels/time of the class-mean differences (length K=2), and of exemplars
    return Gc


def _assign(rng_seed, n_total, K, y_src, pool_mask, n_trials):
    """Balanced labels in blocks of K, exemplar per trial from the given pool, standard-normal jitter draws."""
    rng = np.random.default_rng(rng_seed)
    nb = n_trials // K
    lab = np.concatenate([rng.permutation(K) for _ in range(nb)])
    ex = np.empty(len(lab), int)
    for k in range(K):
        cand = np.flatnonzero((y_src == k) & pool_mask)
        ex[lab == k] = rng.choice(cand, (lab == k).sum(), replace=True)
    zj = np.clip(rng.standard_normal(len(lab)), -2, 2)
    return lab, ex, zj


def _sig_feats(Es, ex, shifts, sub=SUB, nw=NW, npad=NP):
    """Es [n_ex, C, NE] -> [n, C, nw//sub] crops at offset npad + shift."""
    idx = npad + shifts[:, None] + np.arange(0, nw, sub)[None, :]
    return Es[ex[:, None, None], np.arange(Es.shape[1])[None, :, None], idx[:, None, :]]


def _logpow_bins(X, nb=20):
    T = X.shape[-1]
    edges = np.linspace(0, T, nb + 1).astype(int)
    P = X.astype(np.float32) ** 2
    c = np.concatenate([np.zeros(P.shape[:-1] + (1,), np.float32), np.cumsum(P, -1)], -1)
    return np.log((c[..., edges[1:]] - c[..., edges[:-1]]) / np.diff(edges) + 1e-6).astype(np.float32)


def load_noise_ctx(mk, sub_idx, ctx, split="chrono"):
    """split='chrono' (pre-registered): test = chronologically last 30% of the target's trials.
    split='interleaved' (D13 sensitivity): test = a random 30% (no train->test drift)."""
    ds, fname = MONTAGES[mk]
    i = sub_idx
    ctx.drift_ratio = np.nan
    if ds == "model":
        return _model_noise_ctx(mk, i, ctx)
    target = f"sub-{i:02d}"
    z = np.load(f"{OUT}/noise/{ds}/{target}_{mk}.npz", allow_pickle=False)
    te = z["is_test"]
    rr = np.sqrt((z["lf"].astype(np.float64) ** 2).mean((1, 2)))
    ctx.drift_ratio = float(np.median(rr[te]) / np.median(rr[~te]))   # D9: within-subject test/train noise level
    if split == "interleaved":
        te = np.zeros(len(te), bool)
        te[np.random.default_rng(1000 + i).permutation(len(te))[: int(round(0.3 * len(te)))]] = True
    ctx.U = z["U"].astype(np.float64) if ds == "ds003626" else None
    P = (ctx.U @ ctx.U.T).astype(np.float32) if ctx.U is not None else None
    proj = (lambda X: np.einsum("od,ndt->not", P, X, optimize=True)) if P is not None else (lambda X: X)
    lf = proj(z["lf"])
    ctx.Fn_test = lf[te]
    tr_within = lf[~te]
    rng = np.random.default_rng(77 + i)
    tr_within = tr_within[rng.permutation(len(tr_within))]
    pooled = []
    for s in NOISE_SUBJ[ds]:
        if s == target:
            continue
        zz = np.load(f"{OUT}/noise/{ds}/{s}_{mk}.npz", allow_pickle=False)
        pooled.append(zz["lf"])
    pooled = proj(np.concatenate(pooled))
    pooled = pooled[rng.permutation(len(pooled))]
    ctx.Fn_train = np.concatenate([tr_within, pooled]).astype(np.float32)
    ctx.n_within = len(tr_within)
    ctx.ch = [str(c) for c in z["ch"]]
    if "b40" in z.files:
        b = proj(z["b40"])
        ctx.Bn_test, ctx.Bn_train = b[te], b[~te][np.random.default_rng(77 + i).permutation((~te).sum())]
    else:
        ctx.Bn_test = ctx.Bn_train = None
    ctx.do_hg = "hg" in z.files
    if ctx.do_hg:
        h = z["hg"].astype(np.float32)
        if P is not None:
            h = np.einsum("od,ndt->not", P, h, optimize=True)
        ctx.Hn_test, ctx.Hn_train = h[te], h[~te][np.random.default_rng(77 + i).permutation((~te).sum())]
        ctx.sf_hg = float(z["sf_hg"])
    # forward rows + reference operator for the signal
    G, gm = load_G(fname)
    gnames = list(gm["ch_names"])
    del G
    if mk == "ds8":
        ctx.rows = list(range(len(gnames)))
        ctx.R = d5().reference_matrix(gm)        # SPEECH8 at true positions, linked ears
    elif mk in ("ds64", "ds128", "ugr64"):
        ctx.rows = [gnames.index(c) for c in ctx.ch]
        n = len(ctx.rows)
        ctx.R = (np.eye(n) - 1.0 / n).astype(np.float32)
    elif mk == "ugr8":
        ctx.rows = [gnames.index(c) for c in SPEECH8 + ugr_ear_pair(gnames)]
        R = np.zeros((8, 10), np.float32)
        R[:, :8] = np.eye(8)
        R[:, 8:] = -0.5
        ctx.R = R
    ctx.noise_label = ds


def _model_noise_ctx(mk, i, ctx, n_train=6400, n_test=400):
    L = d5()
    ds, fname = MONTAGES[mk]
    G, gm = load_G(fname)
    del G
    params = json.load(open(f"{D5}/fwd/noise_params.json"))
    R = L.reference_matrix(gm)
    rng = np.random.default_rng(5000 + i)
    sos = ss.butter(4, [0.5, 12.0], "bandpass", fs=FS, output="sos")
    per = 100
    seg = int(round(WIN * FS))
    padn = int(FS)
    out = []
    n_all = n_train + n_test
    while sum(len(o) for o in out) < n_all:
        N, _ = L.make_noise(fname, "real", per * seg + 2 * padn, params, rng)
        N = (R @ N).astype(np.float64)
        N = ss.sosfiltfilt(sos, N, axis=1)[:, padn:-padn]
        N = ss.resample_poly(N, 125, 512, axis=1)
        ep = N[:, : per * NW].reshape(N.shape[0], per, NW).transpose(1, 0, 2)
        out.append(ep[:, :, ::SUB].astype(np.float32))
    F = np.concatenate(out)[:n_all]
    ctx.Fn_test, ctx.Fn_train = F[:n_test], F[n_test:]
    ctx.n_within = len(ctx.Fn_train)
    ctx.U = None
    ctx.rows = list(range(len(gm["ch_names"])))
    ctx.R = R.astype(np.float32)
    ctx.ch = [c for c in gm["ch_names"]]
    ctx.Bn_test = ctx.Bn_train = None
    ctx.do_hg = False
    ctx.noise_label = "model"


def run_job(mk: str, sub_idx: int, quick: bool = False, parts=("main", "place", "hg", "ceiling", "d3dec"), split="chrono") -> dict:
    t0 = time.time()
    sub = SEEG_SUBS[sub_idx - 1]
    ctx = Ctx()
    load_noise_ctx(mk, sub_idx, ctx, split)
    log(mk, sub, "noise", ctx.Fn_train.shape, ctx.Fn_test.shape, "within", ctx.n_within)
    make_sensor_sources(mk, sub, ctx)
    log("sources", ctx.Es.shape)
    rows = []
    amps, jits, ns = (AMPS, JITS, NS) if not quick else ([0.0, 0.5, 8.0], [0.0, 0.1], [25, 100])
    if MONTAGES[mk][0] == "model":
        jits = [j for j in jits if j in (0.0, 0.05, 0.1)] if not quick else jits
    n_avail = len(ctx.Fn_train)
    plans = []
    red_j = [j for j in jits if j in (0.0, 0.05, 0.1)]
    full_ex = mk in ("ds8", "ds128", "ugr8")
    if "main" in parts:
        plans += [("reliable", "length", 2, amps, jits), ("reliable", "length", 4, amps, jits),
                  ("exemplar", "length", 2, amps, jits if full_ex else red_j), ("exemplar", "length", 4, amps, jits if full_ex else red_j)]
    if "place" in parts and not quick:
        plans += [("reliable", "place", 4, amps, [0.0, 0.05, 0.1]), ("exemplar", "place", 4, [0.0, 0.5, 2.0, 8.0], [0.0, 0.05])]
    for design, grouping, K, amps_g, jits_g in plans:
        y_src = classes_for(ctx.words, grouping, K)
        pool = split_pools(y_src)
        cnt = [((y_src == k) & pool).sum() for k in range(K)] + [((y_src == k) & ~pool).sum() for k in range(K)]
        if min(cnt) < (4 if grouping == "place" else 2):
            rows.append(dict(mk=mk, sub=sub, design=design, grouping=grouping, K=K, skipped=f"pool counts {cnt}"))
            continue
        ns_g = [n for n in ns if n * K <= n_avail]
        n_max = max(ns_g)
        n_te = (len(ctx.Fn_test) // K) * K
        lab_tr, ex_tr, zj_tr = _assign(11 + sub_idx * 7 + K, None, K, y_src, pool, n_max * K)
        lab_te, ex_te, zj_te = _assign(99 + sub_idx * 7 + K, None, K, y_src, ~pool, n_te)
        if design == "exemplar":
            Esrc, Esrc_b40, ysrc, trpool, tepool, xfit = ctx.Es, ctx.Es_b40, y_src, pool, ~pool, True
            sinfo = _signal_size(ctx, y_src, K)
        else:  # reliable: one fixed template per class, same for train and test (no exemplars)
            Esrc, lam, Rr, Er = reliable_templates(ctx.Es, y_src, pool, K)
            Esrc_b40 = reliable_templates(ctx.Es_b40, y_src, pool, K)[0] if ctx.Es_b40 is not None else None
            ysrc, trpool, tepool, xfit = np.arange(K), np.ones(K, bool), np.ones(K, bool), False
            ex_tr, ex_te = lab_tr.copy(), lab_te.copy()
            d = Esrc[:, :, NP: NP + NW: SUB] - Esrc[:, :, NP: NP + NW: SUB].mean(0)
            sinfo = dict(lam=lam, rel_energy=Rr, all_energy=Er, sig_rms_classdiff=float(np.sqrt((d ** 2).mean())),
                         sig_peak_classdiff=float(np.abs(d).max()), noise_rms=float(ctx.Fn_test.std()))
        Fn_tr, Fn_te = ctx.Fn_train[: n_max * K], ctx.Fn_test[:n_te]
        # D12: the oracle knows the noise covariance from within-subject noise-only train trials, cross-fitted: the
        # whitener of fold f comes from one half of the within-subject train noise, its temperature is calibrated on
        # training rows whose noise trial is in the other half (D10: never on other subjects' noise).
        nwi = min(ctx.n_within, len(ctx.Fn_train))
        Wos = [kron_whitener(ctx.Fn_train[:nwi][j::2]) for j in (0, 1)]
        r_ = np.arange(n_max * K)
        calnoise = [(r_ < nwi) & (r_ % 2 == 1), (r_ < nwi) & (r_ % 2 == 0)]
        for sig in jits_g:
            sh_tr = np.round(zj_tr * sig * SF).astype(int)
            sh_te = np.round(zj_te * sig * SF).astype(int)
            Fs_tr = _sig_feats(Esrc, ex_tr, sh_tr)
            Fs_te = _sig_feats(Esrc, ex_te, sh_te)
            grid, wts = _shift_grid(sig)
            orc = {}
            WT, cls = _exemplar_templates(Esrc, ysrc, trpool, grid)
            exs = np.flatnonzero(trpool & (ysrc >= 0))
            ox = (Fn_tr, Fs_tr, ex_tr, Fn_te, Fs_te)
            orc["oracle"] = _oracle_prep(WT, cls, exs, K, np.log(wts), *ox, xfit, Wos, calnoise)
            WTs = (WT * wts[None, :, None, None]).sum(1, keepdims=True)
            orc["oracle_smear"] = _oracle_prep(WTs, cls, exs, K, np.zeros(1), *ox, xfit, Wos, calnoise)
            del WT, WTs
            if design == "exemplar":
                WT2, cls2 = _exemplar_templates(Esrc, ysrc, tepool, grid)
                orc["oracle_testtpl"] = _oracle_prep(WT2, cls2, np.flatnonzero(tepool), K, np.log(wts), *ox, False, Wos, calnoise)
                del WT2
            for s in amps_g:
                if s == 0 and sig > 0:
                    continue
                Ftr = Fn_tr + s * Fs_tr
                Fte = Fn_te + s * Fs_te
                for n in ns_g:
                    m = n * K
                    ytr = lab_tr[:m]
                    grp = ex_tr[:m] if design == "exemplar" else None
                    base = dict(mk=mk, noise=ctx.noise_label, sub=sub, design=design, grouping=grouping, K=K, amp=s, jitter=sig, n=n,
                                noise_src=("model" if ctx.noise_label == "model" else ("within" if m <= ctx.n_within else "pooled")),
                                n_test=n_te, split=split, drift_ratio=ctx.drift_ratio, **sinfo)
                    lps = {}
                    tt = time.time()
                    lps["stlda"] = (stlda(Ftr[:m], ytr, Fte, K, groups=grp), time.time() - tt)
                    for tag, o in orc.items():
                        lps[tag] = (_oracle_P(o, s, m, ytr, K), 0.0)
                    for dec, (P, secs) in lps.items():
                        inf, lp = info_bits(P, lab_te, K)
                        rows.append(dict(base, decoder=dec, info=inf, bal_acc=bal_acc(P, lab_te, K), sd_lp=float(lp.std()), secs=round(secs, 2)))
                    _, lpo = info_bits(lps["oracle"][0], lab_te, K)
                    _, lpl = info_bits(lps["stlda"][0], lab_te, K)
                    rows.append(dict(base, decoder="paired_oracle_minus_stlda", info=float((lpo - lpl).mean()), sd_lp=float((lpo - lpl).std())))
                    if "d3dec" in parts and ctx.Bn_train is not None and grouping == "length" and s in (0.0, 0.5, 2.0, 8.0) \
                            and sig in (0.0, 0.05, 0.1) and n in (25, 100, 400) and m <= len(ctx.Bn_train) \
                            and (mk.endswith("8") or n <= 100):
                        rows += _d3_decoders(ctx, base, Esrc_b40, ex_tr[:m], sh_tr[:m], ytr, ex_te, sh_te, lab_te, s, K,
                                             do_riem=(mk.endswith("8") and s in (0.0, 2.0, 8.0) and sig in (0.0, 0.1)))
                    if s == 8.0 and sig == 0.0 and n == 200 and grouping == "length":   # C2 shuffled training labels
                        yperm = np.random.default_rng(3).permutation(ytr)
                        P = stlda(Ftr[:m], yperm, Fte, K, groups=grp)
                        inf, lp = info_bits(P, lab_te, K)
                        rows.append(dict(base, decoder="stlda_shuffled", info=inf, bal_acc=bal_acc(P, lab_te, K), sd_lp=float(lp.std())))
                        P = _oracle_P(orc["oracle"], s, m, ytr, K, yfit=yperm)
                        inf, lp = info_bits(P, lab_te, K)
                        rows.append(dict(base, decoder="oracle_shuffled", info=inf, bal_acc=bal_acc(P, lab_te, K), sd_lp=float(lp.std())))
                log(mk, sub, design, grouping, K, "sig", sig, "amp", s, round(time.time() - t0))
        if "ceiling" in parts and grouping == "length" and design == "exemplar":
            rows += _ceilings(ctx, y_src, pool, K, mk, sub, grouping)
        if "hg" in parts and ctx.do_hg and grouping == "length" and design == "exemplar":
            rows += _hg_arm(ctx, y_src, pool, K, mk, sub, quick)
    os.makedirs(f"{OUT}/rows", exist_ok=True)
    import pandas as pd
    df = pd.DataFrame(rows)
    for c, v in (("split", split), ("drift_ratio", ctx.drift_ratio)):
        df[c] = v
    tag = ("_il" if split == "interleaved" else "") + ("_quick" if quick else "")
    df.to_csv(f"{OUT}/rows/{mk}_{sub}{tag}.csv", index=False)
    return dict(mk=mk, sub=sub, split=split, n_rows=len(df), s=round(time.time() - t0, 1), file=f"{mk}_{sub}{tag}.csv")


def _signal_size(ctx, y, K):
    """rms (over channels and the 2-s window) of class-mean deviations at s = 1, sigma = 0 (all exemplars of each
    class), of single exemplars around the grand mean, and the noise rms of the same features."""
    win = ctx.Es[:, :, NP: NP + NW: SUB]
    mu = np.stack([win[y == k].mean(0) for k in range(K) if (y == k).any()])
    d = mu - mu.mean(0)
    use = y >= 0
    return dict(sig_rms_classdiff=float(np.sqrt((d ** 2).mean())), sig_peak_classdiff=float(np.abs(d).max()),
                sig_rms_exemplar=float(np.sqrt(((win[use] - win[use].mean(0)) ** 2).mean())), noise_rms=float(ctx.Fn_test.std()))


def _exemplar_templates(Es, y_src, pm, grid):
    """Noise-free feature templates (unwhitened) of every exemplar in the pool at every shift: [n_e, n_g, C, TF]."""
    exs = np.flatnonzero(pm & (y_src >= 0))
    T = [_sig_feats(Es, np.full(len(grid), e), grid.astype(int)) for e in exs]
    return np.stack(T).astype(np.float32), y_src[exs]


def _oracle_prep(TT, cls, exs, K, lw, Fn_tr, Fs_tr, ex_tr, Fn_te, Fs_te, crossfit, Wos, calnoise):
    """Matched-filter pieces, two folds. Fold f: whitener Wos[f] (one half of the within-subject train noise),
    calibration rows calnoise[f] (training rows whose noise is in the other half). crossfit=True (exemplar design):
    additionally templates from half of the train-pool exemplars and calibration only on rows whose exemplar is in the
    other half. crossfit=False: one template set (reliable design / test-template bound)."""
    n_e, G = TT.shape[:2]
    if crossfit:
        h = np.zeros(n_e, bool)
        for k in range(K):
            idk = np.flatnonzero(cls == k)
            h[idk[0::2]] = True
        thalves = [h, ~h]
    else:
        thalves = [np.ones(n_e, bool), np.ones(n_e, bool)]
    fl = lambda X: X.reshape(len(X), -1)
    folds = []
    for hm, W, cn in zip(thalves, Wos, calnoise):
        if any(not (hm & (cls == k)).any() for k in range(K)):
            continue
        M = np.stack([TT[hm & (cls == k)].mean(0) for k in range(K)])  # K x G x C x TF
        PM = _prewhite(M, W)
        Mf = PM.reshape(K * G, -1).T
        c = (M * PM).reshape(K, G, -1).sum(-1)
        cal = cn.copy()
        if crossfit:
            cal &= ~np.isin(ex_tr, exs[hm])
        folds.append(dict(An_tr=(fl(Fn_tr) @ Mf).reshape(-1, K, G), As_tr=(fl(Fs_tr) @ Mf).reshape(-1, K, G),
                          An_te=(fl(Fn_te) @ Mf).reshape(-1, K, G), As_te=(fl(Fs_te) @ Mf).reshape(-1, K, G),
                          c=c, cal=cal))
    return dict(folds=folds, lw=lw)


def _oracle_P(o, s, m, ytr, K, yfit=None):
    """Calibrated test probabilities (mean over cross-fit folds) of the latency-marginalized matched filter."""
    from scipy.special import logsumexp
    yfit = ytr if yfit is None else yfit
    Ps = []
    for f in o["folds"]:
        cal = f["cal"][:m]
        if len(np.unique(yfit[cal])) < K:
            continue
        S_tr = logsumexp(o["lw"] + s * f["An_tr"][:m][cal] + s * s * f["As_tr"][:m][cal] - 0.5 * s * s * f["c"], axis=-1)
        S_te = logsumexp(o["lw"] + s * f["An_te"] + s * s * f["As_te"] - 0.5 * s * s * f["c"], axis=-1)
        if s == 0:
            S_tr = S_tr + 1e-9 * np.random.default_rng(0).standard_normal(S_tr.shape)
        Ps.append(_temp_proba(_temp_fit(S_tr, yfit[cal]), S_te))
    return np.mean(Ps, axis=0)


def reliable_templates(Es, y_src, pool, K):
    """'Reliable' design: fixed class templates S_k = grand mean + lam * (class mean - grand mean) over all words,
    with lam^2 = max(0, sum_k <D_k^train, D_k^test>) / sum_k |D_k^all|^2, where D are class deviations computed in the
    disjoint train / test word pools (the cross-pool product is an unbiased estimate of the true class-difference
    energy because the pools' residual single-trial background is independent). Returns [K, C, NE], lam, energies."""
    def dev(mask):
        mu = np.stack([Es[mask & (y_src == k)].mean(0) for k in range(K)])
        return mu - mu.mean(0), mu.mean(0)
    w = slice(NP, NP + NW)
    Dtr, _ = dev(pool)
    Dte, _ = dev(~pool)
    Dall, gm = dev(np.ones(len(y_src), bool))
    R = float((Dtr[:, :, w] * Dte[:, :, w]).sum())
    E = float((Dall[:, :, w] ** 2).sum())
    lam = float(np.sqrt(max(R, 0.0) / E)) if E > 0 else 0.0
    return (gm[None] + lam * Dall).astype(np.float32), lam, R, E


def _d3_decoders(ctx, base, Eb, ex_tr, sh_tr, ytr, ex_te, sh_te, yte, s, K, do_riem):
    """erp_flat_lr (D3: 8 Hz LP @ 20 Hz -> flat_lr) and riemann_ts_lr (Round 1) on 1-40 Hz 125 Hz epochs."""
    from sdx import decoders
    p234 = _imp("p234lib")
    m = len(ytr)
    o = np.argsort(ex_tr, kind="stable")   # contiguous inner folds then hold out blocks of exemplars
    ex_tr, sh_tr, ytr = ex_tr[o], sh_tr[o], ytr[o]
    Xtr = ctx.Bn_train[:m][o] + s * _sig_feats(Eb, ex_tr, sh_tr, sub=1)
    Xte = ctx.Bn_test[: len(yte)] + s * _sig_feats(Eb, ex_te, sh_te, sub=1)
    out = []
    todo = [("erp_flat_lr", p234.erp_feats(Xtr), p234.erp_feats(Xte), "flat_lr", None)]
    if do_riem:
        todo.append(("riemann_ts_lr", Xtr.astype(np.float32), Xte.astype(np.float32), "riemann_ts_lr", SF))
    for name, A, B, dec, sf in todo:
        tt = time.time()
        try:
            mdl = decoders.make_decoder(dec, sf).fit(A, ytr)
            P = mdl.predict_proba(B)
            inf, lp = info_bits(P, yte, K)
            out.append(dict(base, decoder=name, info=inf, bal_acc=bal_acc(P, yte, K), sd_lp=float(lp.std()), secs=round(time.time() - tt, 2)))
        except Exception as e:  # noqa: BLE001
            out.append(dict(base, decoder=name, error=repr(e)[:300]))
    return out


def _ceilings(ctx, y_src, pool, K, mk, sub, grouping):
    """C5: intracranial (contacts' LF waveform) and noise-free scalp projection, stLDA train-pool -> test-pool and swapped."""
    out = []
    Ec = ctx.E_ctx[:, :, NP: NP + NW: SUB]
    Esn = ctx.Es[:, :, NP: NP + NW: SUB]
    for tag, E in (("ceiling_intracranial", Ec), ("ceiling_scalp_noisefree", Esn)):
        vals = []
        for a, b in ((pool, ~pool), (~pool, pool)):
            if len(np.unique(y_src[a])) < K:
                continue
            P = stlda(E[a], y_src[a], E[b], K)
            vals.append(info_bits(P, y_src[b], K)[0])
        out.append(dict(mk=mk, sub=sub, grouping=grouping, K=K, decoder=tag, info=float(np.mean(vals)) if vals else np.nan))
    return out


def _hg_arm(ctx, y_src, pool, K, mk, sub, quick):
    """HG log-power (100 ms bins): stLDA and Monte-Carlo template oracle; within-subject noise only."""
    out = []
    Hn_tr, Hn_te = ctx.Hn_train, ctx.Hn_test
    S = ctx.hg_src
    sfh = ctx.sf_hg
    nw = Hn_tr.shape[-1]
    npad = int(round(PAD * sfh))
    n_te = (len(Hn_te) // K) * K
    ns = [n for n in NS if n * K <= len(Hn_tr)]
    if quick:
        ns = ns[:2]
    n_max = max(ns)
    lab_tr, ex_tr, zj_tr = _assign(500 + K, None, K, y_src, pool, n_max * K)
    lab_te, ex_te, zj_te = _assign(600 + K, None, K, y_src, ~pool, n_te)
    for sig in (0.0, 0.05):
        sh_tr = np.round(zj_tr * sig * sfh).astype(int)
        sh_te = np.round(zj_te * sig * sfh).astype(int)
        Str = _sig_feats(S, ex_tr, sh_tr, sub=1, nw=nw, npad=npad)
        Ste = _sig_feats(S, ex_te, sh_te, sub=1, nw=nw, npad=npad)
        Fn_tr0 = _logpow_bins(Hn_tr[: n_max * K])
        for s in (0.0, 0.5, 2.0, 8.0):
            if s == 0 and sig > 0:
                continue
            Ftr = _logpow_bins(Hn_tr[: n_max * K] + s * Str)
            Fte = _logpow_bins(Hn_te[:n_te] + s * Ste)
            # MC oracle templates: E[logpow(N + s S_k)] - E[logpow(N)] over all training noise, train-pool exemplars
            rng = np.random.default_rng(7)
            # template exemplars = half A of the train pool; calibration rows = rows whose exemplar is in half B
            halfA = np.zeros(len(y_src), bool)
            for k in range(K):
                idk = np.flatnonzero((y_src == k) & pool)
                halfA[idk[0::2]] = True
            Tk = []
            for k in range(K):
                exk = rng.choice(np.flatnonzero((y_src == k) & pool & halfA), n_max * K)
                shk = np.round(np.clip(rng.standard_normal(n_max * K), -2, 2) * sig * sfh).astype(int)
                Tk.append((_logpow_bins(Hn_tr[: n_max * K] + s * _sig_feats(S, exk, shk, sub=1, nw=nw, npad=npad)) - Fn_tr0).mean(0))
            Tk = np.stack(Tk)
            # D12: whitener + baseline from one parity half of the noise rows, calibration on the other half
            r_ = np.arange(n_max * K)
            hw = []
            for j in (0, 1):
                N0 = Fn_tr0[r_ % 2 == j]
                mu0 = N0.mean(0)
                PM = _prewhite(Tk, kron_whitener(N0 - mu0)).reshape(K, -1)
                hw.append((mu0, PM, 0.5 * (Tk.reshape(K, -1) * PM).sum(1)))
            for n in ns:
                m = n * K
                base = dict(mk=mk, noise=ctx.noise_label, sub=sub, grouping="length", K=K, amp=s, jitter=sig, n=n, band="hg",
                            noise_src="within", n_test=n_te)
                P = stlda(Ftr[:m], lab_tr[:m], Fte, K, groups=ex_tr[:m])
                inf, lp = info_bits(P, lab_te, K)
                out.append(dict(base, decoder="stlda", info=inf, bal_acc=bal_acc(P, lab_te, K), sd_lp=float(lp.std())))
                Ps = []
                for j, (mu0, PM, c) in enumerate(hw):
                    cal = ~halfA[ex_tr[:m]] & (r_[:m] % 2 != j)
                    if len(np.unique(lab_tr[:m][cal])) < K:
                        continue
                    Str_ = (Ftr[:m][cal] - mu0).reshape(int(cal.sum()), -1) @ PM.T - c
                    Ste_ = (Fte - mu0).reshape(len(Fte), -1) @ PM.T - c
                    if s == 0:
                        Str_ = Str_ + 1e-9 * rng.standard_normal(Str_.shape)
                    Ps.append(_temp_proba(_temp_fit(Str_, lab_tr[:m][cal]), Ste_))
                P = np.mean(Ps, axis=0)
                inf, lp = info_bits(P, lab_te, K)
                out.append(dict(base, decoder="oracle", info=inf, bal_acc=bal_acc(P, lab_te, K), sd_lp=float(lp.std())))
            log(mk, sub, "HG K", K, "sig", sig, "amp", s)
    return out


# ============================================================================ C3: D3 P2 reproduction
def c3_d3_repro(subject: str) -> dict:
    """(i) D3's code path on ds003626 SPEECH8 (EXG1 ref), evoked, sigma 0, amps 0/4/8 uV, n 50-400 total;
    (ii) our stLDA and oracle on the identical planted data and folds;
    (iii) D3 synthetic waveforms substituted into our injection pipeline (EEG-8 noise pools)."""
    import pandas as pd
    from sdx import data, montage, schema
    from sdx import splits as sp
    p = _imp("p234lib")
    rows = []
    meta = schema.load_meta(p.DS)
    trials = data.select(p.DS, subjects=[subject], conditions=p.CONDS, include_bad=False)
    Xe, ie = montage.load_emulated(p.DS, trials, labels=montage.EEG8_SPEECH8, window=None, ref="EXG1")
    Xe = data.filter_epochs(Xe, p.SF, (1.0, 40.0))
    Xs8, _ = data.crop_epochs(Xe, np.asarray(ie["times"]), (1.0, 3.0))
    idx8 = [meta["ch_names"].index(c) for c in ie["ch_names"]]
    dist_idx, D = montage.channel_distances_mm(meta)
    pos = {m: j for j, m in enumerate(dist_idx)}
    cond = trials["condition"].astype(str).to_numpy()
    folds = sp.contiguous_kfold(trials, 5)
    seed = int(subject[-2:])
    Xm = np.asarray(Xs8, np.float64)
    Xn = Xm.copy()
    for c in np.unique(cond):
        Xn[cond == c] -= Xn[cond == c].mean(0, keepdims=True)
    chans = [pos[m] for m in idx8]
    U, rank = p.signal_subspace(Xn)
    rng = np.random.default_rng(seed)
    N = len(Xn)
    y = rng.permutation(np.arange(N) % 4)
    centre = chans[rng.integers(len(chans))]
    topo = p._topo(D, centre, chans, U=U)
    waves = [p._waveform(rng, p.SF) for _ in range(4)]
    for amp in (0.0, 4.0, 8.0):
        Xp = p.plant_evoked(Xn, y, p.SF, topo, waves, amp, 0.0, np.random.default_rng(seed + 1)).astype(np.float32)
        S_only = p.plant_evoked(np.zeros_like(Xn), y, p.SF, topo, waves, amp, 0.0, np.random.default_rng(seed + 1)).astype(np.float32)
        for n in (50, 100, 200, 400):
            r = p.subsample_cv(Xp, y, trials, folds, 4, "erp_flat_lr", n, np.random.default_rng(seed + n))
            rows.append(dict(part="i_d3_code", subject=subject, amp=amp, n_total=n, decoder="erp_flat_lr", info=r["info_unif"], bal_acc=r["bal_acc"]))
            # (ii) our decoders on the same folds / subsamples
            rr = np.random.default_rng(seed + n)
            lps, lpo, ys = [], [], []
            F = Xp[:, :, ::SUB]
            Fs = S_only[:, :, ::SUB]
            lpf = lambda X: ss.sosfiltfilt(ss.butter(4, 12.0, "lowpass", fs=SF, output="sos"), X, axis=-1)
            F = lpf(Xp)[:, :, ::SUB].astype(np.float32)
            Fs = lpf(S_only)[:, :, ::SUB].astype(np.float32)
            for tr, te, *_ in folds:
                tr = np.asarray(tr, int)
                te = np.asarray(te, int)
                if n < len(tr):
                    tr = np.sort(rr.choice(tr, n, replace=False))
                P = stlda(F[tr], y[tr], F[te], 4)
                lps.append(np.log2(np.clip(P[np.arange(len(te)), y[te]], 1e-6, 1)))
                M = np.stack([Fs[y == k].mean(0) for k in range(4)])
                Pos = []
                for wr, cr in ((tr[0::2], tr[1::2]), (tr[1::2], tr[0::2])):   # D12: whitener / calibration halves
                    PM = _prewhite(M, kron_whitener(F[wr] - Fs[wr])).reshape(4, -1)
                    cM = 0.5 * (M.reshape(4, -1) * PM).sum(1)
                    Z = lambda X: X.reshape(len(X), -1) @ PM.T - cM
                    Str = Z(F[cr])
                    if amp == 0:
                        Str = Str + 1e-9 * rr.standard_normal(Str.shape)
                    Pos.append(_temp_proba(_temp_fit(Str, y[cr]), Z(F[te])))
                Po = np.mean(Pos, axis=0)
                lpo.append(np.log2(np.clip(Po[np.arange(len(te)), y[te]], 1e-6, 1)))
            rows.append(dict(part="ii_ours_same_data", subject=subject, amp=amp, n_total=n, decoder="stlda", info=float(np.concatenate(lps).mean() + 2)))
            rows.append(dict(part="ii_ours_same_data", subject=subject, amp=amp, n_total=n, decoder="oracle", info=float(np.concatenate(lpo).mean() + 2)))
    # (iii) substitution into our pipeline: ds8 noise pools of this subject, D3 topography/waveforms as 'sources'
    ctx = Ctx()
    load_noise_ctx("ds8", int(subject[-2:]), ctx)
    topo8 = topo  # same 8 channels (nearest SPEECH8), D3 topography
    L = int(round(0.4 * SF))
    Es = np.zeros((8, 8, NE), np.float32)   # 2 exemplars per class (one per pool), identical
    a0 = NP + int(round(0.8 * SF)) - L // 2
    for k in range(4):
        for j in range(2):
            Es[2 * k + j, :, a0: a0 + L] = topo8[:, None] * waves[k][None, :]
    lpf = lambda X: ss.sosfiltfilt(ss.butter(4, 12.0, "lowpass", fs=SF, output="sos"), X, axis=-1)
    Es = lpf(Es).astype(np.float32)
    y_src = np.repeat(np.arange(4), 2)
    pool = np.tile([True, False], 4)
    n_te = (len(ctx.Fn_test) // 4) * 4
    for amp in (0.0, 4.0, 8.0):
        for npc in (25, 50, 100):
            m = npc * 4
            if m > len(ctx.Fn_train):
                continue
            lab_tr, ex_tr, _ = _assign(1, None, 4, y_src, pool, m)
            lab_te, ex_te, _ = _assign(2, None, 4, y_src, ~pool, n_te)
            z0 = np.zeros(m, int)
            Ftr = ctx.Fn_train[:m] + amp * _sig_feats(Es, ex_tr, z0)
            Fte = ctx.Fn_test[:n_te] + amp * _sig_feats(Es, ex_te, np.zeros(n_te, int))
            P = stlda(Ftr, lab_tr, Fte, 4)
            rows.append(dict(part="iii_substituted", subject=subject, amp=amp, n_total=m, decoder="stlda", info=info_bits(P, lab_te, 4)[0]))
            Xtr = ctx.Bn_train[:m] + amp * _sig_feats(Es, ex_tr, z0, sub=1) if m <= len(ctx.Bn_train) else None
            if Xtr is not None:
                Xte = ctx.Bn_test[:n_te] + amp * _sig_feats(Es, ex_te, np.zeros(n_te, int), sub=1)
                from sdx import decoders
                mdl = decoders.make_decoder("flat_lr").fit(p.erp_feats(Xtr), lab_tr)
                P = mdl.predict_proba(p.erp_feats(Xte))
                rows.append(dict(part="iii_substituted", subject=subject, amp=amp, n_total=m, decoder="erp_flat_lr", info=info_bits(P, lab_te, 4)[0]))
    df = pd.DataFrame(rows)
    os.makedirs(f"{OUT}/c3", exist_ok=True)
    df.to_csv(f"{OUT}/c3/{subject}.csv", index=False)
    return dict(subject=subject, n=len(df))


def safe(fn, *a, **k):
    t0 = time.time()
    try:
        r = fn(*a, **k)
    except Exception as e:  # noqa: BLE001
        r = {"error": repr(e), "tb": traceback.format_exc()[-2500:]}
        print(r["tb"], flush=True)
    if isinstance(r, dict):
        r["args"] = [str(x) for x in a]
        r["secs"] = round(time.time() - t0, 1)
    return r
