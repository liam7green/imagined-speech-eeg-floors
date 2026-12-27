"""R2-D5: information-ceiling forward simulation (intracranial speech -> simulated EEG/MEG/OPM).

Run from the project root:
    PYTHONPATH=. .venv/bin/modal run experiments/r2_d5_forward_ceiling/app.py::fetch
    PYTHONPATH=. .venv/bin/modal run experiments/r2_d5_forward_ceiling/app.py::inspect
Outputs: /vol/raw/verwoert2022/, /vol/results/r2_d5/
"""
from __future__ import annotations

from pathlib import Path

import modal

from cloud.common import CPU_M, CPU_S, CPU_L, VOL, app_tags, base_image, vol, with_local

HERE = Path(__file__).resolve().parent
image = with_local(base_image.uv_pip_install("pynwb", "nibabel")).add_local_file(
    str(HERE / "d5lib.py"), "/root/d5lib.py")
app = modal.App("sd-r2-d5-forward", tags=app_tags("r2_d5"))

RAW = f"{VOL}/raw/verwoert2022"
OUT = f"{VOL}/results/r2_d5"
OSF_FILE = "https://api.osf.io/v2/nodes/nrgx6/files/osfstorage/"


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def fetch() -> dict:
    """Download the iBIDS zip (2.8 GB, CC-BY 4.0) to the volume and extract it (no code is executed)."""
    import json, os, subprocess, zipfile, hashlib
    os.makedirs(RAW, exist_ok=True)
    meta = json.loads(subprocess.run(["curl", "-sL", OSF_FILE], capture_output=True, text=True).stdout)
    f = [d for d in meta["data"] if d["attributes"]["name"].endswith(".zip")][0]
    url = f["links"]["download"]
    zp = f"{RAW}/SingleWordProductionDutch-iBIDS.zip"
    if not os.path.exists(zp) or os.path.getsize(zp) != f["attributes"]["size"]:
        subprocess.run(["curl", "-sL", "-o", zp, url], check=True)
    size = os.path.getsize(zp)
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        for n in names:
            if ".." in n or n.startswith("/"):
                raise ValueError(f"unsafe zip member {n}")
        z.extractall(f"{RAW}/x")
    os.remove(zp)
    vol.commit()
    return {"size": size, "n": len(names), "first": names[:80]}



def _lib():
    import sys
    if "/root" not in sys.path:
        sys.path.insert(0, "/root")
    import d5lib
    return d5lib


@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def forwards(names: str = "") -> dict:
    """Build fixed-orientation gains for every sensor configuration (fsaverage, 3-layer BEM)."""
    import json, os, time
    import numpy as np
    L = _lib()
    os.makedirs(f"{OUT}/fwd", exist_ok=True)
    out = {}
    for name in (names.split(",") if names else list(L.CONFIGS)):
        t0 = time.time()
        G, meta = L.build_forward(name)
        np.save(f"{OUT}/fwd/G_{name}.npy", G)
        json.dump(meta, open(f"{OUT}/fwd/G_{name}.json", "w"))
        out[name] = dict(shape=list(G.shape), n_src_used=meta["n_src_used"], s=round(time.time() - t0, 1),
                         g_absmax=float(np.abs(G).max()))
        print(name, out[name], flush=True)
        vol.commit()
    return out


