"""X2 confound and leakage audit: analysis code that runs inside the Modal image.

Heavy imports are lazy so this file compiles locally. Everything uses sdx (data, montage, splits,
decoders, evaluate, metrics, stats, confounds). Results are rows (one per analysis cell and subject)
written to /vol/results/x2_confounds/rows/*.parquet; selected predictions go to preds/.
"""

from __future__ import annotations

import os
import time
import traceback

import numpy as np
import pandas as pd

DS = "ds003626"
FEIS = "feis"
OUT = "/vol/results/x2_confounds"
BAND = (1.0, 40.0)
SF = 125.0
POST5 = ["O1", "Oz", "O2", "PO7", "PO8"]
TEMPORAL8 = ["T7", "T8", "FT7", "FT8", "F7", "F8", "TP7", "TP8"]
EXG3 = ["name:HEOG", "name:VEOG", "name:EMG_lip"]
WORDS = ["abajo", "arriba", "derecha", "izquierda"]
CONDS = ["overt", "imagined", "visual_imagery"]
DS_WIN = {
    "baseline": (-0.5, 0.0),
    "cue": (0.0, 0.55),
    "early": (0.55, 1.0),
    "late": (1.0, 3.0),
    "relax": (3.08, 4.0),
    "imagery": (0.55, 3.08),
}
TR_WIN = [(round(-0.5 + 0.25 * i, 2), round(0.25 * i, 2)) for i in range(17)]  # -0.5 .. 4.0
HF_BAND_DS = (55.0, 95.0)
HF_EXCL_DS = ((48.0, 52.0), (58.0, 62.0))
HF_BAND_FEIS = (30.0, 45.0)
FEIS_STAGES = [("perceived", 0.0, 5.0), ("fixation", 5.0, 1.0), ("imagined", 6.0, 5.0), ("overt", 11.0, 5.0), ("rest", 16.0, 5.0)]
STAGE = {s: (off, dur) for s, off, dur in FEIS_STAGES}
FEIS_STAGE_WIN = {  # trial-time windows (stage-relative in parentheses)
    "perceived": ("perceived", (0.0, 5.0)),
    "fixation": ("fixation", (5.0, 6.0)),
    "imagined": ("imagined", (6.0, 11.0)),
    "imagined_early": ("imagined", (6.0, 7.0)),
    "imagined_late": ("imagined", (7.0, 11.0)),
    "overt": ("overt", (11.0, 16.0)),
    "rest": ("rest", (16.0, 21.0)),
}
FEIS_TR_STARTS = [round(0.25 * i, 2) for i in range(83)]  # 0 .. 20.5 (windows end at 21.0)
SCORE_KEYS = ("n", "n_classes", "acc", "bal_acc", "top2", "ce_bits", "prior_ce_bits", "info_bits", "ece")
KEY_COLS = ["dataset", "analysis", "condition", "montage", "window", "decoder", "split", "variant", "train", "test"]


# ============================================================================ recording
class Recorder:
    """Collects result rows (+ optional predictions) for one subject/job; flushes to the volume."""

    def __init__(self, dataset: str, subject: str, job: str):
        self.dataset, self.subject, self.job = dataset, subject, job
        self.rows: list[dict] = []
        self.preds: list[pd.DataFrame] = []
        self.measures: list[dict] = []
        self.nflush = 0

    def add(self, scores: dict | None, preds: pd.DataFrame | None = None, keep_preds: bool = False, error: str = "", seconds: float = 0.0, **keys) -> None:
        row = {k: "" for k in KEY_COLS}
        row.update(dataset=self.dataset, subject=self.subject, job=self.job)
        row.update({k: ("" if v is None else str(v)) for k, v in keys.items() if k in KEY_COLS})
        extra = {k: v for k, v in keys.items() if k not in KEY_COLS}
        row.update(extra)
        for k in SCORE_KEYS:
            row[k] = (scores or {}).get(k, np.nan)
        row["error"] = error
        row["seconds"] = float(seconds)
        self.rows.append(row)
        if keep_preds and preds is not None:
            p = preds.copy()
            for k in KEY_COLS:
                p[k] = row[k]
            p["subject"] = self.subject
            self.preds.append(p)

    def measure(self, **kw) -> None:
        self.measures.append(dict(dataset=self.dataset, subject=self.subject, job=self.job, **kw))

    def flush(self, tag: str = "") -> None:
        from cloud.common import vol

        tag = tag or f"part{self.nflush}"
        base = f"{self.dataset}_{self.subject}_{self.job}_{tag}"
        for sub, obj in (("rows", self.rows), ("measures", self.measures)):
            if obj:
                os.makedirs(f"{OUT}/{sub}", exist_ok=True)
                df = pd.DataFrame(obj)
                for c in df.columns:
                    if df[c].dtype == object:
                        df[c] = df[c].astype(str)
                df.to_parquet(f"{OUT}/{sub}/{base}.parquet", index=False)
        if self.preds:
            os.makedirs(f"{OUT}/preds", exist_ok=True)
            pd.concat(self.preds, ignore_index=True).to_parquet(f"{OUT}/preds/{base}.parquet", index=False)
        self.rows, self.preds, self.measures = [], [], []
        self.nflush += 1
        vol.commit()


# ============================================================================ CV helpers
def crop(X: np.ndarray, times: np.ndarray, win) -> np.ndarray:
    from sdx.data import crop_epochs

    Xw, _ = crop_epochs(X, times, tuple(win))
    return np.ascontiguousarray(Xw)


def run_cv(X, y, trials, folds, dec, sfreq, K, check=True, **kw):
    from sdx import decoders, evaluate

    model = decoders.decoder_factory(dec, sfreq, **kw)
    _, preds = evaluate.cross_validate(model, X, y, trials, folds, n_classes=K, check=check)
    return evaluate.pooled_scores(preds), preds


def run_transfer(Xtr, Xte, y, trials, folds, dec, sfreq, K, tr_mask=None, te_mask=None, check=True, **kw):
    """Fit on rows tr (masked) of Xtr, predict rows te (masked) of Xte; rows index the same trials table."""
    from sdx import decoders, evaluate, metrics
    from sdx import splits as sp

    n = len(y)
    tr_mask = np.ones(n, bool) if tr_mask is None else np.asarray(tr_mask, bool)
    te_mask = np.ones(n, bool) if te_mask is None else np.asarray(te_mask, bool)
    fp = evaluate.as_fit_predict(decoders.decoder_factory(dec, sfreq, **kw), K)
    uids = trials["trial_uid"].astype(str).to_numpy()
    frames = []
    for f, split in enumerate(folds):
        tr = np.asarray(split[0], int)
        te = np.asarray(split[1], int)
        tr, te = tr[tr_mask[tr]], te[te_mask[te]]
        if len(te) == 0 or len(tr) < 4 or len(np.unique(y[tr])) < 2:
            continue
        if check:
            sp.check_split(trials, tr, te)
        P = fp(Xtr[tr], y[tr], Xte[te])
        prior = metrics.prior_from_labels(y[tr], K)
        df = pd.DataFrame({"trial_uid": uids[te], "fold": f, "y_true": y[te], "y_pred": P.argmax(1)})
        for k in range(K):
            df[f"p_{k}"] = P[:, k]
        for k in range(K):
            df[f"prior_{k}"] = prior[k]
        frames.append(df)
    if not frames:
        raise ValueError("no valid folds")
    preds = pd.concat(frames, ignore_index=True)
    return evaluate.pooled_scores(preds), preds


