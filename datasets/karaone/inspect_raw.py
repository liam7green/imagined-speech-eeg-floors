"""Inspect extracted KaraOne files (epoch_inds, labels, .cnt header/events, .set header).

PYTHONPATH=. .venv/bin/modal run datasets/karaone/inspect_raw.py --subjects MM05,MM21,P02
"""

import modal

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-ingest-karaone-inspect", tags=app_tags("ingest-feis-karaone"))
PREFIX = "p/spoclab/users/szhao/EEG/data"


def _summ(v, depth=0):
    import numpy as np

    if isinstance(v, np.ndarray):
        if v.dtype == object:
            items = [_summ(x, depth + 1) for x in v.ravel()[:4]]
            return {"object_array": list(v.shape), "first": items}
        if v.dtype.names:
            return {"struct": list(v.dtype.names), "shape": list(v.shape)}
        return {"shape": list(v.shape), "dtype": str(v.dtype), "head": v.ravel()[:8].tolist()}
    return repr(v)[:200]


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=8192, timeout=1800)
def inspect(subj: str) -> dict:
    from pathlib import Path

    import mne
    import numpy as np
    import scipy.io as sio

    d = Path(VOL) / "raw" / "karaone" / subj / PREFIX / subj
    out: dict = {"subj": subj, "files": sorted(p.name for p in d.iterdir())}
    ei = sio.loadmat(d / "epoch_inds.mat")
    out["epoch_inds"] = {k: _summ(v) for k, v in ei.items() if not k.startswith("__")}
    for k, v in ei.items():
        if k.startswith("__"):
            continue
        arr = [np.asarray(x).ravel().tolist() for x in v.ravel()]
        out["epoch_inds"][k]["all"] = arr
    for name in ["kinect_data/labels.txt", f"kinect_data/{subj}.txt", f"kinect_data/{subj}_p.txt",
                 f"kinect_data/{subj}_ind.txt", "colour_inds.txt", f"{subj}.txt", f"{subj}_p.txt"]:
        p = d / name
        if p.exists():
            out[name] = p.read_text(errors="replace")[:3000]
    for p in sorted(d.glob("*.txt")):
        out[p.name] = p.read_text(errors="replace")[:3000]
    cnt = sorted(d.glob("*.cnt"))[0]
    out["cnt"] = cnt.name
    try:
        raw = mne.io.read_raw_cnt(cnt, preload=False, verbose="error")
        out["cnt_info"] = {"sfreq": raw.info["sfreq"], "n_times": raw.n_times, "ch_names": raw.ch_names,
                           "ch_types": raw.get_channel_types(), "meas_date": str(raw.info["meas_date"]),
                           "highpass": raw.info["highpass"], "lowpass": raw.info["lowpass"],
                           "n_annotations": len(raw.annotations)}
        ann = raw.annotations
        out["cnt_annotations_head"] = [(float(o), str(dsc)) for o, dsc in zip(ann.onset[:60], ann.description[:60])]
        desc, cnts = np.unique(ann.description, return_counts=True)
        out["cnt_annotation_counts"] = {str(a): int(b) for a, b in zip(desc, cnts)}
        x = raw.get_data(start=100000, stop=101000)
        out["cnt_sample_sd_uV"] = (x.std(axis=1) * 1e6).round(2).tolist()
    except Exception as e:  # noqa: BLE001
        out["cnt_error"] = repr(e)
    sets = sorted(d.glob("*.set"))
    if sets:
        try:
            m = sio.loadmat(sets[0], squeeze_me=True, struct_as_record=False)
            EEG = m.get("EEG", None)
            if EEG is None:
                out["set_keys"] = [k for k in m if not k.startswith("__")]
                EEG = m
                get = lambda k: m.get(k)  # noqa: E731
            else:
                get = lambda k: getattr(EEG, k, None)  # noqa: E731
            out["set_info"] = {k: _summ(get(k)) if isinstance(get(k), np.ndarray) else repr(get(k))[:300]
                               for k in ("nbchan", "pnts", "trials", "srate", "xmin", "xmax", "ref", "datfile",
                                         "filename", "setname", "comments")}
            hist = get("history")
            out["set_history"] = str(hist)[:4000]
            cl = get("chanlocs")
            if cl is not None:
                out["set_chan_labels"] = [getattr(c, "labels", None) for c in np.atleast_1d(cl)]
            ev = get("event")
            if ev is not None:
                ev = np.atleast_1d(ev)
                out["set_n_events"] = len(ev)
                out["set_events_head"] = [(getattr(e, "type", None), getattr(e, "latency", None)) for e in ev[:40]]
                ty = [str(getattr(e, "type", None)) for e in ev]
                u, c = np.unique(ty, return_counts=True)
                out["set_event_counts"] = {str(a): int(b) for a, b in zip(u, c)}
        except Exception as e:  # noqa: BLE001
            out["set_error"] = repr(e)
    from scipy.io import wavfile

    wavs = sorted((d / "kinect_data").glob("*.wav"), key=lambda p: int(p.stem) if p.stem.isdigit() else -1)
    out["n_wavs"] = len(wavs)
    info = []
    for p in wavs[:3]:
        sr, a = wavfile.read(p)
        info.append((p.name, int(sr), a.shape, float(len(a) / sr)))
    out["wav_head"] = info
    out["kinect_other"] = sorted({p.suffix for p in (d / "kinect_data").iterdir()})
    a3 = sorted((d / "kinect_data").glob("*.AnimU"))[:1]
    if a3:
        out["animu_head"] = a3[0].read_text(errors="replace")[:600]
    return out


