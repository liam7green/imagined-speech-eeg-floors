"""FEIS v1.1 (Wellington & Clayton 2019, Zenodo 3554128) -> std dataset "feis".

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run datasets/feis/app.py              # convert + verify
    PYTHONPATH=. .venv/bin/modal run datasets/feis/app.py::inspect     # scenario / audio facts only
    PYTHONPATH=. .venv/bin/modal run datasets/feis/app.py::verify_only # re-run verification

Input: /vol/raw/feis/FEIS-v1.1.zip (downloaded by datasets/feis/probe.py, md5 checked).
Output: /vol/std/feis/{meta.json, trials.parquet, X/<subject>.npy, verification.json}.

Source structure (verified here): each English participant (01..21) has
full_eeg.csv = the 5 stage epochs of every trial concatenated (21 s per trial, 256 Hz);
the 1-s post-trial gap and the 5-s run baselines were NOT exported, so within a trial the
signal is continuous for 21 s, between trials it is not. Three OpenViBE recordings (runs) of
64/48/48 trials were merged by the authors with time offsets of 0/1408/2464 s.
"""

import modal

from cloud.common import CPU_M, VOL, app_tags, image, vol

app = modal.App("sd-ingest-feis", tags=app_tags("ingest-feis-karaone"))

ZIP_PATH = f"{VOL}/raw/feis/FEIS-v1.1.zip"
ZROOT = "scottwellington-FEIS-7e726fd/"
DATASET_ID = "feis"
SF = 256
CHANNELS = ["F3", "FC5", "AF3", "F7", "T7", "P7", "O1", "O2", "P8", "T8", "F8", "AF4", "FC6", "F4"]
# native stage name -> (canonical condition, onset within trial [s], duration [s])
STAGES = [
    ("stimuli", "perceived", 0.0, 5.0),
    ("articulators", "fixation", 5.0, 1.0),
    ("thinking", "imagined", 6.0, 5.0),
    ("speaking", "overt", 11.0, 5.0),
    ("resting", "rest", 16.0, 5.0),
]
TRIAL_S = 21.0  # exported samples per trial (5+1+5+5+5)
TRIAL_PERIOD_S = 22.0  # scheduled trial period (incl. 1-s post-trial gap that was not exported)
TMIN, TMAX = -0.5, 5.5  # epoch window relative to the row's stage onset
N_TIMES = int(round((TMAX - TMIN) * SF))  # 1536
RUN_BOUNDS = [(0, 64), (64, 112), (112, 160)]  # trial index ranges of the 3 OpenViBE recordings
RUN_TIME_OFFSETS = [0.0, 1408.0, 2464.0]  # added by merge_trial_csvs.py to runs 2 and 3
RUN_BASELINE_S = 5.0  # first trial of each recording starts 5 s after recording start
ENGLISH_SUBJECTS = [f"{i:02d}" for i in range(1, 22)]

# Participant metadata from the FEIS README (E = native English, NNS = non-native >= C1).
SUBJECT_INFO = {
    "01": ("NNS", ""), "02": ("NNS", ""), "03": ("NNS", "left-handed"), "04": ("E", ""),
    "05": ("E", ""), "06": ("E", ""), "07": ("E", ""), "08": ("E", "ambidextrous"),
    "09": ("NNS", "left-handed"), "10": ("E", ""), "11": ("NNS", ""), "12": ("NNS", ""),
    "13": ("E", ""), "14": ("NNS", ""), "15": ("NNS", ""), "16": ("NNS", ""), "17": ("E", ""),
    "18": ("NNS", ""), "19": ("E", ""), "20": ("E", ""), "21": ("E", ""),
}
STIM_VOICE = {s: s for s in ENGLISH_SUBJECTS} | {"05": "04"}  # README: 05 heard 04's recordings

NA = "n/a"
# FEIS native label -> ASCII label (lower-case ARPAbet), IPA (README symbols, length mark as U+02D0),
# and phonological features from standard IPA definitions.
PHONEMES = {
    #  native     arpabet ipa    class        manner       place           voicing     nas    sib    cont   son
    "p":       ("p",  "p",  "consonant", "plosive",   "bilabial",     "voiceless", False, False, False, False),
    "t":       ("t",  "t",  "consonant", "plosive",   "alveolar",     "voiceless", False, False, False, False),
    "k":       ("k",  "k",  "consonant", "plosive",   "velar",        "voiceless", False, False, False, False),
    "m":       ("m",  "m",  "consonant", "nasal",     "bilabial",     "voiced",    True,  False, False, True),
    "n":       ("n",  "n",  "consonant", "nasal",     "alveolar",     "voiced",    True,  False, False, True),
    "ng":      ("ng", "ŋ",  "consonant", "nasal",     "velar",        "voiced",    True,  False, False, True),
    "f":       ("f",  "f",  "consonant", "fricative", "labiodental",  "voiceless", False, False, True,  False),
    "v":       ("v",  "v",  "consonant", "fricative", "labiodental",  "voiced",    False, False, True,  False),
    "s":       ("s",  "s",  "consonant", "fricative", "alveolar",     "voiceless", False, True,  True,  False),
    "z":       ("z",  "z",  "consonant", "fricative", "alveolar",     "voiced",    False, True,  True,  False),
    "sh":      ("sh", "ʃ",  "consonant", "fricative", "postalveolar", "voiceless", False, True,  True,  False),
    "zh":      ("zh", "ʒ",  "consonant", "fricative", "postalveolar", "voiced",    False, True,  True,  False),
    "fleece":  ("iy", "i",  "vowel",     "vowel",     NA,             "voiced",    False, False, True,  True),
    "goose":   ("uw", "uː", "vowel",     "vowel",     NA,             "voiced",    False, False, True,  True),
    "trap":    ("ae", "æ",  "vowel",     "vowel",     NA,             "voiced",    False, False, True,  True),
    "thought": ("ao", "ɔː", "vowel",     "vowel",     NA,             "voiced",    False, False, True,  True),
}
PLACE_COARSE = {"bilabial": "labial", "labiodental": "labial", "alveolar": "coronal",
                "postalveolar": "coronal", "velar": "dorsal", NA: NA}
# vowel: (height, height_coarse, backness, rounding, tense/lax)
VOWELS = {
    "fleece": ("close", "high", "front", "unrounded", "tense"),
    "goose": ("close", "high", "back", "rounded", "tense"),
    "trap": ("near-open", "low", "front", "unrounded", "lax"),
    "thought": ("open-mid", "mid", "back", "rounded", "tense"),
}


