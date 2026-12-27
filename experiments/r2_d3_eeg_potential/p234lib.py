"""P2 (planted-signal sensitivity + real learning curves), P3 (low-frequency phase / PAC features),
P4 (representational transfer with phase-preserving features). Runs inside the Modal image.
Pre-registration: see the manuscript, Methods.2-0.4. Reuses Round-1 loaders from experiments/x2_confounds/x2lib.py
(copied into the image read-only)."""

from __future__ import annotations

import json
import os
import time
import traceback

import numpy as np
import pandas as pd

OUT = "/vol/results/r2_d3_eeg_potential"
SF = 125.0
DS = "ds003626"
CONDS = ["overt", "imagined", "visual_imagery"]
DS_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 11)]
FEIS_SUBJECTS = [f"{i:02d}" for i in range(1, 22)]
KARA_SUBJECTS = ["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18", "MM19", "MM20", "MM21", "P02"]
UGR_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 16)]
PHONEMIC = ["iy", "uw", "piy", "tiy", "diy", "m", "n"]
VOWELS = ["A", "E", "I", "O", "U"]
EXG3 = ["name:HEOG", "name:VEOG", "name:EMG_lip"]


def _x2():
    import sys

    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    import x2lib

    return x2lib


# ============================================================================ features
def _sos(band, sf):
    from scipy.signal import butter

    lo, hi = band
    return butter(4, [lo, hi], "bandpass", fs=sf, output="sos")


def _analytic(X, sf, band):
    from scipy.signal import hilbert, sosfiltfilt

    return hilbert(sosfiltfilt(_sos(band, sf), X, axis=-1), axis=-1)


def _crop_idx(times, win):
    return np.flatnonzero((times >= win[0] - 1e-9) & (times < win[1] - 1e-9))


def features(X, sf, times, win, kinds):
    """X [n, ch, t] full epoch (broadband >= 0.5-50 Hz). Returns dict kind -> [n, d] (label-free, per trial)."""
    from scipy.signal import butter, sosfiltfilt

    idx = _crop_idx(times, win)
    sub = idx[np.round(np.arange(0, len(idx), sf / 10.0)).astype(int).clip(0, len(idx) - 1)]
    out = {}
    need_a = {"lfphase", "pac", "lfpow"} & set(kinds)
    A = {}
    if need_a:
        for b in ((1, 4), (4, 8)):
            A[b] = _analytic(X, sf, b)
    if "lfphase" in kinds:
        f = []
        for b in ((1, 4), (4, 8)):
            ph = np.angle(A[b][:, :, sub])
            f += [np.cos(ph), np.sin(ph)]
        out["lfphase"] = np.concatenate([x.reshape(len(X), -1) for x in f], 1)
    if "pac" in kinds:
        f = []
        for pb, ab in (((4, 8), (30, 45)), ((1, 4), (13, 30))):
            amp = np.abs(_analytic(X, sf, ab))[:, :, idx]
            ph = np.angle(A[pb][:, :, idx])
            mvl = (amp * np.exp(1j * ph)).mean(-1) / (amp.mean(-1) + 1e-12)
            f += [mvl.real, mvl.imag]
        out["pac"] = np.concatenate(f, 1)
    if "lfpow" in kinds:
        out["lfpow"] = np.concatenate([np.log((np.abs(A[b][:, :, idx]) ** 2).mean(-1) + 1e-12) for b in ((1, 4), (4, 8))], 1)
    if "erp" in kinds:
        lp = sosfiltfilt(butter(4, 8.0, "lowpass", fs=sf, output="sos"), X, axis=-1)
        sub20 = idx[np.round(np.arange(0, len(idx), sf / 20.0)).astype(int).clip(0, len(idx) - 1)]
        out["erp"] = lp[:, :, sub20].reshape(len(X), -1)
    if "combo" in kinds:
        out["combo"] = np.concatenate([out[k] for k in ("lfphase", "pac", "lfpow")], 1)
    if "erp_lfphase" in kinds:
        out["erp_lfphase"] = np.concatenate([out["erp"], out["lfphase"]], 1)
    return {k: np.ascontiguousarray(v, dtype=np.float32) for k, v in out.items() if k in kinds}


