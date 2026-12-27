"""KaraOne (Zhao & Rudzicz 2015) -> std dataset "karaone".

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run datasets/karaone/fetch.py           # download + extract (done once)
    PYTHONPATH=. .venv/bin/modal run datasets/karaone/app.py::main       # convert (14 parallel workers) + verify
    PYTHONPATH=. .venv/bin/modal run datasets/karaone/app.py::verify_only

Input : /vol/raw/karaone/<subj>/p/spoclab/users/szhao/EEG/data/<subj>/ (raw Neuroscan .cnt, epoch_inds.mat,
        kinect_data/labels.txt, ...), extracted from the official tar.bz2 archives (sha256 next to them).
Output: /vol/std/karaone/{meta.json, trials.parquet, X/<subj>.npy, verification.json}

Facts established from the raw files: 69 channels at 1 kHz (64 Quik-Cap incl. M1/M2/CB1/CB2,
VEO, HEO, EKG, EMG, Trigger). The channel labelled "EMG" is a screen photodiode ("colour" signal from which the
authors derived epoch_inds: clearing < > thinking levels), NOT a muscle channel. Trigger is idle (65535).
epoch_inds.mat holds 1-based [start, end] sample indices: clearing_inds (rest), thinking_inds (imagery) and
speaking_inds, whose odd entries are the stimulus segments and even entries the overt-speech segments.
The distributed EEG is already common-average referenced over the 64 EEG channels; failing mastoid channels inside
that average leak into every channel, so the EEG is re-referenced here to the average of good channels.
"""

import modal

from cloud.common import VOL, app_tags, image, vol

app = modal.App("sd-ingest-karaone", tags=app_tags("ingest-feis-karaone"))

DATASET_ID = "karaone"
PREFIX = "p/spoclab/users/szhao/EEG/data"
SUBJECTS = ["MM05", "MM08", "MM09", "MM10", "MM11", "MM12", "MM14", "MM15", "MM16", "MM18",
            "MM19", "MM20", "MM21", "P02"]
SF_IN, SF_OUT = 1000, 500
TMIN, TMAX = -0.5, 5.5
N_TIMES = int(round((TMAX - TMIN) * SF_OUT))  # 3000
STAGES = [  # canonical condition, native name, epoch_inds source
    ("rest", "clearing"), ("perceived", "stimulus"), ("imagined", "thinking"), ("overt", "speaking")]
CH_TYPE_OVERRIDE = {"VEO": "eog", "HEO": "eog", "EKG": "misc", "EMG": "misc", "Trigger": "stim"}
RAW_UNIT_CHANNELS = ("EMG", "Trigger")  # photodiode and trigger: no offset removal
CH_STD_OVERRIDE = {"FP1": "Fp1", "FPZ": "Fpz", "FP2": "Fp2", "FZ": "Fz", "FCZ": "FCz", "CZ": "Cz", "CPZ": "CPz",
                   "PZ": "Pz", "POZ": "POz", "OZ": "Oz", "CB1": "PO9", "CB2": "PO10",
                   "VEO": None, "HEO": None, "EKG": None, "EMG": None, "Trigger": None}
NA = "n/a"
# prompt (labels.txt) -> label, CMUdict ARPAbet, IPA (CMUdict-based), hint, is_word
PROMPTS = {
    "/iy/": ("iy", "IY", "i", "ee", False),
    "/uw/": ("uw", "UW", "u", "ooh", False),
    "/piy/": ("piy", "P IY", "pi", "pea", False),
    "/tiy/": ("tiy", "T IY", "ti", "tee", False),
    "/diy/": ("diy", "D IY", "di", "dee", False),
    "/m/": ("m", "M", "m", "mmm", False),
    "/n/": ("n", "N", "n", "nnn", False),
    "pat": ("pat", "P AE T", "pæt", "pat", True),
    "pot": ("pot", "P AA T", "pɑt", "pot", True),
    "knew": ("knew", "N UW", "nu", "knew", True),
    "gnaw": ("gnaw", "N AO", "nɔ", "gnaw", True),
}
CONS = {  # ARPAbet consonant -> place, manner, voicing, nasal
    "P": ("bilabial", "plosive", "voiceless", False), "T": ("alveolar", "plosive", "voiceless", False),
    "D": ("alveolar", "plosive", "voiced", False), "M": ("bilabial", "nasal", "voiced", True),
    "N": ("alveolar", "nasal", "voiced", True),
}
VOW = {  # ARPAbet vowel -> IPA height, coarse height, backness, rounding, tense/lax
    "IY": ("close", "high", "front", "unrounded", "tense"), "UW": ("close", "high", "back", "rounded", "tense"),
    "AE": ("near-open", "low", "front", "unrounded", "lax"), "AA": ("open", "low", "back", "unrounded", "tense"),
    "AO": ("open-mid", "mid", "back", "rounded", "tense"),
}


def prompt_features(native: str) -> dict:
    label, arpa, ipa, hint, is_word = PROMPTS[native]
    ph = arpa.split()
    cons = [p for p in ph if p in CONS]
    vows = [p for p in ph if p in VOW]
    onset = ph[0] if ph[0] in CONS else ""
    coda = ph[-1] if (len(ph) > 1 and ph[-1] in CONS) else ""
    struct = "".join("C" if p in CONS else "V" for p in ph)
    pl, mn, vc, nas = CONS.get(onset, (NA, NA, NA, False)) if onset else ("none", "none", "none", False)
    v = vows[0] if vows else ""
    h, hc, b, r, t = VOW.get(v, (NA, NA, NA, NA, NA))
    return {
        "prompt": native, "prompt_label": label, "prompt_hint": hint, "arpabet": arpa, "ipa": ipa,
        "is_word": is_word, "prompt_type": "word" if is_word else "phonemic", "structure": struct,
        "n_phonemes": len(ph), "onset": onset.lower(), "onset_place": pl, "onset_manner": mn, "onset_voicing": vc,
        "onset_nasal": bool(nas), "vowel": v.lower(), "vowel_height": h, "vowel_height_coarse": hc,
        "vowel_backness": b, "vowel_rounding": r, "vowel_tenseness": t, "coda": coda.lower(),
        "has_nasal": any(CONS[c][3] for c in cons), "has_bilabial": any(CONS[c][0] == "bilabial" for c in cons),
        "has_iy": "IY" in vows, "has_uw": "UW" in vows, "vowel_only": len(cons) == 0, "consonant_only": len(vows) == 0,
    }


def _subject_dir(subj: str):
    from pathlib import Path

    return Path(VOL) / "raw" / "karaone" / subj / PREFIX / subj


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=2048, timeout=600)
def prepare() -> None:
    import shutil
    from pathlib import Path

    vol.reload()
    d = Path(VOL) / "std" / DATASET_ID
    if d.exists():
        shutil.rmtree(d)
    (d / "_stage").mkdir(parents=True)
    vol.commit()