def phoneme_features(native: str) -> dict:
    a, ipa, cls, manner, place, voicing, nasal, sib, cont, son = PHONEMES[native]
    h, hc, b, r, t = VOWELS.get(native, (NA, NA, NA, NA, NA))
    lips = place in ("bilabial", "labiodental") or r == "rounded"
    return {
        "phoneme": a, "label_native": native, "ipa": ipa, "segment_class": cls, "manner": manner,
        "place": place, "place_coarse": PLACE_COARSE[place], "voicing": voicing, "nasal": nasal,
        "sibilant": sib, "continuant": cont, "sonorant": son, "vowel_height": h,
        "vowel_height_coarse": hc, "vowel_backness": b, "vowel_rounding": r, "vowel_tenseness": t,
        "lips_involved": bool(lips),
    }


def _wav_onsets(z) -> dict:
    """Acoustic onset/offset (s) of each participant's 1-s stimulus clip (played 5x at 1-s spacing)."""
    import io

    import numpy as np
    from scipy.io import wavfile

    out = {}
    for s in ENGLISH_SUBJECTS:
        voice = STIM_VOICE[s]
        for native in PHONEMES:
            name = f"{ZROOT}wavs/{voice}/wavs/{native}.wav"
            try:
                sr, a = wavfile.read(io.BytesIO(z.read(name)))
            except KeyError:
                continue
            a = a.astype(np.float64)
            if a.ndim > 1:
                a = a.mean(axis=1)
            a = a - np.median(a)
            win = max(1, int(sr * 0.010))
            env = np.sqrt(np.convolve(a**2, np.ones(win) / win, mode="same"))
            noise = np.percentile(env, 10)
            thr = max(0.1 * env.max(), 3 * noise)
            idx = np.flatnonzero(env > thr)
            out[(s, native)] = (float(idx[0] / sr), float(idx[-1] / sr), float(len(a) / sr)) if len(idx) else (np.nan, np.nan, len(a) / sr)
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=1.0, memory=4096, timeout=1800)
def inspect_scenario() -> dict:
    import re
    import zipfile

    out = {}
    with zipfile.ZipFile(ZIP_PATH) as z:
        mxs = z.read(ZROOT + "experiment_scenario.mxs").decode("utf-8", "replace")
        snippets = []
        for m in re.finditer(r"(\.wav|\.png|Sound|Cue Image|Display|Stimulation based|Epoching|Timeout|Duration|Offset|Sampling)", mxs):
            snippets.append(re.sub(r"\s+", " ", mxs[max(0, m.start() - 250): m.end() + 250]))
        out["mxs_snippets"] = snippets[:80]
        out["mxs_box_names"] = sorted(set(re.findall(r"<Name>([^<]{1,80})</Name>", mxs)))
        out["wav_onsets"] = {f"{k[0]}|{k[1]}": v for k, v in _wav_onsets(z).items()}
        out["wav_dirs"] = sorted({n.split("/")[2] for n in z.namelist() if n.startswith(ZROOT + "wavs/") and n.count("/") >= 3})
    return out


def _read_stage_csv(z, subj: str, stage: str):
    import io
    import zipfile

    import pandas as pd

    inner = zipfile.ZipFile(io.BytesIO(z.read(f"{ZROOT}experiments/{subj}/{stage}.zip")))
    names = [n for n in inner.namelist() if n.endswith(".csv")]
    assert len(names) == 1, names
    with inner.open(names[0]) as fh:
        df = pd.read_csv(fh, dtype={c: "float64" for c in CHANNELS} | {"Time:256Hz": "float64", "Epoch": "int64",
                                                                         "Label": "str", "Stage": "str", "Flag": "str"},
                         keep_default_na=False, na_values={c: ["", "nan"] for c in CHANNELS})
    return df, names[0]


