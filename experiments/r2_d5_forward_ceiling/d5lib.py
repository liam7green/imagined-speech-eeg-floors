"""R2-D5 library: intracranial speech -> fsaverage forward models -> simulated EEG/MEG/OPM -> decoding.

All physics in SI internally; signals in microvolts (EEG, sEEG) or femtotesla (MEG).
Nothing here unpickles anything: .mat via scipy.io.loadmat (struct arrays of numbers), .nwb via h5py,
.npy with allow_pickle=False.
"""
from __future__ import annotations

import json
import os
import re

import numpy as np
import scipy.signal as ss

VOL = "/vol"
RAW = f"{VOL}/raw/verwoert2022/x/SingleWordProductionDutch-iBIDS"
SUBJ_DIR = f"{VOL}/raw/mne_subjects"
OUT = f"{VOL}/results/r2_d5"
SIGMA = 0.33          # S/m, grey-matter / brain conductivity used for the contact->dipole mapping
FS = 512.0            # simulation sampling rate (Hz)
H_CONTACT = 2.0e-3    # m, contact-to-generator distance assumed for grey-matter contacts
R_COH_HG = 4.0e-3     # m, high-gamma coherence radius (Muller 2016: decorrelation at ~4 mm)
A_SUB_HG = np.pi * R_COH_HG ** 2  # 0.50 cm^2 incoherent HG sub-patch
SPLIT_HZ = 40.0       # low/high split for the coherent vs (optionally) incoherent projection
FRAME_WIN, FRAME_SHIFT = 0.05, 0.01
N_MEL = 23
TRIAL_S = 3.0         # 2 s word + 1 s fixation


# ----------------------------------------------------------------------------- anatomy

def fsaverage_dir() -> str:
    import mne
    os.makedirs(SUBJ_DIR, exist_ok=True)
    return str(mne.datasets.fetch_fsaverage(subjects_dir=SUBJ_DIR, verbose=False))


def load_src():
    """fsaverage ico-5 source space (white surface) with per-source cortical area (m^2)."""
    import mne
    fs = fsaverage_dir()
    src = mne.read_source_spaces(f"{fs}/bem/fsaverage-ico-5-src.fif", verbose=False)
    mne.add_source_space_distances(src, dist_limit=0, verbose=False)
    for s in src:
        rr, tris = s["rr"], s["tris"]
        tri_area = 0.5 * np.linalg.norm(np.cross(rr[tris[:, 1]] - rr[tris[:, 0]], rr[tris[:, 2]] - rr[tris[:, 0]]), axis=1)
        v_area = np.zeros(len(rr))
        for k in range(3):
            np.add.at(v_area, tris[:, k], tri_area / 3.0)
        near = s["nearest"]
        area = np.zeros(len(rr))
        np.add.at(area, near, v_area)
        s["src_area"] = area[s["vertno"]]
    return src


def src_graph(s):
    """Sparse adjacency (Euclidean edge lengths) over the used vertices of one hemisphere."""
    import scipy.sparse as sp
    vno = s["vertno"]
    idx = -np.ones(len(s["rr"]), int)
    idx[vno] = np.arange(len(vno))
    t = idx[s["use_tris"]]
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    rr = s["rr"][vno]
    w = np.linalg.norm(rr[e[:, 0]] - rr[e[:, 1]], axis=1)
    g = sp.coo_matrix((w, (e[:, 0], e[:, 1])), shape=(len(vno), len(vno))).tocsr()
    return g.maximum(g.T)


def annot_labels(hemi: str, n_vert: int) -> np.ndarray:
    import nibabel.freesurfer as nfs
    fs = fsaverage_dir()
    lab, ctab, names = nfs.read_annot(f"{fs}/label/{hemi}.aparc.a2009s.annot")
    names = [n.decode() for n in names]
    out = np.array(["unknown"] * len(lab), dtype=object)
    ok = lab >= 0
    out[ok] = np.array(names, dtype=object)[lab[ok]]
    return out


def read_pial(sub: str):
    import scipy.io
    out = []
    for h in ("lh", "rh"):
        m = scipy.io.loadmat(f"{RAW}/derivatives/{sub}/{sub}_{h}_pial.mat")["cortex"]
        out.append(np.asarray(m["vert"][0, 0], float))
    return out


def fsaverage_pial():
    import nibabel.freesurfer as nfs
    fs = fsaverage_dir()
    return [nfs.read_geometry(f"{fs}/surf/{h}.pial")[0] for h in ("lh", "rh")]