# ============================================================================ scoring
def conservative(preds: pd.DataFrame, K: int) -> dict:
    from sdx import evaluate

    s = evaluate.pooled_scores(preds)
    P = evaluate.proba_matrix(preds)
    y = preds["y_true"].to_numpy(int)
    pt = np.clip(P[np.arange(len(y)), y], 1e-6, 1)
    info_unif = float(np.mean(np.log2(pt)) + np.log2(K))
    return {"n": int(len(y)), "bal_acc": float(s["bal_acc"]), "acc": float(s["acc"]), "info_prior": float(s["info_bits"]),
            "info_unif": info_unif, "info": float(min(s["info_bits"], info_unif))}


def cv(F, y, trials, folds, K, dec="flat_lr", sfreq=None, check=True):
    from sdx import decoders, evaluate

    model = decoders.decoder_factory(dec, sfreq)
    _, preds = evaluate.cross_validate(model, F, y, trials, folds, n_classes=K, check=check)
    return conservative(preds, K)


def transfer(Ftr, Fte, y, trials, folds, K, tr_mask, te_mask, dec="flat_lr", sfreq=None):
    s, preds = _x2().run_transfer(Ftr, Fte, y, trials, folds, dec, sfreq, K, tr_mask=tr_mask, te_mask=te_mask)
    return conservative(preds, K)


class Rows:
    def __init__(self, kind, dataset, subject):
        self.rows, self.kind, self.dataset, self.subject = [], kind, dataset, subject

    def add(self, fn, **keys):
        t0 = time.time()
        try:
            r = fn()
            err = ""
        except Exception as e:  # noqa: BLE001
            r, err = {}, f"{e!r} | {traceback.format_exc()[-600:]}"
        self.rows.append({"kind": self.kind, "dataset": self.dataset, "subject": self.subject, **keys, **r,
                          "error": err, "seconds": round(time.time() - t0, 1)})
        print(self.subject, keys, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, err[:200], flush=True)

    def flush(self, tag):
        os.makedirs(f"{OUT}/{self.kind}", exist_ok=True)
        pd.DataFrame(self.rows).to_csv(f"{OUT}/{self.kind}/{self.dataset}_{self.subject}_{tag}.csv", index=False)
        return {"subject": self.subject, "dataset": self.dataset, "kind": self.kind, "n_rows": len(self.rows),
                "n_err": int(sum(bool(r.get("error")) for r in self.rows))}


# ============================================================================ P2: planted signals
def _topo(D, centre, chans, sigma=40.0, U=None):
    g = np.exp(-(D[centre, chans] ** 2) / (2 * sigma**2))
    if U is not None:  # keep only the part inside the data's retained (non-ICA-removed) subspace
        g = U @ (U.T @ g)
    return g / np.abs(g).max()


def signal_subspace(X, rel=1e-4):
    C = np.einsum("nct,ndt->cd", X, X) / (X.shape[0] * X.shape[2])
    w, V = np.linalg.eigh(C)
    return V[:, w > rel * w.max()], int((w > rel * w.max()).sum())


def erp_feats(X, sf=SF):
    from scipy.signal import butter, sosfiltfilt

    lp = sosfiltfilt(butter(4, 8.0, "lowpass", fs=sf, output="sos"), X, axis=-1)
    idx = np.round(np.arange(0, X.shape[-1], sf / 20.0)).astype(int).clip(0, X.shape[-1] - 1)
    return np.ascontiguousarray(lp[:, :, idx].reshape(len(X), -1), np.float32)


def _waveform(rng, sf, dur=0.4):
    t = np.arange(int(round(dur * sf))) / sf
    w = sum(np.sin(2 * np.pi * rng.uniform(2, 8) * t + rng.uniform(0, 2 * np.pi)) for _ in range(3)) * np.hanning(len(t))
    return w / np.abs(w).max()


def plant_evoked(Xn, y, sf, topo, waves, amp, jitter, rng, centre_s=0.8):
    X = Xn.copy()
    n, C, T = X.shape
    L = len(waves[0])
    for i in range(n):
        s = 0.0
        if jitter > 0:
            s = float(np.clip(rng.normal(0, jitter), -2 * jitter, 2 * jitter))
        a = int(round((centre_s + s) * sf)) - L // 2
        a = int(np.clip(a, 0, T - L))
        X[i, :, a : a + L] += amp * topo[:, None] * waves[y[i]][None, :]
    return X