@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def calibrate() -> dict:
    """Fit the background-noise model to real resting EEG (ds003626 rest pseudo-trials, BioSemi 128, avg ref)
    and build per-configuration background / alpha covariances and EMG maps."""
    import json, os
    import numpy as np, pandas as pd
    import scipy.signal as ss
    L = _lib()
    src = L.load_src()
    meta = json.load(open(f"{VOL}/std/ds003626/meta.json"))
    eeg = [i for i, t in enumerate(meta["ch_types"]) if t == "eeg"]
    pos_real = np.array([meta["ch_pos"][i] for i in eeg], float)
    tr = pd.read_parquet(f"{VOL}/std/ds003626/trials.parquet")
    tr = tr[(tr.condition == "rest") & (~tr.bad)]
    segs = []
    for f, g in tr.groupby("file"):
        X = np.load(f"{VOL}/std/ds003626/{f}", mmap_mode="r", allow_pickle=False)
        segs.append(np.asarray(X[g["row"].to_numpy()][:, eeg, :], np.float64))
    X = np.concatenate(segs)  # n, 128, t  (µV)
    X = X - X.mean(1, keepdims=True)
    sf = meta["sfreq"]
    f, P = ss.welch(X, sf, nperseg=int(sf), axis=-1)
    P = np.median(P, axis=0)  # ch x f
    Pm = np.median(P, axis=0)
    # spatial correlation vs distance (2-30 Hz)
    Xb = ss.sosfiltfilt(ss.butter(4, [2, 30], "bandpass", fs=sf, output="sos"), X, axis=-1)
    Cr = np.mean([np.corrcoef(x) for x in Xb], axis=0)
    D = np.linalg.norm(pos_real[:, None] - pos_real[None], axis=-1)
    bins = np.linspace(0.0, 0.2, 11)
    iu = np.triu_indices(len(eeg), 1)
    def curve(C):
        c = C[iu]; d = D[iu] if C.shape[0] == len(eeg) else None
        return c
    real_curve = [float(np.mean(Cr[iu][(D[iu] >= bins[b]) & (D[iu] < bins[b + 1])])) for b in range(10)]
    # simulated eeg128 (biosemi128) covariances for candidate kernel widths
    G, gm = L.load_forward("eeg128")
    R = L.reference_matrix(gm)
    nv0 = len(src[0]["vertno"])
    area = np.r_[src[0]["src_area"], src[1]["src_area"]]
    GA = (G * area[None]).astype(np.float64) * 1e6   # µV per (A/m) of density
    GA_h = [GA[:, :nv0], GA[:, nv0:]]
    pos_sim = np.array(gm["pos"])
    Ds = np.linalg.norm(pos_sim[:, None] - pos_sim[None], axis=-1)
    ius = np.triu_indices(len(pos_sim), 1)
    fits = {}
    for sk in (0.005, 0.01, 0.02, 0.04):
        C = R @ L.kernel_cov(src, GA_h, sk) @ R.T
        sd = np.sqrt(np.diag(C))
        Cc = C / np.outer(sd, sd)
        sim_curve = [float(np.mean(Cc[ius][(Ds[ius] >= bins[b]) & (Ds[ius] < bins[b + 1])])) if np.any((Ds[ius] >= bins[b]) & (Ds[ius] < bins[b + 1])) else np.nan for b in range(10)]
        err = float(np.nanmean((np.array(sim_curve) - np.array(real_curve)) ** 2))
        fits[sk] = dict(curve=sim_curve, err=err, C=C)
    sk_best = min(fits, key=lambda k: fits[k]["err"])
    Cb = fits[sk_best]["C"]
    cm = float(np.median(np.diag(Cb)))
    # temporal fit on the median channel PSD: power law 2-25 Hz (excluding 7-14 Hz), steeper above the knee
    m = (f >= 2) & (f <= 25) & ~((f >= 7) & (f <= 14))
    slope, icpt = np.polyfit(np.log(f[m] / 10.0), np.log(Pm[m]), 1)
    chi = float(-slope)
    s2_b = float(np.exp(icpt) / cm)  # (A/m)^2/Hz at 10 Hz
    f_knee = 25.0
    floor_hf = float(np.median(Pm[(f >= 60) & (f <= 95)]))
    b_knee = np.exp(icpt) * (f_knee / 10.0) ** (-chi)
    whitham = 30.0   # neural share of the >20 Hz scalp floor ~1/10-1/200 (Whitham 2007); geometric-ish middle
    chi2 = float(np.log(b_knee / (floor_hf / whitham)) / np.log(70.0 / f_knee))
    shape = L.brain_psd(chi, chi2, f_knee)
    brain_m = np.exp(icpt) * shape(np.maximum(f, 0.3))
    resid = Pm - brain_m
    ma = (f >= 6) & (f <= 15)
    f0 = float(f[ma][np.argmax(resid[ma])])
    peak = float(max(resid[ma].max(), 0))
    posterior = ["lateraloccipital", "superiorparietal", "inferiorparietal", "cuneus", "precuneus", "pericalcarine", "lingual"]
    import nibabel.freesurfer as nfs
    fsd = L.fsaverage_dir()
    mask = []
    for h, hemi in enumerate(("lh", "rh")):
        lab, ctab, names = nfs.read_annot(f"{fsd}/label/{hemi}.aparc.annot")
        names = [n.decode() for n in names]
        lv = lab[src[h]["vertno"]]
        mask.append(np.isin(np.array(names + ["?"], dtype=object)[np.where(lv >= 0, lv, len(names))], posterior))
    Ca_ref = R @ L.kernel_cov(src, GA_h, sk_best, mask=mask) @ R.T
    s2_a = peak / float(np.median(np.diag(Ca_ref)))
    # EMG (+ residual sensor noise) per real channel: excess over the extrapolated brain fit, 45-95 Hz
    brain_k = np.diag(Cb)[None, :] if False else None
    hf = (f >= 55) & (f <= 95)
    # per-channel brain level: scale median-channel brain spectrum by channel's 2-30 Hz power ratio
    lo = (f >= 2) & (f <= 30)
    ratio = P[:, lo].mean(1) / Pm[lo].mean()
    brain_hf = np.outer(ratio, brain_m[hf])
    emg_real = np.clip(np.median(P[:, hf] - brain_hf, axis=1), 0, None)  # µV^2/Hz
    params = dict(sigma_k=sk_best, chi=chi, chi2=chi2, f_knee=f_knee, floor_hf=floor_hf, whitham=whitham, s2_b=s2_b, s2_a=s2_a, alpha_f0=f0, alpha_bw=1.2,
                  real_curve=real_curve, fit_curves={str(k): v["curve"] for k, v in fits.items()},
                  fit_err={str(k): v["err"] for k, v in fits.items()},
                  f=f.tolist(), Pm_real=Pm.tolist(), emg_real_median=float(np.median(emg_real)),
                  emg_real_quantiles=np.percentile(emg_real, [10, 50, 90]).tolist(),
                  real_rms_1_40=float(np.sqrt(np.trapezoid(Pm[(f >= 1) & (f <= 40)], f[(f >= 1) & (f <= 40)]))),
                  n_rest_epochs=int(X.shape[0]))
    os.makedirs(f"{OUT}/fwd", exist_ok=True)
    np.save(f"{OUT}/fwd/emg_real.npy", emg_real)
    np.save(f"{OUT}/fwd/pos_real.npy", pos_real)
    # per-configuration covariances (unreferenced; sensor units µV or fT)
    for name, cfg in L.CONFIGS.items():
        Gc, mc = L.load_forward(name)
        unit = 1e6 if mc["kind"] == "eeg" else 1e15
        GAc = (Gc * area[None]).astype(np.float64) * unit
        GAc_h = [GAc[:, :nv0], GAc[:, nv0:]]
        np.save(f"{OUT}/fwd/Cbg_{name}.npy", (L.kernel_cov(src, GAc_h, sk_best) * s2_b).astype(np.float64))
        np.save(f"{OUT}/fwd/Calpha_{name}.npy", (L.kernel_cov(src, GAc_h, sk_best, mask=mask) * s2_a).astype(np.float64))
        if mc["kind"] == "eeg":
            pc = np.array(mc["pos"])
            u_r = (pos_real - pos_real.mean(0)); u_r /= np.linalg.norm(u_r, axis=1, keepdims=True)
            u_c = (pc - pc.mean(0)); u_c /= np.linalg.norm(u_c, axis=1, keepdims=True)
            nn_ = np.argmax(u_c @ u_r.T, axis=1)
            np.save(f"{OUT}/fwd/emg_{name}.npy", emg_real[nn_])
        print("cov", name, flush=True)
    json.dump(params, open(f"{OUT}/fwd/noise_params.json", "w"))
    vol.commit()
    return {k: v for k, v in params.items() if k not in ("f", "Pm_real", "fit_curves")}