def affine_icp(src_pts: np.ndarray, dst_pts: np.ndarray, n_iter: int = 40, seed: int = 0):
    """12-parameter affine mapping src_pts (native ACPC, mm) onto dst_pts (fsaverage, mm) by ICP."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    s = src_pts[rng.choice(len(src_pts), min(6000, len(src_pts)), replace=False)]
    tree = cKDTree(dst_pts)
    T = np.eye(4)
    T[:3, 3] = dst_pts.mean(0) - s.mean(0)
    for _ in range(n_iter):
        sp_ = s @ T[:3, :3].T + T[:3, 3]
        d, j = tree.query(sp_)
        keep = d < np.percentile(d, 95)
        A = np.c_[s[keep], np.ones(keep.sum())]
        M, *_ = np.linalg.lstsq(A, dst_pts[j[keep]], rcond=None)
        T = np.eye(4)
        T[:3, :3] = M[:3].T
        T[:3, 3] = M[3]
    sp_ = s @ T[:3, :3].T + T[:3, 3]
    d, _ = tree.query(sp_)
    return T, float(np.median(d))


# ----------------------------------------------------------------------------- data

def shaft(name: str) -> str:
    return re.sub(r"\d+$", "", name)


def load_subject(sub: str):
    """Returns dict with ieeg (T x ch, µV, 1024 Hz), names, labels, coords (mm, ACPC), audio, words."""
    import h5py
    import pandas as pd
    d = f"{RAW}/{sub}/ieeg"
    ch = pd.read_csv(f"{d}/{sub}_task-wordProduction_channels.tsv", sep="\t")
    el = pd.read_csv(f"{d}/{sub}_task-wordProduction_space-ACPC_electrodes.tsv", sep="\t").set_index("name")
    ev = pd.read_csv(f"{d}/{sub}_task-wordProduction_events.tsv", sep="\t")
    with h5py.File(f"{d}/{sub}_task-wordProduction_ieeg.nwb", "r") as h:
        x = h["acquisition/iEEG/data"][:].astype(np.float64)
        ts = h["acquisition/iEEG/timestamps"][:]
        audio = h["acquisition/Audio/data"][:].astype(np.float64)
        ta = h["acquisition/Audio/timestamps"][:]
    names = list(ch["name"])
    coords = np.array([el.loc[n, ["x", "y", "z"]].to_numpy(float) if n in el.index else [np.nan] * 3 for n in names])
    sr_a = (len(ta) - 1) / (ta[-1] - ta[0])
    return dict(ieeg=x, names=names, labels=list(ch["description"].astype(str)), coords=coords,
                sr=1024.0, audio=audio, sr_audio=float(sr_a), t0_offset=float(ta[0] - ts[0]), events=ev)


def preprocess_ieeg(x: np.ndarray, names, sr: float = 1024.0):
    """Shaft-wise common average reference, line-noise notches, 0.5 Hz high-pass, resample to FS."""
    x = x - np.median(x, axis=0, keepdims=True)
    sh = np.array([shaft(n) for n in names])
    for s in np.unique(sh):
        m = sh == s
        if m.sum() >= 3:
            x[:, m] -= x[:, m].mean(1, keepdims=True)
    for f0 in (50, 100, 150, 200, 250, 300, 350, 400, 450):
        b, a = ss.iirnotch(f0, 30.0, sr)
        x = ss.filtfilt(b, a, x, axis=0)
    sos = ss.butter(2, 0.5, "highpass", fs=sr, output="sos")
    x = ss.sosfiltfilt(sos, x, axis=0)
    x = ss.resample_poly(x, 1, int(round(sr / FS)), axis=0)
    return x.T.astype(np.float32)  # ch x T at FS


def split_bands(v: np.ndarray):
    lo = ss.sosfiltfilt(ss.butter(4, SPLIT_HZ, "lowpass", fs=FS, output="sos"), v, axis=-1)
    hi = v - lo
    return lo.astype(np.float32), hi.astype(np.float32)


# ----------------------------------------------------------------------------- audio / targets

def mel_filterbank(n_fft: int, sr: float, n_mel: int = N_MEL, fmin: float = 0.0, fmax: float | None = None):
    fmax = fmax or sr / 2
    hz2mel = lambda f: 2595 * np.log10(1 + f / 700.0)
    mel2hz = lambda m: 700 * (10 ** (m / 2595.0) - 1)
    pts = mel2hz(np.linspace(hz2mel(fmin), hz2mel(fmax), n_mel + 2))
    bins = np.fft.rfftfreq(n_fft, 1 / sr)
    fb = np.zeros((n_mel, len(bins)))
    for i in range(n_mel):
        l, c, r = pts[i], pts[i + 1], pts[i + 2]
        fb[i] = np.clip(np.minimum((bins - l) / (c - l + 1e-9), (r - bins) / (r - c + 1e-9)), 0, None)
    return fb


def n_frames(n_samples: int, sr: float) -> int:
    return int(np.floor((n_samples - FRAME_WIN * sr) / (FRAME_SHIFT * sr)))


def mel_spec(audio: np.ndarray, sr: float, nfr: int) -> np.ndarray:
    a = ss.resample_poly(audio, 1, 3) if sr > 40000 else audio
    sr2 = sr / 3 if sr > 40000 else sr
    W = int(round(FRAME_WIN * sr2))
    win = np.hanning(W + 1)[:-1]
    fb = mel_filterbank(W, sr2)
    out = np.zeros((nfr, N_MEL))
    for k in range(nfr):
        s0 = int(np.floor(k * FRAME_SHIFT * sr2))
        seg = a[s0:s0 + W]
        if len(seg) < W:
            seg = np.pad(seg, (0, W - len(seg)))
        out[k] = np.log(fb @ np.abs(np.fft.rfft(win * seg)) + 1e-6)
    return out


def frame_mean(x: np.ndarray, nfr: int, sr: float = FS) -> np.ndarray:
    """x: ch x T -> nfr x ch (mean in 50 ms windows every 10 ms) via cumulative sums."""
    W = int(round(FRAME_WIN * sr))
    starts = np.floor(np.arange(nfr) * FRAME_SHIFT * sr).astype(int)
    c = np.concatenate([np.zeros((x.shape[0], 1)), np.cumsum(x, axis=1, dtype=np.float64)], axis=1)
    return ((c[:, starts + W] - c[:, starts]) / W).T.astype(np.float32)


def features(x: np.ndarray, nfr: int) -> dict:
    """x: ch x T at FS -> {'hg': nfr x ch, 'lf': nfr x ch}. HG = 70-170 Hz Hilbert envelope; LF = 0.5-12 Hz signal."""
    sos_hg = ss.butter(4, [70, 170], "bandpass", fs=FS, output="sos")
    h = ss.sosfiltfilt(sos_hg, x, axis=1)
    import scipy.fft as sfft
    n = sfft.next_fast_len(h.shape[1])
    env = np.abs(ss.hilbert(h, N=n, axis=1)[:, : h.shape[1]])
    sos_lf = ss.butter(4, [0.5, 12], "bandpass", fs=FS, output="sos")
    lf = ss.sosfiltfilt(sos_lf, x, axis=1)
    return {"hg": np.log(frame_mean(env, nfr) + 1e-12), "lf": frame_mean(lf, nfr)}


def stack(F: np.ndarray, order: int = 4, step: int = 5) -> np.ndarray:
    n = F.shape[0]
    pad = order * step
    P = np.pad(F, ((pad, pad), (0, 0)), mode="edge")
    return np.concatenate([P[pad + o * step: pad + o * step + n] for o in range(-order, order + 1)], axis=1)


# ----------------------------------------------------------------------------- decoding

def trial_frames(onsets_s: np.ndarray, nfr: int):
    """Frame -> trial index (word k from its onset to the next word onset)."""
    t = np.arange(nfr) * FRAME_SHIFT + FRAME_WIN / 2
    return np.clip(np.searchsorted(onsets_s, t, side="right") - 1, 0, len(onsets_s) - 1)


def decode(feats: dict, mel: np.ndarray, onsets_s: np.ndarray, fsets=("both",), n_folds: int = 5,
           n_pc: int = 150, n_spatial: int = 100, gap_s: float = 0.5, seed: int = 0) -> dict:
    """Contiguous trial-block CV; per fold: spatial PCA (if > n_spatial channels, fitted on training frames),
    +-200 ms context stacking, z-score, PCA(n_pc), RidgeCV -> 23 log-mel bins; then word identification.
    Every fitted step uses training frames only (test block +- gap_s excluded from training)."""
    from sklearn.decomposition import PCA
    from sklearn.linear_model import RidgeCV
    nfr = mel.shape[0]
    tr_of = trial_frames(onsets_s, nfr)
    n_tr = len(onsets_s)
    fold_of_trial = np.minimum((np.arange(n_tr) * n_folds) // n_tr, n_folds - 1)
    fold = fold_of_trial[tr_of]
    t = np.arange(nfr) * FRAME_SHIFT
    out = {}
    for fs_ in fsets:
        parts = ["hg", "lf"] if fs_ == "both" else [fs_]
        pred = np.zeros_like(mel)
        for k in range(n_folds):
            te = fold == k
            lo, hi = t[te].min() - gap_s, t[te].max() + gap_s
            trn = (~te) & ((t < lo) | (t > hi))
            blocks = []
            for part in parts:
                F = feats[part]
                mu, sd = F[trn].mean(0), F[trn].std(0) + 1e-8
                F = (F - mu) / sd
                if F.shape[1] > n_spatial:
                    sp = PCA(n_spatial, random_state=seed, svd_solver="randomized").fit(F[trn][::2])
                    F = sp.transform(F).astype(np.float32)
                blocks.append(stack(F))
            X = np.concatenate(blocks, axis=1)
            mu, sd = X[trn].mean(0), X[trn].std(0) + 1e-8
            Xtr = (X[trn] - mu) / sd
            Xte = (X[te] - mu) / sd
            ncomp = min(n_pc, Xtr.shape[1])
            if ncomp < Xtr.shape[1]:
                pca = PCA(ncomp, random_state=seed, svd_solver="randomized").fit(Xtr[::2])
                Xtr, Xte = pca.transform(Xtr), pca.transform(Xte)
            ym, ys = mel[trn].mean(0), mel[trn].std(0) + 1e-8
            r = RidgeCV(alphas=np.logspace(-1, 6, 15)).fit(Xtr, (mel[trn] - ym) / ys)
            pred[te] = r.predict(Xte) * ys + ym
        out[fs_] = score_predictions(pred, mel, onsets_s, fold_of_trial)
    return out


def _pearson_rows(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    A = A - A.mean(1, keepdims=True)
    B = B - B.mean(1, keepdims=True)
    A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-12
    B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-12
    return A @ B.T


def _fit_beta(S: np.ndarray) -> float:
    """Temperature for softmax over candidates (true = diagonal), maximizing mean log-lik."""
    from scipy.optimize import minimize_scalar
    def nll(lb):
        b = np.exp(lb)
        z = b * S
        z = z - z.max(1, keepdims=True)
        return -np.mean(np.diag(z) - np.log(np.exp(z).sum(1)))
    r = minimize_scalar(nll, bounds=(-3, 6), method="bounded")
    return float(np.exp(r.x))


def identification(S: np.ndarray, fold_of_trial: np.ndarray) -> dict:
    """S[i, j] = similarity of trial i's prediction to candidate j's true template (all n candidates).
    beta is fitted on the other folds' trials (rows) only. Bits vs uniform prior over n candidates."""
    n = S.shape[0]
    logp = np.zeros(n)
    rank = np.zeros(n)
    for k in np.unique(fold_of_trial):
        te = fold_of_trial == k
        b = _fit_beta(S[~te][:, :]) if (~te).sum() > 3 else 1.0
        z = b * S[te]
        z = z - z.max(1, keepdims=True)
        lp = z - np.log(np.exp(z).sum(1, keepdims=True))
        idx = np.nonzero(te)[0]
        logp[te] = lp[np.arange(len(idx)), idx]
    for i in range(n):
        rank[i] = (S[i] > S[i, i]).sum()
    bits = np.log2(n) + logp / np.log(2)
    return {"bits": float(bits.mean()), "bits_per_trial": bits, "acc": float(np.mean(rank == 0)),
            "top5": float(np.mean(rank < 5)), "median_rank": float(np.median(rank))}