def plant_induced(Xn, y, sf, topos, amp, rng):
    from scipy.signal import sosfiltfilt

    X = Xn.copy()
    n, C, T = X.shape
    sos = _sos((8, 30), sf)
    src = sosfiltfilt(sos, rng.standard_normal((n, T + 200)), axis=-1)[:, 100:-100]
    src /= src.std()
    for i in range(n):
        X[i] += amp * topos[y[i]][:, None] * src[i][None, :]
    return X


def subsample_cv(X, y, trials, folds, K, dec, n_train, rng, sfreq=SF):
    if dec == "erp_flat_lr":  # 8-Hz low-passed waveform at 20 Hz -> flat_lr (better calibrated than erp_slda)
        X, dec, sfreq = erp_feats(X, sfreq), "flat_lr", None
    """CV where each training fold is randomly subsampled to n_train rows (chronological order kept)."""
    from sdx import decoders, evaluate
    from sdx import splits as sp

    fp = evaluate.as_fit_predict(decoders.decoder_factory(dec, sfreq), K)
    ll, hits, ys, preds = [], [], [], []
    for tr, te, *_ in folds:
        tr = np.asarray(tr, int)
        te = np.asarray(te, int)
        if n_train is not None and n_train < len(tr):
            tr = np.sort(rng.choice(tr, n_train, replace=False))
        sp.check_split(trials, tr, te)
        P = fp(X[tr], y[tr], X[te])
        pt = np.clip(P[np.arange(len(te)), y[te]], 1e-6, 1)
        ll.append(np.log2(pt))
        hits.append(P.argmax(1) == y[te])
        ys.append(y[te])
    ll, hits, ys = np.concatenate(ll), np.concatenate(hits), np.concatenate(ys)
    bal = float(np.mean([hits[ys == k].mean() for k in np.unique(ys)]))
    return {"info_unif": float(ll.mean() + np.log2(K)), "bal_acc": bal, "n_test": int(len(ys))}