@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def prep(sub: str) -> dict:
    """Load one participant, preprocess, register contacts to fsaverage, compute targets and the
    intracranial reference decoding (all contacts and cortical source contacts)."""
    import json, os, time
    import numpy as np
    from scipy.spatial import cKDTree
    import scipy.signal as ss
    L = _lib()
    t0 = time.time()
    d = L.load_subject(sub)
    v_all = L.preprocess_ieeg(d["ieeg"], d["names"])
    T = v_all.shape[1]
    nfr = min(L.n_frames(T, L.FS), L.n_frames(len(d["audio"]), d["sr_audio"]))
    mel = L.mel_spec(d["audio"], d["sr_audio"], nfr)
    ev = d["events"]
    wv = ev[ev.trial_type == "word"]
    onsets = wv.onset.to_numpy(float)
    words = [str(w) for w in wv.value]
    pial = L.read_pial(sub)
    fsp = L.fsaverage_pial()
    Taff, icp_err = L.affine_icp(np.vstack(pial), np.vstack(fsp))
    coords = d["coords"]
    labels = d["labels"]
    tree = cKDTree(np.vstack(pial))
    ok = np.all(np.isfinite(coords), axis=1)
    dn = np.full(len(coords), np.nan)
    dn[ok] = tree.query(coords[ok])[0]
    ctx = [i for i, l in enumerate(labels) if l.startswith("ctx_") and ok[i]]
    src = L.load_src()
    ann = [L.annot_labels(h, 0)[src[i]["vertno"]] for i, h in enumerate(("lh", "rh"))]
    hemi, sidx, dmap, matched = [], [], [], []
    for i in ctx:
        h = 0 if labels[i].startswith("ctx_lh_") else 1
        name = labels[i].split("_", 2)[2]
        p = (Taff[:3, :3] @ coords[i] + Taff[:3, 3]) / 1000.0
        rr = src[h]["rr"][src[h]["vertno"]]
        dist = np.linalg.norm(rr - p, axis=1)
        cand = np.nonzero(ann[h] == name)[0]
        if len(cand) and dist[cand].min() < 0.02:
            j = int(cand[np.argmin(dist[cand])]); matched.append(True)
        else:
            j = int(np.argmin(dist)); matched.append(False)
        hemi.append(h); sidx.append(j); dmap.append(float(dist[j]))
    v_ctx = v_all[ctx]
    # implied speech-evoked dipole density (LF 0.5-12 Hz, trial average, 0-2 s, peak |.|)
    lf = ss.sosfiltfilt(ss.butter(4, [0.5, 12], "bandpass", fs=L.FS, output="sos"), v_ctx, axis=1)
    st = np.round(onsets * L.FS).astype(int)
    W = int(2.0 * L.FS)
    st = st[st + W <= T]
    erp = np.mean([lf[:, s:s + W] for s in st], axis=0)
    erp_pk = np.abs(erp - erp[:, :int(0.1 * L.FS)].mean(1, keepdims=True)).max(1)  # µV
    dens = {}
    for A in (1, 5, 20):
        f = L.disk_factor(L.H_CONTACT, np.sqrt(A * 1e-4 / np.pi))
        m = 2 * L.SIGMA * erp_pk * 1e-6 / f * 1e3   # nAm/mm^2
        dens[A] = np.percentile(m, [10, 50, 90, 100]).round(4).tolist()
    os.makedirs(f"{OUT}/prep", exist_ok=True)
    np.savez(f"{OUT}/prep/{sub}.npz", v_ctx=v_ctx.astype(np.float32), mel=mel.astype(np.float32), onsets=onsets,
             hemi=np.array(hemi), sidx=np.array(sidx), dmap=np.array(dmap), erp_pk=erp_pk,
             ctx_labels=np.array([labels[i] for i in ctx]), ctx_names=np.array([d["names"][i] for i in ctx]),
             words=np.array(words), nfr=nfr)
    # intracranial reference decoding
    res = {}
    for tag, v in (("ieeg_all", v_all), ("ieeg_ctx", v_ctx)):
        feats = L.features(v, nfr)
        r = L.decode(feats, mel, onsets, fsets=("both", "hg", "lf"))
        res[tag] = {fs: {k: v2 for k, v2 in m.items() if not k.startswith("_")} for fs, m in r.items()}
        np.savez(f"{OUT}/prep/{sub}_{tag}_bits.npz", **{f"{fs}_full": m["_bits_full"] for fs, m in r.items()},
                 **{f"{fs}_spec": m["_bits_spec"] for fs, m in r.items()})
    summ = dict(sub=sub, n_all=len(d["names"]), n_ctx=len(ctx), icp_median_mm=icp_err,
                native_ctx_to_pial_mm=np.nanpercentile(dn[ctx], [10, 50, 90]).round(2).tolist(),
                map_dist_mm=(np.percentile(dmap, [10, 50, 90]) * 1000).round(2).tolist(),
                label_matched=float(np.mean(matched)), nfr=int(nfr), n_words=len(onsets),
                erp_pk_uV=np.percentile(erp_pk, [10, 50, 90]).round(2).tolist(), implied_density_nAm_mm2=dens,
                rms_uV=float(np.median(v_ctx.std(1))), decode=res, s=round(time.time() - t0, 1))
    json.dump(summ, open(f"{OUT}/prep/{sub}.json", "w"), indent=1)
    vol.commit()
    return summ


@app.local_entrypoint()
def prep_one(sub: str = "sub-01"):
    import json
    print(json.dumps(prep.remote(sub), indent=1))


@app.local_entrypoint()
def prep_all():
    import json
    subs = [f"sub-{i:02d}" for i in range(1, 11)]
    for r in prep.map(subs, return_exceptions=True):
        if isinstance(r, Exception):
            print("ERR", r); continue
        d = r["decode"]
        print(r["sub"], r["n_ctx"], r["icp_median_mm"], r["native_ctx_to_pial_mm"], r["label_matched"], r["implied_density_nAm_mm2"][5],
              {t: {fs: (round(m["r_mel"], 3), round(m["id_full_bits"], 3), round(m["r_shape"], 3)) for fs, m in d[t].items()} for t in d})


@app.local_entrypoint()
def calib():
    import json
    print(json.dumps(calibrate.remote(), indent=1))