@app.local_entrypoint()
def main(subjects: str = "MM05,MM21,P02", out: str = "/tmp/karaone_inspect.json"):
    import json

    res = list(inspect.map(subjects.split(",")))
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    for r in res:
        print(r["subj"], r.get("cnt_info", {}).get("sfreq"), r.get("cnt_info", {}).get("n_times"), r.get("cnt_error"), r.get("set_error"))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=16384, timeout=1800)
def aux_check(subj: str) -> dict:
    """Which aux channel carries what (EOG/ECG/EMG vs photodiode/audio)? MNE vs EEGLAB scaling."""
    from pathlib import Path

    import mne
    import numpy as np
    import scipy.io as sio
    from scipy import signal

    d = Path(VOL) / "raw" / "karaone" / subj / PREFIX / subj
    cnt = sorted(d.glob("*.cnt"))[0]
    raw = mne.io.read_raw_cnt(cnt, preload=True, verbose="error")
    out = {"subj": subj, "orig_units": str(raw._orig_units) if hasattr(raw, "_orig_units") else None}
    X = raw.get_data()  # volts
    ch = raw.ch_names
    ei = sio.loadmat(d / "epoch_inds.mat")
    c = np.array([np.asarray(x).ravel() for x in ei["clearing_inds"].ravel()], dtype=np.int64)
    t = np.array([np.asarray(x).ravel() for x in ei["thinking_inds"].ravel()], dtype=np.int64)
    s = np.array([np.asarray(x).ravel() for x in ei["speaking_inds"].ravel()], dtype=np.int64)
    st, sp = s[0::2], s[1::2]
    stats = {}
    for name in ["VEO", "HEO", "EKG", "EMG", "Trigger", "CZ", "T7", "FP1", "M1", "CB1"]:
        i = ch.index(name)
        x = X[i] * 1e6
        row = {"global_median": float(np.median(x)), "global_sd": float(x.std()), "p1": float(np.percentile(x, 1)),
               "p99": float(np.percentile(x, 99)), "n_unique_first1e5": int(len(np.unique(x[:100000])))}
        for lab, inds in [("rest", c), ("stim", st), ("think", t), ("speak", sp)]:
            vals = [x[a - 1: a - 1 + 2000] for a, b in inds[:-1]]
            seg = np.array(vals)
            hp = signal.sosfiltfilt(signal.butter(4, 20, "hp", fs=1000, output="sos"), seg, axis=-1)
            row[lab] = {"median": float(np.median(seg)), "sd_within": float(np.median(seg.std(axis=1))),
                        "hf_rms": float(np.median(np.sqrt((hp**2).mean(axis=1))))}
        stats[name] = row
    out["aux_stats"] = stats
    # Trigger channel transitions
    trig = X[ch.index("Trigger")]
    nz = np.flatnonzero(np.diff(trig) != 0)
    out["trigger_changes"] = int(len(nz))
    out["trigger_values"] = np.unique(trig).tolist()[:20]
    # Compare with EEGLAB .fdt (float32, nbchan x pnts) for one channel and sample range
    setf = sorted(d.glob("*.set"))[0]
    m = sio.loadmat(setf, squeeze_me=True, struct_as_record=False)["EEG"]
    nb, pn = int(m.nbchan), int(m.pnts)
    labels = [cc.labels for cc in np.atleast_1d(m.chanlocs)]
    fdt = np.memmap(d / str(m.datfile), dtype=np.float32, mode="r", shape=(pn, nb))  # EEGLAB stores column-major
    cmp = {}
    for name in ["CZ", "T7", "O1"]:
        j = labels.index(name)
        a = fdt[200000:200100, j].astype(np.float64)
        b = X[ch.index(name), 200000:200100] * 1e6
        cmp[name] = {"corr": float(np.corrcoef(a, b)[0, 1]), "ratio_sd": float(a.std() / b.std()),
                     "mean_diff": float((a - b).mean()), "fdt_head": a[:3].tolist(), "mne_head": b[:3].tolist()}
    out["mne_vs_fdt"] = cmp
    # line noise & spectrum summary of Cz
    f, p = signal.welch(X[ch.index("CZ"), :600000] * 1e6, fs=1000, nperseg=4000)
    out["cz_psd_peaks"] = {str(int(fr)): float(10 * np.log10(p[np.argmin(np.abs(f - fr))])) for fr in (10, 50, 60, 120, 180, 240, 300)}
    mont = {}
    for mname in mne.channels.get_builtin_montages():
        mm = mne.channels.make_standard_montage(mname)
        if "CB1" in mm.ch_names or "Cb1" in mm.ch_names:
            mont[mname] = [n for n in mm.ch_names if n.upper() in ("CB1", "CB2")]
    out["montages_with_CB1"] = mont
    m5 = mne.channels.make_standard_montage("standard_1005")
    out["std1005_has"] = {n: (n in m5.ch_names) for n in ("M1", "M2", "TP9", "TP10", "O9", "O10", "PO9", "PO10", "I1", "I2")}
    if mont:
        mname = sorted(mont)[0]
        mm = mne.channels.make_standard_montage(mname)
        pos = mm.get_positions()["ch_pos"]
        p5 = m5.get_positions()["ch_pos"]
        near = {}
        for nn in mont[mname]:
            v = pos[nn] / np.linalg.norm(pos[nn])
            best = sorted(((np.linalg.norm(v - w / np.linalg.norm(w)), k) for k, w in p5.items()))[:3]
            near[nn] = [(k, round(float(dd), 3)) for dd, k in best]
        out["cb_nearest_1005"] = {"montage": mname, "nearest": near}
    return out