def score_predictions(pred: np.ndarray, mel: np.ndarray, onsets_s: np.ndarray, fold_of_trial: np.ndarray, win_s=(0.0, 2.0)) -> dict:
    from sklearn.metrics import roc_auc_score
    nfr = mel.shape[0]
    r_bins = [np.corrcoef(pred[:, b], mel[:, b])[0, 1] for b in range(mel.shape[1])]
    energy = mel.mean(1)
    thr = np.percentile(energy, 10) + 0.5 * (np.percentile(energy, 90) - np.percentile(energy, 10))
    vad = energy > thr
    auc = roc_auc_score(vad, pred.mean(1)) if 0 < vad.mean() < 1 else np.nan
    r_env = float(np.corrcoef(pred.mean(1), energy)[0, 1])
    r_speech = float(np.nanmean([np.corrcoef(pred[vad, b], mel[vad, b])[0, 1] for b in range(mel.shape[1])]))
    # spectral shape within speech frames (per-frame mean removed => loudness removed)
    pc, mc = pred[vad] - pred[vad].mean(1, keepdims=True), mel[vad] - mel[vad].mean(1, keepdims=True)
    r_shape = float(np.nanmean([np.corrcoef(pc[:, b], mc[:, b])[0, 1] for b in range(mel.shape[1])]))
    # standardize per bin (global stats of true mel) for template matching
    mu, sd = mel.mean(0), mel.std(0) + 1e-8
    Z, P = (mel - mu) / sd, (pred - mu) / sd
    w0, w1 = int(win_s[0] / FRAME_SHIFT), int(win_s[1] / FRAME_SHIFT)
    st = np.round(onsets_s / FRAME_SHIFT).astype(int)
    ok = st + w1 <= nfr
    st, fot = st[ok], fold_of_trial[ok]
    T_true = np.stack([Z[s + w0: s + w1].ravel() for s in st])
    T_pred = np.stack([P[s + w0: s + w1].ravel() for s in st])
    full = identification(_pearson_rows(T_pred, T_true), fot)
    # spectral-shape only: mean over the candidate's own speech frames (timing removed)
    sp_true, sp_pred = [], []
    for s in st:
        m = vad[s + w0: s + w1]
        if m.sum() < 5:
            m = np.ones_like(m)
        sp_true.append(Z[s + w0: s + w1][m].mean(0))
        sp_pred.append(P[s + w0: s + w1][m].mean(0))
    sp_true, sp_pred = np.array(sp_true), np.array(sp_pred)
    sp_true = (sp_true - sp_true.mean(0)) / (sp_true.std(0) + 1e-8)
    sp_pred = (sp_pred - sp_pred.mean(0)) / (sp_pred.std(0) + 1e-8)
    spec = identification(_pearson_rows(sp_pred, sp_true), fot)
    # null: shuffled templates
    rng = np.random.default_rng(0)
    perm = rng.permutation(len(st))
    null = identification(_pearson_rows(T_pred, T_true[perm]), fot)
    return {"r_mel": float(np.nanmean(r_bins)), "speech_auc": float(auc), "n_trials": int(len(st)),
            "r_env": r_env, "r_speech": r_speech, "r_shape": r_shape,
            "id_full_bits": full["bits"], "id_full_acc": full["acc"], "id_full_top5": full["top5"],
            "id_full_rank": full["median_rank"], "id_spec_bits": spec["bits"], "id_spec_acc": spec["acc"],
            "id_spec_top5": spec["top5"], "id_null_bits": null["bits"],
            "_bits_full": full["bits_per_trial"].astype(np.float32), "_bits_spec": spec["bits_per_trial"].astype(np.float32)}