AREAS = (1, 5, 20)
GAINS = (0.5, 3, 10, 30)


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=16384, timeout=7200)
def sim(sub: str, cfg: str, fast: bool = False) -> list:
    """All scenarios for one participant x sensor configuration. Writes rows + per-trial bits."""
    import json, os, time
    import numpy as np
    import scipy.signal as ss
    L = _lib()
    t0 = time.time()
    z = np.load(f"{OUT}/prep/{sub}.npz", allow_pickle=False)
    v = z["v_ctx"].astype(np.float32)
    mel, onsets, nfr = z["mel"], z["onsets"], int(z["nfr"])
    vtx = list(zip(z["hemi"].tolist(), z["sidx"].tolist()))
    T = v.shape[1]
    G, gm = L.load_forward(cfg)
    R = L.reference_matrix(gm)
    params = json.load(open(f"{OUT}/fwd/noise_params.json"))
    fam = L.sensor_family(cfg)
    unit_g = 1.0 if fam == "eeg" else 1e9      # µV per µV (EEG) or fT per µV (MEG)
    src = L.load_src()
    for s in src:
        s["_graph"] = L.src_graph(s)
    lo, hi = L.split_bands(v)
    env = np.abs(ss.hilbert(hi, axis=1)).astype(np.float32)
    rng = np.random.default_rng(abs(hash((sub, cfg))) % 2 ** 32)
    noise = {}
    ncomp = {}
    for lvl in ("low", "real"):
        noise[lvl], ncomp[lvl] = L.make_noise(cfg, lvl, T, params, rng)
    rows, bits = [], {}
    fsets_all = ("both", "hg", "lf")

    def run(S, tag, fsets=("both",), **kw):
        for lvl in kw.pop("levels", ("low", "real")):
            X = R @ (S + noise[lvl]) if S is not None else R @ noise[lvl]
            feats = L.features(X, nfr)
            res = L.decode(feats, mel, onsets, fsets=fsets)
            for fs_, m in res.items():
                key = f"{tag}|{lvl}|{fs_}"
                bits[key + "|full"] = m["_bits_full"]
                bits[key + "|spec"] = m["_bits_spec"]
                rows.append(dict(sub=sub, cfg=cfg, noise=lvl, fset=fs_, **kw,
                                 **{k: v2 for k, v2 in m.items() if not k.startswith("_")}))
            print(sub, cfg, tag, lvl, {fs: round(m["id_full_bits"], 3) for fs, m in res.items()},
                  round(time.time() - t0), flush=True)

    # null: noise only
    run(None, "null", A=0, coh="none", kappa=0.0, gain=0.0)
    transfer = {}
    f_c = L.disk_factor(L.H_CONTACT, L.R_COH_HG)
    for A in ((5,) if fast else AREAS):
        cells = L.patches_for_contacts(src, vtx, A * 1e-4)
        f_A = L.disk_factor(L.H_CONTACT, np.sqrt(A * 1e-4 / np.pi))
        Glo = L.contact_gains(G, src, cells, vtx, f_A, unit_g).astype(np.float32)
        transfer[A] = np.abs(R @ Glo).max(0).tolist()
        S_coh = Glo @ v
        # incoherent high band: real carrier on the centre sub-patch, independent carriers elsewhere
        S_inc = Glo @ lo
        for i, (h, idx, areas) in enumerate(cells):
            groups = L.subpatches(src, h, idx, L.A_SUB_HG, vtx[i][1])
            gs = []
            for g in groups:
                cell = [(h, g, src[h]["src_area"][g])]
                gs.append(L.contact_gains(G, src, cell, None, f_c, unit_g)[:, 0])
            gs = np.array(gs).T  # n_ch x K
            S_inc += np.outer(gs[:, 0], hi[i]).astype(np.float32)
            if gs.shape[1] > 1:
                U, sv, _ = np.linalg.svd(gs[:, 1:], full_matrices=False)
                r = int(min(8, (sv > sv[0] * 1e-3).sum()))
                Wm = (U[:, :r] * sv[:r]).astype(np.float32)
                S_inc += Wm @ (env[i][None] * L.hg_carriers(r, T, rng))
        for coh, S in (("coh", S_coh), ("incoh", S_inc)):
            central = (A == 5 and coh == "incoh")
            optimistic = (A == 20 and coh == "coh")
            run(S, f"A{A}_{coh}", fsets=fsets_all if (central or optimistic) else ("both",),
                A=A, coh=coh, kappa=1.0, gain=1.0)
            if A == 1 and coh == "incoh" and not fast:   # pre-registered pessimistic: imagined scaling
                run(0.5 * S, f"A{A}_{coh}_g0.5", fsets=fsets_all, A=A, coh=coh, kappa=1.0, gain=0.5, levels=("real",))
            if central and not fast:
                for g in GAINS:   # gain 0.5 == imagined/attempted ratio (Kunz 2025)
                    run(g * S, f"A{A}_{coh}_g{g}", fsets=fsets_all, A=A, coh=coh, kappa=1.0, gain=float(g),
                        levels=("real",))
        del S_coh, S_inc
    os.makedirs(f"{OUT}/sim", exist_ok=True)
    tag = "_fast" if fast else ""
    json.dump(dict(rows=rows, transfer=transfer, noise=ncomp, s=round(time.time() - t0, 1)),
              open(f"{OUT}/sim/{sub}_{cfg}{tag}.json", "w"))
    np.savez(f"{OUT}/sim/{sub}_{cfg}{tag}_bits.npz", **{k.replace("|", "__"): b for k, b in bits.items()})
    vol.commit()
    return rows


@app.local_entrypoint()
def sim_one(sub: str = "sub-03", cfg: str = "eeg128", fast: bool = True):
    rows = sim.remote(sub, cfg, fast)
    for r in rows:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in
               ("cfg", "noise", "fset", "A", "coh", "kappa", "gain", "r_mel", "r_env", "r_shape", "speech_auc", "id_full_bits", "id_spec_bits", "id_null_bits")})