class Ctx:
    """Thin wrapper: run a CV / transfer, catch errors, record one row."""

    def __init__(self, rec: Recorder, log_every: int = 25):
        self.rec = rec
        self.n = 0
        self.t0 = time.time()
        self.log_every = log_every

    def _log(self, keys):
        self.n += 1
        if self.n % self.log_every == 0:
            print(f"[{self.rec.dataset} {self.rec.subject} {self.rec.job}] {self.n} cells, {time.time() - self.t0:.0f}s; last {keys}", flush=True)

    def cv(self, X, y, trials, folds, dec, K, sfreq=SF, check=True, keep_preds=False, dec_kw=None, **keys):
        t0 = time.time()
        keys.setdefault("decoder", dec)
        try:
            s, p = run_cv(X, y, trials, folds, dec, sfreq, K, check=check, **(dec_kw or {}))
            self.rec.add(s, p, keep_preds=keep_preds, seconds=time.time() - t0, n_folds=len(folds), **keys)
            out = (s, p)
        except Exception as e:  # keep going; record the failure
            self.rec.add(None, error=f"{type(e).__name__}: {e}"[:500], seconds=time.time() - t0, **keys)
            print("ERROR", keys, traceback.format_exc()[-1500:], flush=True)
            out = (None, None)
        self._log(keys)
        return out

    def transfer(self, Xtr, Xte, y, trials, folds, dec, K, tr_mask=None, te_mask=None, sfreq=SF, keep_preds=False, dec_kw=None, check=True, **keys):
        t0 = time.time()
        keys.setdefault("decoder", dec)
        try:
            s, p = run_transfer(Xtr, Xte, y, trials, folds, dec, sfreq, K, tr_mask, te_mask, check=check, **(dec_kw or {}))
            self.rec.add(s, p, keep_preds=keep_preds, seconds=time.time() - t0, n_folds=len(folds), **keys)
            out = (s, p)
        except Exception as e:
            self.rec.add(None, error=f"{type(e).__name__}: {e}"[:500], seconds=time.time() - t0, **keys)
            print("ERROR", keys, traceback.format_exc()[-1500:], flush=True)
            out = (None, None)
        self._log(keys)
        return out


def make_crops(X, times, trials, win, crop_s=0.5, step_s=0.25):
    """Cut each trial's window into overlapping crops (trial-major rows) with trial_group = parent uid."""
    starts = np.arange(win[0], win[1] - crop_s + 1e-9, step_s)
    crops = [crop(X, times, (s, s + crop_s)) for s in starts]
    L = min(c.shape[-1] for c in crops)
    crops = [c[..., :L] for c in crops]
    C, n = len(crops), len(X)
    Xc = np.stack(crops, axis=1).reshape(n * C, X.shape[1], L)
    tc = trials.iloc[np.repeat(np.arange(n), C)].reset_index(drop=True)
    parent = trials["trial_uid"].astype(str).to_numpy().repeat(C)
    tc["trial_group"] = parent
    tc["crop"] = np.tile(np.arange(C), n)
    tc["trial_uid"] = [f"{p}#c{c}" for p, c in zip(parent, tc["crop"])]
    return Xc, tc, C


def crop_leaky_folds(n_rows: int, n_splits: int = 5, seed: int = 0):
    """LEAKY DEMO ONLY: random k-fold over crops, ignoring the parent trial."""
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n_rows)
    out = []
    for k, part in enumerate(np.array_split(perm, n_splits)):
        te = np.zeros(n_rows, bool)
        te[part] = True
        out.append((np.flatnonzero(~te), np.flatnonzero(te), {"split": "LEAKY_crop_random_kfold5", "fold": k}))
    return out


def trial_aggregate_scores(preds: pd.DataFrame) -> dict:
    """Average crop log-probabilities within the parent trial, renormalize, score vs mean fold prior."""
    from sdx import evaluate, metrics

    parent = preds["trial_uid"].astype(str).str.rsplit("#c", n=1).str[0].to_numpy()
    P = np.log(metrics.clip_probs(evaluate.proba_matrix(preds, "p_")))
    PR = evaluate.proba_matrix(preds, "prior_")
    _, inv = np.unique(parent, return_inverse=True)
    G = inv.max() + 1
    K = P.shape[1]
    S = np.zeros((G, K))
    PRs = np.zeros((G, K))
    cnt = np.bincount(inv, minlength=G).astype(float)
    np.add.at(S, inv, P)
    np.add.at(PRs, inv, PR)
    S /= cnt[:, None]
    PRs /= cnt[:, None]
    y = np.zeros(G, int)
    y[inv] = preds["y_true"].to_numpy(int)
    return metrics.scores(y, metrics.softmax(S, axis=1), PRs)


def shuffle_within(y, blocks, seed=0):
    rng = np.random.default_rng(seed)
    y = np.asarray(y).copy()
    b = np.asarray(blocks)
    for v in pd.unique(b):
        i = np.flatnonzero(b == v)
        y[i] = rng.permutation(y[i])
    return y


# ============================================================================ ds003626 data
def ds_load(subject: str, which=("speech8",)) -> dict:
    """Load one subject (overt/imagined/visual_imagery, bad included) in the requested forms."""
    from sdx import data, montage, schema

    meta = schema.load_meta(DS)
    trials = data.select(DS, subjects=[subject], conditions=CONDS, include_bad=True)
    out: dict = {"trials": trials, "meta": meta, "picks": {}}
    t0 = time.time()
    if "eeg128" in which:
        X, info = data.load_epochs(DS, trials, picks="eeg", band=BAND, sfreq=SF, meta=meta)
        out["eeg128"], out["times"] = X, info["times"]
    emu = {"speech8": montage.EEG8_SPEECH8, "pilot5": montage.EEG8_PILOT5, "post5": POST5}
    for name, labels in emu.items():
        if name in which:
            Xe, ie = montage.load_emulated(DS, trials, labels=labels, window=None, ref="EXG1")
            out[name] = data.filter_epochs(Xe, SF, (None, 40.0)).astype(np.float32)
            out[name + "_lp8"] = data.filter_epochs(Xe, SF, (None, 8.0)).astype(np.float32)
            out["times"] = np.asarray(ie["times"])
            out["picks"][name] = {"labels": list(labels), "channels": ie.get("ch_names"), "dist_mm": ie.get("pick_dist_mm"), "clip_fraction": ie.get("clip_fraction")}
    if "exg" in which:
        X, info = data.load_epochs(DS, trials, picks=EXG3, band=(None, 8.0), sfreq=SF, meta=meta)
        out["exg_lp8"], out["times"] = X, info["times"]
        X, info = data.load_epochs(DS, trials, picks=EXG3, band=BAND, sfreq=SF, meta=meta)
        out["exg"] = X
    if "hf" in which:
        picks = ["std:" + c for c in TEMPORAL8] + ["name:EMG_lip"]
        X, info = data.load_epochs(DS, trials, picks=picks, band=None, sfreq=None, meta=meta)
        out["hf256"], out["times256"] = X, info["times"]
        out["picks"]["temporal8"] = {"labels": TEMPORAL8, "channels": info["ch_names"][:8], "ch_std": info["ch_std"][:8]}
    out["load_seconds"] = time.time() - t0
    return out


def ds_masks(t: pd.DataFrame) -> dict:
    cond = t["condition"].astype(str).to_numpy()
    return {
        "cond": cond,
        "bad": t["bad"].to_numpy(bool),
        "emg": t["emg_flag_nieto"].to_numpy(bool),
        "run": t["run"].astype(int).to_numpy(),
        "ses": t["session"].astype(str).to_numpy(),
    }


def subset(t: pd.DataFrame, mask) -> tuple[np.ndarray, pd.DataFrame]:
    idx = np.flatnonzero(mask)
    return idx, t.iloc[idx].reset_index(drop=True)