def p2_ds(subject, test=False):
    from sdx import data, montage, schema
    from sdx import splits as sp

    rows = Rows("p2", DS, subject)
    meta = schema.load_meta(DS)
    trials = data.select(DS, subjects=[subject], conditions=CONDS, include_bad=False)
    win = (1.0, 3.0)
    # montages
    Xe, ie = montage.load_emulated(DS, trials, labels=montage.EEG8_SPEECH8, window=None, ref="EXG1")
    Xe = data.filter_epochs(Xe, SF, (1.0, 40.0))
    Xs8, _ = data.crop_epochs(Xe, np.asarray(ie["times"]), win)
    idx8 = [meta["ch_names"].index(c) for c in ie["ch_names"]]
    idx32 = montage.spread_subset(meta, 32, seed=0)
    X32, _ = data.load_epochs(DS, trials, picks=idx32, window=win, band=(1.0, 40.0), sfreq=SF, meta=meta)
    dist_idx, D = montage.channel_distances_mm(meta)
    pos = {m: j for j, m in enumerate(dist_idx)}
    cond = trials["condition"].astype(str).to_numpy()
    folds = sp.contiguous_kfold(trials, 5)
    seed = int(subject[-2:])
    for mname, Xm, chan_meta in (("speech8", np.asarray(Xs8, np.float64), idx8), ("spread32", np.asarray(X32, np.float64), idx32)):
        Xn = Xm.copy()
        for c in np.unique(cond):
            Xn[cond == c] -= Xn[cond == c].mean(0, keepdims=True)
        noise_sd = float(Xn.std())
        rows.rows.append({"kind": "p2", "dataset": DS, "subject": subject, "analysis": "noise_sd", "montage": mname, "value": noise_sd})
        chans = [pos[m] for m in chan_meta]
        U, rank = signal_subspace(Xn)
        rows.rows.append({"kind": "p2", "dataset": DS, "subject": subject, "analysis": "rank", "montage": mname, "value": rank})
        rng = np.random.default_rng(seed)
        N = len(Xn)
        y = rng.permutation(np.arange(N) % 4)
        # evoked: one temporal-cortex-ish centre (random montage channel), class-specific waveforms
        centre = chans[rng.integers(len(chans))]
        topo = _topo(D, centre, chans, U=U)
        waves = [_waveform(rng, SF) for _ in range(4)]
        topos = [_topo(D, chans[j], chans, U=U) for j in rng.choice(len(chans), 4, replace=False)]
        amps = [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]
        ns = [50, 100, 200, 400]
        jits = [0.0, 0.1, 0.3]
        if test:
            amps, ns, jits = [0.0, 2.0], [100], [0.0]
        for amp in amps:
            for jit in (jits if amp > 0 else [0.0]):
                Xp = plant_evoked(Xn, y, SF, topo, waves, amp, jit, np.random.default_rng(seed + 1)).astype(np.float32)
                for n in ns:
                    rows.add(lambda: subsample_cv(Xp, y, trials, folds, 4, "erp_flat_lr", n, np.random.default_rng(seed + n)),
                             analysis="planted_evoked", montage=mname, amp=amp, jitter=jit, n_train=n, decoder="erp_flat_lr")
            Xp = plant_induced(Xn, y, SF, topos, amp, np.random.default_rng(seed + 2)).astype(np.float32)
            for n in ns:
                rows.add(lambda: subsample_cv(Xp, y, trials, folds, 4, "riemann_ts_lr", n, np.random.default_rng(seed + n)),
                         analysis="planted_induced", montage=mname, amp=amp, jitter=0.0, n_train=n, decoder="riemann_ts_lr")
        # real labels, imagined words, cross-session, learning curve
        im = cond == "imagined"
        ti = trials[im].reset_index(drop=True)
        yi, _ = data.encode_labels(ti["label"].astype(str))
        fi = sp.cross_session(ti)
        ntr = min(len(f[0]) for f in fi)
        for n in ([33, 66, None] if not test else [None]):
            for dec in ("riemann_ts_lr", "erp_flat_lr"):
                rows.add(lambda: subsample_cv(np.ascontiguousarray(Xm[im], np.float32), yi, ti, fi, 4, dec, n, np.random.default_rng(seed)),
                         analysis="real_curve_imagined_words", montage=mname, n_train=(n or ntr), decoder=dec)
    return rows.flush("p2")


# ============================================================================ P3 + P4 per dataset
def eog_regress(X, E):
    """Regress EOG/EMG reference channels E [n, e, t] out of X [n, c, t]; weights fitted on all trials (label-free)."""
    Xc = X.transpose(1, 0, 2).reshape(X.shape[1], -1)
    Ec = E.transpose(1, 0, 2).reshape(E.shape[1], -1)
    Ec = Ec - Ec.mean(1, keepdims=True)
    B = np.linalg.lstsq(Ec.T, (Xc - Xc.mean(1, keepdims=True)).T, rcond=None)[0]
    return (X - np.einsum("ec,net->nct", B, E)).astype(np.float32)


P3_KINDS = ["lfphase", "pac", "lfpow", "combo", "erp", "erp_lfphase"]


def p34_ds(subject, test=False):
    from sdx import data, schema
    from sdx import splits as sp

    rows = Rows("p3", DS, subject)
    meta = schema.load_meta(DS)
    t = data.select(DS, subjects=[subject], conditions=["overt", "imagined"], include_bad=False)
    X, info = data.load_epochs(DS, t, picks="eeg", band=(0.5, 50.0), sfreq=SF, meta=meta)
    tm = np.asarray(info["times"])
    E, _ = data.load_epochs(DS, t, picks=EXG3, band=(0.5, 50.0), sfreq=SF, meta=meta)
    cond = t["condition"].astype(str).to_numpy()
    y, _ = data.encode_labels(t["label"].astype(str))
    im = cond == "imagined"
    ti = t[im].reset_index(drop=True)
    fi = sp.cross_session(ti)
    F = features(X[im], SF, tm, (1.0, 3.0), P3_KINDS)
    for k in P3_KINDS:
        rows.add(lambda: cv(F[k], y[im], ti, fi, 4), analysis="p3_imagined", feat=k, window="late_1_3", montage="eeg128")
    Fn = features(X[im], SF, tm, (-0.5, 0.0), ["pac", "lfpow"])
    for k in ("pac", "lfpow"):
        rows.add(lambda: cv(Fn[k], y[im], ti, fi, 4), analysis="p3_null", feat=k, window="baseline", montage="eeg128")
    # P4: overt -> imagined with EXG regressed out
    Xr = eog_regress(X, E)
    Fr = features(Xr, SF, tm, (1.0, 3.0), ["erp", "lfphase", "erp_lfphase"])
    fo = sp.cross_session(t)
    for k in ("erp_lfphase", "erp", "lfphase"):
        rows.add(lambda: transfer(Fr[k], Fr[k], y, t, fo, 4, cond == "overt", im), analysis="p4_transfer", feat=k,
                 train="overt_exgreg", test="imagined", window="late_1_3")
        to = t[cond == "overt"].reset_index(drop=True)
        rows.add(lambda: cv(Fr[k][cond == "overt"], y[cond == "overt"], to, sp.cross_session(to), 4), analysis="p4_source",
                 feat=k, train="overt_exgreg", test="overt_exgreg", window="late_1_3")
    return rows.flush("p34")