@app.function(image=image, volumes={VOL: vol}, **CPU_L)
def sanity() -> dict:
    """(1) noise generator PSD; (2) absolute magnitudes for 10/30 nAm dipoles (cf. D4 sphere model);
    (3) contact->sensor transfer ratios vs patch radius; (4) MNE sample auditory N100: measured amplitudes
    vs our template prediction for the dipole moments fitted on the sample data."""
    import json, os
    import numpy as np
    import mne
    import nibabel.freesurfer as nfs
    L = _lib()
    out = {"white_check_psd2": L.white_check()}
    src = L.load_src()
    for s in src:
        s["_graph"] = L.src_graph(s)
    nv0 = len(src[0]["vertno"])
    fsd = L.fsaverage_dir()
    labs = {}
    for h, hemi in enumerate(("lh", "rh")):
        lab, ctab, names = nfs.read_annot(f"{fsd}/label/{hemi}.aparc.annot")
        names = [n.decode() for n in names]
        lv = lab[src[h]["vertno"]]
        labs[h] = np.array(names + ["?"], dtype=object)[np.where(lv >= 0, lv, len(names))]
    centre = np.r_[src[0]["rr"][src[0]["vertno"]], src[1]["rr"][src[1]["vertno"]]].mean(0)

    def pick(h, label, mode):
        idx = np.nonzero(labs[h] == label)[0]
        rr = src[h]["rr"][src[h]["vertno"][idx]]
        nn = src[h]["nn"][src[h]["vertno"][idx]]
        radial = np.abs(np.sum(nn * (rr - centre), 1) / np.linalg.norm(rr - centre, axis=1))
        dist = np.linalg.norm(rr - centre, axis=1)
        if mode == "crown":   # most radial among the outermost third
            ok = dist > np.percentile(dist, 66)
            return int(idx[ok][np.argmax(radial[ok])])
        if mode == "sulcal":  # most tangential among the outer half
            ok = dist > np.percentile(dist, 50)
            return int(idx[ok][np.argmin(radial[ok])])
        return int(idx[np.argmin(np.linalg.norm(rr - rr.mean(0), axis=1))])

    sites = {"precentral_crown_L": (0, pick(0, "precentral", "crown")),
             "precentral_sulcal_L": (0, pick(0, "precentral", "sulcal")),
             "heschl_L": (0, pick(0, "transversetemporal", "centroid")),
             "heschl_R": (1, pick(1, "transversetemporal", "centroid"))}
    mags = {}
    for cfg in ("eeg8", "eeg64", "eeg128", "squid102", "opm128", "opm128x3"):
        G, gm = L.load_forward(cfg)
        R = L.reference_matrix(gm)
        unit = 1e6 if gm["kind"] == "eeg" else 1e15
        d = {}
        for nm, (h, j) in sites.items():
            col = j + (0 if h == 0 else nv0)
            d[nm + "_10nAm"] = float(np.abs(R @ G[:, col]).max() * 10e-9 * unit)
        # bilateral N100-like: 30 nAm per Heschl's gyrus
        cols = [sites["heschl_L"][1], sites["heschl_R"][1] + nv0]
        d["N100_bilateral_30nAm"] = float(np.abs(R @ G[:, cols].sum(1)).max() * 30e-9 * unit)
        if cfg == "eeg8":
            cz = gm["ch_names"].index("Cz")
            keep = [i for i, n in enumerate(gm["ch_names"]) if n not in gm["ref"]]
            d["N100_Cz_minus_ears_30nAm"] = float((R @ G[:, cols].sum(1))[keep.index(cz)] * 30e-9 * unit)
        # contact->sensor transfer ratio vs patch radius at the precentral crown (contact at h = 2 mm)
        for rad_mm in (1.5, 4, 10, 20, 25):
            A = np.pi * (rad_mm * 1e-3) ** 2
            cells = L.patches_for_contacts(src, [sites["precentral_crown_L"]], A)
            g = L.contact_gains(G, src, cells, None, L.disk_factor(L.H_CONTACT, rad_mm * 1e-3), 1.0 if gm["kind"] == "eeg" else 1e9)
            d[f"transfer_r{rad_mm}mm"] = float(np.abs(R @ g[:, 0]).max())
        mags[cfg] = d
    out["magnitudes"] = mags
    # MNE sample data check
    try:
        sp = mne.datasets.sample.data_path(path=f"{VOL}/raw/mne_data", download=True, verbose=False)
        ev = mne.read_evokeds(f"{sp}/MEG/sample/sample_audvis-ave.fif", condition="Left Auditory", baseline=(None, 0), verbose=False)
        cov = mne.read_cov(f"{sp}/MEG/sample/sample_audvis-cov.fif", verbose=False)
        trans = f"{sp}/MEG/sample/sample_audvis_raw-trans.fif"
        bem = f"{sp}/subjects/sample/bem/sample-5120-5120-5120-bem-sol.fif"
        evc = ev.copy().crop(0.07, 0.12)
        mag = evc.copy().pick("mag")
        eeg = evc.copy().pick("eeg").set_eeg_reference("average", verbose=False)
        tpk = mag.times[np.argmax(np.sqrt((mag.data ** 2).mean(0)))]
        meas = {"t_peak": float(tpk), "mag_max_fT": float(np.abs(mag.copy().crop(tpk, tpk).data).max() * 1e15),
                "eeg_max_uV": float(np.abs(eeg.copy().crop(tpk, tpk).data).max() * 1e6)}
        Q = {}
        for side in ("Left", "Right"):
            sel = mne.read_vectorview_selection(f"{side}-temporal", info=ev.info)
            e1 = ev.copy().pick(sel).pick("meg").crop(tpk, tpk)
            dip, _ = mne.fit_dipole(e1, cov, bem, trans, verbose=False)
            Q[side] = float(dip.amplitude[0] * 1e9)
        meas["Q_fit_nAm"] = Q
        pred = {}
        for cfg in ("eeg64", "squid102"):
            G, gm = L.load_forward(cfg)
            R = L.reference_matrix(gm)
            unit = 1e6 if gm["kind"] == "eeg" else 1e15
            gsum = G[:, sites["heschl_L"][1]] * Q["Left"] * 1e-9 + G[:, sites["heschl_R"][1] + nv0] * Q["Right"] * 1e-9
            pred[cfg] = float(np.abs(R @ gsum).max() * unit)
        meas["pred_template"] = pred
        out["mne_sample"] = meas
    except Exception as e:  # report, don't fail the whole check
        out["mne_sample_error"] = repr(e)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(f"{OUT}/sanity.json", "w"), indent=1)
    vol.commit()
    return out


@app.local_entrypoint()
def sanity_run():
    import json
    print(json.dumps(sanity.remote(), indent=1))


@app.function(image=image, volumes={VOL: vol}, cpu=0.5, memory=1024, timeout=10800)
def orchestrate(subs: str = "", cfgs: str = "") -> dict:
    """Remote orchestrator: fan out sim(sub, cfg) and report failures (results are on the volume)."""
    L = _lib()
    S = subs.split(",") if subs else [f"sub-{i:02d}" for i in range(1, 11)]
    C = cfgs.split(",") if cfgs else ["opm128x3", "eeg256", "eeg128", "opm128", "squid102", "eeg64", "opm64", "eeg32", "eeg8"]
    args = [(s, c, False) for c in C for s in S]
    errs = []
    n = 0
    for a, r in zip(args, sim.starmap(args, return_exceptions=True)):
        if isinstance(r, Exception):
            errs.append((a, repr(r)[:300]))
        else:
            n += 1
        print(a, "ERR" if isinstance(r, Exception) else "ok", flush=True)
    return {"ok": n, "errors": errs}


@app.local_entrypoint()
def launch(subs: str = "", cfgs: str = ""):
    call = orchestrate.spawn(subs, cfgs)
    print("spawned", call.object_id)