def condition_sets(t: pd.DataFrame) -> dict:
    """C1..C4 masks and binary labels for condition / time-in-session decoding (good trials only)."""
    m = ds_masks(t)
    good = ~m["bad"]
    sets = {}
    lab_c1 = np.full(len(t), -1)
    lab_c1[good & (m["cond"] == "imagined")] = 0
    lab_c1[good & (m["cond"] == "visual_imagery")] = 1
    sets["C1_imag_vs_vis"] = lab_c1
    lab = {k: np.full(len(t), -1) for k in ("C2_adjacent_imag_vs_vis", "C3_imag_run1_vs_run2", "C4_vis_run1_vs_run2")}
    for s in pd.unique(m["ses"]):
        ins = m["ses"] == s
        r_im = sorted(set(m["run"][ins & good & (m["cond"] == "imagined")]))
        r_vi = sorted(set(m["run"][ins & good & (m["cond"] == "visual_imagery")]))
        if r_im and r_vi and r_vi[0] == r_im[-1] + 1:
            lab["C2_adjacent_imag_vs_vis"][ins & good & (m["run"] == r_im[-1])] = 0
            lab["C2_adjacent_imag_vs_vis"][ins & good & (m["run"] == r_vi[0])] = 1
        if len(r_im) >= 2 and r_im[1] == r_im[0] + 1:
            lab["C3_imag_run1_vs_run2"][ins & good & (m["run"] == r_im[0])] = 0
            lab["C3_imag_run1_vs_run2"][ins & good & (m["run"] == r_im[1])] = 1
        if len(r_vi) >= 2 and r_vi[1] == r_vi[0] + 1:
            lab["C4_vis_run1_vs_run2"][ins & good & (m["run"] == r_vi[0])] = 0
            lab["C4_vis_run1_vs_run2"][ins & good & (m["run"] == r_vi[1])] = 1
    sets.update(lab)
    return sets


# ============================================================================ ds003626 jobs
def ds_light(subject: str) -> dict:
    """All small-montage ds003626 analyses for one subject (items a[speech8], 1-6)."""
    from sdx import confounds, data
    from sdx import splits as sp

    rec = Recorder(DS, subject, "light")
    ctx = Ctx(rec)
    D = ds_load(subject, ("speech8", "pilot5", "post5", "exg", "hf"))
    t, tm, tm256 = D["trials"], D["times"], D["times256"]
    m = ds_masks(t)
    good, cond = ~m["bad"], m["cond"]
    y_all, _ = data.encode_labels(t["label"], WORDS)
    K = 4
    rec.measure(measure="picks", value=np.nan, note=str(D["picks"]), load_seconds=D["load_seconds"])

    # ---- (a) time-resolved, speech8
    idx, ti = subset(t, good & (cond == "imagined"))
    y, folds = y_all[idx], sp.cross_session(ti)
    for a, b in TR_WIN:
        ctx.cv(crop(D["speech8"][idx], tm, (a, b)), y, ti, folds, "riemann_ts_lr", K, keep_preds=True,
               analysis="timeresolved", condition="imagined", montage="speech8", window=f"{a:+.2f}:{b:+.2f}", split="cross_session")
    rec.flush("a")

    # ---- (1) cue confound + (2) EXG, per condition and window; (5) timing-only words
    for c in CONDS:
        idx, ti = subset(t, good & (cond == c))
        y, folds = y_all[idx], sp.cross_session(ti)
        for mo in ("post5", "pilot5", "speech8"):
            for wn in ("baseline", "cue", "early", "late", "relax"):
                kp = c == "imagined"
                ctx.cv(crop(D[mo][idx], tm, DS_WIN[wn]), y, ti, folds, "riemann_ts_lr", K, keep_preds=kp,
                       analysis="cue_confound", condition=c, montage=mo, window=wn, split="cross_session")
                ctx.cv(crop(D[mo + "_lp8"][idx], tm, DS_WIN[wn]), y, ti, folds, "erp_slda", K, dec_kw={"lowpass": None}, keep_preds=kp,
                       analysis="cue_confound", condition=c, montage=mo, window=wn, split="cross_session")
        for wn in ("baseline", "cue", "early", "late", "relax"):
            ctx.cv(crop(D["exg_lp8"][idx], tm, DS_WIN[wn]), y, ti, folds, "erp_slda", K, dec_kw={"lowpass": None},
                   analysis="exg", condition=c, montage="exg", window=wn, split="cross_session")
            ctx.cv(crop(D["exg_lp8"][idx][:, :2], tm, DS_WIN[wn]), y, ti, folds, "erp_slda", K, dec_kw={"lowpass": None},
                   analysis="exg", condition=c, montage="eog2", window=wn, split="cross_session", variant="exploratory")
            ctx.cv(crop(D["exg"][idx], tm, DS_WIN[wn]), y, ti, folds, "riemann_ts_lr", K,
                   analysis="exg", condition=c, montage="exg", window=wn, split="cross_session", variant="exploratory")
        for wn in ("cue", "early", "late", "relax"):
            F = confounds.highfreq_power(crop(D["hf256"][idx], tm256, DS_WIN[wn]), 256.0, HF_BAND_DS, exclude=HF_EXCL_DS)
            ctx.cv(F[:, :8], y, ti, folds, "flat_lr", K, sfreq=None, analysis="hf_decode", condition=c, montage="temporal8_hf", window=wn, split="cross_session")
            ctx.cv(F[:, 8:9], y, ti, folds, "flat_lr", K, sfreq=None, analysis="hf_decode", condition=c, montage="lip_hf", window=wn, split="cross_session")
            if wn == "late":
                for j in range(9):
                    rec.measure(measure="hf_logpow_55_95", condition=c, window=wn, channel=(TEMPORAL8 + ["EMG_lip"])[j], value=float(np.mean(F[:, j])), n=int(len(F)))
        Ft = confounds.timing_only_features(ti).to_numpy()
        ctx.cv(Ft, y, ti, folds, "flat_lr", K, sfreq=None, analysis="timing_words", condition=c, montage="timing", window="none", split="cross_session")
        ctx.cv(Ft, y, ti, sp.contiguous_kfold(ti, 5), "flat_lr", K, sfreq=None, analysis="timing_words", condition=c, montage="timing", window="none", split="contiguous_kfold5")
        ctx.cv(Ft, y, ti, sp.leaky_random_kfold(ti, 5), "flat_lr", K, sfreq=None, analysis="timing_words", condition=c, montage="timing", window="none", split="LEAKY_random_kfold5")
    rec.flush("b")

    # ---- temporal generalization (exploratory): imagined, train window -> test window
    idx, ti = subset(t, good & (cond == "imagined"))
    y, folds = y_all[idx], sp.cross_session(ti)
    for mo in ("post5", "speech8"):
        for wtr in ("cue", "late"):
            for wte in ("cue", "early", "late", "relax"):
                if wtr == wte:
                    continue
                ctx.transfer(crop(D[mo][idx], tm, DS_WIN[wtr]), crop(D[mo][idx], tm, DS_WIN[wte]), y, ti, folds, "riemann_ts_lr", K,
                             analysis="temporal_gen", condition="imagined", montage=mo, window=wte, train=wtr, test=wte, split="cross_session", variant="exploratory")

    # ---- (2c) headline variants (speech8, late)
    for tag, mask in (("bad_included", cond == "imagined"), ("emg_removed", good & (cond == "imagined") & ~m["emg"])):
        iv, tv = subset(t, mask)
        ctx.cv(crop(D["speech8"][iv], tm, DS_WIN["late"]), y_all[iv], tv, sp.cross_session(tv), "riemann_ts_lr", K,
               analysis="headline_variant", condition="imagined", montage="speech8", window="late", split="cross_session", variant=tag)
    for wn in ("imagery",):
        ctx.cv(crop(D["speech8"][idx], tm, DS_WIN[wn]), y, ti, folds, "riemann_ts_lr", K,
               analysis="headline_variant", condition="imagined", montage="speech8", window=wn, split="cross_session", variant="full_imagery_window")
    rec.flush("c")

    # ---- (3) cross-condition generalization matrix
    i3, t3 = subset(t, good)
    y3, c3, f3 = y_all[i3], cond[i3], sp.cross_session(t3)
    for mo in ("speech8", "post5"):
        for wn in ("cue", "late"):
            Xw = crop(D[mo][i3], tm, DS_WIN[wn])
            for A in CONDS:
                for B in CONDS:
                    ctx.transfer(Xw, Xw, y3, t3, f3, "riemann_ts_lr", K, tr_mask=c3 == A, te_mask=c3 == B,
                                 analysis="xcond", montage=mo, window=wn, train=A, test=B, split="cross_session")
    # EXG cross-condition (erp_slda), late window
    Xw = crop(D["exg_lp8"][i3], tm, DS_WIN["late"])
    for A in CONDS:
        for B in CONDS:
            ctx.transfer(Xw, Xw, y3, t3, f3, "erp_slda", K, tr_mask=c3 == A, te_mask=c3 == B, dec_kw={"lowpass": None},
                         analysis="xcond", montage="exg", window="late", train=A, test=B, split="cross_session")
    rec.flush("d")

    # ---- (4) condition / time-in-session decoding; (5) timing-only for conditions
    for name, lab in condition_sets(t).items():
        ic, tc = subset(t, lab >= 0)
        yc = lab[ic].astype(int)
        if len(np.unique(yc)) < 2 or tc["session"].nunique() < 2:
            continue
        splits_c = {"leave_one_run_out": sp.leave_one_run_out(tc), "cross_session": sp.cross_session(tc)}
        if name.startswith("C1"):
            splits_c["LEAKY_random_kfold5"] = sp.leaky_random_kfold(tc, 5)
        for sname, fo in splits_c.items():
            for mo in ("speech8", "post5"):
                ctx.cv(crop(D[mo][ic], tm, DS_WIN["late"]), yc, tc, fo, "riemann_ts_lr", 2,
                       analysis="condition", condition=name, montage=mo, window="late", split=sname)
            ctx.cv(confounds.timing_only_features(tc).to_numpy(), yc, tc, fo, "flat_lr", 2, sfreq=None,
                   analysis="condition_timing", condition=name, montage="timing", window="none", split=sname)
        rec.measure(measure="condition_set_size", condition=name, value=float(len(ic)), n_runs=int(tc.groupby(["session", "run"]).ngroups))
    rec.flush("e")

    # ---- (6) leakage demonstration: speech8, imagined, late
    idx, ti = subset(t, good & (cond == "imagined"))
    y = y_all[idx]
    X = crop(D["speech8"][idx], tm, DS_WIN["late"])
    for sname, fo in (("LEAKY_random_kfold5", sp.leaky_random_kfold(ti, 5)), ("contiguous_kfold5", sp.contiguous_kfold(ti, 5)), ("cross_session", sp.cross_session(ti))):
        ctx.cv(X, y, ti, fo, "riemann_ts_lr", K, analysis="leakage", condition="imagined", montage="speech8", window="late", split=sname, variant="trial_level")
    Xc, tcrop, C = make_crops(D["speech8"][idx], tm, ti, DS_WIN["late"])
    yc = np.repeat(y, C)
    crop_splits = (
        ("LEAKY_crop_random_kfold5", crop_leaky_folds(len(tcrop), 5), False),
        ("LEAKY_random_kfold5", sp.leaky_random_kfold(tcrop, 5), True),
        ("contiguous_kfold5", sp.contiguous_kfold(tcrop, 5), True),
        ("cross_session", sp.cross_session(tcrop), True),
    )
    for sname, fo, chk in crop_splits:
        t0 = time.time()
        s, p = ctx.cv(Xc, yc, tcrop, fo, "riemann_ts_lr", K, check=chk,
                      analysis="leakage", condition="imagined", montage="speech8", window="late", split=sname, variant="crops_per_crop", n_crops=C)
        if p is not None:
            rec.add(trial_aggregate_scores(p), seconds=time.time() - t0, analysis="leakage", condition="imagined", montage="speech8",
                    window="late", split=sname, variant="crops_per_trial", decoder="riemann_ts_lr", n_crops=C)
    rec.flush("f")
    return {"subject": subject, "cells": ctx.n, "seconds": time.time() - ctx.t0}