@app.local_entrypoint()
def aux(subj: str = "MM05", out: str = "/tmp/karaone_aux.json"):
    import json

    res = aux_check.remote(subj)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(json.dumps(res, indent=1, default=str)[:8000])


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=8192, timeout=1200)
def ekg_check(subj: str) -> dict:
    """Is the 'EKG' channel a usable ECG? R-peak detection on 5-30 Hz band-passed signal (first 10 min)."""
    from pathlib import Path

    import mne
    import numpy as np
    from scipy import signal

    d = Path(VOL) / "raw" / "karaone" / subj / PREFIX / subj
    raw = mne.io.read_raw_cnt(sorted(d.glob("*.cnt"))[0], preload=False, verbose="error")
    out = {"subj": subj}
    for name in ("EKG", "VEO", "HEO", "FP1", "CZ"):
        x = raw.get_data(picks=[name], start=60000, stop=660000)[0] * 1e6
        y = signal.sosfiltfilt(signal.butter(3, [5, 30], "band", fs=1000, output="sos"), x)
        res = {}
        for pol in (1, -1):
            z = pol * y
            pk, _ = signal.find_peaks(z, distance=330, prominence=4 * np.median(np.abs(z)) / 0.6745)
            rr = np.diff(pk) / 1000
            res["pos" if pol > 0 else "neg"] = {"n_peaks": int(len(pk)), "hr_bpm": float(60 / np.median(rr)) if len(rr) else None,
                                                "rr_cv": float(np.std(rr) / np.mean(rr)) if len(rr) > 2 else None,
                                                "frac_rr_in_0.5_1.5s": float(np.mean((rr > 0.5) & (rr < 1.5))) if len(rr) else None}
        f, p = signal.welch(x, fs=1000, nperseg=8000)
        res["psd_peak_hz_0.7_3"] = float(f[(f > 0.7) & (f < 3)][np.argmax(p[(f > 0.7) & (f < 3)])])
        res["rms_uV"] = float(y.std())
        out[name] = res
    return out