def p34_feis(subject, test=False):
    from sdx import data
    from sdx import splits as sp

    x2 = _x2()
    rows = Rows("p3", "feis", subject)
    Fd = x2.feis_load(subject)
    tt, bad = Fd["trials"], Fd["bad"]
    X = data.filter_epochs(Fd["X256"], Fd["sf0"], (0.5, 50.0))
    X, _ = data.resample_epochs(X, Fd["sf0"], SF)
    tm = np.arange(X.shape[-1]) / SF
    y, _ = data.encode_labels(tt["label"].astype(str))
    K = len(np.unique(y))
    ok = ~bad["imagined"].to_numpy()
    idx = np.flatnonzero(ok)
    ti = tt.iloc[idx].reset_index(drop=True)
    fi = sp.contiguous_kfold(ti, 5)
    F = features(X[idx], SF, tm, (7.0, 11.0), P3_KINDS)
    for k in P3_KINDS:
        rows.add(lambda: cv(F[k], y[idx], ti, fi, K), analysis="p3_imagined", feat=k, window="imag_1_5", montage="emotiv14")
    okr = ~bad["rest"].to_numpy()
    ir = np.flatnonzero(okr)
    tr_ = tt.iloc[ir].reset_index(drop=True)
    Fn = features(X[ir], SF, tm, (17.0, 21.0), ["lfphase", "pac", "combo", "lfpow"])
    for k in ("lfphase", "pac", "combo"):
        rows.add(lambda: cv(Fn[k], y[ir], tr_, sp.contiguous_kfold(tr_, 5), K), analysis="p3_null", feat=k, window="rest_1_5", montage="emotiv14")
    # P4 perceived -> imagined
    okb = ok & ~bad["perceived"].to_numpy()
    ib = np.flatnonzero(okb)
    tb = tt.iloc[ib].reset_index(drop=True)
    fb = sp.contiguous_kfold(tb, 5)
    Fp = features(X[ib], SF, tm, (1.0, 5.0), ["erp", "lfphase", "erp_lfphase"])
    Fi = features(X[ib], SF, tm, (7.0, 11.0), ["erp", "lfphase", "erp_lfphase"])
    allm = np.ones(len(ib), bool)
    for k in ("erp_lfphase", "erp", "lfphase"):
        rows.add(lambda: transfer(Fp[k], Fi[k], y[ib], tb, fb, K, allm, allm), analysis="p4_transfer", feat=k, train="perceived", test="imagined")
        rows.add(lambda: cv(Fp[k], y[ib], tb, fb, K), analysis="p4_source", feat=k, train="perceived", test="perceived")
    return rows.flush("p34")