def _subject_epochs(z, subj: str, wav_on: dict):
    """Return X [n_rows, 14, N_TIMES] float32, trials DataFrame, and a QC dict for one participant."""
    import numpy as np
    import pandas as pd

    full, full_name = _read_stage_csv(z, subj, "full_eeg")
    qc: dict = {"subject": subj, "full_rows": int(len(full)), "flag_values": sorted(set(full["Flag"]))[:5]}
    spt = int(TRIAL_S * SF)  # 5376 samples per exported trial
    assert len(full) % spt == 0, f"{subj}: {len(full)} rows not a multiple of {spt}"
    n_trials = len(full) // spt
    qc["n_trials"] = n_trials
    t = full["Time:256Hz"].to_numpy()
    assert np.all(np.diff(t) > 0), f"{subj}: time not strictly increasing"
    sig = full[CHANNELS].to_numpy(np.float64)
    assert np.isfinite(sig).all(), f"{subj}: non-finite samples"
    T = t.reshape(n_trials, spt)
    S = sig.reshape(n_trials, spt, len(CHANNELS)).transpose(0, 2, 1)  # trials, ch, samples
    ep = full["Epoch"].to_numpy().reshape(n_trials, spt)
    lab = full["Label"].to_numpy().reshape(n_trials, spt)
    stg = full["Stage"].to_numpy().reshape(n_trials, spt)

    # --- structural checks (all must hold; recorded in QC) ---
    within = np.diff(T, axis=1)
    qc["max_within_trial_dt_err"] = float(np.abs(within - 1 / SF).max())
    gaps = T[1:, 0] - T[:-1, -1]
    qc["between_trial_gap_s"] = sorted({round(float(g), 6) for g in gaps})
    qc["trial_onsets_match_schedule"] = bool(np.allclose(T[:, 0], RUN_BASELINE_S + TRIAL_PERIOD_S * np.arange(n_trials)))
    qc["epoch_const_within_trial"] = bool((ep == ep[:, :1]).all())
    qc["epoch_is_trial_index"] = bool((ep[:, 0] == np.arange(n_trials)).all())
    qc["label_const_within_trial"] = bool((lab == lab[:, :1]).all())
    expect_stage = np.concatenate([[name] * int(dur * SF) for name, _, _, dur in STAGES])
    qc["stage_layout_ok_fraction"] = float(np.mean([(stg[i] == expect_stage).all() for i in range(n_trials)]))
    # repeated samples (all 14 channels identical to the previous sample) = possible packet loss fill
    rep = np.all(np.diff(S, axis=2) == 0, axis=1)  # trials, spt-1
    qc["repeated_sample_fraction"] = float(rep.mean())
    # amplitude grid (CyKit conversion step)
    d = np.abs(np.diff(sig[:20000, 0]))
    d = d[d > 1e-6]
    qc["amplitude_step_uV"] = float(np.percentile(d, 1)) if len(d) else None
    assert qc["max_within_trial_dt_err"] < 1e-6 and qc["epoch_const_within_trial"] and qc["label_const_within_trial"]
    assert qc["stage_layout_ok_fraction"] == 1.0 and qc["trial_onsets_match_schedule"] and qc["epoch_is_trial_index"]

    # --- cross-check: the five stage files are exact subsets of full_eeg.csv ---
    tindex = pd.Index(t)
    xcheck = {}
    for name, _, _, _ in STAGES:
        sdf, _ = _read_stage_csv(z, subj, name)
        pos = tindex.get_indexer(sdf["Time:256Hz"].to_numpy())
        ok = (pos >= 0).all()
        if ok:
            ok = bool(np.array_equal(sig[pos], sdf[CHANNELS].to_numpy(np.float64))
                      and (full["Stage"].to_numpy()[pos] == name).all()
                      and (full["Label"].to_numpy()[pos] == sdf["Label"].to_numpy()).all())
        xcheck[name] = {"rows": int(len(sdf)), "identical_to_full": bool(ok)}
    qc["stage_file_crosscheck"] = xcheck

    # --- offsets: constant per trial & channel (median over the 21-s trial) ---
    offsets = np.median(S, axis=2, keepdims=True)
    S = S - offsets
    qc["median_offset_uV"] = float(np.median(offsets))

    # --- epochs: one row per stage, window [TMIN, TMAX] around the stage onset ---
    n_pre = int(round(-TMIN * SF))
    rows, X = [], np.zeros((n_trials * len(STAGES), len(CHANNELS), N_TIMES), dtype=np.float32)
    trial_labels = lab[:, 0]
    for i in range(n_trials):
        run = next(r for r, (a, b) in enumerate(RUN_BOUNDS) if a <= i < b)
        j = i - RUN_BOUNDS[run][0]
        native = trial_labels[i]
        feats = phoneme_features(native)
        a_on, a_off, _ = wav_on.get((subj, native), (np.nan, np.nan, np.nan))
        for si, (name, cond, o, dur) in enumerate(STAGES):
            s0 = int(round(o * SF)) - n_pre  # first sample of the epoch in trial coordinates
            s1 = s0 + N_TIMES
            a, b = max(s0, 0), min(s1, spt)
            k = i * len(STAGES) + si
            X[k, :, a - s0: b - s0] = S[i, :, a:b]
            valid_tmin = TMIN + (a - s0) / SF
            valid_tmax = TMIN + (b - s0) / SF
            # QC inside the stage itself
            st = S[i, :, int(o * SF): int((o + dur) * SF)]
            ptp = float((st.max(axis=1) - st.min(axis=1)).max())
            sd = st.std(axis=1)
            n_rep = int(rep[i, int(o * SF): int((o + dur) * SF) - 1].sum())
            onset_in_run = T[i, 0] - RUN_TIME_OFFSETS[run] + o
            row = {
                "session": "1", "run": str(run + 1), "trial_in_run": j * len(STAGES) + si,
                "order_in_session": k, "onset_s": float(onset_in_run), "condition": cond,
                "condition_native": name,
                "label": feats["phoneme"] if cond != "rest" else "",
                "cue": {"perceived": f"audio+image:{native}", "fixation": "image:prepare_articulators",
                        "imagined": "image:think_of_speaking", "overt": "image:speaking",
                        "rest": "image:rest"}[cond],
                "bad": False,
                "trial_group": f"{DATASET_ID}/{subj}/1/{run + 1}/{j:03d}",
                "trial_index": i, "trial_in_run_index": j, "stage_index": si,
                "rep_block": i // 16, "trial_onset_s": float(T[i, 0] - RUN_TIME_OFFSETS[run]),
                "stage_onset_in_trial_s": o, "stage_dur_s": dur,
                "valid_tmin_s": float(valid_tmin), "valid_tmax_s": float(valid_tmax),
                "pad_zero_filled": "pre" if a > s0 else ("post" if b < s1 else "none"),
                "source_time_s": float(T[i, 0] + o), "source_epoch": int(ep[i, 0]),
                "subset": "en", "native_english": SUBJECT_INFO[subj][0] == "E",
                "speaker_group": SUBJECT_INFO[subj][0], "handedness_note": SUBJECT_INFO[subj][1],
                "stim_voice": STIM_VOICE[subj],
                "stim_audio_onset_s": float(a_on), "stim_audio_offset_s": float(a_off),
                "qc_ptp_uV": ptp, "qc_max_sd_uV": float(sd.max()), "qc_min_sd_uV": float(sd.min()),
                "qc_repeated_samples": n_rep,
            }
            row.update(feats)
            rows.append(row)
    trials = pd.DataFrame(rows)
    # bad = gross artifact within the stage window: any channel flat (SD < 0.5 uV) or
    # peak-to-peak > 1000 uV, or > 5% repeated (packet-loss) samples. Thresholds are deliberately
    # loose; the qc_* columns let users apply stricter rules.
    trials["bad"] = ((trials["qc_ptp_uV"] > 1000) | (trials["qc_min_sd_uV"] < 0.5)
                     | (trials["qc_repeated_samples"] > 0.05 * trials["stage_dur_s"] * SF))
    qc["bad_fraction"] = float(trials["bad"].mean())
    qc["bad_by_condition"] = trials.groupby("condition")["bad"].mean().round(4).to_dict()
    # run-boundary check: per-trial offset jumps at the authors' run boundaries vs elsewhere
    off = offsets[:, :, 0]
    jumps = np.abs(np.diff(off, axis=0)).mean(axis=1)
    bidx = [b - 1 for _, b in RUN_BOUNDS[:-1] if b <= n_trials - 1]
    qc["offset_jump_at_run_boundaries_uV"] = [float(jumps[b]) for b in bidx if b < len(jumps)]
    qc["offset_jump_median_uV"] = float(np.median(jumps))
    qc["full_csv"] = full_name
    return X, trials, qc