# ----------------------------------------------------------------------------- source mapping

def disk_factor(h: float, R: float) -> float:
    """Fraction of the infinite-sheet potential m/(2 sigma) seen on-axis at height h above a disk of radius R."""
    return 1.0 - h / np.sqrt(h * h + R * R)


def patches_for_contacts(src, vtx, area_m2: float, max_r: float = 0.05):
    """Grow geodesic patches of target area around each contact's centre vertex; resolve overlaps by
    nearest contact (Voronoi). vtx: list of (hemi, src_index). Returns list of (hemi, idx array, areas)."""
    from scipy.sparse.csgraph import dijkstra
    res = []
    dist_maps = []
    for h, j in vtx:
        s = src[h]
        g = s["_graph"]
        d = dijkstra(g, indices=j, limit=max_r)
        order = np.argsort(d)
        order = order[np.isfinite(d[order])]
        cum = np.cumsum(s["src_area"][order])
        n = int(np.searchsorted(cum, area_m2) + 1)
        sel = order[:n]
        dm = np.full(len(d), np.inf)
        dm[sel] = d[sel]
        dist_maps.append((h, dm))
    for i, (h, dm) in enumerate(dist_maps):
        keep = np.isfinite(dm)
        for k, (h2, dm2) in enumerate(dist_maps):
            if k != i and h2 == h:
                keep &= ~(dm2 < dm)
        idx = np.nonzero(keep)[0]
        res.append((h, idx, src[h]["src_area"][idx]))
    return res