def ds_dense(subject: str, part: str) -> dict:
    """All-128-channel ds003626 analyses (expensive): part 'tr' (time-resolved) or 'misc'."""
    from sdx import data
    from sdx import splits as sp

    rec = Recorder(DS, subject, f"dense_{part}")
    ctx = Ctx(rec, log_every=3)
    D = ds_load(subject, ("eeg128",))
    t, tm = D["trials"], D["times"]
    m = ds_masks(t)
    good, cond = ~m["bad"], m["cond"]
    y_all, _ = data.encode_labels(t["label"], WORDS)
    K = 4
    idx, ti = subset(t, good & (cond == "imagined"))
    y, folds = y_all[idx], sp.cross_session(ti)
    if part == "tr":
        for i, (a, b) in enumerate(TR_WIN):
            ctx.cv(crop(D["eeg128"][idx], tm, (a, b)), y, ti, folds, "riemann_ts_lr", K, keep_preds=True,
                   analysis="timeresolved", condition="imagined", montage="eeg128", window=f"{a:+.2f}:{b:+.2f}", split="cross_session")
            if i % 4 == 3:
                rec.flush(f"tr{i}")
        rec.flush("trend")
        return {"subject": subject, "part": part, "cells": ctx.n, "seconds": time.time() - ctx.t0}
    # part == "misc"
    Xl = crop(D["eeg128"][idx], tm, DS_WIN["late"])
    ctx.cv(Xl, y, ti, folds, "riemann_ts_lr", K, keep_preds=True, analysis="cue_confound", condition="imagined", montage="eeg128", window="late", split="cross_session")
    for wn in ("cue", "imagery"):
        ctx.cv(crop(D["eeg128"][idx], tm, DS_WIN[wn]), y, ti, folds, "riemann_ts_lr", K,
               analysis="cue_confound", condition="imagined", montage="eeg128", window=wn, split="cross_session")
    rec.flush("m1")
    for tag, mask in (("bad_included", cond == "imagined"), ("emg_removed", good & (cond == "imagined") & ~m["emg"])):
        iv, tv = subset(t, mask)
        ctx.cv(crop(D["eeg128"][iv], tm, DS_WIN["late"]), y_all[iv], tv, sp.cross_session(tv), "riemann_ts_lr", K,
               analysis="headline_variant", condition="imagined", montage="eeg128", window="late", split="cross_session", variant=tag)
    rec.flush("m2")
    for sname, fo in (("LEAKY_random_kfold5", sp.leaky_random_kfold(ti, 5)), ("contiguous_kfold5", sp.contiguous_kfold(ti, 5))):
        ctx.cv(Xl, y, ti, fo, "riemann_ts_lr", K, analysis="leakage", condition="imagined", montage="eeg128", window="late", split=sname, variant="trial_level")
    rec.add(None, analysis="leakage", condition="imagined", montage="eeg128", window="late", split="cross_session", variant="trial_level", decoder="riemann_ts_lr",
            error="see cue_confound/eeg128/late (identical cell)")
    rec.flush("m3")
    for name, lab in condition_sets(t).items():
        if name.startswith("C1"):
            continue
        ic, tc = subset(t, lab >= 0)
        yc = lab[ic].astype(int)
        if len(np.unique(yc)) < 2 or tc["session"].nunique() < 2:
            continue
        ctx.cv(crop(D["eeg128"][ic], tm, DS_WIN["late"]), yc, tc, sp.cross_session(tc), "riemann_ts_lr", 2,
               analysis="condition", condition=name, montage="eeg128", window="late", split="cross_session", variant="exploratory")
    rec.flush("m4")
    return {"subject": subject, "part": part, "cells": ctx.n, "seconds": time.time() - ctx.t0}