def _meta(qcs: list, wav_on: dict) -> dict:
    import importlib.metadata as im

    return {
        "title": "FEIS: Fourteen-channel EEG with Imagined Speech (English subset)",
        "source": {
            "url": "https://zenodo.org/records/3554128",
            "doi": "10.5281/zenodo.3554128",
            "version": "v1.1 (file scottwellington/FEIS-v1.1.zip, md5 9e7d74253e3c14d090dd076288383a42)",
            "license": "ODC-BY 1.0 (Open Data Commons Attribution)",
            "citation": "S. Wellington, J. Clayton, 'Fourteen-channel EEG with Imagined Speech (FEIS) dataset', "
                        "University of Edinburgh, 2019. doi:10.5281/zenodo.3369178 (v1.0) / 10.5281/zenodo.3554128 (v1.1)",
        },
        "sfreq": float(SF),
        "tmin": TMIN,
        "n_times": N_TIMES,
        "time_zero": "onset of the row's own stage: perceived = stimulus onset (audio playback of the participant's "
                     "own 1-s recording x5 + phoneme flashcard), fixation = 'prepare articulators' screen (README: "
                     "1-s fixation point), imagined = 'think of speaking' screen, overt = 'speaking' screen, rest = "
                     "'rest' screen. Stage onsets are the OpenViBE-scheduled times (Lua stimulator).",
        "windows": {
            "pre_pad": [-0.5, 0.0], "stage": [0.0, 5.0], "stage_fixation": [0.0, 1.0], "post_pad": [5.0, 5.5],
            "erp_baseline_perceived_rep2to5": "[-0.2, 0] around k + stim_audio_onset_s, k = 1..4",
        },
        "trial_layout_s": {"perceived": [0, 5], "fixation": [5, 6], "imagined": [6, 11], "overt": [11, 16],
                           "rest": [16, 21], "post_trial_gap_not_exported": [21, 22]},
        "ch_names": CHANNELS,
        "ch_types": ["eeg"] * len(CHANNELS),
        "ch_std": CHANNELS,
        "units": "uV",
        "reference": "Emotiv EPOC+ CMS/DRL reference (default P3/P4 locations per Emotiv spec; FEIS does not "
                     "document the reference placement). No re-referencing applied.",
        "filters_applied": [
            "Emotiv EPOC+ on-board: 2048 Hz internal sampling, digital 5th-order sinc filter, decimated to 256 Hz; "
            "nominal bandwidth 0.16-43 Hz; digital notches at 50 and 60 Hz (manufacturer spec, not verified).",
            "Acquisition via CyKit -> OpenViBE 'Generic Raw Telnet Reader' (32-bit float, drift correction off).",
            "FEIS authors: none (released CSVs are 'raw (unprocessed)').",
            "This conversion: subtracted a constant per-trial, per-channel offset (median over the 21-s trial) to "
            "remove the ~4200 uV Emotiv DC offset. No filtering, no resampling, no re-referencing.",
        ],
        "conditions": ["perceived", "fixation", "imagined", "overt", "rest"],
        "design": {
            "label_order": "10 repetitions x 16 phonemes; each block of 16 consecutive trials is a permutation; the SAME "
                           "160-trial sequence was used for all 21 participants (verified 2026-12-26; undocumented in the FEIS readme); blocks 0-3 = run 1, 4-6 = "
                           "run 2, 7-9 = run 3",
            "condition_blocking": "fixed within-trial sequence: perceived(5 s) -> fixation(1 s) -> imagined(5 s) "
                                  "-> overt(5 s) -> rest(5 s) -> 1-s blank (not exported). Every imagined epoch "
                                  "starts 1 s after the end of 5 s of hearing the SAME phoneme, and every overt "
                                  "epoch immediately follows imagining it (carry-over confound).",
            "cue_modality": "audio (participant's own voice; 05 heard 04's voice) repeated 5x at 1-s spacing + "
                            "visual flashcard during the stimulus stage; text/picture screens for other stages",
            "sessions_per_subject": 1,
            "runs_per_subject": "3 OpenViBE recordings (64/48/48 trials); participant 12: runs 1-2 only (112 "
                                "trials). The FEIS README calls these 'sessions' but they were recorded in one visit.",
            "trials_per_subject": {q["subject"]: q["n_trials"] for q in qcs},
            "n_phonemes": 16,
            "trial_group": "all 5 stage rows of one trial share trial_group; split by trial_group (or run).",
        },
        "notes": [
            "Rows are stage-epochs: 5 rows per trial (perceived, fixation, imagined, overt, rest), time-locked to "
            "the stage onset, window [-0.5, 5.5] s. Adjacent stages of the same trial overlap in the padding.",
            "The released 'full_eeg.csv' is NOT the continuous recording: it is the concatenation of the stage "
            "epochs (21 s/trial). The 1-s post-trial gap and the 5-s run baselines are missing. Therefore "
            "perceived rows have NO data in [-0.5, 0) and rest rows have NO data in [5.0, 5.5); these samples are "
            "ZERO-FILLED (columns valid_tmin_s/valid_tmax_s/pad_zero_filled). Never compare conditions on the "
            "full epoch: crop to [valid_tmin_s, valid_tmax_s] or to a named window, otherwise the zero pad is a "
            "trivial condition cue.",
            "Fixation rows (1-s stage) contain 4.5 s of the following imagined stage after t = 1 s.",
            "Carry-over confound: imagined epochs always follow hearing the same phoneme (5 repetitions ending "
            "1 s before imagery onset) and precede overt production of the same phoneme; labels are constant "
            "within a trial. Within-trial cross-condition transfer is confounded by temporal adjacency.",
            "Run boundaries are not visible in the timestamps (authors added 1408/2464 s offsets, which equal "
            "64x22 and 112x22 s); runs are assigned from the authors' merge script (trial index 0-63/64-111/"
            "112-159). onset_s = seconds from the start of the run's OpenViBE recording (offset removed).",
            "Stage onsets come from OpenViBE's scheduled stimulation times on the nominal 256 Hz sample clock with "
            "drift correction disabled; packet loss or clock drift could misalign EEG and events (cannot be checked "
            "without hardware timestamps; see verification ERP latency).",
            "Labels were attached post hoc by the authors' merge script from the randomised sequences (ground truth = "
            "instructed label as released). No audio was recorded during speaking; compliance is unverified.",
            "Speakers: 10 native English (E) and 11 non-native (NNS, >= C1); vowels are lexical sets (FLEECE, GOOSE, "
            "TRAP, THOUGHT) produced in the participant's own accent; IPA and features use the README's /i/ /u:/ "
            "/ae/ /O:/ (canonical values).",
            "stim_audio_onset_s/offset_s: acoustic onset/offset within the 1-s stimulus clip (10-ms RMS envelope, "
            "threshold max(10% peak, 3x noise)); the clip was played 5x back to back, so acoustic onsets are at "
            "k + stim_audio_onset_s (k = 0..4) after stage onset, plus unknown playback latency.",
            "bad = gross artifact inside the stage window (any channel ptp > 1000 uV, flat SD < 0.5 uV, or > 5% "
            "repeated samples). Speaking epochs are flagged more often (EMG/movement). qc_* columns hold the raw "
            "metrics. No trials were dropped.",
            "Chinese subset (chinese-1, chinese-2) NOT included: it uses 16 Mandarin syllables (ma/meng/duo/tui x 4 "
            "tones), not the English phonemes, and has no full_eeg file. It remains in /vol/raw/feis/FEIS-v1.1.zip.",
            "Emotiv EPOC+ bandwidth (~0.16-43 Hz) limits high-gamma / EMG analyses to < ~43 Hz.",
            "Verification (/vol/std/feis/verification.json): NO auditory evoked response is "
            "detectable at the stimulus acoustic onsets (N1/P2 and 1-Hz phase locking at chance), so the perceived-stage "
            "audio timing cannot be validated from the EEG; stage-onset GFP rises modestly vs pseudo-onsets (events not "
            "grossly misaligned). Overt > imagined 30-45 Hz power x1.37 (20/21 subjects, broad topography): EMG leaks "
            "into all 14 channels.",
        ],
        "provenance": {
            "script": "datasets/feis/app.py",
            "raw_files": [ZIP_PATH],
            "packages": {p: im.version(p) for p in ("numpy", "pandas", "scipy", "mne", "pyarrow")},
            "qc_per_subject": qcs,
            "stimulus_audio_onsets": {f"{k[0]}|{k[1]}": v for k, v in wav_on.items()},
        },
    }


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def convert(subjects: list[str] | None = None) -> dict:
    import shutil
    import zipfile
    from pathlib import Path

    from sdx.schema import StdWriter

    vol.reload()
    subjects = subjects or ENGLISH_SUBJECTS
    out_dir = Path(VOL) / "std" / DATASET_ID
    if out_dir.exists():
        shutil.rmtree(out_dir)
    w = StdWriter(DATASET_ID)
    qcs = []
    with zipfile.ZipFile(ZIP_PATH) as z:
        wav_on = _wav_onsets(z)
        for s in subjects:
            X, trials, qc = _subject_epochs(z, s, wav_on)
            trials["trial_uid"] = [f"{DATASET_ID}/{s}/{r.session}/{r.run}/{int(r.trial_in_run):04d}"
                                   for r in trials.itertuples()]
            w.add_subject(s, X, trials)
            qcs.append(qc)
            print(s, qc["n_trials"], "trials, bad", round(qc["bad_fraction"], 3), qc["stage_file_crosscheck"], flush=True)
    summary = w.finalize(_meta(qcs, wav_on))
    vol.commit()
    summary["trials_by_condition_label"] = {f"{c}|{l}": int(n) for (c, l), n in summary["trials_by_condition_label"].items()}
    return {"validate_std": summary, "qc": qcs}


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def verify() -> dict:
    """Auditory ERP (stimulus reps), speaking-vs-thinking > 30 Hz power, label order, stage ordering."""
    import json
    from pathlib import Path

    import numpy as np
    from scipy import signal, stats

    from sdx.schema import load_meta, load_trials, load_X, validate_std

    vol.reload()
    meta, df = load_meta(DATASET_ID), load_trials(DATASET_ID)
    ch = meta["ch_names"]
    t = meta["tmin"] + np.arange(meta["n_times"]) / meta["sfreq"]
    fc = [ch.index(c) for c in ("FC5", "FC6", "F3", "F4")]
    tmp = [ch.index(c) for c in ("T7", "T8")]
    sos = signal.butter(4, [1, 30], btype="band", fs=SF, output="sos")
    erp_t = np.arange(int(-0.2 * SF), int(0.5 * SF)) / SF
    nb = int(0.2 * SF)
    n1w = (erp_t >= 0.08) & (erp_t <= 0.16)
    p2w = (erp_t >= 0.16) & (erp_t <= 0.28)
    gpost = (erp_t >= 0.05) & (erp_t <= 0.30)
    gpre = erp_t < 0
    res: dict = {"erp": {}, "hf_power": {}, "label_order": {}, "stage_order": {}}
    per = []
    hf = []
    for s in sorted(df["subject"].unique()):
        g = df[df["subject"] == s]
        X = load_X(DATASET_ID, s, mmap=False)

        def reps(cond):
            """Filtered segments [n, ch(14), time] around k + audio onset; reps 0 and 1-4 separately."""
            rows = g[(g["condition"] == cond) & ~g["bad"]]
            r0, r14, pos = [], [], []
            for r in rows.itertuples():
                on = r.stim_audio_onset_s
                if not np.isfinite(on):
                    continue
                v0 = int(round((r.valid_tmin_s - meta["tmin"]) * SF))
                v1 = int(round((r.valid_tmax_s - meta["tmin"]) * SF))
                x = np.zeros((len(ch), meta["n_times"]))
                x[:, v0:v1] = signal.sosfiltfilt(sos, X[r.row][:, v0:v1].astype(np.float64), axis=-1)
                for k in range(5):
                    i0 = int(round((k + on - meta["tmin"]) * SF)) - nb
                    # reps 1-4 need a valid baseline; rep 0 (no data before stage onset) is used baseline-free
                    if (k > 0 and i0 < v0) or i0 + nb < v0 or i0 + len(erp_t) > v1:
                        continue
                    seg = x[:, i0: i0 + len(erp_t)]
                    if k == 0:
                        r0.append(seg)
                    else:
                        r14.append(seg - seg[:, :nb].mean(axis=1, keepdims=True))
                        pos.append(r.trial_in_run_index)
            return np.array(r0), np.array(r14), np.array(pos)

        e0, e, pos = reps("perceived")
        c0, c, _ = reps("imagined")  # same latencies, no sound: control
        evk, cvk = e.mean(axis=0), c.mean(axis=0)  # ch x time
        gfp_e, gfp_c = evk.std(axis=0), cvk.std(axis=0)
        per.append({
            "subject": s, "n_sweeps": int(len(e)),
            "fc": evk[fc].mean(axis=0), "fc_ctrl": cvk[fc].mean(axis=0),
            "rep0_fc": e0[:, fc].mean(axis=(0, 1)), "rep0_fc_ctrl": c0[:, fc].mean(axis=(0, 1)),
            "gfp_ratio": float(gfp_e[gpost].mean() / gfp_e[gpre].mean()),
            "gfp_ratio_ctrl": float(gfp_c[gpost].mean() / gfp_c[gpre].mean()),
            "early": e[pos < 16][:, fc].mean(axis=(0, 1)), "late": e[pos >= 32][:, fc].mean(axis=(0, 1)),
        })

        # --- > 30 Hz power: overt vs imagined, stage window [0.5, 4.5] s ---
        i0, i1 = np.searchsorted(t, 0.5), np.searchsorted(t, 4.5)

        def band_pow(cond, good_only, lo=30, hi=45):
            rows = g[(g["condition"] == cond) & (~g["bad"] if good_only else True)]
            f, p = signal.welch(X[rows["row"].to_numpy()][:, :, i0:i1].astype(np.float64), fs=SF, nperseg=256, axis=-1)
            m = (f >= lo) & (f <= hi)
            return np.log10(p[..., m].mean(axis=-1))  # trials x ch

        row = {"subject": s}
        for good in (False, True):
            po, pi = band_pow("overt", good), band_pow("imagined", good)
            key = "good" if good else "all"
            row[key] = {"overt_T": float(po[:, tmp].mean()), "imagined_T": float(pi[:, tmp].mean()),
                        "overt_ch": po.mean(axis=0), "imagined_ch": pi.mean(axis=0)}
        hf.append(row)

    def wmean(a, w):
        return a[:, w].mean(axis=1)

    FC = np.array([p["fc"] for p in per])
    FCc = np.array([p["fc_ctrl"] for p in per])
    R0 = np.array([p["rep0_fc"] for p in per])
    R0c = np.array([p["rep0_fc_ctrl"] for p in per])
    n1, p2, n1c, p2c = wmean(FC, n1w), wmean(FC, p2w), wmean(FCc, n1w), wmean(FCc, p2w)
    pn, pnc = p2 - n1, p2c - n1c
    r0, r0c = wmean(R0, p2w) - wmean(R0, n1w), wmean(R0c, p2w) - wmean(R0c, n1w)
    gr, grc = np.array([p["gfp_ratio"] for p in per]), np.array([p["gfp_ratio_ctrl"] for p in per])
    ga = FC.mean(axis=0)
    post = (erp_t > 0.05) & (erp_t < 0.35)
    E = np.array([p["early"] for p in per])
    L = np.array([p["late"] for p in per])

    def tt(a, b=None):
        r = stats.ttest_1samp(a, 0) if b is None else stats.ttest_rel(a, b)
        return {"t": float(r.statistic), "p": float(r.pvalue)}

    res["erp"] = {
        "channels": ["FC5", "FC6", "F3", "F4"], "filter": "1-30 Hz zero-phase Butterworth on valid samples (verification only)",
        "time_lock": "acoustic onsets k + stim_audio_onset_s; reps k=1..4 baseline [-0.2, 0] s; rep k=0 baseline-free (P2-N1)",
        "control": "imagined epochs of the same trials at the same latencies (no sound)",
        "windows_s": {"N1": [0.08, 0.16], "P2": [0.16, 0.28]},
        "n_subjects": len(per), "median_sweeps_per_subject": float(np.median([p["n_sweeps"] for p in per])),
        "grand_avg_min_latency_s": float(erp_t[post][np.argmin(ga[post])]), "grand_avg_min_uV": float(ga[post].min()),
        "grand_avg_max_latency_s": float(erp_t[post][np.argmax(ga[post])]), "grand_avg_max_uV": float(ga[post].max()),
        "N1_mean_uV": float(n1.mean()), "N1_vs_0": tt(n1), "P2_mean_uV": float(p2.mean()), "P2_vs_0": tt(p2),
        "P2_minus_N1_uV": float(pn.mean()), "P2_minus_N1_ctrl_uV": float(pnc.mean()), "P2_minus_N1_vs_ctrl": tt(pn, pnc),
        "subjects_P2_minus_N1_gt_ctrl": int((pn > pnc).sum()),
        "rep0_P2_minus_N1_uV": float(r0.mean()), "rep0_ctrl_uV": float(r0c.mean()), "rep0_vs_ctrl": tt(r0, r0c),
        "gfp_post_over_pre": float(gr.mean()), "gfp_post_over_pre_ctrl": float(grc.mean()), "gfp_vs_ctrl": tt(gr, grc),
        "grand_avg_fc_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in zip(erp_t[::5], ga[::5])},
        "grand_avg_ctrl_uV_every_20ms": {f"{x:.3f}": float(v) for x, v in zip(erp_t[::5], FCc.mean(axis=0)[::5])},
        "drift_check_P2_minus_N1_first16_vs_last16_trials_of_run_uV": [
            float((wmean(E, p2w) - wmean(E, n1w)).mean()), float((wmean(L, p2w) - wmean(L, n1w)).mean())],
    }
    for key in ("all", "good"):
        d = np.array([h[key]["overt_T"] - h[key]["imagined_T"] for h in hf])
        oa = np.array([h[key]["overt_ch"] for h in hf])
        ia = np.array([h[key]["imagined_ch"] for h in hf])
        res["hf_power"][key] = {
            "band_hz": [30, 45], "window_s": [0.5, 4.5], "channels": ["T7", "T8"],
            "epochs": "all epochs (bad included)" if key == "all" else "bad == False only",
            "mean_log10_ratio_overt_minus_imagined": float(d.mean()), "ratio": float(10 ** d.mean()),
            "n_subjects_overt_gt_imagined": int((d > 0).sum()), "n_subjects": int(len(d)),
            "t": float(stats.ttest_1samp(d, 0).statistic), "p": float(stats.ttest_1samp(d, 0).pvalue),
            "wilcoxon_p": float(stats.wilcoxon(d).pvalue) if len(d) > 5 else None,
            "per_channel_log10_ratio": {c: float(v) for c, v in zip(ch, (oa - ia).mean(axis=0))},
        }
    # --- label order & stage ordering ---
    lab = df[df["label"] != ""]
    blocks_perm = []
    for (s, b), g in df[df["condition"] == "imagined"].groupby(["subject", "rep_block"]):
        blocks_perm.append(g["label"].nunique() == len(g) == 16)
    rr = []
    for (s, c), g in lab.sort_values("order_in_session").groupby(["subject", "condition"]):
        L_ = g["label"].to_numpy()
        rr.append({"subject": s, "condition": c, "repeat_rate": float(np.mean(L_[1:] == L_[:-1])),
                   "expected_iid": float(np.sum(g["label"].value_counts(normalize=True) ** 2))})
    imag = df[df["condition"] == "imagined"].sort_values(["subject", "order_in_session"])
    res["label_order"] = {
        "blocks_are_permutations_fraction": float(np.mean(blocks_perm)), "n_blocks": len(blocks_perm),
        "imagined_repeat_rate_mean": float(np.mean([r["repeat_rate"] for r in rr if r["condition"] == "imagined"])),
        "expected_iid_mean": float(np.mean([r["expected_iid"] for r in rr if r["condition"] == "imagined"])),
        "max_repeat_rate": float(max(r["repeat_rate"] for r in rr)),
        "note": "repeats only possible across the boundary of two 16-trial permutation blocks (expected 1/16 per boundary)",
    }
    ok_order, same_label = [], []
    for tg, g in df.sort_values("order_in_session").groupby("trial_group"):
        ok_order.append(list(g["condition"]) == ["perceived", "fixation", "imagined", "overt", "rest"])
        same_label.append(g["phoneme"].nunique() == 1)
    res["stage_order"] = {
        "n_trials": len(ok_order), "fixed_order_fraction": float(np.mean(ok_order)),
        "same_phoneme_all_stages_fraction": float(np.mean(same_label)),
        "imagined_preceded_by_perceived_same_phoneme_fraction": float(np.mean(np.array(ok_order) & np.array(same_label))),
        "gap_perceived_end_to_imagined_onset_s": 1.0,
        "previous_trial_same_phoneme_fraction": float(np.mean(
            [a == b for s, g in imag.groupby("subject") for a, b in zip(g["label"].to_numpy()[1:], g["label"].to_numpy()[:-1])])),
    }
    summary = validate_std(DATASET_ID)
    summary["trials_by_condition_label"] = {f"{c}|{l}": int(n) for (c, l), n in summary["trials_by_condition_label"].items()}
    res["validate_std"] = summary
    res["bad_fraction_by_condition"] = df.groupby("condition")["bad"].mean().round(4).to_dict()
    res["bad_fraction_by_subject"] = df.groupby("subject")["bad"].mean().round(4).to_dict()
    res["per_subject_erp"] = [{"subject": p["subject"], "P2_minus_N1_uV": float(x), "ctrl_uV": float(y), "gfp_ratio": p["gfp_ratio"],
                               "gfp_ratio_ctrl": p["gfp_ratio_ctrl"]} for p, x, y in zip(per, pn, pnc)]
    res["per_subject_hf_log10_ratio_T7T8"] = {h["subject"]: float(h["all"]["overt_T"] - h["all"]["imagined_T"]) for h in hf}
    (Path(VOL) / "std" / DATASET_ID / "verification.json").write_text(json.dumps(res, indent=1, default=float))
    vol.commit()
    return json.loads(json.dumps(res, default=float))