@app.local_entrypoint()
def ekg(subjects: str = "MM05,MM10,MM21,P02"):
    import json

    for r in ekg_check.map(subjects.split(",")):
        print(json.dumps(r))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=1800)
def artifact_check(subj: str) -> dict:
    """Which channels drive the >1000 uV ptp artifact flags (per-channel ptp of each std stage-epoch)."""
    import numpy as np
    import pandas as pd

    vol.reload()
    from sdx.schema import load_meta, load_trials, load_X

    meta, df = load_meta("karaone"), load_trials("karaone")
    ch, ty = meta["ch_names"], meta["ch_types"]
    eeg = [i for i, t in enumerate(ty) if t == "eeg"]
    g = df[df["subject"] == subj].sort_values("row")
    X = load_X("karaone", subj)
    i0, i1 = 250, 250 + 2 * 500  # [0, 2] s of each stage
    ptp = np.empty((len(g), len(eeg)), dtype=np.float32)
    for k, r in enumerate(g["row"].to_numpy()):
        x = np.asarray(X[r][eeg, i0:i1], dtype=np.float64)
        ptp[k] = x.max(axis=1) - x.min(axis=1)
    frac = (ptp > 1000).mean(axis=0)
    order = np.argsort(-frac)
    out = {"subject": subj, "rows": len(g),
           "frac_rows_any_gt1000": float((ptp > 1000).any(axis=1).mean()),
           "top_channels_frac_gt1000": [(ch[eeg[j]], round(float(frac[j]), 3)) for j in order[:10]],
           "median_ptp_by_channel_top": sorted(((round(float(np.median(ptp[:, j])), 1), ch[eeg[j]]) for j in range(len(eeg))), reverse=True)[:8]}
    # without the worst channel(s): fraction of rows still flagged
    for kdrop in (1, 2, 3):
        keep = [j for j in range(len(eeg)) if j not in order[:kdrop]]
        out[f"frac_rows_gt1000_without_top{kdrop}"] = float((ptp[:, keep] > 1000).any(axis=1).mean())
    # describe the worst channel's waveform in a flagged row
    j = order[0]
    rows_bad = np.flatnonzero(ptp[:, j] > 1000)
    if len(rows_bad):
        r = g["row"].to_numpy()[rows_bad[len(rows_bad) // 2]]
        x = np.asarray(X[r][eeg[j]], dtype=np.float64)
        dx = np.diff(x)
        out["worst_example"] = {"row": int(r), "channel": ch[eeg[j]], "min": float(x.min()), "max": float(x.max()),
                                "pct_1_50_99": np.percentile(x, [1, 50, 99]).round(1).tolist(),
                                "max_abs_step_uV": float(np.abs(dx).max()),
                                "n_steps_gt500uV": int((np.abs(dx) > 500).sum()),
                                "unique_values_frac": float(len(np.unique(x.round(1))) / len(x)),
                                "every_50th_sample": x[::50].round(0).tolist()}
        # first and last flagged trial index for the worst channel
        ti = g["trial_index"].to_numpy()[rows_bad]
        out["worst_flagged_trial_index_range"] = [int(ti.min()), int(ti.max())]
        out["worst_flagged_by_condition"] = pd.Series(g["condition"].to_numpy()[rows_bad]).value_counts().to_dict()
    return out


@app.local_entrypoint()
def artifacts(subjects: str = "P02,MM05,MM10"):
    import json

    for r in artifact_check.map(subjects.split(",")):
        print(json.dumps(r, default=str))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=1800)
def noise_check(subj: str) -> dict:
    """What dominates the per-epoch EEG SD: slow drift (< 1 Hz), 1-40 Hz EEG band, or 60-Hz line noise?"""
    import numpy as np
    from scipy import signal

    vol.reload()
    from sdx.schema import load_meta, load_trials, load_X

    meta, df = load_meta("karaone"), load_trials("karaone")
    ch, ty = meta["ch_names"], meta["ch_types"]
    bad = set(meta.get("bad_channels", {}).get(subj, []))
    eeg = [i for i, t in enumerate(ty) if t == "eeg" and ch[i] not in bad]
    g = df[(df["subject"] == subj) & (df["condition"] == "imagined") & ~df["bad"]]
    X = load_X("karaone", subj)
    x = np.asarray(X[g["row"].to_numpy()][:, eeg, 250:2750], dtype=np.float64)  # [0, 5] s
    x -= x.mean(axis=-1, keepdims=True)
    sf = meta["sfreq"]
    bands = {"raw": None, "lt1Hz": ("low", 1.0), "1_40Hz": ("band", [1.0, 40.0]), "55_65Hz": ("band", [55.0, 65.0]),
             "70_150Hz_excl120": None}
    out = {"subject": subj, "n_epochs": int(len(g)), "n_channels": len(eeg)}
    for k, spec in bands.items():
        if k == "raw":
            y = x
        elif k == "70_150Hz_excl120":
            y = signal.sosfiltfilt(signal.butter(4, [70, 150], "band", fs=sf, output="sos"), x, axis=-1)
            y = signal.sosfiltfilt(signal.butter(4, [115, 125], "bandstop", fs=sf, output="sos"), y, axis=-1)
        else:
            y = signal.sosfiltfilt(signal.butter(4, spec[1], spec[0], fs=sf, output="sos"), x, axis=-1)
        out[f"median_sd_uV_{k}"] = round(float(np.median(y.std(axis=-1))), 2)
    f, p = signal.welch(x, fs=sf, nperseg=500, axis=-1)
    pm = np.median(p, axis=(0, 1))
    out["line60_over_neighbours"] = round(float(pm[f == 60][0] / np.median(pm[(f >= 50) & (f <= 70) & (np.abs(f - 60) > 2)])), 1)
    return out


@app.local_entrypoint()
def noise(subjects: str = "MM05,MM08,MM09,MM10,MM11,MM12,MM14,MM15,MM16,MM18,MM19,MM20,MM21,P02"):
    import json

    for r in noise_check.map(subjects.split(",")):
        print(json.dumps(r))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=1800)