# ============================================================================ FEIS
PHONEMES = None  # filled from data (sorted unique labels, K=16)


def feis_load(subject: str) -> dict:
    """Stitch the 5 stage-epochs of each trial into the continuous 21-s trial; filter once."""
    from sdx import data, schema

    meta = schema.load_meta(FEIS)
    rows = data.select(FEIS, subjects=[subject], include_bad=True)
    X, info = data.load_epochs(FEIS, rows, picks="eeg", meta=meta)
    sf0 = float(info["sfreq"])
    tmin = float(info["times"][0])
    groups = rows["trial_group"].astype(str).to_numpy()
    trial_ids = list(pd.unique(groups))
    pos = {g: i for i, g in enumerate(trial_ids)}
    n, T = len(trial_ids), int(round(21.0 * sf0))
    Xc = np.zeros((n, X.shape[1], T), np.float32)
    bad = pd.DataFrame(False, index=np.arange(n), columns=list(STAGE))
    seen = np.zeros((n, len(STAGE)), bool)
    i0 = int(round(-tmin * sf0))
    cond = rows["condition"].astype(str).to_numpy()
    isbad = rows["bad"].to_numpy(bool)
    for r in range(len(rows)):
        off, dur = STAGE[cond[r]]
        k = pos[groups[r]]
        a, mlen = int(round(off * sf0)), int(round(dur * sf0))
        Xc[k, :, a : a + mlen] = X[r, :, i0 : i0 + mlen]
        bad.iloc[k, list(STAGE).index(cond[r])] = bool(isbad[r])
        seen[k, list(STAGE).index(cond[r])] = True
    if not seen.all():
        raise ValueError(f"{subject}: {int((~seen).sum())} missing stage-epochs")
    tt = rows[cond == "imagined"].copy()
    tt = tt.set_index(tt["trial_group"].astype(str)).loc[trial_ids].reset_index(drop=True)
    X125 = data.filter_epochs(Xc, sf0, BAND)
    X125, sf = data.resample_epochs(X125, sf0, SF)
    return {"trials": tt, "X125": X125.astype(np.float32), "X256": Xc, "bad": bad, "sf0": sf0,
            "t125": np.arange(X125.shape[-1]) / SF, "t256": np.arange(T) / sf0, "meta": meta}


def stages_overlapping(win) -> list[str]:
    return [s for s, off, dur in FEIS_STAGES if off < win[1] - 1e-9 and off + dur > win[0] + 1e-9]


def feis_subject(subject: str) -> dict:
    from sdx import confounds, data
    from sdx import splits as sp

    rec = Recorder(FEIS, subject, "feis")
    ctx = Ctx(rec, log_every=20)
    F = feis_load(subject)
    tt, X, X256, bad, t125, t256 = F["trials"], F["X125"], F["X256"], F["bad"], F["t125"], F["t256"]
    classes = sorted(pd.unique(tt["label"].astype(str)))
    y_all, classes = data.encode_labels(tt["label"], classes)
    K = len(classes)
    rec.measure(measure="n_trials", value=float(len(tt)), note=",".join(classes),
                bad_fraction=";".join(f"{s}={bad[s].mean():.3f}" for s in STAGE))

    def good_for(win):
        return ~bad[stages_overlapping(win)].any(axis=1).to_numpy()

    # ---- (b) time-resolved along the whole trial (subset to good trials, then contiguous folds)
    for a in FEIS_TR_STARTS:
        win = (a, a + 0.5)
        ok = good_for(win)
        idx, ti = subset(tt, ok)
        centre_stage = stages_overlapping((a + 0.25 - 1e-6, a + 0.25 + 1e-6))[0]
        ctx.cv(crop(X[idx], t125, win), y_all[idx], ti, sp.contiguous_kfold(ti, 5), "riemann_ts_lr", K, keep_preds=False,
               analysis="feis_timeresolved", condition=centre_stage, montage="emotiv14", window=f"{a:05.2f}:{a + 0.5:05.2f}", split="contiguous_kfold5")
        if len(rec.rows) >= 40:
            rec.flush(f"tr{int(a * 100):04d}")
    rec.flush("trend")

    # ---- (7) stage-wise decoding
    for name, (stage, win) in FEIS_STAGE_WIN.items():
        idx, ti = subset(tt, ~bad[stage].to_numpy())
        ctx.cv(crop(X[idx], t125, win), y_all[idx], ti, sp.contiguous_kfold(ti, 5), "riemann_ts_lr", K, keep_preds=True,
               analysis="feis_stage", condition=name, montage="emotiv14", window=f"{win[0]:g}:{win[1]:g}", split="contiguous_kfold5")
    # carry-over transfers (folds on all trials; bad masked per side)
    folds_all = sp.contiguous_kfold(tt, 5)
    transfers = [("perceived", "imagined"), ("imagined", "perceived"), ("overt", "imagined"), ("imagined", "overt"),
                 ("perceived", "imagined_early"), ("perceived", "imagined_late"), ("perceived", "overt")]
    for A, B in transfers:
        sa, wa = FEIS_STAGE_WIN[A]
        sb, wb = FEIS_STAGE_WIN[B]
        ctx.transfer(crop(X, t125, wa), crop(X, t125, wb), y_all, tt, folds_all, "riemann_ts_lr", K,
                     tr_mask=~bad[sa].to_numpy(), te_mask=~bad[sb].to_numpy(),
                     analysis="feis_transfer", montage="emotiv14", window=f"{wb[0]:g}:{wb[1]:g}", train=A, test=B, split="contiguous_kfold5")
    rec.flush("stage")

    # ---- (8) high-frequency (30-45 Hz) power: contrast + decoding; timing-only
    HF = {}
    for name in ("perceived", "fixation", "imagined", "overt", "rest"):
        stage, win = FEIS_STAGE_WIN[name]
        HF[name] = confounds.highfreq_power(crop(X256, t256, win), F["sf0"], HF_BAND_FEIS, exclude=())
        okm = ~bad[stage].to_numpy()
        idx, ti = subset(tt, okm)
        ctx.cv(HF[name][idx], y_all[idx], ti, sp.contiguous_kfold(ti, 5), "flat_lr", K, sfreq=None,
               analysis="feis_hf_decode", condition=name, montage="emotiv14_hf30_45", window=f"{win[0]:g}:{win[1]:g}", split="contiguous_kfold5")
        ch = list(F["meta"]["ch_names"])
        for j, c in enumerate(ch):
            rec.measure(measure="hf_logpow_30_45", condition=name, channel=c, value=float(np.mean(HF[name][okm, j])), n=int(okm.sum()))
    Ft = confounds.timing_only_features(tt).to_numpy()
    ctx.cv(Ft, y_all, tt, folds_all, "flat_lr", K, sfreq=None, analysis="feis_timing", condition="phoneme", montage="timing", window="none", split="contiguous_kfold5")
    ctx.cv(Ft, y_all, tt, sp.leaky_random_kfold(tt, 5), "flat_lr", K, sfreq=None, analysis="feis_timing", condition="phoneme", montage="timing", window="none", split="LEAKY_random_kfold5")
    rec.flush("hf")

    # ---- (8b) leakage demonstrations on imagined [0, 5]
    stage, win = FEIS_STAGE_WIN["imagined"]
    idx, ti = subset(tt, ~bad[stage].to_numpy())
    yi = y_all[idx]
    Xi = crop(X[idx], t125, win)
    for sname, fo in (("LEAKY_random_kfold5", sp.leaky_random_kfold(ti, 5)), ("contiguous_kfold5", sp.contiguous_kfold(ti, 5))):
        ctx.cv(Xi, yi, ti, fo, "riemann_ts_lr", K, analysis="feis_leakage", condition="imagined", montage="emotiv14", window="6:11", split=sname, variant="trial_level")
    Xc, tcrop, C = make_crops(X[idx], t125, ti, win)
    yc = np.repeat(yi, C)
    for sname, fo, chk in (("LEAKY_crop_random_kfold5", crop_leaky_folds(len(tcrop), 5), False),
                           ("LEAKY_random_kfold5", sp.leaky_random_kfold(tcrop, 5), True),
                           ("contiguous_kfold5", sp.contiguous_kfold(tcrop, 5), True)):
        t0 = time.time()
        s, p = ctx.cv(Xc, yc, tcrop, fo, "riemann_ts_lr", K, check=chk, analysis="feis_leakage", condition="imagined", montage="emotiv14",
                      window="6:11", split=sname, variant="crops_per_crop", n_crops=C)
        if p is not None:
            rec.add(trial_aggregate_scores(p), seconds=time.time() - t0, analysis="feis_leakage", condition="imagined", montage="emotiv14",
                    window="6:11", split=sname, variant="crops_per_trial", decoder="riemann_ts_lr", n_crops=C)
    # stage-epoch leak: perceived/imagined/overt 5-s windows of the same trial as separate samples
    parts, tabs, ys, isim = [], [], [], []
    for nm in ("perceived", "imagined", "overt"):
        st, w = FEIS_STAGE_WIN[nm]
        okm = ~bad[st].to_numpy()
        ii, tsub = subset(tt, okm)
        parts.append(crop(X[ii], t125, w))
        tsub = tsub.copy()
        tsub["trial_group"] = tsub["trial_uid"].astype(str)
        tsub["trial_uid"] = tsub["trial_uid"].astype(str) + "#" + nm
        tsub["order_in_session"] = tsub["order_in_session"].astype(int) * 10 + {"perceived": 0, "imagined": 2, "overt": 3}[nm]
        tabs.append(tsub)
        ys.append(y_all[ii])
        isim.append(np.full(len(ii), nm == "imagined"))
    Xs = np.concatenate(parts)
    ts = pd.concat(tabs, ignore_index=True)
    ys_, isim = np.concatenate(ys), np.concatenate(isim)
    order = np.argsort(ts["order_in_session"].to_numpy(), kind="stable")
    Xs, ts, ys_, isim = Xs[order], ts.iloc[order].reset_index(drop=True), ys_[order], isim[order]
    for sname, fo, chk in (("LEAKY_stage_random_kfold5", crop_leaky_folds(len(ts), 5, seed=1), False),
                           ("LEAKY_random_kfold5", sp.leaky_random_kfold(ts, 5, seed=1), True),
                           ("contiguous_kfold5", sp.contiguous_kfold(ts, 5), True)):
        ctx.transfer(Xs, Xs, ys_, ts, fo, "riemann_ts_lr", K, tr_mask=np.ones(len(ts), bool), te_mask=isim, check=chk,
                     analysis="feis_leakage", condition="imagined", montage="emotiv14", window="6:11", split=sname, variant="stage_pooled")
    rec.flush("leak")
    return {"subject": subject, "cells": ctx.n, "seconds": time.time() - ctx.t0}