def _pd_transitions(pds, anchors, direction, half=300, win=300):
    """Locate photodiode level changes near anchor samples (0-based, 1 kHz).

    pre/post level = median of pds in [a-half-win, a-half) / [a+half, a+half+win); the onset is the
    midpoint crossing (in the expected direction) closest to the anchor within +-half samples.
    Returns onset index (-1 if not found), step amplitude, 10-90% rise time (ms).
    """
    import numpy as np

    n = len(anchors)
    idx, amp, rise = np.full(n, -1, dtype=np.int64), np.full(n, np.nan), np.full(n, np.nan)
    for k, a in enumerate(np.asarray(anchors, dtype=np.int64)):
        if a - half - win < 0 or a + half + win > len(pds):
            continue
        pre_seg = pds[a - half - win: a - half]
        pre, post = np.median(pre_seg), np.median(pds[a + half: a + half + win])
        noise = 1.4826 * np.median(np.abs(pre_seg - pre)) + 1e-9
        step = post - pre
        if np.sign(step) != direction or abs(step) < 6 * noise:
            continue
        seg = (pds[a - half: a + half] - pre) / step  # 0 = pre level, 1 = post level
        cross = np.flatnonzero((seg[:-1] < 0.5) & (seg[1:] >= 0.5)) + 1
        if not len(cross):
            continue
        c = int(cross[np.argmin(np.abs(cross - half))])
        idx[k], amp[k] = a - half + c, step
        lo = np.flatnonzero(seg[:c] < 0.1)
        hi = np.flatnonzero(seg[c:] > 0.9)
        if len(lo) and len(hi):
            rise[k] = float(c + hi[0] - lo[-1])
    return idx, amp, rise


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=16384, timeout=3600)
def convert_subject(subj: str) -> dict:
    import difflib
    import json
    from pathlib import Path

    import mne
    import numpy as np
    import pandas as pd
    import scipy.io as sio
    from scipy import signal
    from scipy.io import wavfile

    vol.reload()
    d = _subject_dir(subj)
    cnt = sorted(d.glob("*.cnt"))
    assert len(cnt) == 1, cnt
    raw = mne.io.read_raw_cnt(cnt[0], preload=True, verbose="error")
    assert raw.info["sfreq"] == SF_IN, raw.info["sfreq"]
    ch = raw.ch_names
    qc: dict = {"subject": subj, "cnt": cnt[0].name, "n_samples_1k": int(raw.n_times),
                "duration_s": raw.n_times / SF_IN, "meas_date": str(raw.info["meas_date"]), "ch_names": ch}
    data = raw.get_data() * 1e6  # uV (Trigger -> raw code, photodiode -> raw units)
    del raw
    N1k = data.shape[1]

    # ---------- epoch indices & labels ----------
    ei = sio.loadmat(d / "epoch_inds.mat")
    rd = lambda k: np.array([np.asarray(x).ravel() for x in ei[k].ravel()], dtype=np.int64)  # noqa: E731
    clr, thk, spk = rd("clearing_inds"), rd("thinking_inds"), rd("speaking_inds")
    labels = [ln.strip() for ln in (d / "kinect_data" / "labels.txt").read_text().splitlines() if ln.strip()]
    n = len(clr)
    qc["n_trials"], qc["n_labels"], qc["n_speaking_inds"] = n, len(labels), len(spk)
    assert len(thk) == n and len(labels) == n, (n, len(thk), len(labels))
    # clearing/thinking indices must be chronological and interleaved: clr_i < thk_i < clr_{i+1}
    inter = np.stack([clr[:, 0], clr[:, 1], thk[:, 0], thk[:, 1]], axis=1).ravel()
    assert np.all(np.diff(inter) > 0), "clearing/thinking indices not interleaved"
    extra = {}
    for name in (f"{subj}.txt", f"{subj}_p.txt", f"{subj}_ind.txt", "colour_inds.txt", "colour_values.txt"):
        for pth in (d / "kinect_data" / name, d / name):
            if pth.exists():
                extra[name] = pth.read_text(errors="replace")
    hint_lines = [ln for ln in extra.get(f"{subj}.txt", "").splitlines() if ln.strip()]
    qc["hint_file_matches_labels"] = bool(len(hint_lines) == n and all(ln.split()[0] == lab for ln, lab in zip(hint_lines, labels)))
    plist = [x.strip() for x in extra.get(f"{subj}_p.txt", "").splitlines() if x.strip()]
    sm = difflib.SequenceMatcher(a=plist, b=labels, autojunk=False)
    ops = [(tag, i1, i2, j1, j2) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]
    qc["p_file_len"] = len(plist)
    qc["p_file_vs_labels_ops"] = ops[:20]
    qc["p_file_is_labels_plus_deletions"] = bool(all(o[0] == "delete" for o in ops))
    qc["ind_file"] = extra.get(f"{subj}_ind.txt", "").strip()
    unknown = sorted(set(labels) - set(PROMPTS))
    assert not unknown, f"unknown prompts {unknown}"
    is_word = np.array([PROMPTS[x][4] for x in labels])
    qc["first_word_trial"] = int(np.argmax(is_word)) if is_word.any() else None
    qc["blocked_phonemic_then_word"] = bool(is_word.any() and not is_word[: np.argmax(is_word)].any()
                                            and is_word[np.argmax(is_word):].all())
    qc["prompt_counts"] = pd.Series(labels).value_counts().to_dict()

    # ---------- aux channels: identify the photodiode, check ECG periodicity ----------
    aux = {}
    for name in ("VEO", "HEO", "EKG", "EMG"):
        x = data[ch.index(name)]
        segs = {"rest": clr[:, 0], "think": thk[:, 0]}
        meds = {k: float(np.median(np.concatenate([x[a + 300: a + 1500] for a in v - 1]))) for k, v in segs.items()}
        between = [float(np.median(x[c1 + 300: t0 - 300])) for c1, t0 in zip(clr[:, 1], thk[:, 0] - 1) if t0 - c1 > 800]
        within = float(np.median([np.std(x[a + 300: a + 1500]) for a in thk[:, 0] - 1]))
        meds["stimulus"] = float(np.median(between))
        aux[name] = {"stage_medians": meds, "within_sd": within,
                     "separation": float(np.std(list(meds.values())) / (within + 1e-9))}
    # ECG test: R-peak-like peaks of the 5-30 Hz signal must be regular (RR CV < 0.3, 40-140 bpm)
    seg = data[ch.index("EKG"), 60000:660000]
    ekg = signal.sosfiltfilt(signal.butter(3, [5, 30], "band", fs=SF_IN, output="sos"), seg)
    best = None
    for pol in (1, -1):
        z = pol * ekg
        pk, _ = signal.find_peaks(z, distance=330, prominence=4 * np.median(np.abs(z)) / 0.6745)
        rr = np.diff(pk) / SF_IN
        if len(rr) > 10:
            cand = (float(np.std(rr) / np.mean(rr)), float(60 / np.median(rr)))
            best = cand if best is None or cand[0] < best[0] else best
    aux["EKG"]["rr_cv"], aux["EKG"]["hr_bpm"] = best if best else (None, None)
    qc["ecg_heartbeat_detected"] = bool(best and best[0] < 0.3 and 40 < best[1] < 140)
    # EOG test: slow (< 5 Hz) VEO should track FP1 (blinks), HEO should track F7-F8 (saccades)
    lp = signal.butter(2, 5, "low", fs=SF_IN, output="sos")
    sl = slice(60000, 660000)
    f = lambda v: signal.sosfiltfilt(lp, v - v.mean())  # noqa: E731
    qc["veo_fp1_corr"] = float(np.corrcoef(f(data[ch.index("VEO"), sl]), f(data[ch.index("FP1"), sl]))[0, 1])
    qc["heo_f7f8_corr"] = float(np.corrcoef(f(data[ch.index("HEO"), sl]),
                                            f(data[ch.index("F7"), sl] - data[ch.index("F8"), sl]))[0, 1])
    qc["aux"] = aux
    qc["photodiode_channel"] = max(aux, key=lambda k: aux[k]["separation"])
    assert qc["photodiode_channel"] == "EMG", qc["photodiode_channel"]

    # ---------- stage onsets from photodiode transitions (anchored on clearing/thinking indices) ----------
    pdx = data[ch.index("EMG")]
    pds = np.convolve(pdx, np.ones(17) / 17, mode="same")  # one 60-Hz frame boxcar
    anchors = {"rest": clr[:, 0] - 1, "perceived": clr[:, 1], "imagined": thk[:, 0] - 1, "overt": thk[:, 1]}
    # expected step signs from this subject's own screen-colour levels (stimulus and overt share the "speaking"
    # colour). Most subjects: speaking < clearing < thinking; MM08/MM09 record the photodiode with inverted polarity.
    lv = aux["EMG"]["stage_medians"]
    sg = lambda v: int(np.sign(v))  # noqa: E731
    direction = {"rest": sg(lv["rest"] - lv["stimulus"]), "perceived": sg(lv["stimulus"] - lv["rest"]),
                 "imagined": sg(lv["think"] - lv["stimulus"]), "overt": sg(lv["stimulus"] - lv["think"])}
    assert all(v != 0 for v in direction.values()), direction
    qc["photodiode_step_direction"] = direction
    qc["photodiode_polarity"] = "normal" if direction["imagined"] > 0 else "inverted"
    on = np.zeros((n, 4), dtype=np.int64)
    found = np.zeros((n, 4), bool)
    rise = np.full((n, 4), np.nan)
    for j, (cond, _) in enumerate(STAGES):
        idx, amp, rs = _pd_transitions(pds, anchors[cond], direction[cond])
        found[:, j] = idx >= 0
        on[:, j] = np.where(idx >= 0, idx, anchors[cond])
        rise[:, j] = rs
    assert np.all(np.diff(on.ravel()) > 0), "photodiode onsets not chronological"
    # original epoch_inds onsets (0-based) for comparison; speaking_inds checked for consistency
    ei_on = np.stack([clr[:, 0] - 1, np.full(n, -1), thk[:, 0] - 1, np.full(n, -1)], axis=1)
    spk_ok = np.zeros(n, bool)
    if len(spk) == 2 * n:
        st0, ov0 = spk[0::2, 0] - 1, spk[1::2, 0] - 1
        nxt = np.append(on[1:, 0], N1k)
        spk_ok = (st0 >= clr[:, 1] - 50) & (st0 < on[:, 2]) & (ov0 >= thk[:, 1] - 50) & (ov0 < nxt)
        ei_on[:, 1] = np.where(spk_ok, st0, -1)
        ei_on[:, 3] = np.where(spk_ok, ov0, -1)
    qc["speaking_inds_consistent_fraction"] = float(spk_ok.mean())
    qc["photodiode_found_fraction_by_stage"] = {c: float(found[:, j].mean()) for j, (c, _) in enumerate(STAGES)}
    shift = np.where(ei_on >= 0, on - ei_on, np.nan).astype(float)
    qc["onset_shift_pd_minus_epoch_inds_ms"] = {c: [float(np.nanmedian(shift[:, j])), float(np.nanpercentile(shift[:, j], 5)),
                                                    float(np.nanpercentile(shift[:, j], 95))] for j, (c, _) in enumerate(STAGES)}
    qc["photodiode_rise_10_90_ms_median"] = {c: float(np.nanmedian(rise[:, j])) for j, (c, _) in enumerate(STAGES)}
    nxt_on = np.append(on[1:, 0], N1k)
    dur = np.stack([on[:, 1] - on[:, 0], on[:, 2] - on[:, 1], on[:, 3] - on[:, 2], nxt_on - on[:, 3]], axis=1) / SF_IN
    qc["stage_dur_s_pct_0_5_50_95_100"] = {c: np.percentile(dur[:, j], [0, 5, 50, 95, 100]).round(3).tolist()
                                           for j, (c, _) in enumerate(STAGES)}
    qc["stimulus_dur_s_median_by_prompt_type"] = {
        "phonemic": float(np.median(dur[~is_word, 1])) if (~is_word).any() else None,
        "word": float(np.median(dur[is_word, 1])) if is_word.any() else None}
    qc["rest_onset_not_found_trial_index"] = [int(i) for i in np.flatnonzero(~found[:, 0])]

    # ---------- channel offsets, anti-aliased decimation 1 kHz -> 500 Hz ----------
    types = [CH_TYPE_OVERRIDE.get(c, "eeg") for c in ch]
    offset_chs = [i for i, c in enumerate(ch) if c not in RAW_UNIT_CHANNELS]
    data[offset_chs] -= np.median(data[offset_chs], axis=1, keepdims=True)
    y = np.empty((data.shape[0], int(np.ceil(N1k / 2))), dtype=np.float64)
    for i in range(data.shape[0]):
        y[i] = signal.resample_poly(data[i], 1, 2, padtype="line")  # Kaiser-window FIR, zero phase
    del data, pds, pdx
    n500 = y.shape[1]

    # ---------- bad channels (dead/flat, extremely noisy, or intermittently failing) ----------
    eeg_idx = [i for i, t in enumerate(types) if t == "eeg"]
    im_win = [(int(round(on[i, 2] / 2)), int(round(on[i, 2] / 2)) + 5 * SF_OUT) for i in range(n)]

    def find_bad(yy):
        sds = [yy[eeg_idx, a:b].std(axis=1) for a, b in im_win]
        chan_sd = np.median(np.array(sds), axis=0)
        ref_sd = np.median(chan_sd)
        # intermittent failures (e.g. electrode pops of ~-14 mV on M2/O2 in P02): fraction of stage windows
        # [onset, onset + min(stage duration, 5 s)] in which the channel's peak-to-peak exceeds 1000 uV
        hit = np.zeros(len(eeg_idx))
        for i in range(n):
            for j in range(4):
                o = int(round(on[i, j] / 2))
                sg = yy[eeg_idx, o: o + int(round(min(dur[i, j], 5.0) * SF_OUT))]
                hit += (sg.max(axis=1) - sg.min(axis=1)) > 1000
        frac = hit / (4 * n)
        ref_frac = float(np.median(frac))
        bad = [ch[eeg_idx[k]] for k, sd in enumerate(chan_sd)
               if sd < 0.5 or sd > 8 * ref_sd or (frac[k] > 0.15 and frac[k] > 5 * ref_frac + 0.01)]
        return bad, chan_sd, frac

    def common_mode_sd(yy, chans):  # median over imagined windows of the SD of the channel mean
        return float(np.median([yy[chans, a:b].mean(axis=0).std() for a, b in im_win]))

    # The distributed .cnt EEG is already common-average referenced over the 64 EEG channels (the 64-channel
    # mean is ~0). A failing channel inside that average (M1/M2 with mV-level 3-5 Hz activity in MM09, MM12, MM14,
    # MM15, MM20) therefore leaks 1/64 of its signal (~80-130 uV) into EVERY channel. Re-compute the common average
    # over good EEG channels only (up to 3 passes: bad channels are re-assessed after each correction).
    qc["avg_ref_residual_ratio_before"] = common_mode_sd(y, eeg_idx) / float(
        np.median([y[eeg_idx, a:b].std(axis=1).mean() for a, b in im_win]))
    bad1, chan_sd1, frac1 = find_bad(y)
    removed = []
    bad_ch = list(bad1)
    for _ in range(3):
        good = [i for i in eeg_idx if ch[i] not in bad_ch]
        removed.append(common_mode_sd(y, good))
        y[eeg_idx] -= y[good].mean(axis=0, keepdims=True)
        bad2, chan_sd, ptp_frac = find_bad(y)
        new = [c for c in bad2 if c not in bad_ch]
        if not new:
            break
        bad_ch = sorted(set(bad_ch) | set(new), key=ch.index)
    qc["bad_channels_pass1"] = bad1
    qc["bad_channels"] = bad_ch
    qc["car_channels_excluded"] = [ch[i] for i in eeg_idx if i not in good]
    qc["car_n_channels"] = len(good)
    qc["common_mode_removed_sd_uV"] = [round(r, 3) for r in removed]
    qc["bad_channel_rule"] = ("median imagined-epoch SD < 0.5 uV or > 8x the median channel, or ptp > 1000 uV in "
                              "> 15% of stage windows (and > 5x the median channel's rate + 0.01); assessed before "
                              "and after re-referencing to the average of good EEG channels")
    qc["chan_sd_uV_before_reref"] = {ch[eeg_idx[k]]: round(float(sd), 2) for k, sd in enumerate(chan_sd1)}
    qc["chan_sd_uV"] = {ch[eeg_idx[k]]: round(float(sd), 2) for k, sd in enumerate(chan_sd)}
    qc["chan_frac_windows_ptp_gt1000uV_top5"] = sorted(((round(float(f), 3), ch[eeg_idx[k]]) for k, f in enumerate(ptp_frac)),
                                                       reverse=True)[:5]
    good_eeg = [i for i in eeg_idx if ch[i] not in bad_ch]
    good_rel = [offset_chs.index(c) for c in good_eeg]

    # ---------- epochs ----------
    n_pre = int(round(-TMIN * SF_OUT))
    X = np.zeros((n * 4, len(ch), N_TIMES), dtype=np.float32)
    rows = []
    wavdir = d / "kinect_data"
    for i in range(n):
        o_all = [int(round(on[i, j] / 2)) for j in range(4)]
        span0, span1 = max(o_all[0] - n_pre, 0), min(o_all[3] - n_pre + N_TIMES, n500)
        trial_off = np.median(y[offset_chs, span0:span1], axis=1, keepdims=True)
        feats = prompt_features(labels[i])
        wav = wavdir / f"{i}.wav"
        a_dur = np.nan
        if wav.exists():
            try:
                sr, a = wavfile.read(wav)
                a_dur = len(a) / sr
            except Exception:  # noqa: BLE001
                pass
        for j, (cond, native) in enumerate(STAGES):
            o = o_all[j]
            s0, s1 = o - n_pre, o - n_pre + N_TIMES
            a, b = max(s0, 0), min(s1, n500)
            k = i * 4 + j
            seg = y[:, a:b].copy()
            seg[offset_chs] -= trial_off
            X[k, :, a - s0: b - s0] = seg
            w1 = int(round(min(dur[i, j], 5.0) * SF_OUT))
            st = y[good_eeg, o: o + w1] - trial_off[good_rel]
            ptp = float((st.max(axis=1) - st.min(axis=1)).max())
            sd = st.std(axis=1)
            row = {
                "session": "1", "run": "1", "trial_in_run": k, "order_in_session": k,
                "onset_s": float(on[i, j] / SF_IN), "condition": cond, "condition_native": native,
                "label": feats["prompt_label"] if cond != "rest" else "",
                "cue": {"rest": "screen:clearing (relax)", "perceived": f"text+audio:{labels[i]}",
                        "imagined": "screen:thinking (imagine speaking the prompt)",
                        "overt": "screen:speaking (say the prompt aloud)"}[cond],
                "bad": False, "trial_group": f"{DATASET_ID}/{subj}/1/1/{i:03d}", "trial_index": i, "stage_index": j,
                "stage_dur_s": float(dur[i, j]),
                "onset_source": "photodiode" if found[i, j] else "epoch_inds_anchor",
                "onset_epoch_inds_s": float(ei_on[i, j] / SF_IN) if ei_on[i, j] >= 0 else np.nan,
                "onset_shift_vs_epoch_inds_ms": float(shift[i, j]),
                "photodiode_rise_ms": float(rise[i, j]),
                "speaking_inds_consistent": bool(spk_ok[i]),
                "t0_rounding_ms": float(o * 2 - on[i, j]),
                "valid_tmin_s": float(TMIN + (a - s0) / SF_OUT), "valid_tmax_s": float(TMIN + (b - s0) / SF_OUT),
                "qc_ptp_uV": ptp, "qc_max_sd_uV": float(sd.max()), "qc_min_sd_uV": float(sd.min()),
                "audio_wav": f"kinect_data/{i}.wav" if cond == "overt" and wav.exists() else "",
                "audio_dur_s": float(a_dur) if cond == "overt" else np.nan,
            }
            row.update(feats)
            rows.append(row)
    trials = pd.DataFrame(rows)
    # stimulus segments: ~2.0 s, except P02's word trials (3.2-3.5 s, a protocol difference, not an error)
    rng = {"rest": (4.8, 5.3), "perceived": (1.8, 3.6), "imagined": (4.8, 5.3), "overt": (1.0, np.inf)}
    timing_bad = np.array([not (rng[c][0] <= dd <= rng[c][1]) for c, dd in zip(trials["condition"], trials["stage_dur_s"])])
    timing_bad |= (trials["onset_source"] != "photodiode").to_numpy()
    artifact = ((trials["qc_ptp_uV"] > 1000) | (trials["qc_min_sd_uV"] < 0.1)).to_numpy()
    trials["bad"] = timing_bad | artifact
    trials["bad_reason"] = [",".join(r for r, f in (("timing", tb), ("artifact", ar)) if f) for tb, ar in zip(timing_bad, artifact)]
    qc["bad_fraction"] = float(trials["bad"].mean())
    qc["bad_timing_fraction"] = float(timing_bad.mean())
    qc["bad_artifact_fraction"] = float(artifact.mean())
    qc["bad_by_condition"] = trials.groupby("condition")["bad"].mean().round(4).to_dict()
    qc["extra_files"] = {k: v[:1500] for k, v in extra.items()}
    stage = Path(VOL) / "std" / DATASET_ID / "_stage"
    stage.mkdir(parents=True, exist_ok=True)
    np.save(stage / f"{subj}.npy", X)
    trials.to_parquet(stage / f"{subj}.parquet", index=False)
    (stage / f"{subj}.qc.json").write_text(json.dumps(qc, indent=1, default=str))
    vol.commit()
    return json.loads(json.dumps(qc, default=str))