def subpatches(src, h, idx, a_sub: float, centre: int, seed: int = 0):
    """Partition a patch into ~a_sub m^2 clusters (k-means on coordinates). Cluster 0 holds the centre."""
    from scipy.cluster.vq import kmeans2
    areas = src[h]["src_area"][idx]
    k = int(max(1, np.ceil(areas.sum() / a_sub)))
    if k == 1 or len(idx) <= k:
        return [idx]
    rr = src[h]["rr"][src[h]["vertno"][idx]]
    _, lab = kmeans2(rr, k, minit="++", seed=seed)
    groups = [idx[lab == c] for c in np.unique(lab)]
    c0 = [gi for gi, g in enumerate(groups) if centre in g]
    if c0:
        groups.insert(0, groups.pop(c0[0]))
    return groups


# ----------------------------------------------------------------------------- noise

def colored_noise(n: int, T: int, psd_fn, rng, fs: float = FS) -> np.ndarray:
    """n x T Gaussian noise with one-sided PSD psd_fn(f) (units^2/Hz)."""
    f = np.fft.rfftfreq(T, 1 / fs)
    amp = np.sqrt(np.maximum(psd_fn(f), 0) * fs / 2.0)
    amp[0] = 0
    out = np.empty((n, T), np.float32)
    for i0 in range(0, n, 32):
        i1 = min(n, i0 + 32)
        W = rng.standard_normal((i1 - i0, len(f))) + 1j * rng.standard_normal((i1 - i0, len(f)))
        out[i0:i1] = np.fft.irfft(W * amp / np.sqrt(2) * np.sqrt(T), n=T, axis=1) / np.sqrt(1.0)
    return out