def p34_kara(subject, test=False):
    from sdx import data, schema
    from sdx import splits as sp

    rows = Rows("p3", "karaone", subject)
    meta = schema.load_meta("karaone")
    names, types = list(meta["ch_names"]), list(meta["ch_types"])
    badch = set(meta["bad_channels"].get(subject, [])) | {"M1", "M2"}
    eeg_idx = [i for i, ty in enumerate(types) if ty == "eeg" and names[i] not in badch]
    tall = data.select("karaone", subjects=[subject], conditions=["rest", "perceived", "imagined"], include_bad=False)
    g = tall["trial_group"].astype(str)
    lab_by_group = tall[tall["condition"] == "imagined"].set_index(g[tall["condition"] == "imagined"])["label"].astype(str).to_dict()
    tall = tall.assign(lab=g.map(lab_by_group))
    tall = tall[tall["lab"].isin(PHONEMIC)]
    out = {}
    for c, win in (("imagined", (1.0, 5.0)), ("rest", (1.0, 5.0)), ("perceived", (0.0, 2.0))):
        tc = tall[tall["condition"] == c].reset_index(drop=True)
        X, info = data.load_epochs("karaone", tc, picks=eeg_idx, band=(0.5, 50.0), sfreq=SF, meta=meta)
        X = X - X.mean(1, keepdims=True)
        out[c] = (tc, X, np.asarray(info["times"]), win)
    K = len(PHONEMIC)
    tc, X, tm, win = out["imagined"]
    y, _ = data.encode_labels(tc["lab"], PHONEMIC)
    fo = sp.contiguous_kfold(tc, 5)
    F = features(X, SF, tm, win, P3_KINDS)
    for k in P3_KINDS:
        rows.add(lambda: cv(F[k], y, tc, fo, K), analysis="p3_imagined", feat=k, window="imag_1_5", montage="eeg_avgref")
    tr_, Xr, tmr, winr = out["rest"]
    yr, _ = data.encode_labels(tr_["lab"], PHONEMIC)
    Fn = features(Xr, SF, tmr, winr, ["lfphase", "pac", "lfpow", "combo"])
    for k in ("lfphase", "pac", "combo"):
        rows.add(lambda: cv(Fn[k], yr, tr_, sp.contiguous_kfold(tr_, 5), K), analysis="p3_null", feat=k, window="rest_1_5", montage="eeg_avgref")
    # P4 perceived -> imagined, matched trials
    tp, Xp, tmp, winp = out["perceived"]
    gi = tc["trial_group"].astype(str).to_numpy()
    gp = tp["trial_group"].astype(str).to_numpy()
    common = [x for x in gi if x in set(gp)]
    ii = np.array([np.flatnonzero(gi == x)[0] for x in common])
    ip = np.array([np.flatnonzero(gp == x)[0] for x in common])
    tb = tc.iloc[ii].reset_index(drop=True)
    yb = y[ii]
    fb = sp.contiguous_kfold(tb, 5)
    Fp = features(Xp[ip], SF, tmp, winp, ["erp", "lfphase", "erp_lfphase"])
    Fi = features(X[ii], SF, tm, (1.0, 3.0), ["erp", "lfphase", "erp_lfphase"])  # 2 s, same length as perceived 0-2 s
    allm = np.ones(len(ii), bool)
    for k in ("erp_lfphase", "erp", "lfphase"):
        rows.add(lambda: transfer(Fp[k], Fi[k], yb, tb, fb, K, allm, allm), analysis="p4_transfer", feat=k, train="perceived", test="imagined")
        rows.add(lambda: cv(Fp[k], yb, tb, fb, K), analysis="p4_source", feat=k, train="perceived", test="perceived")
    return rows.flush("p34")


def _ugr_load(subject, conds):
    from sdx import data, schema

    meta = schema.load_meta("ugr_mindvoice")
    t = data.select("ugr_mindvoice", subjects=[subject], conditions=conds, include_bad=False)
    t = t[(t["stim_set"].astype(str) == "syllables") & t["cue_modality"].astype(str).isin(["audio", "text"])].reset_index(drop=True)
    vow = t["vowel"].astype(str).str.upper().str[0].to_numpy()
    keep = np.isin(vow, VOWELS)
    t, vow = t[keep].reset_index(drop=True), vow[keep]
    X, info = data.load_epochs("ugr_mindvoice", t, picks="eeg", band=None, sfreq=SF, meta=meta)
    X = data.filter_epochs(X - X.mean(-1, keepdims=True), SF, (0.5, 50.0))  # DC-coupled: centre before filtering
    sd = X.std(axis=(0, 2))
    good = sd < 5 * np.median(sd)
    X = X[:, good]
    E, _ = data.load_epochs("ugr_mindvoice", t, picks="eog", band=None, sfreq=SF, meta=meta)
    E = data.filter_epochs(E - E.mean(-1, keepdims=True), SF, (0.5, 50.0))
    X = X - X.mean(1, keepdims=True)
    y, _ = data.encode_labels(vow, VOWELS)
    return t, X, E, np.asarray(info["times"]), y