def _meta(qcs: list) -> dict:
    import importlib.metadata as im

    ch = qcs[0]["ch_names"]
    return {
        "title": "KaraOne: EEG during imagined and articulated phonemic and single-word prompts",
        "source": {
            "url": "http://www.cs.toronto.edu/~complingweb/data/karaOne/karaOne.html",
            "doi": None,
            "version": "web release (archives <subj>.tar.bz2, sha256 in /vol/raw/karaone/*.sha256), fetched 2026-12-24",
            "license": "not stated on the dataset page (academic research use; cite the paper)",
            "citation": "S. Zhao, F. Rudzicz, 'Classifying phonological categories in imagined and articulated speech', "
                        "Proc. ICASSP 2015, pp. 992-996.",
        },
        "sfreq": float(SF_OUT),
        "tmin": TMIN,
        "n_times": N_TIMES,
        "time_zero": "onset of the row's own stage = midpoint crossing of the screen-colour photodiode transition "
                     "(channel labelled 'EMG') nearest to the authors' clearing/thinking indices: rest = 'clearing' "
                     "screen, perceived = stimulus segment (prompt text + audio), imagined = 'thinking' screen, "
                     "overt = 'speaking' screen. +-1 ms rounding at 500 Hz (t0_rounding_ms); onset_source says "
                     "whether the photodiode or the epoch_inds anchor was used.",
        "windows": {"pre_pad": [-0.5, 0.0], "rest": [0.0, 5.0], "stimulus": [0.0, 2.0], "imagery": [0.0, 5.0],
                    "overt_nominal": [0.0, 2.0], "post_pad_example": [5.0, 5.5],
                    "note": "per-row stage_dur_s gives the actual stage length (next stage onset - onset); the "
                            "window [-0.5, 5.5] runs into the following stage for the ~2-s stages"},
        "trial_layout_s_typical": {"rest": [0, 5.0], "stimulus": [5.0, 7.0], "imagined": [7.05, 12.05],
                                   "overt": [12.1, "until next rest onset (~2.2-2.5 s; longer before breaks)"]},
        "ch_names": ch,
        "ch_types": [CH_TYPE_OVERRIDE.get(c, "eeg") for c in ch],
        "ch_std": [CH_STD_OVERRIDE.get(c, c) for c in ch],
        "units": "uV",
        "bad_channels": {q["subject"]: q["bad_channels"] for q in qcs},
        "reference": "Common average of the GOOD EEG channels (per subject; meta bad_channels are excluded from the "
                     "average but are re-referenced too). The distributed .cnt EEG was already common-average "
                     "referenced over all 64 EEG channels (64-channel mean ~0; qc avg_ref_residual_ratio_before); the "
                     "original online reference electrode is not documented (Quik-Cap default: vertex between Cz and "
                     "CPz, ground AFz). VEO/HEO/EKG are bipolar and were not re-referenced.",
        "filters_applied": [
            "Acquisition: SynAmps RT, 1 kHz, DC-coupled (no high-pass in the .cnt header), hardware anti-alias low-pass.",
            "KaraOne authors: none on the .cnt (their published pipeline filtered 1-50 Hz, ICA, Laplacian - NOT applied here).",
            "This conversion: per-channel constant offset removal, scipy.signal.resample_poly(1, 2) anti-aliased "
            "decimation to 500 Hz (Kaiser-window FIR, linear phase, no delay); EEG re-referenced to the common "
            "average of good EEG channels (removes the leak of failing channels contained in the distributed average "
            "reference; qc common_mode_removed_sd_uV); a constant per-trial, per-channel offset (median over "
            "[rest onset - 0.5 s, overt onset + 5.5 s]) subtracted from all voltage channels (EEG, EOG, EKG). "
            "No filtering otherwise (DC-coupled data: slow drifts and 60-Hz line noise remain). "
            "Photodiode (EMG label) and Trigger kept in raw units (no offset removal); all other channels in uV.",
        ],
        "conditions": ["rest", "perceived", "imagined", "overt"],
        "design": {
            "label_order": "BLOCKED by prompt type: all phonemic prompts (/iy/ /uw/ /piy/ /tiy/ /diy/ /m/ /n/, "
                           "pseudo-random order) first, then all words (pat pot knew gnaw); see first_word_trial",
            "condition_blocking": "fixed within-trial sequence: rest (5 s) -> stimulus (~2 s, prompt text + audio) "
                                  "-> imagined (5 s) -> overt (~2.2-2.5 s); every imagined epoch follows the "
                                  "stimulus of the same prompt by ~50 ms and precedes its overt production",
            "cue_modality": "text on screen + recorded audio of the prompt during the stimulus segment",
            "sessions_per_subject": 1,
            "runs_per_subject": 1,
            "trials_per_subject": {q["subject"]: q["n_trials"] for q in qcs},
            "first_word_trial": {q["subject"]: q["first_word_trial"] for q in qcs},
            "prompts": list(PROMPTS),
            "trial_group": "all 4 stage rows of one trial share trial_group; split by trial_group or, better, by "
                           "time blocks/subjects (never by overlapping windows or random samples)",
        },
        "notes": [
            "Rows are stage-epochs (4 per trial: rest, perceived, imagined, overt), window [-0.5, 5.5] s around the "
            "stage onset taken from the continuous recording (real data in the pads; no zero-filling needed unless "
            "valid_tmin_s/valid_tmax_s say otherwise).",
            "Stage timing: the authors' epoch_inds.mat was derived by thresholding a screen-colour photodiode recorded "
            "on the channel labelled 'EMG' (colour_inds.txt: speaking < clearing < thinking levels, thresholds re-set "
            "by hand over the session). Threshold crossings lag the real transition by a stage-dependent amount "
            "(e.g. overt onsets in speaking_inds lag the thinking->speaking change by ~60-200 ms), and speaking_inds "
            "is corrupted (misaligned/duplicated entries) for MM15, MM16 and MM20. We therefore anchor on "
            "clearing_inds/thinking_inds (consistent for all subjects) and set every stage onset to the midpoint "
            "crossing of the photodiode step (10-90% rise ~ms, see provenance). onset_epoch_inds_s and "
            "onset_shift_vs_epoch_inds_ms keep the authors' values where speaking_inds is consistent.",
            "Channel 'EMG' is a PHOTODIODE (typed misc): it encodes the stage (screen colour) and trivially leaks the "
            "condition - exclude it from any model input. 'Trigger' is idle (raw code 65535; typed stim). There is no "
            "facial EMG channel. VEO/HEO are EOG (blink/saccade correlations in provenance qc veo_fp1_corr / "
            "heo_f7f8_corr). The channel labelled 'EKG' shows no regular heartbeat (R-peak RR-interval CV 0.5-2.3 in all "
            "subjects; qc ecg_heartbeat_detected) and is typed misc, not ecg.",
            "Photodiode polarity is inverted in MM08 and MM09 (negative raw levels: thinking < clearing < speaking); "
            "the expected step direction of each transition is derived per subject from its own stage levels "
            "(provenance qc photodiode_step_direction / photodiode_polarity).",
            "The rest onset right after each self-paced break (trial_index 41, 81, 121 and 161 for 165-trial "
            "subjects) shows no clean clearing-colour step (a break screen precedes it): onset_source = "
            "epoch_inds_anchor and the row is flagged bad (timing).",
            "Stimulus segment (~2 s) and overt segment share the same screen colour; the website describes a 2-s "
            "articulator-preparation period after the stimulus that is not separately marked in epoch_inds; the "
            "~2-s stimulus segment probably includes it. Audio playback latency/onset within the segment is unknown. "
            "P02 (165 trials, likely a pilot) has 3.2-3.5 s stimulus segments for word prompts (2.0 s for phonemic "
            "prompts and for all prompts in the other subjects); qc stimulus_dur_s_median_by_prompt_type.",
            "Overt segments end at the next rest onset (median ~2.2 s); before breaks the segment can last minutes "
            "(stage_dur_s). Kinect per-trial audio (kinect_data/<trial>.wav, 16 kHz, silence-trimmed) and facial "
            "animation units (*.AnimU) exist in /vol/raw/karaone but are NOT time-aligned to the EEG.",
            "Prompt type is blocked in time (phonemic prompts first, words last): any phonemic-vs-word or "
            "cross-block transfer analysis is confounded with time-in-session drift (fatigue, impedance, gel). "
            "Within-block order is pseudo-random.",
            "Carry-over: imagined epochs start ~50 ms after the stimulus segment of the same prompt ends; overt "
            "speech follows imagery of the same prompt. Rest precedes the stimulus (so rest rows are label-free "
            "except for carry-over from the previous trial).",
            "Known pitfall: many published KaraOne results used overlapping sliding windows or random epoch/sample "
            "splits (windows of the same trial in train and test), and the authors' own features used overlapping "
            "windows; such accuracies are inflated. Split by trial_group at minimum, preferably by contiguous "
            "time block or leave-subject-out.",
            "Phonology uses CMUdict transcriptions (knew N UW, gnaw N AO, pot P AA T, pat P AE T). The Toronto "
            "participants speak Canadian English (cot-caught merger), so gnaw/pot vowels are likely both [ɑ]; "
            "'knew' may be [nju] for some speakers. Phonemic prompts were cued with hints ee/ooh/pea/tee/dee/mmm/nnn.",
            "Compositional test support: onset p occurs in /piy/ and pat/pot, onset n in /n/ and knew/gnaw, vowel iy "
            "in /iy/ /piy/ /tiy/ /diy/, uw in /uw/ and knew; columns onset*, vowel*, has_*, is_word.",
            "bad = timing anomaly (no photodiode step found -> epoch_inds anchor used, or stage duration outside "
            "rest 4.8-5.3 s / stimulus 1.8-3.6 s / imagined 4.8-5.3 s / overt >= 1 s) OR gross artifact in the stage "
            "window [onset, onset + min(stage_dur_s, 5 s)] (good-EEG ptp > 1000 uV or a channel SD < 0.1 uV); see "
            "bad_reason and qc_* columns. No trials dropped.",
            "Bad channels (meta bad_channels; rule in provenance qc bad_channel_rule): flat/extremely noisy by median "
            "imagined-epoch SD, or intermittently failing (ptp > 1000 uV in > 15% of stage windows, e.g. M2 and O2 "
            "pops of ~-14 mV in P02). They are kept in X (re-referenced, not interpolated), excluded from the common "
            "average and from the per-row artifact metric; mask or interpolate them before analysis.",
            "Reference leak (fixed here): the distributed EEG is average-referenced over all 64 channels including "
            "failing mastoid electrodes (M1 and/or M2 with ~5-7 mV SD, 3-5 Hz, in MM09, MM12, MM14, MM15, MM20), so "
            "every channel of those subjects carried an identical ~80-130 uV common signal (common-mode fraction "
            "> 0.98 of 1-40 Hz variance). Re-referencing to the average of good channels restores ~5 uV (1-40 Hz) "
            "EEG; qc common_mode_removed_sd_uV gives the removed signal per subject.",
            "Line noise (60 Hz and harmonics) is present and varies strongly across subjects (e.g. MM10, P02 >> "
            "others); no notch was applied.",
            "The EEGLAB .set/.fdt files in the archives are a different (preprocessed) version of the data and were "
            "not used; the precomputed feature .mat files were not used.",
        ],
        "provenance": {
            "script": "datasets/karaone/app.py",
            "raw_files": [f"/vol/raw/karaone/{q['subject']}.tar.bz2 -> {PREFIX}/{q['subject']}/{q['cnt']}" for q in qcs],
            "packages": {p: im.version(p) for p in ("numpy", "pandas", "scipy", "mne", "pyarrow")},
            "qc_per_subject": qcs,
        },
    }


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=16384, timeout=3600)
def finalize(subjects: list[str], qcs: list[dict]) -> dict:
    import shutil
    from pathlib import Path

    import numpy as np
    import pandas as pd

    from sdx.schema import StdWriter

    vol.reload()
    stage = Path(VOL) / "std" / DATASET_ID / "_stage"
    w = StdWriter(DATASET_ID)
    for s in subjects:
        X = np.load(stage / f"{s}.npy")
        trials = pd.read_parquet(stage / f"{s}.parquet")
        trials["trial_uid"] = [f"{DATASET_ID}/{s}/{r.session}/{r.run}/{int(r.trial_in_run):04d}" for r in trials.itertuples()]
        w.add_subject(s, X, trials)
        del X
    chs = {tuple(q["ch_names"]) for q in qcs}
    assert len(chs) == 1, "channel lists differ across subjects"
    summary = w.finalize(_meta(qcs))
    shutil.rmtree(stage)
    vol.commit()
    summary["trials_by_condition_label"] = {f"{c}|{l}": int(n) for (c, l), n in summary["trials_by_condition_label"].items()}
    return summary