# ============================================================================ permutation tests
def perm_claim(claim: str, subject: str, n_perm: int, seed: int) -> dict:
    """Blocked permutation test with refitting (labels shuffled within runs) for key claims K1-K4."""
    from sdx import data, decoders, stats
    from sdx import splits as sp

    t0 = time.time()
    if claim in ("K1", "K2", "K3"):
        which = {"K1": ("speech8",), "K2": ("post5",), "K3": ("exg",)}[claim]
        D = ds_load(subject, which)
        t, tm = D["trials"], D["times"]
        m = ds_masks(t)
        idx, ti = subset(t, ~m["bad"] & (m["cond"] == "imagined"))
        y, _ = data.encode_labels(ti["label"], WORDS)
        folds = sp.cross_session(ti)
        if claim == "K1":
            X, fac, K = crop(D["speech8"][idx], tm, DS_WIN["late"]), decoders.decoder_factory("riemann_ts_lr", SF), 4
        elif claim == "K2":
            X, fac, K = crop(D["post5"][idx], tm, DS_WIN["cue"]), decoders.decoder_factory("riemann_ts_lr", SF), 4
        else:
            X, fac, K = crop(D["exg_lp8"][idx], tm, DS_WIN["late"]), decoders.decoder_factory("erp_slda", SF, lowpass=None), 4
    elif claim == "K4":
        F = feis_load(subject)
        tt, bad = F["trials"], F["bad"]
        idx, ti = subset(tt, ~bad["imagined"].to_numpy())
        classes = sorted(pd.unique(tt["label"].astype(str)))
        y, _ = data.encode_labels(ti["label"], classes)
        K = len(classes)
        folds = sp.contiguous_kfold(ti, 5)
        X, fac = crop(F["X125"][idx], F["t125"], FEIS_STAGE_WIN["imagined"][1]), decoders.decoder_factory("riemann_ts_lr", SF)
    else:
        raise ValueError(claim)
    res = stats.permutation_test(fac, X, y, ti, folds, n_perm=n_perm, metric="info_bits", permute_within="run", seed=seed, n_classes=K)
    out = {"claim": claim, "subject": subject, "observed": float(res["observed"]), "p": float(res["p"]), "n_perm": int(n_perm),
           "null": [float(v) for v in res["null"]], "bal_acc": float(res["observed_scores"]["bal_acc"]), "seconds": time.time() - t0}
    from cloud.common import vol

    os.makedirs(f"{OUT}/perm", exist_ok=True)
    pd.DataFrame([{**{k: v for k, v in out.items() if k != "null"}, "null": ",".join(f"{v:.6g}" for v in out["null"])}]).to_parquet(
        f"{OUT}/perm/{claim}_{subject}.parquet", index=False)
    vol.commit()
    return {k: v for k, v in out.items() if k != "null"}