def spectrum_check(subj: str) -> dict:
    """Spectral peaks of imagined good epochs (bad channels excluded) and which channels carry the 1-40 Hz power."""
    import numpy as np
    from scipy import signal

    vol.reload()
    from sdx.schema import load_meta, load_trials, load_X

    meta, df = load_meta("karaone"), load_trials("karaone")
    ch, ty = meta["ch_names"], meta["ch_types"]
    bad = set(meta.get("bad_channels", {}).get(subj, []))
    eeg = [i for i, t in enumerate(ty) if t == "eeg" and ch[i] not in bad]
    g = df[(df["subject"] == subj) & (df["condition"] == "imagined") & ~df["bad"]]
    X = load_X("karaone", subj)
    x = np.asarray(X[g["row"].to_numpy()][:, :, 250:2750], dtype=np.float64)
    x -= x.mean(axis=-1, keepdims=True)
    f, p = signal.welch(x, fs=meta["sfreq"], nperseg=1000, axis=-1)  # 0.5 Hz bins
    pe = np.median(p[:, eeg], axis=(0, 1))
    m = (f >= 1) & (f <= 45)
    top = np.argsort(-pe[m])[:8]
    sd140 = np.sqrt(p[:, :, (f >= 1) & (f <= 40)].sum(axis=-1) * (f[1] - f[0]))  # epochs x ch
    chsd = np.median(sd140, axis=0)
    order = np.argsort(-chsd)
    # coherence of the dominant peak across channels: fraction of channels within 3x of median
    return {"subject": subj, "top_peaks_1_45Hz": [(float(f[m][k]), float(pe[m][k])) for k in top],
            "psd_at": {str(hz): float(pe[np.argmin(np.abs(f - hz))]) for hz in (2, 5, 10, 20, 30, 40, 60)},
            "ch_sd_1_40_top8": [(ch[i], round(float(chsd[i]), 1)) for i in order[:8]],
            "ch_sd_1_40_bottom5": [(ch[i], round(float(chsd[i]), 1)) for i in order[-5:]],
            "ch_sd_1_40_median_eeg": round(float(np.median(chsd[eeg])), 1),
            "aux_sd_1_40": {c: round(float(chsd[ch.index(c)]), 1) for c in ("VEO", "HEO", "EKG")}}