@app.function(image=image, volumes={VOL: vol}, cpu=2.0, memory=16384, timeout=3600)
def verify() -> dict:
    import json
    from pathlib import Path

    import numpy as np
    from scipy import signal, stats

    from sdx.schema import load_meta, load_trials, load_X, validate_std

    vol.reload()
    meta, df = load_meta(DATASET_ID), load_trials(DATASET_ID)
    ch = meta["ch_names"]
    sf = meta["sfreq"]
    t = meta["tmin"] + np.arange(meta["n_times"]) / sf
    fcz = [ch.index(c) for c in ("FCZ", "CZ", "FC1", "FC2", "C1", "C2")]
    occ = [ch.index(c) for c in ("O1", "OZ", "O2")]
    tmp = [ch.index(c) for c in ("T7", "T8", "FT7", "FT8", "TP7", "TP8")]
    eeg = [i for i, ty in enumerate(meta["ch_types"]) if ty == "eeg"]
    sos = signal.butter(4, [1, 30], btype="band", fs=sf, output="sos")
    i_m02, i_0, i_05 = np.searchsorted(t, -0.2), np.searchsorted(t, 0.0), np.searchsorted(t, 0.5)
    et = t[i_m02:i_05]
    n1w, p2w = (et >= 0.08) & (et <= 0.16), (et >= 0.16) & (et <= 0.28)
    gpost, gpre = (et >= 0.05) & (et <= 0.30), et < 0
    badch = meta.get("bad_channels", {})
    sos140 = signal.butter(4, [1, 40], btype="band", fs=sf, output="sos")
    per, hf, skipped, quality = [], [], [], {}
    for s in sorted(df["subject"].unique()):
        g = df[df["subject"] == s]
        X = load_X(DATASET_ID, s)
        ok_eeg = [i for i in eeg if ch[i] not in badch.get(s, [])]  # bad channels -> NaN in channel averages

        def evoked(cond):
            rows = g[(g["condition"] == cond) & ~g["bad"]]["row"].to_numpy()
            if len(rows) < 10:
                return None, len(rows)
            x = signal.sosfiltfilt(sos, np.asarray(X[rows][:, eeg], dtype=np.float64), axis=-1)[:, :, i_m02:i_05]
            x -= x[:, :, : i_0 - i_m02].mean(axis=-1, keepdims=True)
            e = x.mean(axis=0)  # eeg-ch x time
            e[[eeg.index(i) for i in eeg if i not in ok_eeg]] = np.nan
            return e, len(rows)

        # signal quality after re-referencing: 1-40 Hz SD and residual common-mode fraction (imagined, good rows)
        rows_im = g[(g["condition"] == "imagined") & ~g["bad"]]["row"].to_numpy()
        if len(rows_im) >= 10:
            xi = signal.sosfiltfilt(sos140, np.asarray(X[rows_im][:, ok_eeg, i_0:i_0 + int(5 * sf)], dtype=np.float64),
                                    axis=-1)
            quality[s] = {"median_sd_1_40Hz_uV": round(float(np.median(xi.std(axis=-1))), 2),
                          "common_mode_fraction_1_40Hz": round(float(np.median(xi.mean(axis=1).var(axis=-1)
                                                                               / xi.var(axis=-1).mean(axis=1))), 4),
                          "n_good_eeg_channels": len(ok_eeg)}
            del xi

        ev = {c: evoked(c) for c in ("perceived", "imagined", "overt", "rest")}
        if any(e is None for e, _ in ev.values()):
            skipped.append({"subject": s, "reason": "< 10 good rows", "n_good": {c: n for c, (_, n) in ev.items()}})
        else:
            ep, ei, eo, er = (ev[c][0] for c in ("perceived", "imagined", "overt", "rest"))
            pick = lambda e, idx: np.nanmean(e[[eeg.index(i) for i in idx]], axis=0)  # noqa: E731
            gfp = lambda e: np.nanstd(e, axis=0)  # noqa: E731
            per.append({"subject": s, "n": ev["perceived"][1], "fc_p": pick(ep, fcz), "fc_i": pick(ei, fcz),
                        "fc_o": pick(eo, fcz), "fc_r": pick(er, fcz), "occ_p": pick(ep, occ), "occ_i": pick(ei, occ),
                        "gfp_p": float(gfp(ep)[gpost].mean() / gfp(ep)[gpre].mean()),
                        "gfp_i": float(gfp(ei)[gpost].mean() / gfp(ei)[gpre].mean())})

        # high-frequency power: overt vs imagined, [0, 2] s after stage onset
        a0, a1 = np.searchsorted(t, 0.0), np.searchsorted(t, 2.0)

        def bp(cond, good_only):
            sel = g["condition"] == cond
            if good_only:
                sel &= ~g["bad"]
            rows = g[sel]["row"].to_numpy()
            if len(rows) < 10:
                return None
            f, p = signal.welch(np.asarray(X[rows][:, :, a0:a1], dtype=np.float64), fs=sf, nperseg=250, axis=-1)
            bands = {"30_45": (f >= 30) & (f <= 45),
                     "70_150_no_line": (f >= 70) & (f <= 150) & ~((f >= 115) & (f <= 125))}
            return {k: np.log10(p[..., m].mean(axis=-1) + 1e-30) for k, m in bands.items()}  # trials x ch

        row = {"subject": s}
        tmp_ok = [i for i in tmp if i in ok_eeg]
        for good in (False, True):
            po, pi = bp("overt", good), bp("imagined", good)
            for band in ("30_45", "70_150_no_line"):
                key = f"{'good' if good else 'all'}_{band}"
                if po is None or pi is None:
                    row[key] = None
                    continue
                pc = po[band].mean(axis=0) - pi[band].mean(axis=0)
                pc[[i for i in eeg if i not in ok_eeg]] = np.nan
                row[key] = {"temporal": float(pc[tmp_ok].mean()), "per_ch": pc}
        hf.append(row)

    def w(a, m):
        return a[:, m].mean(axis=1)

    def tt(a, b=None):
        r = stats.ttest_1samp(a, 0) if b is None else stats.ttest_rel(a, b)
        return {"t": float(r.statistic), "p": float(r.pvalue)}

    P = np.array([p["fc_p"] for p in per])
    Ic = np.array([p["fc_i"] for p in per])
    O_ = np.array([p["fc_o"] for p in per])
    R = np.array([p["fc_r"] for p in per])
    pn, pni, pno = w(P, p2w) - w(P, n1w), w(Ic, p2w) - w(Ic, n1w), w(O_, p2w) - w(O_, n1w)
    ga = P.mean(axis=0)
    post = (et > 0.05) & (et < 0.35)
    res: dict = {"erp": {
        "channels": ["FCZ", "CZ", "FC1", "FC2", "C1", "C2"], "filter": "1-30 Hz zero-phase (verification only)",
        "baseline_s": [-0.2, 0.0], "n_subjects": len(per), "windows_s": {"N1": [0.08, 0.16], "P2": [0.16, 0.28]},
        "grand_avg_min_latency_s": float(et[post][np.argmin(ga[post])]), "grand_avg_min_uV": float(ga[post].min()),
        "grand_avg_max_latency_s": float(et[post][np.argmax(ga[post])]), "grand_avg_max_uV": float(ga[post].max()),
        "N1_perceived_uV": float(w(P, n1w).mean()), "N1_vs_0": tt(w(P, n1w)),
        "P2_perceived_uV": float(w(P, p2w).mean()), "P2_vs_0": tt(w(P, p2w)),
        "P2_minus_N1": {"perceived": float(pn.mean()), "imagined_onset": float(pni.mean()), "overt_onset": float(pno.mean())},
        "P2_minus_N1_perceived_vs_imagined": tt(pn, pni), "P2_minus_N1_perceived_vs_overt": tt(pn, pno),
        "subjects_perceived_gt_imagined": int((pn > pni).sum()),
        "gfp_post_over_pre": {"perceived": float(np.mean([p["gfp_p"] for p in per])),
                              "imagined": float(np.mean([p["gfp_i"] for p in per]))},
        "gfp_perceived_vs_imagined": tt(np.array([p["gfp_p"] for p in per]), np.array([p["gfp_i"] for p in per])),
        "grand_avg_fc_perceived_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in zip(et[::10], ga[::10])},
        "grand_avg_fc_imagined_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in zip(et[::10], Ic.mean(axis=0)[::10])},
        "grand_avg_fc_rest_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in zip(et[::10], R.mean(axis=0)[::10])},
        "grand_avg_occipital_perceived_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in
                                                        zip(et[::10], np.array([p["occ_p"] for p in per]).mean(axis=0)[::10])},
    }, "hf_power": {}}
    res["erp"]["subjects_skipped"] = skipped
    res["erp"]["bad_channels_excluded"] = True
    for key in [k for k in hf[0] if k != "subject"]:
        hk = [h for h in hf if h[key] is not None]
        d = np.array([h[key]["temporal"] for h in hk])
        pc = np.nanmean(np.array([h[key]["per_ch"] for h in hk]), axis=0)
        res["hf_power"][key] = {
            "subjects_skipped": [h["subject"] for h in hf if h[key] is None],
            "window_s": [0.0, 2.0], "temporal_channels": ["T7", "T8", "FT7", "FT8", "TP7", "TP8"],
            "mean_log10_ratio_overt_minus_imagined": float(d.mean()), "ratio": float(10 ** d.mean()),
            "n_subjects_overt_gt_imagined": int((d > 0).sum()), "n_subjects": len(d), **tt(d),
            "wilcoxon_p": float(stats.wilcoxon(d).pvalue),
            "aux_log10_ratio": {c: float(pc[ch.index(c)]) for c in ("VEO", "HEO", "EKG")},
            "top5_channels": sorted(((float(v), c) for c, v in zip(ch, pc)
                                     if meta["ch_types"][ch.index(c)] == "eeg" and np.isfinite(v)), reverse=True)[:5],
        }
    # label order / blocking
    lab = df[df["label"] != ""]
    rr = []
    for (s, c), g in lab.sort_values("order_in_session").groupby(["subject", "condition"]):
        L = g["label"].to_numpy()
        rr.append({"repeat_rate": float(np.mean(L[1:] == L[:-1])),
                   "expected_iid": float(np.sum(g["label"].value_counts(normalize=True) ** 2)), "condition": c})
    im = df[df["condition"] == "imagined"].sort_values(["subject", "order_in_session"])
    blk = []
    for s, g in im.groupby("subject"):
        wv = g["is_word"].to_numpy()
        L = g["label"].to_numpy()
        fw = int(np.argmax(wv))
        within = [float(np.mean(x[1:] == x[:-1])) for x in (L[:fw], L[fw:]) if len(x) > 2]
        blk.append({"subject": s, "n": len(wv), "first_word": fw, "n_words": int(wv.sum()),
                    "strictly_blocked": bool(not wv[:fw].any() and wv[fw:].all()),
                    "repeat_rate_phonemic_block": within[0] if within else None,
                    "repeat_rate_word_block": within[1] if len(within) > 1 else None})
    res["label_order"] = {
        "imagined_repeat_rate_mean": float(np.mean([r["repeat_rate"] for r in rr if r["condition"] == "imagined"])),
        "expected_iid_mean_overall": float(np.mean([r["expected_iid"] for r in rr if r["condition"] == "imagined"])),
        "expected_within_block_note": "within the phonemic block expected 1/7, within the word block 1/4",
        "blocking": blk, "all_strictly_blocked": bool(all(b["strictly_blocked"] for b in blk)),
        "repeat_rate_phonemic_block_mean": float(np.mean([b["repeat_rate_phonemic_block"] for b in blk])),
        "repeat_rate_word_block_mean": float(np.mean([b["repeat_rate_word_block"] for b in blk])),
    }
    res["timing"] = {
        "photodiode_onset_fraction_by_condition": df.assign(pd=df["onset_source"] == "photodiode").groupby("condition")["pd"].mean().to_dict(),
        "shift_vs_epoch_inds_ms_median_by_condition": df.groupby("condition")["onset_shift_vs_epoch_inds_ms"].median().to_dict(),
        "photodiode_rise_10_90_ms_median_by_condition": df.groupby("condition")["photodiode_rise_ms"].median().to_dict(),
        "speaking_inds_consistent_fraction_by_subject": df.groupby("subject")["speaking_inds_consistent"].mean().round(3).to_dict(),
        "stage_dur_s_median": df.groupby("condition")["stage_dur_s"].median().to_dict(),

    }
    summary = validate_std(DATASET_ID)
    summary["trials_by_condition_label"] = {f"{c}|{l}": int(n) for (c, l), n in summary["trials_by_condition_label"].items()}
    res["validate_std"] = summary
    res["signal_quality_imagined_good_rows"] = quality
    res["bad_fraction_by_condition"] = df.groupby("condition")["bad"].mean().round(4).to_dict()
    res["bad_reason_counts"] = df["bad_reason"].value_counts().to_dict()
    res["bad_fraction_by_subject"] = df.groupby("subject")["bad"].mean().round(4).to_dict()
    res["per_subject_erp_P2_minus_N1"] = {p["subject"]: [float(a), float(b)] for p, a, b in zip(per, pn, pni)}
    (Path(VOL) / "std" / DATASET_ID / "verification.json").write_text(json.dumps(res, indent=1, default=float))
    vol.commit()
    return json.loads(json.dumps(res, default=float))