# ============================================================================ probe (timing, permuted labels)
def probe(subject_ds: str = "sub-01", subject_feis: str = "01") -> dict:
    from sdx import data
    from sdx import splits as sp

    out: dict = {}
    t0 = time.time()
    D = ds_load(subject_ds, ("eeg128", "speech8", "post5", "exg", "hf"))
    out["ds_load_s"] = time.time() - t0
    out["picks"] = D["picks"]
    t, tm = D["trials"], D["times"]
    m = ds_masks(t)
    idx, ti = subset(t, ~m["bad"] & (m["cond"] == "imagined"))
    y, _ = data.encode_labels(ti["label"], WORDS)
    y = shuffle_within(y, ti["run"].astype(str) + ti["session"].astype(str), seed=123)  # permuted: no real result
    folds = sp.cross_session(ti)
    for key, win, dec, kw in (("eeg128", (1.0, 1.5), "riemann_ts_lr", {}), ("eeg128", DS_WIN["late"], "riemann_ts_lr", {}),
                              ("speech8", (1.0, 1.5), "riemann_ts_lr", {}), ("speech8", DS_WIN["late"], "riemann_ts_lr", {}),
                              ("post5_lp8", DS_WIN["late"], "erp_slda", {"lowpass": None}), ("exg_lp8", DS_WIN["late"], "erp_slda", {"lowpass": None})):
        t1 = time.time()
        run_cv(crop(D[key][idx], tm, win), y, ti, folds, dec, SF, 4, **kw)
        out[f"cv_{key}_{win[0]}_{win[1]}_{dec}_s"] = time.time() - t1
    t1 = time.time()
    Xc, tcrop, C = make_crops(D["speech8"][idx], tm, ti, DS_WIN["late"])
    run_cv(Xc, np.repeat(y, C), tcrop, sp.contiguous_kfold(tcrop, 5), "riemann_ts_lr", SF, 4)
    out["cv_speech8_crops_contig_s"] = time.time() - t1
    del D
    t1 = time.time()
    F = feis_load(subject_feis)
    out["feis_load_s"] = time.time() - t1
    tt, bad = F["trials"], F["bad"]
    idx, ti = subset(tt, ~bad["imagined"].to_numpy())
    classes = sorted(pd.unique(tt["label"].astype(str)))
    yf, _ = data.encode_labels(ti["label"], classes)
    yf = shuffle_within(yf, ti["run"].astype(str), seed=7)
    fo = sp.contiguous_kfold(ti, 5)
    for win in ((6.0, 11.0), (6.0, 6.5)):
        t1 = time.time()
        run_cv(crop(F["X125"][idx], F["t125"], win), yf, ti, fo, "riemann_ts_lr", SF, len(classes))
        out[f"feis_cv_{win[0]}_{win[1]}_s"] = time.time() - t1
    t1 = time.time()
    Xc, tcrop, C = make_crops(F["X125"][idx], F["t125"], ti, (6.0, 11.0))
    run_cv(Xc, np.repeat(yf, C), tcrop, sp.contiguous_kfold(tcrop, 5), "riemann_ts_lr", SF, len(classes))
    out["feis_cv_crops_s"] = time.time() - t1
    out["feis_n_trials"] = int(len(tt))
    out["feis_bad"] = {s: float(bad[s].mean()) for s in STAGE}
    out["total_s"] = time.time() - t0
    return out


# ============================================================================ KaraOne (added on resume, pre-registered in REPORT §0.6)
KARA = "karaone"
KARA_SUBJECTS = ["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18", "MM19", "MM20", "MM21", "P02"]
PHONEMIC = ["iy", "uw", "piy", "tiy", "diy", "m", "n"]
KWORDS = ["pat", "pot", "knew", "gnaw"]
KSPEECH8 = ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"]


def _decim_feats(X, sf0, lp=8.0, sf_out=20.0):
    from sdx import data

    Xf = data.filter_epochs(X, sf0, (None, lp))
    Xd, _ = data.resample_epochs(Xf, sf0, sf_out)
    return Xd.reshape(len(Xd), -1).astype(np.float32)