@app.local_entrypoint()
def main(subjects: str = "", out: str = "datasets/feis/summary.json"):
    import json

    conv = convert.remote([s for s in subjects.split(",") if s] or None)
    print(json.dumps(conv["validate_std"], indent=1)[:3000])
    ver = verify.remote()
    with open(out, "w") as fh:
        json.dump({"validate_std": ver["validate_std"], "verification": {k: v for k, v in ver.items() if k != "validate_std"},
                   "qc_per_subject": conv["qc"]}, fh, indent=1, default=str)
    print(json.dumps({k: v for k, v in ver.items() if k not in ("validate_std",)}, indent=1, default=str)[:6000])


@app.local_entrypoint()
def inspect(out: str = "/tmp/feis_inspect.json"):
    import json

    res = inspect_scenario.remote()
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print("box names:", res["mxs_box_names"])
    print("wav dirs:", res["wav_dirs"])


@app.local_entrypoint()
def verify_only(out: str = "datasets/feis/verification_only.json"):
    import json

    ver = verify.remote()
    with open(out, "w") as fh:
        json.dump(ver, fh, indent=1, default=str)
    print(json.dumps({k: v for k, v in ver.items() if k != "validate_std"}, indent=1, default=str)[:6000])


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def visual_check() -> dict:
    """Timing check independent of audio: visual evoked responses to the screen changes at stage onsets.

    Every FEIS stage onset changes the displayed image. Compare the evoked response (1-30 Hz, baseline
    [-0.2, 0]) at stage onsets with a pseudo-onset inside the imagined stage (t = 2.5 s, no screen change).
    """
    import numpy as np
    from scipy import signal, stats

    from sdx.schema import load_meta, load_trials, load_X

    vol.reload()
    meta, df = load_meta(DATASET_ID), load_trials(DATASET_ID)
    ch = meta["ch_names"]
    post_ch = [ch.index(c) for c in ("O1", "O2", "P7", "P8")]
    sos = signal.butter(4, [1, 30], btype="band", fs=SF, output="sos")
    nb, nw = int(0.2 * SF), int(0.7 * SF)
    et = np.arange(-nb, nw - nb) / SF
    pw = (et >= 0.06) & (et <= 0.30)
    out = {"conditions": {}}
    per = {c: [] for c in ("fixation", "imagined", "overt", "rest", "pseudo_imagined_2.5s", "perceived_rep0_nobaseline")}
    early_late = {c: [] for c in ("fixation", "imagined", "overt", "rest")}
    for s in sorted(df["subject"].unique()):
        g = df[(df["subject"] == s) & ~df["bad"]]
        X = load_X(DATASET_ID, s, mmap=False)
        for cond in per:
            base = "imagined" if cond.startswith("pseudo") else cond.split("_")[0]
            rows = g[g["condition"] == base]
            t0 = 2.5 if cond.startswith("pseudo") else 0.0
            segs, pos = [], []
            for r in rows.itertuples():
                v0 = int(round((r.valid_tmin_s - TMIN) * SF))
                v1 = int(round((r.valid_tmax_s - TMIN) * SF))
                x = signal.sosfiltfilt(sos, X[r.row][:, v0:v1].astype(np.float64), axis=-1)
                i0 = int(round((t0 - TMIN) * SF)) - nb - v0
                if cond.startswith("perceived"):
                    seg = np.zeros((len(ch), nw))
                    seg[:, nb:] = x[:, 0: nw - nb]
                else:
                    seg = x[:, i0: i0 + nw]
                    seg = seg - seg[:, :nb].mean(axis=1, keepdims=True)
                segs.append(seg)
                pos.append(r.trial_in_run_index)
            e = np.array(segs)
            ev = e.mean(axis=0)
            gfp = ev.std(axis=0)
            per[cond].append({"post": ev[post_ch].mean(axis=0), "gfp_post": float(gfp[pw].mean()),
                              "gfp_pre": float(gfp[:nb].mean())})
            if cond in early_late:
                pos = np.array(pos)
                ee, ll = e[pos < 16].mean(axis=0), e[pos >= 32].mean(axis=0)
                early_late[cond].append((float(ee.std(axis=0)[pw].mean()), float(ll.std(axis=0)[pw].mean())))
    ctrl = np.array([p["gfp_post"] for p in per["pseudo_imagined_2.5s"]])
    for cond, lst in per.items():
        gp = np.array([p["gfp_post"] for p in lst])
        wave = np.array([p["post"] for p in lst]).mean(axis=0)
        r = stats.ttest_rel(gp, ctrl) if not cond.startswith("pseudo") else None
        out["conditions"][cond] = {
            "gfp_post_60_300ms_uV": float(gp.mean()), "vs_pseudo_t": float(r.statistic) if r else None,
            "vs_pseudo_p": float(r.pvalue) if r else None, "n_subjects_gt_pseudo": int((gp > ctrl).sum()),
            "posterior_wave_uV_every_20ms": {f"{x:.3f}": round(float(v), 3) for x, v in zip(et[::5], wave[::5])},
        }
        if cond in early_late:
            a = np.array(early_late[cond])
            out["conditions"][cond]["gfp_first16_vs_last16_of_run"] = [float(a[:, 0].mean()), float(a[:, 1].mean())]
    return out