def white_check():
    rng = np.random.default_rng(0)
    x = colored_noise(4, 2 ** 16, lambda f: np.ones_like(f) * 2.0, rng)
    f, p = ss.welch(x, FS, nperseg=1024)
    return float(np.median(p[:, 5:-5]))  # should be ~2.0


def pink_psd(chi: float, f_ref: float = 10.0):
    return lambda f: np.where(f > 0.3, (np.maximum(f, 0.3) / f_ref) ** (-chi), 0.0)


def brain_psd(chi: float, chi2: float, f_knee: float, f_ref: float = 10.0):
    """Unit (1 at f_ref) background spectrum: (f/f_ref)^-chi up to f_knee, then steeper (f/f_knee)^-chi2."""
    def fn(f):
        f = np.maximum(f, 0.3)
        lo = (f / f_ref) ** (-chi)
        hi = (f_knee / f_ref) ** (-chi) * (f / f_knee) ** (-chi2)
        return np.where(f <= f_knee, lo, hi)
    return fn


def alpha_psd(f0: float, bw: float):
    return lambda f: np.exp(-0.5 * ((f - f0) / bw) ** 2)


def emg_psd(f):
    """Unit EMG spectrum: flat 20-250 Hz with smooth high-pass at 20 Hz (Muthukumaraswamy 2013 range)."""
    return 1.0 / (1.0 + (20.0 / np.maximum(f, 1e-3)) ** 4)


def sqrtm_psd(C: np.ndarray) -> np.ndarray:
    w, V = np.linalg.eigh((C + C.T) / 2)
    return (V * np.sqrt(np.clip(w, 0, None))) @ V.T


# ----------------------------------------------------------------------------- sensor configurations

SPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]
CONFIGS = {
    "eeg8": dict(kind="eeg", montage="standard_1005", picks=SPEECH8, ref=["A1", "A2"]),
    "eeg32": dict(kind="eeg", montage="biosemi32"),
    "eeg64": dict(kind="eeg", montage="biosemi64"),
    "eeg128": dict(kind="eeg", montage="biosemi128"),
    "eeg256": dict(kind="eeg", montage="GSN-HydroCel-256"),
    "squid102": dict(kind="meg", n=102, standoff=0.025, triax=False),
    "opm64": dict(kind="meg", n=64, standoff=0.0065, triax=False),
    "opm128": dict(kind="meg", n=128, standoff=0.0065, triax=False),
    "opm128x3": dict(kind="meg", n=128, standoff=0.0065, triax=True),
}


def eeg_info(cfg):
    import mne
    mont = mne.channels.make_standard_montage(cfg["montage"])
    names = list(mont.ch_names)
    if "picks" in cfg:
        ref = [r for r in cfg["ref"] if r in names] or ["TP9", "TP10"]
        names = list(cfg["picks"]) + ref
        cfg["ref"] = ref
    info = mne.create_info(names, FS, "eeg")
    info.set_montage(mont, on_missing="raise")
    return info


def scalp_surface():
    import mne
    from mne.io.constants import FIFF
    fs = fsaverage_dir()
    surfs = mne.read_bem_surfaces(f"{fs}/bem/fsaverage-5120-5120-5120-bem.fif", verbose=False)
    head = [s for s in surfs if s["id"] == FIFF.FIFFV_BEM_SURF_ID_HEAD][0]
    fids = mne.io.read_fiducials(f"{fs}/bem/fsaverage-fiducials.fif")[0]
    fid = {d["ident"]: d["r"] for d in fids}
    return head["rr"], head["nn"], fid