def p34_ugr(subject, test=False):
    from sdx import splits as sp

    rows = Rows("p3", "ugr_mindvoice", subject)
    t, X, E, tm, y = _ugr_load(subject, ["imagined", "overt"])
    cond = t["condition"].astype(str).to_numpy()
    im = cond == "imagined"
    ti = t[im].reset_index(drop=True)
    fi = sp.contiguous_kfold(ti, 5)
    F = features(X[im], SF, tm, (2.25, 3.25), P3_KINDS)
    for k in P3_KINDS:
        rows.add(lambda: cv(F[k], y[im], ti, fi, 5), analysis="p3_imagined", feat=k, window="imagery_2.25_3.25", montage="eeg_car")
    Fn = features(X[im], SF, tm, (-1.0, 0.0), ["lfphase", "pac", "lfpow", "combo"])
    for k in ("lfphase", "pac", "combo"):
        rows.add(lambda: cv(Fn[k], y[im], ti, fi, 5), analysis="p3_null", feat=k, window="baseline", montage="eeg_car")
    # P4 overt -> imagined (EOG regressed)
    Xr = eog_regress(X, E)
    Fr = features(Xr, SF, tm, (2.25, 3.25), ["erp", "lfphase", "erp_lfphase"])
    fo = sp.contiguous_kfold(t, 5)
    for k in ("erp_lfphase", "erp", "lfphase"):
        rows.add(lambda: transfer(Fr[k], Fr[k], y, t, fo, 5, cond == "overt", im), analysis="p4_transfer", feat=k, train="overt_eogreg", test="imagined")
        to = t[cond == "overt"].reset_index(drop=True)
        rows.add(lambda: cv(Fr[k][cond == "overt"], y[cond == "overt"], to, sp.contiguous_kfold(to, 5), 5), analysis="p4_source",
                 feat=k, train="overt_eogreg", test="overt_eogreg")
    # P2 real-label learning curve (vowels, imagined), 1-40 Hz at 125 Hz
    from sdx import data

    Xi = data.filter_epochs(X[im], SF, (1.0, 40.0))
    Xi, _ = data.crop_epochs(Xi, tm, (2.25, 3.25))
    Xi = np.ascontiguousarray(Xi, np.float32)
    ntr = min(len(f[0]) for f in fi)
    for n in (40, 80, None):
        for dec in ("riemann_ts_lr", "erp_flat_lr"):
            rows.add(lambda: subsample_cv(Xi, y[im], ti, fi, 5, dec, n, np.random.default_rng(0)),
                     analysis="real_curve_ugr_vowels", montage="eeg_car", n_train=(n or ntr), decoder=dec)
    return rows.flush("p34")


JOBS = {("p2", DS): p2_ds, ("p34", DS): p34_ds, ("p34", "feis"): p34_feis, ("p34", "karaone"): p34_kara, ("p34", "ugr_mindvoice"): p34_ugr}
SUBJ = {DS: DS_SUBJECTS, "feis": FEIS_SUBJECTS, "karaone": KARA_SUBJECTS, "ugr_mindvoice": UGR_SUBJECTS}


def all_specs(which="all"):
    specs = []
    for (kind, ds), _ in JOBS.items():
        if which != "all" and which not in (kind, ds):
            continue
        specs += [{"kind": kind, "dataset": ds, "subject": s} for s in SUBJ[ds]]
    return specs


def run(spec):
    t0 = time.time()
    fn = JOBS[(spec["kind"], spec["dataset"])]
    try:
        r = fn(spec["subject"], test=bool(spec.get("test", False)))
    except Exception as e:  # noqa: BLE001
        r = {"error": repr(e), "tb": traceback.format_exc()[-1500:]}
        print(r, flush=True)
    r["spec"] = spec
    r["seconds"] = round(time.time() - t0, 1)
    return r