@app.local_entrypoint()
def spectra(subjects: str = "MM09,MM12,MM14,MM15,MM20,MM21,MM10"):
    import json

    for r in spectrum_check.map(subjects.split(",")):
        print(json.dumps(r))


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=8192, timeout=1800)
def car_check(subj: str) -> dict:
    """Is the large 1-40 Hz activity common to all EEG channels (reference contamination)? Effect of CAR."""
    import numpy as np
    from scipy import signal

    vol.reload()
    from sdx.schema import load_meta, load_trials, load_X

    meta, df = load_meta("karaone"), load_trials("karaone")
    ch, ty = meta["ch_names"], meta["ch_types"]
    bad = set(meta.get("bad_channels", {}).get(subj, []))
    eeg = [i for i, t in enumerate(ty) if t == "eeg" and ch[i] not in bad]
    g = df[(df["subject"] == subj) & (df["condition"] == "imagined") & ~df["bad"]]
    X = load_X("karaone", subj)
    x = np.asarray(X[g["row"].to_numpy()][:, eeg, 250:2750], dtype=np.float64)
    x = signal.sosfiltfilt(signal.butter(4, [1, 40], "band", fs=meta["sfreq"], output="sos"), x, axis=-1)
    cm = x.mean(axis=1, keepdims=True)  # common mode (average over good EEG channels)
    car = x - cm
    cmf = (cm[:, 0].var(axis=-1) / x.var(axis=-1).mean(axis=1))  # per epoch
    f, p = signal.welch(cm[:, 0], fs=meta["sfreq"], nperseg=1000, axis=-1)
    pm = np.median(p, axis=0)
    m = (f >= 1) & (f <= 40)
    # spatial check after CAR: does any channel still dominate?
    sd_car = np.median(car.std(axis=-1), axis=0)
    return {"subject": subj, "common_mode_fraction_median": round(float(np.median(cmf)), 3),
            "median_sd_1_40_uV": round(float(np.median(x.std(axis=-1))), 2),
            "median_sd_1_40_after_car_uV": round(float(np.median(car.std(axis=-1))), 2),
            "common_mode_peak_hz": float(f[m][np.argmax(pm[m])]),
            "car_top3_channels": sorted(((round(float(s), 1), ch[eeg[k]]) for k, s in enumerate(sd_car)), reverse=True)[:3]}


@app.local_entrypoint()
def car(subjects: str = "MM05,MM08,MM09,MM10,MM11,MM12,MM14,MM15,MM16,MM18,MM19,MM20,MM21,P02"):
    import json

    for r in car_check.map(subjects.split(",")):
        print(json.dumps(r))


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=8192, timeout=1800)
def validate(ds: str) -> dict:
    """Re-run sdx validate_std after metadata patches (feis, karaone)."""
    vol.reload()
    from sdx.schema import validate_std

    s = validate_std(ds)
    return {k: v for k, v in s.items() if k not in ("trials_by_condition_label", "median_eeg_sd_uV")}


@app.local_entrypoint()
def revalidate(datasets: str = "feis,karaone"):
    for r in validate.map(datasets.split(",")):
        print(r)