@app.local_entrypoint()
def visual(out: str = "datasets/feis/visual_check.json"):
    import json

    res = visual_check.remote()
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1)
    for c, v in res["conditions"].items():
        print(c, {k: v[k] for k in v if not k.startswith("posterior")})


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def periodicity_check() -> dict:
    """Latency-free auditory check: the stimulus is the 1-s clip played 5x back to back, so auditory responses
    should appear as peaks at 1-Hz harmonics in the perceived stage (phase-locked across trials -> evoked SNR,
    or at least in single-trial power), but not in the imagined stage. 5-s windows -> 0.2 Hz resolution."""
    import numpy as np
    from scipy import stats

    from sdx.schema import load_meta, load_trials, load_X

    vol.reload()
    meta, df = load_meta(DATASET_ID), load_trials(DATASET_ID)
    ch = meta["ch_names"]
    fc = [ch.index(c) for c in ("F3", "F4", "FC5", "FC6")]
    i0 = int(round((0.0 - TMIN) * SF))
    n = 5 * SF
    f = np.fft.rfftfreq(n, 1 / SF)
    harm = [1, 2, 3, 4, 5, 6]
    hi = [int(np.argmin(np.abs(f - h))) for h in harm]

    def snr(spec, k):  # spec: [..., freq]; neighbours +-0.4..0.8 Hz
        nbr = [k - 4, k - 3, k - 2, k + 2, k + 3, k + 4]
        return spec[..., k] / spec[..., nbr].mean(axis=-1)

    res = {"harmonics_hz": harm, "per_subject": {}}
    acc = {c: {"evoked": [], "itc": [], "total": []} for c in ("perceived", "imagined")}
    for s in sorted(df["subject"].unique()):
        g = df[(df["subject"] == s) & ~df["bad"]]
        X = load_X(DATASET_ID, s, mmap=False)
        for cond in acc:
            rows = g[g["condition"] == cond]["row"].to_numpy()
            x = X[rows][:, :, i0: i0 + n].astype(np.float64)
            x = x - x.mean(axis=-1, keepdims=True)
            F = np.fft.rfft(x * np.hanning(n), axis=-1)  # trials, ch, freq
            ev = np.abs(F.mean(axis=0)) ** 2  # ch, freq
            itc = np.abs((F / (np.abs(F) + 1e-12)).mean(axis=0))
            tot = (np.abs(F) ** 2).mean(axis=0)
            acc[cond]["evoked"].append([float(snr(ev[fc].mean(axis=0), k)) for k in hi])
            acc[cond]["itc"].append([float(itc[fc].mean(axis=0)[k]) for k in hi])
            acc[cond]["total"].append([float(snr(tot[fc].mean(axis=0), k)) for k in hi])
    for kind in ("evoked", "itc", "total"):
        p = np.array(acc["perceived"][kind])
        q = np.array(acc["imagined"][kind])
        r = stats.ttest_rel(p.mean(axis=1), q.mean(axis=1))
        res[kind] = {"perceived_mean_by_harmonic": p.mean(axis=0).round(3).tolist(),
                     "imagined_mean_by_harmonic": q.mean(axis=0).round(3).tolist(),
                     "perceived_vs_imagined_t": float(r.statistic), "p": float(r.pvalue),
                     "n_subjects_perceived_gt": int((p.mean(axis=1) > q.mean(axis=1)).sum())}
    res["note"] = ("evoked/total = power at harmonic / mean power at +-0.4-0.8 Hz neighbours (F3 F4 FC5 FC6, good epochs, "
                   "stage window [0, 5] s); itc = inter-trial phase coherence at the harmonic")
    return res


@app.local_entrypoint()
def periodicity(out: str = "datasets/feis/periodicity_check.json"):
    import json

    res = periodicity_check.remote()
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "per_subject"}, indent=1))