@app.local_entrypoint()
def main(subjects: str = ",".join(SUBJECTS), out: str = "datasets/karaone/summary.json"):
    import json

    subs = subjects.split(",")
    prepare.remote()
    qcs = list(convert_subject.map(subs))
    for q in qcs:
        print(q["subject"], q["n_trials"], "bad", round(q["bad_fraction"], 3), "pd", q["photodiode_found_fraction_by_stage"],
              "shift", q["onset_shift_pd_minus_epoch_inds_ms"], "spk_ok", q["speaking_inds_consistent_fraction"],
              "badch", q["bad_channels"], "ecg", q["ecg_heartbeat_detected"], "polarity", q["photodiode_polarity"],
              "bad_t/a", round(q["bad_timing_fraction"], 3), round(q["bad_artifact_fraction"], 3),
              "rest_nf", q["rest_onset_not_found_trial_index"], "stim_dur", q["stimulus_dur_s_median_by_prompt_type"],
              "avgref_resid", round(q["avg_ref_residual_ratio_before"], 4), "cm_removed", q["common_mode_removed_sd_uV"],
              "car_excl", q["car_channels_excluded"], "badch_pass1", q["bad_channels_pass1"], flush=True)
    summary = finalize.remote(subs, qcs)
    print(json.dumps(summary, indent=1)[:2000], flush=True)
    ver = verify.remote()
    with open(out, "w") as fh:
        json.dump({"validate_std": ver["validate_std"], "verification": {k: v for k, v in ver.items() if k != "validate_std"},
                   "qc_per_subject": qcs}, fh, indent=1, default=str)
    print(json.dumps({k: v for k, v in ver.items() if k != "validate_std"}, indent=1, default=str)[:8000])


@app.local_entrypoint()
def verify_only(out: str = "datasets/karaone/verification_only.json"):
    import json

    ver = verify.remote()
    with open(out, "w") as fh:
        json.dump(ver, fh, indent=1, default=str)
    print(json.dumps({k: v for k, v in ver.items() if k != "validate_std"}, indent=1, default=str)[:8000])