def kara_subject(subject: str) -> dict:
    """KaraOne: photodiode leakage, EOG, timing, block/time confound, leaky vs contiguous splits."""
    from sdx import confounds, data, schema
    from sdx import splits as sp

    rec = Recorder(KARA, subject, "kara")
    ctx = Ctx(rec, log_every=10)
    meta = schema.load_meta(KARA)
    names = list(meta["ch_names"])
    std = [str(s) for s in meta["ch_std"]]
    types = list(meta["ch_types"])
    badch = set(meta["bad_channels"].get(subject, [])) | {"M1", "M2"}
    eeg_idx = [i for i, t in enumerate(types) if t == "eeg" and names[i] not in badch]
    sp8 = [eeg_idx.index(std.index(c)) for c in KSPEECH8 if std.index(c) in eeg_idx]
    out = {}
    for c in ("perceived", "imagined"):
        t = data.select(KARA, subjects=[subject], conditions=[c], include_bad=False)
        X, info = data.load_epochs(KARA, t, picks=eeg_idx, band=BAND, sfreq=SF, meta=meta)
        Xe, _ = data.load_epochs(KARA, t, picks="eog", band=(None, 8.0), sfreq=SF, meta=meta)
        Xp, ip = data.load_epochs(KARA, t, picks=["name:EMG"], band=None, sfreq=None, meta=meta)
        out[c] = dict(t=t, X=X, Xe=Xe, Xp=Xp, tm=np.asarray(info["times"]), tp=np.asarray(ip["times"]), sfp=float(ip["sfreq"]))
    rec.measure(measure="channels", value=float(len(eeg_idx)), note=",".join(names[i] for i in eeg_idx))

    for c, W in (("perceived", {"stim": (0.0, 2.0)}), ("imagined", {"imag": (0.0, 5.0), "imag_early": (0.0, 1.0), "imag_late": (1.0, 5.0)})):
        d = out[c]
        t, lab = d["t"], d["t"]["label"].astype(str).to_numpy()
        isw = np.isin(lab, KWORDS)
        blocks = {"phonemic7": (~isw, PHONEMIC), "words4": (isw, KWORDS)}
        y11, _ = data.encode_labels(lab, PHONEMIC + KWORDS)
        for wn, win in W.items():
            Xw = crop(d["X"], d["tm"], win)
            Xs8 = Xw[:, sp8]
            Xeog = crop(d["Xe"], d["tm"], win)
            Fpd = _decim_feats(crop(d["Xp"], d["tp"], win), d["sfp"])
            Fpd_stats = np.stack([f(crop(d["Xp"], d["tp"], win)[:, 0], axis=1) for f in (np.mean, np.std, np.min, np.max)], 1)
            Fpd = np.concatenate([Fpd, Fpd_stats], 1)
            primary = wn in ("stim", "imag")
            # within-block, contiguous (proper)
            for bname, (mask, cls) in blocks.items():
                idx, tb = subset(t, mask)
                yb, _ = data.encode_labels(lab[idx], cls)
                fo = sp.contiguous_kfold(tb, 5)
                kw = dict(condition=f"{c}_{bname}", window=wn, split="contiguous_kfold5")
                ctx.cv(Fpd[idx], yb, tb, fo, "flat_lr", len(cls), sfreq=None, analysis="kara_photodiode", montage="photodiode", **kw)
                ctx.cv(Xw[idx], yb, tb, fo, "riemann_ts_lr", len(cls), analysis="kara_eeg", montage="eeg_avgref", **kw)
                if primary:
                    ctx.cv(Xs8[idx], yb, tb, fo, "riemann_ts_lr", len(cls), analysis="kara_eeg", montage="speech8_avgref", **kw)
                    ctx.cv(Xeog[idx], yb, tb, fo, "erp_slda", len(cls), dec_kw={"lowpass": None}, analysis="kara_eog", montage="eog2", **kw)
                    ctx.cv(confounds.timing_only_features(tb).to_numpy(), yb, tb, fo, "flat_lr", len(cls), sfreq=None,
                           analysis="kara_timing", montage="timing", **kw)
                    ctx.cv(Xw[idx], yb, tb, sp.leaky_random_kfold(tb, 5), "riemann_ts_lr", len(cls), analysis="kara_leakage", montage="eeg_avgref",
                           condition=f"{c}_{bname}", window=wn, split="LEAKY_random_kfold5", variant="within_block")
            if not primary:
                continue
            # published-style 11-class, random CV over the whole blocked session (LEAKY)
            lk = sp.leaky_random_kfold(t, 5)
            kw = dict(condition=f"{c}_all11", window=wn, split="LEAKY_random_kfold5")
            ctx.cv(Fpd, y11, t, lk, "flat_lr", 11, sfreq=None, analysis="kara_photodiode", montage="photodiode", **kw)
            ctx.cv(Xw, y11, t, lk, "riemann_ts_lr", 11, analysis="kara_leakage", montage="eeg_avgref", variant="all11", **kw)
            ctx.cv(confounds.timing_only_features(t).to_numpy(), y11, t, lk, "flat_lr", 11, sfreq=None, analysis="kara_timing", montage="timing", **kw)
            # block (phonemic vs word) vs time-in-session control (1st vs 2nd half of phonemic block), random CV
            yb = isw.astype(int)
            iph = np.flatnonzero(~isw)
            th = t.iloc[iph].reset_index(drop=True)
            yh = (np.arange(len(iph)) >= len(iph) // 2).astype(int)
            for name, Xc_, yc_, tc_ in (("block_phon_vs_word", Xw, yb, t), ("time_phon_half1_vs_half2", Xw[iph], yh, th)):
                ctx.cv(Xc_, yc_, tc_, sp.leaky_random_kfold(tc_, 5), "riemann_ts_lr", 2, analysis="kara_block", montage="eeg_avgref",
                       condition=f"{c}_{name}", window=wn, split="LEAKY_random_kfold5")
                Fp_ = Fpd if name.startswith("block") else Fpd[iph]
                ctx.cv(Fp_, yc_, tc_, sp.leaky_random_kfold(tc_, 5), "flat_lr", 2, sfreq=None, analysis="kara_block", montage="photodiode",
                       condition=f"{c}_{name}", window=wn, split="LEAKY_random_kfold5")
        rec.flush(c)
    return {"subject": subject, "cells": ctx.n, "seconds": time.time() - ctx.t0}


def feis_stage_leak(subject: str) -> dict:
    """Re-run only the FEIS stage-pooled leakage cells (fix: check flag was not passed through on the first run)."""
    from sdx import data
    from sdx import splits as sp

    rec = Recorder(FEIS, subject, "feisfix")
    ctx = Ctx(rec)
    F = feis_load(subject)
    tt, X, bad, t125 = F["trials"], F["X125"], F["bad"], F["t125"]
    classes = sorted(pd.unique(tt["label"].astype(str)))
    y_all, classes = data.encode_labels(tt["label"], classes)
    K = len(classes)
    parts, tabs, ys, isim = [], [], [], []
    for nm in ("perceived", "imagined", "overt"):
        st, w = FEIS_STAGE_WIN[nm]
        ii, tsub = subset(tt, ~bad[st].to_numpy())
        parts.append(crop(X[ii], t125, w))
        tsub = tsub.copy()
        tsub["trial_group"] = tsub["trial_uid"].astype(str)
        tsub["trial_uid"] = tsub["trial_uid"].astype(str) + "#" + nm
        tsub["order_in_session"] = tsub["order_in_session"].astype(int) * 10 + {"perceived": 0, "imagined": 2, "overt": 3}[nm]
        tabs.append(tsub)
        ys.append(y_all[ii])
        isim.append(np.full(len(ii), nm == "imagined"))
    Xs, ts = np.concatenate(parts), pd.concat(tabs, ignore_index=True)
    ys_, isim = np.concatenate(ys), np.concatenate(isim)
    order = np.argsort(ts["order_in_session"].to_numpy(), kind="stable")
    Xs, ts, ys_, isim = Xs[order], ts.iloc[order].reset_index(drop=True), ys_[order], isim[order]
    ctx.transfer(Xs, Xs, ys_, ts, crop_leaky_folds(len(ts), 5, seed=1), "riemann_ts_lr", K, tr_mask=np.ones(len(ts), bool), te_mask=isim, check=False,
                 analysis="feis_leakage", condition="imagined", montage="emotiv14", window="6:11", split="LEAKY_stage_random_kfold5", variant="stage_pooled")
    rec.flush("leak")
    return {"subject": subject, "cells": ctx.n}


# ============================================================================ UGR-MINDVOICE cue-modality test (added on resume, REPORT §0.7)
UGR = "ugr_mindvoice"
UGR_SUBJECTS = [f"sub-{i:02d}" for i in range(1, 16)]
UGR_WIN = {"baseline": (-1.0, 0.0), "cue": (0.0, 0.75), "imagery": (2.25, 3.25)}
VOWELS = ["A", "E", "I", "O", "U"]


def ugr_subject(subject: str) -> dict:
    from sdx import confounds, data, schema
    from sdx import splits as sp

    rec = Recorder(UGR, subject, "ugr")
    ctx = Ctx(rec, log_every=5)
    meta = schema.load_meta(UGR)
    t = data.select(UGR, subjects=[subject], conditions=["imagined"], include_bad=False)
    t = t[(t["stim_set"].astype(str) == "syllables") & t["cue_modality"].astype(str).isin(["audio", "text"])].reset_index(drop=True)
    vow = t["vowel"].astype(str).str.upper().str[0].to_numpy()
    keep = np.isin(vow, VOWELS)
    t, vow = t[keep].reset_index(drop=True), vow[keep]
    X, info = data.load_epochs(UGR, t, picks="eeg", band=BAND, sfreq=SF, meta=meta)
    sd = X.std(axis=(0, 2))
    good = sd < 5 * np.median(sd)  # label-free channel screen, then common average reference
    X = X[:, good]
    X = X - X.mean(axis=1, keepdims=True)
    tm = np.asarray(info["times"])
    names = [n for n, g in zip([meta["ch_names"][i] for i in data.resolve_picks(meta, "eeg")], good) if g]
    std = [str(s) for s in np.asarray(meta["ch_std"], dtype=object)[data.resolve_picks(meta, "eeg")][good]]
    sp8 = [std.index(c) for c in ["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"] if c in std]
    rec.measure(measure="channels", value=float(good.sum()), note=",".join(names), n_trials=int(len(t)))
    mod = (t["cue_modality"].astype(str).to_numpy() == "text").astype(int)
    yv, _ = data.encode_labels(vow, VOWELS)
    fo = sp.contiguous_kfold(t, 5)
    for wn, win in UGR_WIN.items():
        Xw = crop(X, tm, win)
        for mo, Xm in (("eeg_car", Xw), ("speech8_car", Xw[:, sp8])):
            ctx.cv(Xm, mod, t, fo, "riemann_ts_lr", 2, analysis="ugr_modality", condition="imagined_syll", montage=mo, window=wn, split="contiguous_kfold5")
            if wn == "baseline":
                continue
            ctx.cv(Xm, yv, t, fo, "riemann_ts_lr", 5, analysis="ugr_vowel", condition="imagined_syll", montage=mo, window=wn, split="contiguous_kfold5", train="both", test="both")
            for A, B in ((0, 0), (1, 1), (0, 1), (1, 0)):
                nm = {0: "audio", 1: "text"}
                ctx.transfer(Xm, Xm, yv, t, fo, "riemann_ts_lr", 5, tr_mask=mod == A, te_mask=mod == B, analysis="ugr_vowel", condition="imagined_syll",
                             montage=mo, window=wn, split="contiguous_kfold5", train=nm[A], test=nm[B])
        ctx.cv(crop(X, tm, win)[:, sp8], mod, t, sp.leaky_random_kfold(t, 5), "riemann_ts_lr", 2, analysis="ugr_modality", condition="imagined_syll",
               montage="speech8_car", window=wn, split="LEAKY_random_kfold5")
    ctx.cv(confounds.timing_only_features(t).to_numpy(), mod, t, fo, "flat_lr", 2, sfreq=None, analysis="ugr_modality", condition="imagined_syll",
           montage="timing", window="none", split="contiguous_kfold5")
    rec.flush("all")
    return {"subject": subject, "cells": ctx.n, "seconds": time.time() - ctx.t0}