CFG_ORDER = ["eeg8", "eeg32", "eeg64", "eeg128", "eeg256", "squid102", "opm64", "opm128", "opm128x3"]
CFG_LABEL = {"eeg8": "EEG-8 (EEG-8)", "eeg32": "EEG-32", "eeg64": "EEG-64", "eeg128": "EEG-128", "eeg256": "EEG-256",
             "squid102": "SQUID-102", "opm64": "OPM-64", "opm128": "OPM-128", "opm128x3": "OPM-128x3"}


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def summarize() -> dict:
    import glob, json, os
    import numpy as np, pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sdx.stats import subject_level
    vol.reload()
    D = f"{OUT}/summary"
    os.makedirs(D, exist_ok=True)
    rows, transfer, noise = [], [], []
    for f in sorted(glob.glob(f"{OUT}/sim/*.json")):
        if "_fast" in f:
            continue
        j = json.load(open(f))
        rows += j["rows"]
        for A, tr in j["transfer"].items():
            r0 = j["rows"][0]
            transfer.append(dict(sub=r0["sub"], cfg=r0["cfg"], A=int(A), median=float(np.median(tr)), p90=float(np.percentile(tr, 90)), max=float(np.max(tr))))
    sim = pd.DataFrame(rows)
    ref = []
    preps = {}
    for f in sorted(glob.glob(f"{OUT}/prep/sub-??.json")):
        j = json.load(open(f))
        preps[j["sub"]] = j
        for tag in ("ieeg_all", "ieeg_ctx"):
            for fs_, m in j["decode"][tag].items():
                ref.append(dict(sub=j["sub"], cfg=tag, fset=fs_, **m))
    ref = pd.DataFrame(ref)
    sim.to_csv(f"{D}/sim_rows.csv", index=False)
    ref.to_csv(f"{D}/ieeg_rows.csv", index=False)
    pd.DataFrame(transfer).to_csv(f"{D}/transfer.csv", index=False)
    metrics = ["id_full_bits", "id_spec_bits", "r_mel", "r_env", "r_shape", "speech_auc", "id_null_bits", "id_full_acc", "id_full_top5"]
    ctx = ref[ref.cfg == "ieeg_ctx"].set_index(["sub", "fset"])
    sim["ret_bits"] = [r.id_full_bits / ctx.loc[(r.sub, r.fset), "id_full_bits"] for r in sim.itertuples()]
    sim["ret_rmel"] = [r.r_mel / ctx.loc[(r.sub, r.fset), "r_mel"] for r in sim.itertuples()]
    keys = ["cfg", "A", "coh", "noise", "gain", "fset"]
    out = []
    for k, g in sim.groupby(keys):
        rec = dict(zip(keys, k), n=len(g))
        for m in metrics + ["ret_bits", "ret_rmel"]:
            s = subject_level(g[m].to_numpy())
            rec[m] = s["mean"]; rec[m + "_lo"] = s["ci_low"] if "ci_low" in s else s.get("ci", [np.nan, np.nan])[0]
            rec[m + "_hi"] = s["ci_high"] if "ci_high" in s else s.get("ci", [np.nan, np.nan])[1]
        rec["ret_bits_pooled"] = g.id_full_bits.sum() / sum(ctx.loc[(s_, f_), "id_full_bits"] for s_, f_ in zip(g["sub"], g.fset))
        out.append(rec)
    for k, g in ref.groupby(["cfg", "fset"]):
        rec = dict(cfg=k[0], fset=k[1], A=-1, coh="", noise="", gain=np.nan, n=len(g))
        for m in metrics:
            s = subject_level(g[m].to_numpy())
            rec[m] = s["mean"]; rec[m + "_lo"] = s.get("ci_low", np.nan); rec[m + "_hi"] = s.get("ci_high", np.nan)
        out.append(rec)
    T = pd.DataFrame(out)
    T.to_csv(f"{D}/group_table.csv", index=False)
    # ---- figures
    scen = {"optimistic (A20, coh, low noise)": dict(A=20, coh="coh", noise="low", gain=1.0),
            "central (A5, incoh, real noise)": dict(A=5, coh="incoh", noise="real", gain=1.0),
            "pessimistic (A1, incoh, real, g=0.5)": dict(A=1, coh="incoh", noise="real", gain=0.5)}
    def sel(**kw):
        m = np.ones(len(T), bool)
        for a, b in kw.items():
            m &= (T[a] == b).to_numpy()
        return T[m]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    x = np.arange(len(CFG_ORDER))
    ic = sel(cfg="ieeg_ctx", fset="both").iloc[0]
    for (nm, kw), col in zip(scen.items(), ["#2a9d8f", "#264653", "#e76f51"]):
        s = sel(fset="both", **kw).set_index("cfg").reindex(CFG_ORDER)
        ax[0].errorbar(x, s.id_full_bits, yerr=[s.id_full_bits - s.id_full_bits_lo, s.id_full_bits_hi - s.id_full_bits], marker="o", capsize=3, label=nm, color=col)
        ax[1].plot(x, 100 * s.ret_bits_pooled, marker="o", label=nm, color=col)
    ax[0].axhline(ic.id_full_bits, color="k", ls="--", label="intracranial (same cortical contacts)")
    ax[0].axhline(0, color="grey", lw=0.5)
    for a in ax:
        a.set_xticks(x); a.set_xticklabels([CFG_LABEL[c] for c in CFG_ORDER], rotation=35, ha="right")
    ax[0].set_ylabel("word identification, bits/trial (100-way)"); ax[0].legend(fontsize=7)
    ax[1].set_ylabel("% of intracranial bits retained"); ax[1].axhline(0, color="grey", lw=0.5)
    ax[0].set_title("Information surviving the forward projection (overt speech, 10 participants)")
    ax[1].set_title("Retention (pooled over participants)")
    plt.tight_layout(); plt.savefig(f"{D}/fig_info_loss.png", dpi=130); plt.close()
    # gain sweep
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for i, fs_ in enumerate(["both", "lf", "hg"]):
        for c in CFG_ORDER:
            s = T[(T.cfg == c) & (T.A == 5) & (T.coh == "incoh") & (T.noise == "real") & (T.fset == fs_)].sort_values("gain")
            if len(s):
                ax[i].plot(s.gain, s.id_full_bits, marker="o", label=CFG_LABEL[c], lw=2 if c in ("eeg8", "eeg128", "opm128") else 1)
        ax[i].axhline(sel(cfg="ieeg_ctx", fset=fs_).iloc[0].id_full_bits, color="k", ls="--", label="intracranial")
        ax[i].axvspan(10, 40, color="grey", alpha=0.12)
        ax[i].set_xscale("log"); ax[i].set_xlabel("source gain g (0.5 = imagined; >10 beyond physiological density)")
        ax[i].set_title(f"features: {fs_}  (A5, incoherent HG, real noise)"); ax[i].set_ylabel("bits/trial")
    ax[0].legend(fontsize=7)
    plt.tight_layout(); plt.savefig(f"{D}/fig_gain_sweep.png", dpi=130); plt.close()
    # feature analysis
    fig, ax = plt.subplots(figsize=(10, 4))
    w = 0.27
    groups = [("intracranial", dict(cfg="ieeg_ctx"))] + [(f"{CFG_LABEL[c]} {sn}", dict(cfg=c, **scen[sk]))
              for c in ("eeg8", "eeg128", "squid102", "opm128") for sn, sk in (("opt", list(scen)[0]), ("cen", list(scen)[1]))]
    for i, fs_ in enumerate(["hg", "lf", "both"]):
        vals = []
        for nm, kw in groups:
            s = sel(fset=fs_, **kw)
            vals.append(s.id_full_bits.iloc[0] if len(s) else np.nan)
        ax.bar(np.arange(len(groups)) + (i - 1) * w, vals, w, label=fs_)
    ax.set_xticks(np.arange(len(groups))); ax.set_xticklabels([g[0] for g in groups], rotation=40, ha="right", fontsize=8)
    ax.set_ylabel("bits/trial"); ax.legend(); ax.axhline(0, color="grey", lw=0.5)
    ax.set_title("Which features survive: high-gamma envelope vs low-frequency (<12 Hz)")
    plt.tight_layout(); plt.savefig(f"{D}/fig_features.png", dpi=130); plt.close()
    # noise calibration
    p = json.load(open(f"{OUT}/fwd/noise_params.json"))
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    f = np.array(p["f"]); Pm = np.array(p["Pm_real"])
    import sys; sys.path.insert(0, "/root"); import d5lib as L
    ax[0].loglog(f[1:], Pm[1:], "k", label="real EEG (ds003626 rest, median ch)")
    b = p["s2_b"] * float(np.median(np.diag(np.load(f"{OUT}/fwd/Cbg_eeg128.npy")))) / p["s2_b"]
    ax[0].loglog(f[1:], b * L.brain_psd(p["chi"], p["chi2"], p["f_knee"])(f[1:]), label="model brain background (pre-reference)")
    ax[0].axhline(p["emg_real_median"], color="r", ls=":", label="EMG+sensor floor (median ch)")
    ax[0].set_xlabel("Hz"); ax[0].set_ylabel("µV²/Hz"); ax[0].legend(fontsize=7)
    bins = np.linspace(0, 0.2, 11); bc = (bins[1:] + bins[:-1]) / 2
    ax[1].plot(bc * 100, p["real_curve"], "k", marker="o", label="real")
    for k, c in p["fit_curves"].items():
        ax[1].plot(bc * 100, c, marker=".", label=f"model σ={float(k)*1000:.0f} mm")
    ax[1].set_xlabel("electrode distance (cm)"); ax[1].set_ylabel("correlation 2-30 Hz"); ax[1].legend(fontsize=7)
    plt.tight_layout(); plt.savefig(f"{D}/fig_noise_calibration.png", dpi=130); plt.close()
    # ---- oracle spatial filter pass
    orows = []
    for f in sorted(glob.glob(f"{OUT}/oracle/*.json")):
        orows += json.load(open(f))
    if orows:
        O = pd.DataFrame(orows)
        O["ret_bits"] = [r.id_full_bits / ctx.loc[(r.sub, r.fset), "id_full_bits"] for r in O.itertuples()]
        O.to_csv(f"{D}/oracle_rows.csv", index=False)
        oo = []
        for k, g in O.groupby(["cfg", "A", "coh", "noise", "gain", "fset"]):
            rec = dict(zip(["cfg", "A", "coh", "noise", "gain", "fset"], k), n=len(g))
            for m in metrics + ["ret_bits"]:
                s_ = subject_level(g[m].to_numpy())
                rec[m] = s_["mean"]; rec[m + "_lo"] = s_["ci_low"]; rec[m + "_hi"] = s_["ci_high"]
            rec["ret_bits_pooled"] = g.id_full_bits.sum() / sum(ctx.loc[(s2, f2), "id_full_bits"] for s2, f2 in zip(g["sub"], g.fset))
            oo.append(rec)
        OT = pd.DataFrame(oo)
        OT.to_csv(f"{D}/group_oracle.csv", index=False)
        fig, ax = plt.subplots(1, 3, figsize=(16, 4.4))
        cf = [c for c in CFG_ORDER if c in set(OT.cfg)]
        x = np.arange(len(cf))
        for i, (nm, kw) in enumerate(scen.items()):
            for j, (lab, tab) in enumerate((("learned spatial filter", T), ("oracle MMSE spatial filter", OT))):
                m = np.ones(len(tab), bool)
                for a, b in dict(fset="both", **kw).items():
                    m &= (tab[a] == b).to_numpy()
                s_ = tab[m].set_index("cfg").reindex(cf)
                ax[i].bar(x + (j - 0.5) * 0.4, s_.id_full_bits, 0.4, yerr=[s_.id_full_bits - s_.id_full_bits_lo, s_.id_full_bits_hi - s_.id_full_bits], capsize=2, label=lab)
            ax[i].axhline(ic.id_full_bits, color="k", ls="--", label="intracranial")
            ax[i].set_xticks(x); ax[i].set_xticklabels([CFG_LABEL[c] for c in cf], rotation=35, ha="right", fontsize=8)
            ax[i].set_title(nm, fontsize=9); ax[i].set_ylabel("bits/trial"); ax[i].axhline(0, color="grey", lw=0.5)
        ax[0].legend(fontsize=7)
        plt.tight_layout(); plt.savefig(f"{D}/fig_oracle.png", dpi=130); plt.close()
    vol.commit()
    return {"n_sim_rows": len(sim), "n_jobs": int(sim.groupby(["sub", "cfg"]).ngroups), "n_oracle_rows": len(orows)}