def helmet_sites(n: int, standoff: float):
    from mne.io.constants import FIFF
    rr, nn, fid = scalp_surface()
    lpa, nas = fid[FIFF.FIFFV_POINT_LPA], fid[FIFF.FIFFV_POINT_NASION]
    ok = (rr[:, 2] > lpa[2] - 0.015) & ~((rr[:, 1] > nas[1] - 0.035) & (rr[:, 2] < nas[2] + 0.025))
    cand, cn = rr[ok], nn[ok]
    sel = [int(np.argmax(cand[:, 2]))]
    d = np.linalg.norm(cand - cand[sel[0]], axis=1)
    for _ in range(n - 1):
        k = int(np.argmax(d))
        sel.append(k)
        d = np.minimum(d, np.linalg.norm(cand - cand[k], axis=1))
    pos, ori = cand[sel], cn[sel]
    ori = ori / np.linalg.norm(ori, axis=1, keepdims=True)
    out_sign = np.sign(np.sum(ori * (pos - rr.mean(0)), axis=1))
    ori = ori * np.where(out_sign == 0, 1, out_sign)[:, None]   # force outward normals
    pos = pos + standoff * ori
    # MRI (surface RAS) -> head coordinates of the fsaverage 'trans'
    import mne
    t = mne.read_trans(f"{fsaverage_dir()}/bem/fsaverage-trans.fif")
    if t["from"] != mne.io.constants.FIFF.FIFFV_COORD_MRI:
        t = mne.transforms.invert_transform(t)
    pos = mne.transforms.apply_trans(t, pos)
    ori = ori @ t["trans"][:3, :3].T
    return pos, ori


def meg_info(cfg):
    import mne
    from mne.io.constants import FIFF
    pos, ori = helmet_sites(cfg["n"], cfg["standoff"])
    chans = []
    for i, (p, ez) in enumerate(zip(pos, ori)):
        a = np.array([1.0, 0, 0]) if abs(ez[0]) < 0.9 else np.array([0, 1.0, 0])
        ex = np.cross(a, ez); ex /= np.linalg.norm(ex)
        ey = np.cross(ez, ex)
        axes = [(ez, ex, ey, "z")] + ([(ex, ey, ez, "x"), (ey, ez, ex, "y")] if cfg["triax"] else [])
        for o, u, w, tag in axes:
            chans.append((f"M{i:03d}{tag}", p, u, w, o))
    info = mne.create_info([c[0] for c in chans], FS, "mag")
    with info._unlock():
        for ch, (_, p, u, w, o) in zip(info["chs"], chans):
            ch["loc"] = np.r_[p, u, w, o].astype(float)
            ch["coil_type"] = FIFF.FIFFV_COIL_POINT_MAGNETOMETER
            ch["coord_frame"] = FIFF.FIFFV_COORD_DEVICE
        info["dev_head_t"] = mne.transforms.Transform("meg", "head", np.eye(4))
    return info


def build_forward(name: str, src=None):
    """Fixed-orientation (cortical normal) gain on all 20484 fsaverage ico-5 sources. Returns G, meta."""
    import mne
    cfg = dict(CONFIGS[name])
    fs = fsaverage_dir()
    src = src or mne.read_source_spaces(f"{fs}/bem/fsaverage-ico-5-src.fif", verbose=False)
    bem = f"{fs}/bem/fsaverage-5120-5120-5120-bem-sol.fif"
    info = eeg_info(cfg) if cfg["kind"] == "eeg" else meg_info(cfg)
    fwd = mne.make_forward_solution(info, trans="fsaverage", src=src, bem=bem, eeg=cfg["kind"] == "eeg",
                                    meg=cfg["kind"] == "meg", mindist=0.0, n_jobs=4, verbose=False)
    fwd = mne.convert_forward_solution(fwd, surf_ori=True, force_fixed=True, use_cps=False, verbose=False)
    nv = [len(s["vertno"]) for s in src]
    G = np.zeros((fwd["sol"]["data"].shape[0], sum(nv)), np.float32)
    col = 0
    for h, s in enumerate(fwd["src"]):
        full_idx = np.searchsorted(src[h]["vertno"], s["vertno"]) + (0 if h == 0 else nv[0])
        G[:, full_idx] = fwd["sol"]["data"][:, col: col + len(s["vertno"])]
        col += len(s["vertno"])
    pos = np.array([c["loc"][:3] for c in fwd["info"]["chs"]])
    meta = dict(name=name, kind=cfg["kind"], ch_names=fwd["info"]["ch_names"], pos=pos.tolist(),
                ref=cfg.get("ref"), n_src_used=int(sum(len(s["vertno"]) for s in fwd["src"])))
    return G, meta


def load_forward(name: str):
    G = np.load(f"{OUT}/fwd/G_{name}.npy", allow_pickle=False)
    meta = json.load(open(f"{OUT}/fwd/G_{name}.json"))
    return G, meta