@app.local_entrypoint()
def summary():
    print(summarize.remote())


def _build_signals(L, G, src, vtx, v, lo, hi, env, A, unit_g, rng):
    import numpy as np
    cells = L.patches_for_contacts(src, vtx, A * 1e-4)
    f_A = L.disk_factor(L.H_CONTACT, np.sqrt(A * 1e-4 / np.pi))
    f_c = L.disk_factor(L.H_CONTACT, L.R_COH_HG)
    Glo = L.contact_gains(G, src, cells, vtx, f_A, unit_g).astype(np.float32)
    S_coh = Glo @ v
    S_inc = Glo @ lo
    T = v.shape[1]
    for i, (h, idx, areas) in enumerate(cells):
        groups = L.subpatches(src, h, idx, L.A_SUB_HG, vtx[i][1])
        gs = np.array([L.contact_gains(G, src, [(h, g, src[h]["src_area"][g])], None, f_c, unit_g)[:, 0] for g in groups]).T
        S_inc += np.outer(gs[:, 0], hi[i]).astype(np.float32)
        if gs.shape[1] > 1:
            U, sv, _ = np.linalg.svd(gs[:, 1:], full_matrices=False)
            r = int(min(8, (sv > sv[0] * 1e-3).sum()))
            S_inc += (U[:, :r] * sv[:r]).astype(np.float32) @ (env[i][None] * L.hg_carriers(r, T, rng))
    return S_coh, S_inc


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=12288, timeout=7200)
def sim_oracle(sub: str, cfg: str) -> list:
    """Oracle spatial filtering: per band (0.5-12 Hz, 70-170 Hz) the MMSE estimate of each contact's own
    signal from the sensors, W = C_vS (C_S + C_N)^-1, using the KNOWN forward mixing and noise covariance
    (label-free, uses the clean simulated signals => an upper bound on any spatial filter). The decoder then
    sees n_ctx virtual channels, exactly like the intracranial reference."""
    import json, os, time
    import numpy as np
    import scipy.signal as ss
    L = _lib()
    t0 = time.time()
    z = np.load(f"{OUT}/prep/{sub}.npz", allow_pickle=False)
    v = z["v_ctx"].astype(np.float32)
    mel, onsets, nfr = z["mel"], z["onsets"], int(z["nfr"])
    vtx = list(zip(z["hemi"].tolist(), z["sidx"].tolist()))
    T = v.shape[1]
    G, gm = L.load_forward(cfg)
    R = L.reference_matrix(gm)
    params = json.load(open(f"{OUT}/fwd/noise_params.json"))
    unit_g = 1.0 if L.sensor_family(cfg) == "eeg" else 1e9
    src = L.load_src()
    for s in src:
        s["_graph"] = L.src_graph(s)
    lo, hi = L.split_bands(v)
    env = np.abs(ss.hilbert(hi, axis=1)).astype(np.float32)
    rng = np.random.default_rng(abs(hash((sub, cfg, "oracle"))) % 2 ** 32)
    noise = {lvl: R @ L.make_noise(cfg, lvl, T, params, rng)[0] for lvl in ("low", "real")}
    bands = {"lf": ss.butter(4, [0.5, 12], "bandpass", fs=L.FS, output="sos"),
             "hg": ss.butter(4, [70, 170], "bandpass", fs=L.FS, output="sos")}
    vb = {b: ss.sosfiltfilt(sos, v, axis=1)[:, ::4] for b, sos in bands.items()}
    nb = {(lvl, b): ss.sosfiltfilt(sos, noise[lvl], axis=1)[:, ::4] for lvl in noise for b, sos in bands.items()}
    rows = []
    plan = [(20, "coh", "low", 1.0), (5, "incoh", "real", 1.0), (1, "incoh", "real", 0.5),
            (5, "incoh", "real", 3.0), (5, "incoh", "real", 10.0)]
    cache = {}
    for A, coh, lvl, g in plan:
        if (A, coh) not in cache:
            S_coh, S_inc = _build_signals(L, G, src, vtx, v, lo, hi, env, A, unit_g, rng)
            cache = {(A, coh): R @ (S_coh if coh == "coh" else S_inc)}
            del S_coh, S_inc
        S = g * cache[(A, coh)]
        X = S + noise[lvl]
        feats = {}
        for b, sos in bands.items():
            Sb = ss.sosfiltfilt(sos, S, axis=1)[:, ::4]
            Cs = Sb @ Sb.T / Sb.shape[1]
            Cn = nb[(lvl, b)] @ nb[(lvl, b)].T / Sb.shape[1]
            Cvs = vb[b] @ Sb.T / Sb.shape[1]
            Ct = Cs + Cn
            Ct += np.eye(len(Ct)) * 1e-6 * np.trace(Ct) / len(Ct)
            W = np.linalg.solve(Ct, Cvs.T).T.astype(np.float32)   # n_ctx x n_sens
            feats[b] = L.features(W @ X, nfr)[b]
        res = L.decode(feats, mel, onsets, fsets=("both", "hg", "lf"))
        for fs_, m in res.items():
            rows.append(dict(sub=sub, cfg=cfg, noise=lvl, fset=fs_, A=A, coh=coh, gain=g, decoder="oracle_mmse",
                             **{k: v2 for k, v2 in m.items() if not k.startswith("_")}))
        print(sub, cfg, A, coh, lvl, g, {fs: round(m["id_full_bits"], 3) for fs, m in res.items()}, round(time.time() - t0), flush=True)
    os.makedirs(f"{OUT}/oracle", exist_ok=True)
    json.dump(rows, open(f"{OUT}/oracle/{sub}_{cfg}.json", "w"))
    vol.commit()
    return rows


@app.function(image=image, volumes={VOL: vol}, cpu=0.5, memory=1024, timeout=10800)
def orchestrate_oracle(cfgs: str = "") -> dict:
    S = [f"sub-{i:02d}" for i in range(1, 11)]
    C = cfgs.split(",") if cfgs else ["opm128x3", "eeg256", "eeg128", "opm128", "squid102", "eeg64", "eeg8"]
    args = [(s, c) for c in C for s in S]
    errs = []
    for a, r in zip(args, sim_oracle.starmap(args, return_exceptions=True)):
        if isinstance(r, Exception):
            errs.append((a, repr(r)[:300]))
        print(a, "ERR" if isinstance(r, Exception) else "ok", flush=True)
    return {"errors": errs}


@app.local_entrypoint()
def oracle_one(sub: str = "sub-03", cfg: str = "eeg128"):
    for r in sim_oracle.remote(sub, cfg):
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in ("A", "coh", "noise", "gain", "fset", "id_full_bits", "r_mel", "r_shape")})


@app.local_entrypoint()
def launch_oracle(cfgs: str = ""):
    print("spawned", orchestrate_oracle.spawn(cfgs).object_id)