def reference_matrix(meta) -> np.ndarray:
    """Linear re-referencing operator R (n_out x n_ch): EEG average or ear reference; identity for MEG."""
    n = len(meta["ch_names"])
    if meta["kind"] != "eeg":
        return np.eye(n, dtype=np.float32)
    if meta.get("ref"):
        ref_idx = [meta["ch_names"].index(r) for r in meta["ref"]]
        keep = [i for i in range(n) if i not in ref_idx]
        R = np.zeros((len(keep), n), np.float32)
        for o, i in enumerate(keep):
            R[o, i] = 1.0
            R[o, ref_idx] -= 1.0 / len(ref_idx)
        return R
    return (np.eye(n) - 1.0 / n).astype(np.float32)


def kernel_cov(src, GA_h: list, sigma_k: float, mask=None) -> np.ndarray:
    """Sensor covariance of a smooth dipole-density field: sum_h GA_h K_h GA_h^T, K = exp(-d^2/2s^2)
    over 3-D distance between sources within a hemisphere (unit density variance)."""
    from scipy.spatial.distance import cdist
    C = 0
    for h, GA in enumerate(GA_h):
        rr = src[h]["rr"][src[h]["vertno"]]
        m = np.ones(len(rr), bool) if mask is None else mask[h]
        rrm, GAm = rr[m], GA[:, m]
        acc = np.zeros((GA.shape[0], GA.shape[0]))
        for i0 in range(0, len(rrm), 2048):
            K = np.exp(-cdist(rrm[i0:i0 + 2048], rrm) ** 2 / (2 * sigma_k ** 2))
            acc += GAm[:, i0:i0 + 2048] @ (K @ GAm.T)
        C = C + acc
    return C


# ----------------------------------------------------------------------------- simulation

NOISE = {  # sensor white-noise PSD (unit^2/Hz) and EMG power factor per level
    "low": {"eeg": 0.5 ** 2 / 100.0, "squid": 3.0 ** 2, "opm": 10.0 ** 2, "emg": 0.05},
    "real": {"eeg": 1.5 ** 2 / 100.0, "squid": 5.0 ** 2, "opm": 15.0 ** 2, "emg": 1.0},
}


def sensor_family(name: str) -> str:
    return "eeg" if name.startswith("eeg") else ("squid" if name.startswith("squid") else "opm")


def make_noise(name: str, level: str, T: int, params: dict, rng) -> tuple[np.ndarray, dict]:
    """Unreferenced noise n_ch x T (µV or fT): brain background (smooth 1/f field + posterior alpha),
    EMG (EEG only, independent per electrode, real-data spatial map) and white sensor noise."""
    Cbg = np.load(f"{OUT}/fwd/Cbg_{name}.npy", allow_pickle=False)
    Ca = np.load(f"{OUT}/fwd/Calpha_{name}.npy", allow_pickle=False)
    n = Cbg.shape[0]
    fam = sensor_family(name)
    N = (sqrtm_psd(Cbg).astype(np.float32) @ colored_noise(n, T, brain_psd(params["chi"], params["chi2"], params["f_knee"]), rng))
    N += sqrtm_psd(Ca).astype(np.float32) @ colored_noise(n, T, alpha_psd(params["alpha_f0"], params["alpha_bw"]), rng)
    comp = {"brain_psd10_median": float(np.median(np.diag(Cbg)))}
    if fam == "eeg":
        emg = np.load(f"{OUT}/fwd/emg_{name}.npy", allow_pickle=False) * NOISE[level]["emg"]
        N += np.sqrt(emg)[:, None].astype(np.float32) * colored_noise(n, T, emg_psd, rng)
        comp["emg_psd_median"] = float(np.median(emg))
    N += np.float32(np.sqrt(NOISE[level][fam] * FS / 2.0)) * rng.standard_normal((n, T)).astype(np.float32)
    comp["sensor_psd"] = NOISE[level][fam]
    return N, comp


def contact_gains(G, src, cells, vtx, f_fac: float, unit_g: float):
    """Sum of fixed-orientation gains over each contact's patch, weighted by area and 2*sigma/f."""
    nv0 = len(src[0]["vertno"])
    out = np.zeros((G.shape[0], len(cells)), np.float64)
    for i, (h, idx, areas) in enumerate(cells):
        cols = idx + (0 if h == 0 else nv0)
        out[:, i] = G[:, cols].astype(np.float64) @ areas
    return out * (2 * SIGMA / f_fac) * unit_g


def hg_carriers(n: int, T: int, rng) -> np.ndarray:
    """Unit-amplitude random-phase carriers in 40-250 Hz: cos(angle(hilbert(band-limited noise)))."""
    w = rng.standard_normal((n, T))
    w = ss.sosfiltfilt(ss.butter(4, [SPLIT_HZ, 240], "bandpass", fs=FS, output="sos"), w, axis=1)
    return np.cos(np.angle(ss.hilbert(w, axis=1))).astype(np.float32)
