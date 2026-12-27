"""UGR-MINDVOICE (OSF 6sh5d) -> std format, dataset_id "ugr_mindvoice".

Run from the project root (all heavy work happens in Modal; nothing large is written locally):

    cd speech-decoding-paper
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step listing   # OSF file tree + sha256
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step small     # sidecars, events, Materials
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step survey    # design / timing survey
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step convert --sessions sub-01_ses-01
    PYTHONPATH=. .venv/bin/modal run --detach datasets/ugr_mindvoice/app.py --step all  # every session + assemble
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step assemble  # re-assemble from parts
    PYTHONPATH=. .venv/bin/modal run datasets/ugr_mindvoice/app.py --step cleanup   # delete _parts after QC

Volume layout
    /vol/raw/ugr_mindvoice/osf_listing.json        OSF file tree with OSF-reported sha256/md5
    /vol/raw/ugr_mindvoice/osf/<OSF path>          byte-exact mirror (EDF, WAV, sidecars, Materials)
    /vol/std/ugr_mindvoice/{meta.json,trials.parquet,X/<subject>.npy}
    /vol/std/ugr_mindvoice/qc/                     per-session QC + verification results/figures
    /vol/std/ugr_mindvoice/_parts/                 per-session intermediate output (deleted by cleanup)

Processing (documented in meta.json)
    EDF int16 -> uV with the EDF header gain/offset (own numpy reader, cross-checked against MNE),
    zero-phase Kaiser FIR anti-alias low-pass (pass <= 200 Hz, -6 dB 225 Hz, >= 60 dB from 250 Hz)
    + decimation 1000 -> 500 Hz (scipy.signal.resample_poly) on the continuous recording, then
    epochs [-1.5, +5.5) s around the cue-onset marker (StartStimulus). No re-referencing, high-pass,
    notch or artifact correction. Audio (16 kHz, anonymized) -> 200-4000 Hz RMS envelope at 500 Hz
    stored as channel AUDIO_ENV plus per-trial audio metrics.
"""

from __future__ import annotations

import json
import os
import re
import unicodedata
from pathlib import Path

import modal

from cloud.common import CPU_M, CPU_S, VOL, app_tags, image, vol

DATASET_ID = "ugr_mindvoice"
OSF_NODE = "6sh5d"
RAW = Path(VOL) / "raw" / DATASET_ID
MIRROR = RAW / "osf"
STD_DIR = Path(VOL) / "std" / DATASET_ID
PARTS = STD_DIR / "_parts"
QC_DIR = STD_DIR / "qc"

SFREQ_IN = 1000.0
SFREQ = 500.0
TMIN = -1.5  # s relative to cue onset (StartStimulus marker)
N_TIMES = 3500  # [-1.5, +5.5) s at 500 Hz
AUDIO_CH = "AUDIO_ENV"

app = modal.App("sd-ingest-ugr", tags=app_tags("ingest-ugr"))

# ----------------------------------------------------------------------------------------------
# Design knowledge (from the PsychoPy script, presentation lists and session notes on OSF)
# ----------------------------------------------------------------------------------------------
STAGES = ["Fixation", "Stimulus", "ISI", "Speech", "ITI"]
STAGE_COL = {"Fixation": "fix", "Stimulus": "cue", "ISI": "isi", "Speech": "go", "ITI": "iti"}
EV_RX = re.compile(
    r"^(?P<block>(?:Silent|Real)(?:Syllables|Words)(?:Practice|Experiment))"
    r"(?P<se>Start|End)(?P<stage>Fixation|Stimulus|ISI|Speech|ITI):(?P<stim>.*)$",
    re.S,
)
MODALITY = {"Audio": "audio", "Text": "text", "Pictures": "picture"}

# Spanish consonant graphemes -> (IPA, place, place_detail, manner, voicing)
CONS = {
    "p": ("p", "labial", "bilabial", "stop", "voiceless"),
    "b": ("b", "labial", "bilabial", "stop", "voiced"),
    "v": ("b", "labial", "bilabial", "stop", "voiced"),
    "m": ("m", "labial", "bilabial", "nasal", "voiced"),
    "f": ("f", "labial", "labiodental", "fricative", "voiceless"),
    "t": ("t", "coronal", "dental", "stop", "voiceless"),
    "d": ("d", "coronal", "dental", "stop", "voiced"),
    "z": ("θ", "coronal", "interdental", "fricative", "voiceless"),
    "s": ("s", "coronal", "alveolar", "fricative", "voiceless"),
    "n": ("n", "coronal", "alveolar", "nasal", "voiced"),
    "l": ("l", "coronal", "alveolar", "lateral", "voiced"),
    "r": ("ɾ", "coronal", "alveolar", "tap", "voiced"),
    "rr": ("r", "coronal", "alveolar", "trill", "voiced"),
    "ch": ("tʃ", "coronal", "postalveolar", "affricate", "voiceless"),
    "ll": ("ʝ", "palatal", "palatal", "fricative", "voiced"),
    "y": ("ʝ", "palatal", "palatal", "fricative", "voiced"),
    "ñ": ("ɲ", "palatal", "palatal", "nasal", "voiced"),
    "k": ("k", "dorsal", "velar", "stop", "voiceless"),
    "g": ("g", "dorsal", "velar", "stop", "voiced"),
    "j": ("x", "dorsal", "velar", "fricative", "voiceless"),
    "x": ("ks", "dorsal", "velar", "stop", "voiceless"),
    "w": ("w", "labial", "labial-velar", "approximant", "voiced"),
}
VOWELS = set("aeiou")


def _strip_accents(s: str) -> str:
    out = []
    for ch in s:
        if ch in "ñÑ":
            out.append(ch)
            continue
        d = unicodedata.normalize("NFD", ch)
        out.append("".join(c for c in d if unicodedata.category(c) != "Mn"))
    return "".join(out)


def spanish_onset(text: str, syllable_mode: bool) -> dict:
    """Onset consonant(s) and first vowel of a Spanish syllable/word (orthography-based).

    syllable_mode: isolated CV stimuli of the experiment (e.g. "RA" vs "RRA"): single r is
    taken as the intended tap /ɾ/; in words (rodilla) word-initial r is a trill /r/.
    """
    w = _strip_accents(text.strip().lower())
    res = dict(consonant="", vowel="", onset_ipa="", place="", place_detail="", manner="", voicing="",
               syllable_structure="")
    if not w:
        return res
    if not syllable_mode and w.startswith("h"):
        w = w[1:]  # silent h
    i, onset, first = 0, "", None
    while i < len(w) and w[i] not in VOWELS:
        two = w[i:i + 2]
        if two in ("ch", "ll", "rr"):
            g, ipa_key = two, two
            i += 2
        elif two == "qu" and i + 2 < len(w) and w[i + 2] in "ei":
            g, ipa_key = "qu", "k"
            i += 2
        elif two == "gu" and i + 2 < len(w) and w[i + 2] in "ei":
            g, ipa_key = "gu", "g"
            i += 2
        else:
            g = w[i]
            nxt = w[i + 1] if i + 1 < len(w) else ""
            if g == "c":
                ipa_key = "z" if nxt in ("e", "i") else "k"
            elif g == "g":
                ipa_key = "j" if nxt in ("e", "i") else "g"
            elif g == "r" and not syllable_mode and i == 0:
                ipa_key = "rr"
            else:
                ipa_key = g
            i += 1
        onset += g
        if first is None:
            first = ipa_key
    rest = w[i:]
    nucleus = ""
    for ch in rest:
        if ch in VOWELS:
            nucleus += ch
        else:
            break
    coda = rest[len(nucleus):]
    res["consonant"] = onset
    res["vowel"] = nucleus[:1]
    if first is not None and first in CONS:
        ipa, place, detail, manner, voicing = CONS[first]
        res.update(onset_ipa=ipa, place=place, place_detail=detail, manner=manner, voicing=voicing)
    if syllable_mode:
        n_on = 0 if not onset else (1 if onset in ("ch", "ll", "rr", "gu", "qu") or len(onset) == 1 else len(onset))
        res["syllable_structure"] = "C" * n_on + "V" * max(1, len(nucleus[:1])) + ("C" * len(coda))
    return res


def parse_events(ev, n_stage_keys: int = 10):
    """Group BIDS events (10 rows per trial) into one record per trial.

    Returns (records, other_events): records are dicts with block_native, stim_native,
    <stage>_on_s / <stage>_off_s (seconds from EDF start), cue_sample (1000 Hz), event row
    indices (1-based data rows, header not counted) and anomalies.
    """
    records, other = [], []
    cur = None
    for i, (onset, sample, tt) in enumerate(zip(ev["onset"], ev["sample"], ev["trial_type"])):
        m = EV_RX.match(str(tt))
        if not m:
            other.append(dict(row_1based=i + 1, onset=float(onset), trial_type=str(tt)))
            continue
        block, se, stage, stim = m.group("block", "se", "stage", "stim")
        if se == "Start" and stage == "Fixation":
            if cur is not None:
                records.append(cur)
            cur = dict(block_native=block, stim_native=stim, ev={}, anomalies=[])
        elif cur is None or block != cur["block_native"] or stim != cur["stim_native"]:
            other.append(dict(row_1based=i + 1, onset=float(onset), trial_type=str(tt), why="orphan"))
            continue
        key = f"{STAGE_COL[stage]}_{'on' if se == 'Start' else 'off'}"
        if key in cur["ev"]:
            cur["anomalies"].append(f"duplicate:{key}")
            continue
        cur["ev"][key] = (float(onset), int(sample), i + 1)
    if cur is not None:
        records.append(cur)
    out = []
    keys = [f"{STAGE_COL[s]}_{x}" for s in STAGES for x in ("on", "off")]
    for r in records:
        d = dict(block_native=r["block_native"], stim_native=r["stim_native"])
        miss = [k for k in keys if k not in r["ev"]]
        for k in keys:
            d[f"{k}_s"] = r["ev"][k][0] if k in r["ev"] else float("nan")
        d["cue_sample_1000"] = r["ev"]["cue_on"][1] if "cue_on" in r["ev"] else -1
        d["events_row_cue"] = r["ev"]["cue_on"][2] if "cue_on" in r["ev"] else -1
        d["events_row_go"] = r["ev"]["go_on"][2] if "go_on" in r["ev"] else -1
        d["anomalies"] = ";".join(r["anomalies"] + [f"missing:{k}" for k in miss])
        out.append(d)
    return out, other


def load_word_table(materials_xlsx: Path) -> dict:
    """Word attributes from Materials/Materials characteristics.xlsx keyed by normalized word."""
    sheets = read_xlsx(materials_xlsx)
    rows = sheets["Words and Pseudowords"]
    hdr = [h.strip() for h in rows[0]]
    table = {}
    for r in rows[1:]:
        r = [c.strip() for c in r] + [""] * (len(hdr) - len(r))
        d = dict(zip(hdr, r))
        word = d.get("Spanish word", "")
        if not word:
            continue
        cat = d.get("Category", "")
        table[_norm_word(word)] = dict(
            word_category=cat,
            word_translation=d.get("Translation", ""),
            word_freq_group=d.get("FreqencyGroup", ""),
            word_freq_per_million=_to_float(d.get("FreqTotal", "")),
            word_n_letters=_to_float(d.get("n_letters", "")),
            word_structure=d.get("structure", ""),
            word_n_syllables=_to_float(d.get("Syl_num", "")),
            word_stress_end=_to_float(d.get("stressEnd", "")),
            word_stress_ini=_to_float(d.get("stressIni", "")),
            is_pseudoword=(cat == "Pseudoword") or (d.get("Translation", "") == "Pseudoword"),
        )
    return table


def _norm_word(w: str) -> str:
    return unicodedata.normalize("NFC", w.strip().lower())


def _to_float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return float("nan")


def read_xlsx(path) -> dict:
    """Minimal stdlib xlsx reader -> {sheet_name: [[cell strings]]} (no openpyxl needed)."""
    import xml.etree.ElementTree as ET
    import zipfile

    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    names = [s.get("name") for s in wb.find("m:sheets", ns)]
    sheets = sorted([n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml", n)],
                    key=lambda s: int(re.findall(r"\d+", s)[-1]))

    def col(c):
        n = 0
        for ch in c:
            n = n * 26 + ord(ch) - 64
        return n - 1

    out = {}
    for name, sh in zip(names, sheets):
        rows = []
        for r in ET.fromstring(z.read(sh)).iter("{%s}row" % ns["m"]):
            row = {}
            for c in r.findall("m:c", ns):
                ref = re.match(r"([A-Z]+)", c.get("r")).group(1)
                v = c.find("m:v", ns)
                t = c.get("t")
                if t == "s" and v is not None:
                    val = ss[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % ns["m"]))
                else:
                    val = v.text if v is not None else ""
                row[col(ref)] = val
            if row:
                rows.append([row.get(i, "") for i in range(max(row) + 1)])
        out[name] = rows
    return out


def build_trials(records: list[dict], sub: str, ses: str, word_table: dict):
    """Trial table (one row per trial) with labels, design columns and stage timing."""
    import numpy as np
    import pandas as pd

    from sdx.schema import make_trial_uid

    df = pd.DataFrame(records).rename(columns={"anomalies": "event_anomalies"})
    df = df[np.isfinite(df["cue_on_s"])].reset_index(drop=True)
    # chronological mini-blocks: a new block whenever the block type changes
    blk = (df["block_native"] != df["block_native"].shift()).cumsum().astype(int)
    df["block"] = blk
    df["run"] = [f"blk{b:02d}" for b in blk]
    df["trial_in_run"] = df.groupby("block").cumcount() + 1
    df["order_in_session"] = np.arange(1, len(df) + 1)
    kind_idx = {}
    bik = []
    for b, kind in zip(df["block"], df["block_native"]):
        kind_idx.setdefault(kind, [])
        if b not in kind_idx[kind]:
            kind_idx[kind].append(b)
        bik.append(kind_idx[kind].index(b) + 1)
    df["block_index_in_kind"] = bik
    df["is_practice"] = df["block_native"].str.endswith("Practice")
    df["block_condition"] = np.where(df["block_native"].str.startswith("Silent"), "imagined", "overt")
    df["stim_set"] = np.where(df["block_native"].str.contains("Syllables"), "syllables", "words")
    df["block_kind"] = df["stim_set"] + "-" + df["block_condition"] + np.where(df["is_practice"], "-practice", "")

    mod, items = [], []
    for s in df["stim_native"]:
        m, _, it = s.partition("_")
        mod.append(MODALITY.get(m, m.lower()))
        items.append(it)
    df["cue_modality"] = mod
    df["item_native"] = items
    lab = [unicodedata.normalize("NFC", it.strip()) for it in items]
    is_sil = np.array([x.lower() == "silence" for x in lab])
    df["label"] = np.where(is_sil, "", lab)
    df["condition"] = np.where(is_sil, "cued_silence", df["block_condition"])
    df["condition_native"] = df["block_native"] + np.where(is_sil, ":silence", "")
    df["cue"] = [f"{m}:{'silence' if s else x}" for m, x, s in zip(df["cue_modality"], lab, is_sil)]

    stim_type, phon, wattr = [], [], []
    for x, s, sset in zip(lab, is_sil, df["stim_set"]):
        if s:
            stim_type.append("silence")
            phon.append(spanish_onset("", True))
            wattr.append({})
            continue
        if sset == "syllables":
            stim_type.append("syllable")
            phon.append(spanish_onset(x, True))
            wattr.append({})
        else:
            wa = word_table.get(_norm_word(x), {})
            stim_type.append("pseudoword" if wa.get("is_pseudoword") else "word")
            phon.append(spanish_onset(x, False))
            wattr.append(wa)
    df["stim_type"] = stim_type
    ph = pd.DataFrame(phon)
    for c in ph.columns:
        df[c] = ph[c].values
    df["phon_scope"] = np.where(df["stim_type"] == "syllable", "syllable_onset",
                                np.where(df["stim_type"].isin(["word", "pseudoword"]), "word_onset", ""))
    cv_exp = (df["stim_type"] == "syllable") & (df["syllable_structure"] == "CV") & (~df["is_practice"])
    df["contrast"] = ""
    df.loc[cv_exp & df["consonant"].isin(["p", "t"]), "contrast"] = "PT"
    df.loc[cv_exp & df["consonant"].isin(["b", "d"]), "contrast"] = "BD"
    wcols = ["word_category", "word_translation", "word_freq_group", "word_freq_per_million", "word_n_letters",
             "word_structure", "word_n_syllables", "word_stress_end", "word_stress_ini"]
    for c in wcols:
        num = c in ("word_freq_per_million", "word_n_letters", "word_n_syllables", "word_stress_end",
                    "word_stress_ini")
        df[c] = [w.get(c, float("nan") if num else "") for w in wattr]
        if num:
            df[c] = df[c].astype(float)

    # stage timing relative to time zero (= cue onset marker), seconds
    t0 = df["cue_on_s"].to_numpy()
    for k in ["fix_on", "fix_off", "cue_off", "isi_on", "isi_off", "go_on", "go_off", "iti_on", "iti_off"]:
        df[f"{k}_rel"] = df[f"{k}_s"].to_numpy() - t0
    df["onset_s"] = t0
    df["go_onset_s"] = df["go_on_s"]
    df["subject"] = sub
    df["session"] = ses
    df["bids_run"] = "run-01"
    df["trial_uid"] = [make_trial_uid(DATASET_ID, sub, ses, r, t) for r, t in zip(df["run"], df["trial_in_run"])]
    return df


# ----------------------------------------------------------------------------------------------
# Remote helpers
# ----------------------------------------------------------------------------------------------
def _session_paths(sub: str, ses: str) -> dict:
    b = f"Data/{sub}/{ses}"
    stem = f"{sub}_{ses}"
    return dict(
        edf=f"{b}/eeg/{stem}_task-VCV_run-01_eeg.edf",
        events=f"{b}/eeg/{stem}_task-VCV_run-01_events.tsv",
        channels=f"{b}/eeg/{stem}_task-VCV_run-01_channels.tsv",
        eegjson=f"{b}/eeg/{stem}_task-VCV_run-01_eeg.json",
        electrodes=f"{b}/eeg/{stem}_space-CapTrak_electrodes.tsv",
        coordsystem=f"{b}/eeg/{stem}_space-CapTrak_coordsystem.json",
        wav=f"{b}/audio/anonymized.wav",
        audio_events=f"{b}/audio/{stem}_task-VCV_run-01_events.tsv",
        scans=f"{b}/{stem}_scans.tsv",
    )


def _sha256(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(16 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url: str, dest: Path, size: int | None, sha256: str | None, tries: int = 10) -> dict:
    """Resumable download with backoff on 429/5xx; verifies size and OSF sha256."""
    import time

    import requests

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (size is None or dest.stat().st_size == size):
        if sha256 is None or _sha256(dest) == sha256:
            return dict(path=str(dest), status="cached", seconds=0.0)
    part = dest.with_name(dest.name + ".part")
    t0 = time.time()
    last = None
    if size == 0:
        part.write_bytes(b"")
    for attempt in range(tries):
        have = part.stat().st_size if part.exists() else 0
        if size is not None and have == size:
            break
        headers = {"User-Agent": "research-ingest/0.1"}
        if have:
            headers["Range"] = f"bytes={have}-"
        try:
            with requests.get(url, headers=headers, stream=True, timeout=(30, 300), allow_redirects=True) as r:
                if r.status_code in (429, 500, 502, 503, 504):
                    wait = float(r.headers.get("Retry-After", 0) or 0) or min(120, 5 * 2 ** attempt)
                    last = f"HTTP {r.status_code}"
                    time.sleep(wait)
                    continue
                if have and r.status_code == 200:
                    have = 0
                r.raise_for_status()
                with open(part, "ab" if have else "wb") as f:
                    for chunk in r.iter_content(chunk_size=8 << 20):
                        if chunk:
                            f.write(chunk)
        except requests.RequestException as e:  # noqa: PERF203
            last = repr(e)
            time.sleep(min(120, 5 * 2 ** attempt))
            continue
        if size is None or part.stat().st_size == size:
            break
    if size is not None and (not part.exists() or part.stat().st_size != size):
        raise RuntimeError(f"download failed {url} -> {dest}: {last}")
    digest = _sha256(part)
    if sha256 is not None and digest != sha256:
        part.unlink()
        raise RuntimeError(f"sha256 mismatch for {dest}: {digest} != {sha256}")
    part.rename(dest)
    return dict(path=str(dest), status="downloaded", seconds=round(time.time() - t0, 1), sha256=digest)


def _listing() -> dict:
    rows = json.loads((RAW / "osf_listing.json").read_text())
    return {r["path"]: r for r in rows}


def read_edf_header(path: Path) -> dict:
    with open(path, "rb") as f:
        h = f.read(256)
        ns = int(h[252:256])
        sh = f.read(256 * ns).decode("latin1")

    def col(off, n):
        return [sh[off + i * n: off + (i + 1) * n].strip() for i in range(ns)]

    off, cols = 0, {}
    for k, n in [("label", 16), ("transducer", 80), ("physdim", 8), ("physmin", 8), ("physmax", 8),
                 ("digmin", 8), ("digmax", 8), ("prefilter", 80), ("nsamp", 8), ("reserved", 32)]:
        cols[k] = col(off, n)
        off += n * ns
    hd = h.decode("latin1")
    return dict(
        version=hd[0:8].strip(), patient=hd[8:88].strip(), recording=hd[88:168].strip(),
        startdate=hd[168:176], starttime=hd[176:184], hdr_bytes=int(hd[184:192]), reserved=hd[192:236].strip(),
        nrec=int(hd[236:244]), recdur=float(hd[244:252]), ns=ns,
        labels=cols["label"], physdim=cols["physdim"], prefilter=cols["prefilter"],
        physmin=[float(x) for x in cols["physmin"]], physmax=[float(x) for x in cols["physmax"]],
        digmin=[int(x) for x in cols["digmin"]], digmax=[int(x) for x in cols["digmax"]],
        nsamp=[int(x) for x in cols["nsamp"]],
    )


def read_wav_info(path: Path) -> dict:
    import struct

    with open(path, "rb") as f:
        b = f.read(1 << 16)
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE", "not a RIFF/WAVE file"
    p, fmt = 12, None
    while p < len(b) - 8:
        cid, sz = b[p:p + 4], struct.unpack("<I", b[p + 4:p + 8])[0]
        if cid == b"fmt ":
            tag, ch, sr, br, al, bits = struct.unpack("<HHIIHH", b[p + 8:p + 24])
            fmt = dict(tag=tag, channels=ch, sr=sr, bits=bits)
        elif cid == b"data":
            return dict(**fmt, data_offset=p + 8, data_bytes=sz, n=sz // (fmt["channels"] * fmt["bits"] // 8))
        p += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")


def anti_alias_filter():
    from scipy.signal import firwin, kaiserord

    numtaps, beta = kaiserord(60.0, 50.0 / (0.5 * SFREQ_IN))  # 60 dB, 200->250 Hz transition
    numtaps |= 1
    h = firwin(numtaps, 225.0, window=("kaiser", beta), fs=SFREQ_IN)
    return h, dict(numtaps=int(numtaps), kaiser_beta=float(beta), cutoff_hz_6db=225.0, passband_edge_hz=200.0,
                   stopband_edge_hz=250.0, stopband_atten_db=60.0, design="scipy.signal.kaiserord+firwin",
                   applied_with="scipy.signal.resample_poly(x, up=1, down=2, window=h) (linear phase, "
                                "delay-compensated => zero-phase)")


# ----------------------------------------------------------------------------------------------
# Step 1: OSF listing / small files / survey
# ----------------------------------------------------------------------------------------------
@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def fetch_listing() -> dict:
    import time

    import requests

    def get(url):
        for i in range(8):
            r = requests.get(url, timeout=60, headers={"User-Agent": "research-ingest/0.1"})
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(min(120, 3 * 2 ** i))
                continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError(url)

    node = get(f"https://api.osf.io/v2/nodes/{OSF_NODE}/")["data"]["attributes"]
    rows = []

    def walk(url, prefix):
        while url:
            d = get(url)
            for it in d["data"]:
                a = it["attributes"]
                if a["kind"] == "folder":
                    href = it["relationships"]["files"]["links"]["related"]["href"]
                    walk(href + ("&" if "?" in href else "?") + "page[size]=100", prefix + a["name"] + "/")
                else:
                    hashes = (a.get("extra") or {}).get("hashes") or {}
                    rows.append(dict(path=prefix + a["name"], size=a.get("size"), osf_id=it["id"],
                                     download=it["links"].get("download"), sha256=hashes.get("sha256"),
                                     md5=hashes.get("md5"), modified=a.get("date_modified")))
            url = d["links"].get("next")

    walk(f"https://api.osf.io/v2/nodes/{OSF_NODE}/files/osfstorage/?page[size]=100", "")
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "osf_listing.json").write_text(json.dumps(rows, indent=1))
    (RAW / "osf_node.json").write_text(json.dumps(node, indent=1, default=str))
    vol.commit()
    return dict(n_files=len(rows), total_gb=sum(r["size"] or 0 for r in rows) / 1e9,
                node_title=node.get("title"), node_modified=node.get("date_modified"),
                node_license=node.get("node_license"))


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def fetch_small(max_mb: float = 5.0) -> dict:
    from concurrent.futures import ThreadPoolExecutor

    vol.reload()
    rows = list(_listing().values())
    # everything except the per-session EDF and audio recordings (fetched per session)
    todo = [r for r in rows if not r["path"].endswith(".edf") and not r["path"].endswith("anonymized.wav")
            and (r["size"] or 0) <= max_mb * 1e6]

    def one(r):
        try:
            return _download(r["download"], MIRROR / r["path"], r["size"], r.get("sha256"))["status"]
        except Exception as e:  # noqa: BLE001
            return f"ERR {e!r}"

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, todo))
    vol.commit()
    errs = [(r["path"], s) for r, s in zip(todo, res) if s.startswith("ERR")]
    return dict(n=len(todo), downloaded=res.count("downloaded"), cached=res.count("cached"), errors=errs[:20])


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def survey() -> dict:
    import numpy as np
    import pandas as pd

    vol.reload()
    lst = _listing()
    sessions = sorted({tuple(p.split("/")[1:3]) for p in lst if p.startswith("Data/sub-") and p.endswith("_eeg.edf")})
    word_table = load_word_table(MIRROR / "Materials" / "Materials characteristics.xlsx")
    out, timing, chans, elecs = {}, [], {}, {}
    for sub, ses in sessions:
        p = _session_paths(sub, ses)
        ev = pd.read_csv(MIRROR / p["events"], sep="\t", encoding="utf-8-sig", keep_default_na=False,
                         dtype={"trial_type": str})
        recs, other = parse_events(ev)
        df = build_trials(recs, sub, ses, word_table)
        if (MIRROR / p["audio_events"]).exists():
            aev = pd.read_csv(MIRROR / p["audio_events"], sep="\t", encoding="utf-8-sig", keep_default_na=False)
            same = len(aev) == len(ev) and bool((aev["description"].values == ev["trial_type"].values).all())
            dmax = float(np.abs(aev["onset"].values - ev["onset"].values).max() * 1000) if same else None
        else:
            same, dmax = None, None
        js = json.loads((MIRROR / p["eegjson"]).read_text())
        ch = pd.read_csv(MIRROR / p["channels"], sep="\t", encoding="utf-8-sig", keep_default_na=False)
        chans[f"{sub}_{ses}"] = list(ch["name"])
        if (MIRROR / p["electrodes"]).exists():
            el = pd.read_csv(MIRROR / p["electrodes"], sep="\t", encoding="utf-8-sig", keep_default_na=False)
            elecs[f"{sub}_{ses}"] = el.to_dict(orient="list")
        gaps = (df["fix_on_s"].to_numpy()[1:] - df["iti_off_s"].to_numpy()[:-1])
        out[f"{sub}_{ses}"] = dict(
            n_events=len(ev), n_trials=len(df), other_events=other[:10], n_other=len(other),
            anomalies=df.loc[df["event_anomalies"] != "", ["order_in_session", "event_anomalies"]].values.tolist()[:10],
            blocks=df.groupby(["block", "block_native"]).size().reset_index().values.tolist(),
            by_kind=df.groupby("block_kind").size().to_dict(),
            by_cond=df.groupby("condition").size().to_dict(),
            recording_s=js.get("RecordingDuration"), last_event_s=float(ev["onset"].max()),
            audio_events_identical=same, audio_vs_eeg_onset_maxdiff_ms=dmax,
            max_gap_within_block_s=float(np.nanmax(np.where(df["block"].to_numpy()[1:] == df["block"].to_numpy()[:-1], gaps, np.nan))),
            scans=(MIRROR / p["scans"]).read_text(encoding="utf-8-sig").strip().splitlines()[-1]
            if (MIRROR / p["scans"]).exists() else None,
            channels_tsv=ch[["name", "type", "units", "low_cutoff", "high_cutoff", "status"]].astype(str).agg("|".join, axis=1).tolist()
            if f"{sub}_{ses}" == "sub-01_ses-01" else None,
            channel_status_bad=ch.loc[ch["status"].astype(str) != "good", "name"].tolist(),
            eeg_json=js,
        )
        timing.append(df[["subject", "session", "stim_set", "is_practice", "fix_on_rel", "cue_off_rel", "go_on_rel",
                          "go_off_rel", "iti_off_rel", "condition", "label", "cue_modality", "contrast"]])
    t = pd.concat(timing)
    tim = {}
    for sset, g in t.groupby("stim_set"):
        tim[sset] = {c: [float(g[c].min()), float(g[c].quantile(0.001)), float(g[c].median()),
                         float(g[c].quantile(0.999)), float(g[c].max())]
                     for c in ["fix_on_rel", "cue_off_rel", "go_on_rel", "go_off_rel", "iti_off_rel"]}
    ref_ch = next(iter(chans.values()))
    same_ch = {k: v == ref_ch for k, v in chans.items()}
    ref_el = next(iter(elecs.values()))
    el_diff = {}
    for k, v in elecs.items():
        try:
            a = np.array([[float(x) if x != "n/a" else np.nan for x in v[c]] for c in ("x", "y", "z")])
            b = np.array([[float(x) if x != "n/a" else np.nan for x in ref_el[c]] for c in ("x", "y", "z")])
            el_diff[k] = float(np.nanmax(np.abs(a - b)))
        except Exception as e:  # noqa: BLE001
            el_diff[k] = repr(e)
    pt = t[(t["contrast"] != "") & (t["condition"] == "imagined")]
    res = dict(sessions=out, timing_rel_cue=tim, channels_identical=same_ch, electrodes_maxdiff_m=el_diff,
               channel_names=ref_ch, n_imagined_ptbd=int(len(pt)),
               labels_by_set={s: sorted(g["label"].unique().tolist()) for s, g in t.groupby("stim_set")})
    QC_DIR.mkdir(parents=True, exist_ok=True)
    (QC_DIR / "survey.json").write_text(json.dumps(res, indent=1, default=_json_default))
    vol.commit()
    return _plain(res)


# ----------------------------------------------------------------------------------------------
# Step 2: per-session conversion
# ----------------------------------------------------------------------------------------------
@app.function(image=image, volumes={VOL: vol}, max_containers=6, **CPU_M)
def convert_session(sub: str, ses: str) -> dict:
    import time

    import numpy as np
    import pandas as pd
    from scipy import signal as ss

    T0 = time.time()
    vol.reload()
    lst = _listing()
    p = _session_paths(sub, ses)
    key = f"{sub}_{ses}"
    if all((d / f"{key}{e}").exists() for d, e in ((PARTS, ".npy"), (PARTS, ".parquet"), (QC_DIR, ".json"))):
        q = json.loads((QC_DIR / f"{key}.json").read_text())
        return dict(session=key, skipped="part already converted", n_trials=q.get("n_trials"))
    prov = {}
    for k in ("edf", "wav"):
        r = lst.get(p[k])
        if r is None:
            prov[k] = None
            continue
        info = _download(r["download"], MIRROR / p[k], r["size"], r.get("sha256"))
        prov[k] = dict(path=p[k], size=r["size"], sha256_osf=r.get("sha256"), sha256_verified=True,
                       download=info["status"], seconds=info["seconds"])
    vol.commit()
    t_dl = time.time() - T0

    # ---------------- events -> trials
    word_table = load_word_table(MIRROR / "Materials" / "Materials characteristics.xlsx")
    ev = pd.read_csv(MIRROR / p["events"], sep="\t", encoding="utf-8-sig", keep_default_na=False,
                     dtype={"trial_type": str})
    recs, other_events = parse_events(ev)
    df = build_trials(recs, sub, ses, word_table)
    n = len(df)

    # ---------------- EDF
    edf_path = MIRROR / p["edf"]
    H = read_edf_header(edf_path)
    ns = H["ns"]
    sig_idx = [i for i in range(ns) if H["labels"][i] != "EDF Annotations"]
    rec_len = sum(H["nsamp"])
    fsize = edf_path.stat().st_size
    assert fsize == H["hdr_bytes"] + H["nrec"] * rec_len * 2, f"EDF size mismatch {fsize}"
    raw = np.fromfile(edf_path, dtype="<i2", offset=H["hdr_bytes"]).reshape(H["nrec"], rec_len)
    offs = np.concatenate([[0], np.cumsum(H["nsamp"])])
    js = json.loads((MIRROR / p["eegjson"]).read_text())
    n_valid_1000 = int(round(float(js.get("RecordingDuration", H["nrec"] * H["recdur"])) * SFREQ_IN))
    native_names = [H["labels"][i] for i in sig_idx]
    # EOG1/EOG2 occupy the TP9/TP10 amplifier slots; sub-13 ses-01 keeps the slot names -> harmonize
    ch_names = [EOG_SLOT_RENAME.get(c, c) for c in native_names]
    renamed = {a: b for a, b in zip(native_names, ch_names) if a != b}
    assert all(H["nsamp"][i] == 1000 for i in sig_idx) and H["recdur"] == 1.0
    eog_names = [c for c in ch_names if c.upper().startswith("EOG")]
    eeg_names = [c for c in ch_names if c not in eog_names]
    n_ch = len(ch_names) + 1  # + audio envelope

    h_aa, aa_info = anti_alias_filter()
    # alignment self-test: an impulse at input sample 2000 must land on output sample 1000
    imp = np.zeros(4001)
    imp[2000] = 1.0
    y_imp = ss.resample_poly(imp, 1, 2, window=h_aa)
    assert int(np.argmax(y_imp)) == 1000, "resample_poly alignment"

    i0 = int(round(TMIN * SFREQ))
    c500 = np.floor(df["cue_sample_1000"].to_numpy() / 2.0 + 0.5).astype(np.int64)  # cue on 500 Hz grid
    df["t0_rounding_ms"] = c500 * 2 - df["cue_sample_1000"].to_numpy()
    n500 = int(np.ceil(H["nrec"] * 1000 / 2))
    n500_valid = n_valid_1000 // 2
    idx = c500[:, None] + i0 + np.arange(N_TIMES)[None, :]
    out_of_range = (idx[:, 0] < 0) | (idx[:, -1] >= n500_valid)
    idx_c = np.clip(idx, 0, n500_valid - 1)

    X = np.zeros((n, n_ch, N_TIMES), dtype=np.float32)
    rec_sd = np.zeros((len(sig_idx), H["nrec"]), dtype=np.float32)
    chq = []
    psd = []
    keep = {}
    sos_1_40 = ss.butter(4, [1.0, 40.0], btype="bandpass", fs=SFREQ, output="sos")
    sos_eog = ss.butter(2, [0.5, 15.0], btype="bandpass", fs=SFREQ, output="sos")
    sum_good = np.zeros(n500, dtype=np.float64)
    sum_eogband = None
    n_sum = 0
    for j, i in enumerate(sig_idx):
        dig = raw[:, offs[i]:offs[i + 1]].reshape(-1)
        gain = (H["physmax"][i] - H["physmin"][i]) / (H["digmax"][i] - H["digmin"][i])
        off = H["physmin"][i] - H["digmin"][i] * gain
        x = dig.astype(np.float64) * gain + off  # uV
        rec_sd[j] = x.reshape(H["nrec"], 1000).std(axis=1)
        valid = slice(0, n_valid_1000)
        rail = float(np.mean((dig[valid] <= H["digmin"][i]) | (dig[valid] >= H["digmax"][i])))
        y = ss.resample_poly(x, 1, 2, window=h_aa)
        X[:, j, :] = y[idx_c].astype(np.float32)
        yv = y[:n500_valid]
        f, P = ss.welch(yv, fs=SFREQ, nperseg=1000, noverlap=500, detrend="constant", average="median")
        psd.append(P.astype(np.float32))
        y140 = ss.sosfiltfilt(sos_1_40, yv)
        mad_sd = float(1.4826 * np.median(np.abs(y140 - np.median(y140))))
        flat_frac = float(np.mean(rec_sd[j][: n_valid_1000 // 1000] < 0.5))
        lf = (f >= 40) & (f <= 60) & (np.abs(f - 50) > 2)
        chq.append(dict(name=ch_names[j], gain_uV_per_bit=gain, dc_median_uV=float(np.median(yv)),
                        rail_frac=rail, flat_sec_frac=flat_frac, sd_1_40_uV=mad_sd,
                        line50_db=float(10 * np.log10(P[np.argmin(np.abs(f - 50))] / np.median(P[lf]))),
                        hf_floor_160_195_uV2Hz=float(np.median(P[(f >= 160) & (f <= 195)]))))
        ye = ss.sosfiltfilt(sos_eog, yv)[::5]  # 100 Hz, 0.5-15 Hz
        if ch_names[j] in ("Fp1", "Fp2", "F7", "F8") + tuple(eog_names):
            keep[ch_names[j]] = ye
        if ch_names[j] in eeg_names and rail < 1e-3 and flat_frac < 0.2:
            sum_good[: len(y140)] += y140
            n_sum += 1
            sum_eogband = ye.copy() if sum_eogband is None else sum_eogband + ye
        del dig, x, y, yv, y140, ye
    del raw
    psd = np.array(psd)
    # channel QC: bad = railed, flat or robust-z(log SD) > 3 or SD > 100 uV
    sd = np.array([c["sd_1_40_uV"] for c in chq])
    eeg_mask = np.array([c in eeg_names for c in ch_names])
    lsd = np.log(np.maximum(sd, 1e-3))
    med, mad = np.median(lsd[eeg_mask]), 1.4826 * np.median(np.abs(lsd[eeg_mask] - np.median(lsd[eeg_mask])))
    for c, z in zip(chq, (lsd - med) / max(mad, 1e-6)):
        c["robust_z_logsd"] = float(z)
        c["bad"] = bool(c["rail_frac"] > 1e-3 or c["flat_sec_frac"] > 0.2 or z > 3 or c["sd_1_40_uV"] > 100
                        or c["sd_1_40_uV"] < 0.5)
    bad_ch = [c["name"] for c in chq if c["bad"] and c["name"] in eeg_names]
    good_eeg = [c for c in eeg_names if c not in bad_ch]
    # reference diagnostics: SD of the across-channel mean relative to the median channel SD
    mean_sig = sum_good[:n500_valid] / max(n_sum, 1)
    ref_ratio = float(1.4826 * np.median(np.abs(mean_sig - np.median(mean_sig))) / np.median(sd[eeg_mask]))
    lowest_sd = [ch_names[k] for k in np.argsort(sd) if eeg_mask[k] and ch_names[k] not in bad_ch][:6]
    # EOG identity (0.5-15 Hz, 100 Hz, whole recording): as recorded and after average reference
    def _eog_identity(kk):
        out = {}
        hz = kk["F7"] - kk["F8"] if "F7" in kk and "F8" in kk else None
        vz = (kk["Fp1"] + kk["Fp2"]) / 2 if "Fp1" in kk and "Fp2" in kk else None
        for e in eog_names:
            if vz is not None:
                out[f"{e}~(Fp1+Fp2)/2"] = float(np.corrcoef(kk[e], vz)[0, 1])
            if hz is not None:
                out[f"{e}~(F7-F8)"] = float(np.corrcoef(kk[e], hz)[0, 1])
        if len(eog_names) == 2:
            out["EOG1~EOG2"] = float(np.corrcoef(kk[eog_names[0]], kk[eog_names[1]])[0, 1])
        if "Fp1" in kk and "Fp2" in kk:
            out["Fp1~Fp2"] = float(np.corrcoef(kk["Fp1"], kk["Fp2"])[0, 1])
        out.update({f"sd_uV_{c}": float(np.std(v)) for c, v in kk.items()})
        return out

    nv = n_valid_1000 // 10
    eog_corr_asrec = _eog_identity({c: v[:nv] for c, v in keep.items()}) if keep else {}
    car_e = sum_eogband[:nv] / max(n_sum, 1) if sum_eogband is not None else 0.0
    eog_corr = _eog_identity({c: v[:nv] - car_e for c, v in keep.items()}) if keep else {}
    del keep, sum_good, mean_sig, sum_eogband

    # signal-loss: 1-s records where >= 50 % of EEG channels have SD < 0.5 uV
    eeg_rows = [k for k, c in enumerate(ch_names) if c in eeg_names]
    lost = (rec_sd[eeg_rows] < 0.5).mean(axis=0) >= 0.5
    lost[n_valid_1000 // 1000:] = False
    lost_sec = np.flatnonzero(lost)
    ep_start_s = (idx[:, 0] / SFREQ)
    ep_stop_s = (idx[:, -1] / SFREQ)
    lost_trial = np.array([bool(np.any((lost_sec + 1 > a) & (lost_sec < b))) for a, b in zip(ep_start_s, ep_stop_s)])

    # ---------------- audio: 1-kHz envelope, re-aligned to the EEG clock with the captured audio cues
    audio_qc = {}
    wav_path = MIRROR / p["wav"] if prov.get("wav") else None
    have_audio = wav_path is not None and wav_path.exists()
    dig_sil_frac = None
    for c in ("audio_cue_onset_raw_s", "audio_shift_s", "audio_cue_onset_s"):
        df[c] = np.nan
    if have_audio:
        env1k, ainfo = session_envelope(wav_path, 1000)
        est = estimate_audio_lag(env1k, df, stimulus_files(), word_audio_map())
        aligned = est["fn"] is not None
        lag_fn = est["fn"] if aligned else (lambda t: 0.0 * np.asarray(t, dtype=float))
        df["audio_cue_onset_raw_s"] = est["raw_onset"]
        df["audio_shift_s"] = lag_fn(df["cue_on_s"].to_numpy(dtype=float))
        df["audio_cue_onset_s"] = df["audio_cue_onset_raw_s"] - df["audio_shift_s"]
        dsil = env1k < 10 ** (-130 / 20)  # digital silence (anonymization gating), fraction of the recording
        dig_sil_frac = float(dsil.mean())
        del dsil
        A = aligned_envelope(env1k, (idx / SFREQ).ravel(), lag_fn).reshape(idx.shape)
        ok_a = np.isfinite(A).all(axis=1)
        X[:, -1, :] = np.nan_to_num(A, nan=0.0).astype(np.float32)
        df["audio_available"] = ok_a
        audio_qc = dict(sr=ainfo["sr"], n=ainfo["n"], duration_s=ainfo["duration_s"],
                        eeg_duration_s=n_valid_1000 / SFREQ_IN, band_hz=[200, 4000], window_ms=10, envelope_fs=1000,
                        aligned_to_eeg_clock=aligned, alignment=est["summary"], digital_silence_frac=dig_sil_frac,
                        lag_fn_knots=dict(t_s=[round(float(v), 3) for v in est.get("tb", [])],
                                          lag_s=[round(float(v), 4) for v in est.get("lb", [])]))
        del env1k, A
    else:
        df["audio_available"] = False

    # ---------------- per-trial timing / audio / EMG / EOG metrics
    tt = TMIN + np.arange(N_TIMES) / SFREQ

    def win_idx(a, b):
        return int(np.clip(round((a - TMIN) * SFREQ), 0, N_TIMES)), int(np.clip(round((b - TMIN) * SFREQ), 0, N_TIMES))

    go_on = df["go_on_rel"].to_numpy()
    go_off = df["go_off_rel"].to_numpy()
    cue_off = df["cue_off_rel"].to_numpy()
    df["epoch_covers_production"] = np.isfinite(go_off) & (go_off + 0.5 <= tt[-1])
    ai = n_ch - 1
    if have_audio:
        edb = 20 * np.log10(np.maximum(X[:, ai, :].astype(np.float64), 1e-7))
        a0, a1 = win_idx(-1.0, 0.0)
        noise_db = float(np.median(np.percentile(edb[df["audio_available"].to_numpy(), a0:a1], 20, axis=1)))
        stats = {"pre": [], "cue": [], "isi": [], "prod": [], "post": []}
        for k in range(n):
            wins = {"pre": (-1.0, 0.0), "cue": (0.0, cue_off[k]), "isi": (cue_off[k], go_on[k]),
                    "prod": (go_on[k], go_off[k]), "post": (go_off[k], go_off[k] + 0.5)}
            for nm, (u, v) in wins.items():
                if not (np.isfinite(u) and np.isfinite(v)) or v <= u:
                    stats[nm].append(np.nan)
                    continue
                s0, s1 = win_idx(u, v)
                e = X[k, ai, s0:s1].astype(np.float64)
                stats[nm].append(float(10 * np.log10(max(np.mean(e * e), 1e-14))))
        for nm, v in stats.items():
            df[f"audio_db_{nm}"] = v
        ov = (df["condition"] == "overt").to_numpy() & df["audio_available"].to_numpy() & np.isfinite(go_on)
        p95 = [np.percentile(edb[k, slice(*win_idx(go_on[k], go_off[k]))], 95) for k in np.flatnonzero(ov)]
        speech_db = float(np.median(p95)) if p95 else noise_db + 20
        thr = noise_db + max(10.0, 0.3 * (speech_db - noise_db))
        min_run = int(0.03 * SFREQ)

        def first_run(mask):
            if mask.size < min_run:
                return -1
            c = np.convolve(mask.astype(int), np.ones(min_run, int), "valid")
            w = np.flatnonzero(c == min_run)
            return int(w[0]) if w.size else -1

        vo, vdur, xs = [], [], []
        for k in range(n):
            if not df["audio_available"].iat[k] or not np.isfinite(go_on[k]):
                vo.append(np.nan); vdur.append(np.nan); xs.append(np.nan)  # noqa: E702
                continue
            s0, s1 = win_idx(go_on[k], go_off[k])
            m = edb[k, s0:s1] > thr
            r0 = first_run(m)
            vo.append(r0 / SFREQ if r0 >= 0 else np.nan)
            vdur.append(float(m.sum() / SFREQ))
            # extraneous sound outside cue and production: fixation (from -1 s) and ISI (cue end + 0.25 s -> go)
            parts = [edb[k, slice(*win_idx(-1.0, -0.05))]]
            if np.isfinite(cue_off[k]) and go_on[k] - cue_off[k] > 0.35:
                parts.append(edb[k, slice(*win_idx(cue_off[k] + 0.25, go_on[k]))])
            xs.append(float(np.max([first_run(pp > thr) >= 0 for pp in parts])))
        df["voice_onset_from_go_s"] = vo
        df["voice_dur_s"] = vdur
        df["vocalization_detected"] = np.isfinite(df["voice_onset_from_go_s"])
        df["sound_outside_cue_prod"] = np.array(xs) > 0.5
        audio_qc.update(noise_db=noise_db, speech_db_p95_overt=speech_db, voice_threshold_db=thr)
    else:
        for nm in ("pre", "cue", "isi", "prod", "post"):
            df[f"audio_db_{nm}"] = np.nan
        df["voice_onset_from_go_s"] = np.nan
        df["voice_dur_s"] = np.nan
        df["vocalization_detected"] = False
        df["sound_outside_cue_prod"] = False

    # EMG proxy: 70-195 Hz power (50-Hz harmonics excluded) on low lateral (temporal) sites
    temporal = [c for c in ["FT9", "FT10", "T7", "T8", "FT7", "FT8", "TP7", "TP8"] if c in ch_names]
    tix = [ch_names.index(c) for c in temporal]
    eix = [ch_names.index(c) for c in eog_names]

    def band_logpow(seg):
        f, P = ss.welch(seg, fs=SFREQ, nperseg=min(250, seg.shape[-1]), noverlap=None, axis=-1)
        m = (f >= 70) & (f <= 195) & (np.abs(f - 100) > 4) & (np.abs(f - 150) > 4)
        return np.log10(np.maximum(P[..., m].mean(axis=-1), 1e-12))

    hf = {"base": [], "cue": [], "prod": []}
    eogp = {"base": [], "prod": []}
    gi = [ch_names.index(c) for c in good_eeg]
    car = X[:, gi, :].mean(axis=1)  # (n, T) average of the good EEG channels (EOG excluded)
    Xe = ss.sosfiltfilt(sos_eog, X[:, eix, :].astype(np.float64) - car[:, None, :], axis=-1) if eix else None
    Xt = X[:, tix, :] - car[:, None, :]
    for k in range(n):
        for nm, (u, v) in {"base": (-1.0, 0.0), "cue": (0.0, cue_off[k]), "prod": (go_on[k], go_off[k])}.items():
            if not (np.isfinite(u) and np.isfinite(v)) or v - u < 0.2:
                hf[nm].append(np.nan)
                if nm != "cue":
                    eogp[nm].append(np.nan)
                continue
            s0, s1 = win_idx(u, v)
            hf[nm].append(float(np.mean(band_logpow(Xt[k, :, s0:s1].astype(np.float64)))))
            if nm != "cue":
                eogp[nm].append(float(np.ptp(Xe[k, :, s0:s1], axis=-1).max()) if Xe is not None else np.nan)
    df["hf_temporal_log10pow_base"] = hf["base"]
    df["hf_temporal_log10pow_cue"] = hf["cue"]
    df["hf_temporal_log10pow_prod"] = hf["prod"]
    df["eog_ptp_uV_base"] = eogp["base"]
    df["eog_ptp_uV_prod"] = eogp["prod"]
    del Xe, Xt
    # per-trial flat EEG channels (detrended epoch SD < 0.5 uV): partial channel loss during a session
    eegi = [ch_names.index(c) for c in eeg_names]
    sd_ep = ss.detrend(X[:, eegi, :].astype(np.float64), axis=-1).std(axis=-1)
    flat = sd_ep < 0.5
    df["n_ch_flat"] = flat.sum(axis=1)
    df["ch_flat"] = [",".join(eeg_names[i] for i in np.flatnonzero(r)) for r in flat]
    del sd_ep

    # ---------------- bad flags (documented problems + objective data loss only)
    reasons = [[] for _ in range(n)]
    for k in np.flatnonzero(lost_trial):
        reasons[k].append("eeg_signal_lost")
    for k in np.flatnonzero(out_of_range):
        reasons[k].append("epoch_exceeds_recording")
    sess_note = SESSION_NOTES.get(key, {})
    if sess_note.get("speakers_off_first_block"):
        first_exp = int(df.loc[~df["is_practice"], "block"].min())
        for k in np.flatnonzero((df["block"] == first_exp).to_numpy() & (df["cue_modality"] == "audio").to_numpy()):
            reasons[k].append("audio_cue_inaudible_speakers_off")
    note_check = {}
    if sess_note.get("overt_speech_last_covert_block"):
        lb_ = int(df.loc[df["block_condition"] == "imagined", "block"].max())
        mb = (df["block"] == lb_).to_numpy()
        for k in np.flatnonzero(mb):
            reasons[k].append("session_note_overt_speech_in_last_covert_block")
        note_check["last_covert_block"] = dict(block=lb_, n=int(mb.sum()),
                                               vocalization_rate=float(df.loc[mb, "vocalization_detected"].mean()),
                                               vocalization_rate_other_covert=float(df.loc[(df["block_condition"] == "imagined")
                                                                                           & ~mb, "vocalization_detected"].mean()))
    if sess_note.get("interruption_antepenultimate_block"):
        ab = int(df["block"].max()) - 2
        mb = (df["block"] == ab).to_numpy()
        snd = mb & (df["sound_outside_cue_prod"].to_numpy(dtype=bool)
                    | ((df["block_condition"] == "imagined").to_numpy() & df["vocalization_detected"].to_numpy(dtype=bool)))
        tgt = snd if snd.any() else mb
        for k in np.flatnonzero(tgt):
            reasons[k].append("session_note_interruption_someone_spoke" + ("" if snd.any() else "_block_not_localized"))
        note_check["antepenultimate_block"] = dict(block=ab, n=int(mb.sum()), n_with_extraneous_sound=int(snd.sum()),
                                                   flagged=int(tgt.sum()),
                                                   rate_extraneous_sound_other_blocks=float(
                                                       df.loc[~mb, "sound_outside_cue_prod"].mean()))
    df["bad"] = [len(r) > 0 for r in reasons]
    df["bad_reason"] = [";".join(r) for r in reasons]
    df["edf_uV_per_bit"] = float(np.median([c["gain_uV_per_bit"] for c in chq]))

    # ---------------- physiological verification summaries (small arrays)
    ver = {}
    sel_ok = (~df["bad"]).to_numpy() & (~df["is_practice"]).to_numpy()
    w0, w1 = win_idx(-0.5, 1.0)
    sos30 = ss.butter(4, 30.0, btype="lowpass", fs=SFREQ, output="sos")
    erp_ch = [c for c in ["Fz", "FCz", "Cz", "FC1", "FC2", "C1", "C2", "C3", "C4", "T7", "T8", "O1", "Oz", "O2",
                          "PO7", "PO8", "PO3", "PO4", "POz", "P7", "P8"] if c in ch_names]
    erps = {}
    for grp in ("audio", "text", "picture"):
        for sset in ("syllables", "words"):
            m = sel_ok & (df["cue_modality"] == grp).to_numpy() & (df["stim_set"] == sset).to_numpy()
            if m.sum() < 10:
                continue
            e = X[np.flatnonzero(m), :, w0:w1].astype(np.float64).mean(axis=0)[: len(ch_names)]
            e = e - e[gi].mean(axis=0, keepdims=True)  # average reference (good EEG channels)
            e = ss.sosfiltfilt(sos30, e, axis=-1)
            b0, b1 = win_idx(-0.2, 0.0)
            e = e - e[:, b0 - w0:b1 - w0].mean(axis=-1, keepdims=True)
            erps[f"{grp}_{sset}"] = dict(n=int(m.sum()), data={c: e[ch_names.index(c)].astype(np.float32).tolist()
                                                                 for c in erp_ch})
    ver["erp_times"] = (tt[w0:w1]).round(4).tolist()
    ver["erps"] = erps
    # HF (EMG) time course and audio envelope aligned to the go signal, syllable blocks
    sos_hf = ss.butter(4, [70.0, 195.0], btype="bandpass", fs=SFREQ, output="sos")
    notch = [ss.tf2sos(*ss.iirnotch(f0, 20.0, fs=SFREQ)) for f0 in (100.0, 150.0)]
    tc = {}
    gwin = np.arange(int(-0.5 * SFREQ), int(2.0 * SFREQ))
    groups = {"overt": (df["condition"] == "overt").to_numpy(),
              "imagined": (df["condition"] == "imagined").to_numpy(),
              "silence_overt_block": ((df["condition"] == "cued_silence") & (df["block_condition"] == "overt")).to_numpy(),
              "silence_imagined_block": ((df["condition"] == "cued_silence")
                                         & (df["block_condition"] == "imagined")).to_numpy()}
    for sset in ("syllables", "words"):
        for cond, gm in groups.items():
            m = sel_ok & gm & (df["stim_set"] == sset).to_numpy()
            ks = np.flatnonzero(m)
            if len(ks) < 5:
                continue
            seg = (X[ks[:, None], np.array(tix)[None, :], :] - car[ks][:, None, :]).astype(np.float64)
            seg = ss.sosfiltfilt(sos_hf, seg, axis=-1)
            for sn in notch:
                seg = ss.sosfiltfilt(sn, seg, axis=-1)
            pw = ss.sosfiltfilt(ss.butter(2, 10.0, fs=SFREQ, output="sos"), seg * seg, axis=-1).mean(axis=1)
            gidx = np.clip(((go_on[ks] - TMIN) * SFREQ).round().astype(int)[:, None] + gwin[None, :], 0, N_TIMES - 1)
            hf_go = np.take_along_axis(pw, gidx, axis=1)
            au_go = np.take_along_axis(X[ks, ai, :].astype(np.float64), gidx, axis=1)
            b = slice(0, int(0.5 * SFREQ))
            tc[f"{sset}_{cond}"] = dict(n=int(len(ks)),
                                        hf_log10=np.log10(np.maximum(np.median(hf_go, axis=0), 1e-12))[::5].astype(np.float32).tolist(),
                                        audio_rms=np.median(au_go, axis=0)[::5].astype(np.float32).tolist(),
                                        hf_base_log10=float(np.log10(np.median(hf_go[:, b]))))
            del seg, pw
    ver["go_times"] = (gwin[::5] / SFREQ).round(3).tolist()
    ver["go_timecourses"] = tc

    def med(cond, sset, col):
        m = sel_ok & groups[cond] & (df["stim_set"] == sset).to_numpy()
        v = df.loc[m, col].to_numpy(dtype=float)
        v = v[np.isfinite(v)]
        return float(np.median(v)) if v.size else None

    hfsum = {}
    for sset in ("syllables", "words"):
        d = {}
        for cond in groups:
            m = sel_ok & groups[cond] & (df["stim_set"] == sset).to_numpy()
            d[cond] = dict(n=int(m.sum()), prod=med(cond, sset, "hf_temporal_log10pow_prod"),
                           base=med(cond, sset, "hf_temporal_log10pow_base"),
                           voice_rate=float(df.loc[m, "vocalization_detected"].mean()) if m.any() else None,
                           voice_onset_median=med(cond, sset, "voice_onset_from_go_s"),
                           voice_dur_median=med(cond, sset, "voice_dur_s"))
        if d["overt"]["prod"] is not None and d["imagined"]["prod"] is not None:
            d["overt_over_imagined_prod_power_ratio"] = float(10 ** (d["overt"]["prod"] - d["imagined"]["prod"]))
            d["overt_prod_over_base_ratio"] = float(10 ** (d["overt"]["prod"] - d["overt"]["base"]))
            d["imagined_prod_over_base_ratio"] = float(10 ** (d["imagined"]["prod"] - d["imagined"]["base"]))
        hfsum[sset] = d
    ver["hf_summary"] = hfsum
    ac = df["audio_cue_onset_s"].to_numpy(dtype=float)
    am = (~df["is_practice"]).to_numpy() & (df["cue_modality"] == "audio").to_numpy()
    tm = (~df["is_practice"]).to_numpy() & (df["cue_modality"] == "text").to_numpy()
    fin = np.isfinite(ac[am])
    ver["audio_cue_detect"] = dict(
        audio_cued_detected_rate=float(np.mean(fin)) if am.any() else None,
        aligned_onset_median_ms=float(1000 * np.median(ac[am][fin])) if fin.any() else None,
        aligned_onset_mad_ms=float(1000 * 1.4826 * np.median(np.abs(ac[am][fin] - np.median(ac[am][fin]))))
        if fin.any() else None,
        speakers_off_block=None)
    if have_audio and aligned:
        # control: the same detector on text-cued trials (no sound expected)
        ver["audio_cue_detect"]["text_cued_audio_db_cue_minus_pre_median"] = float(
            np.nanmedian(df.loc[tm, "audio_db_cue"] - df.loc[tm, "audio_db_pre"]))
        ver["audio_cue_detect"]["audio_cued_audio_db_cue_minus_pre_median"] = float(
            np.nanmedian(df.loc[am, "audio_db_cue"] - df.loc[am, "audio_db_pre"]))
    if sess_note.get("speakers_off_first_block"):
        first_exp = int(df.loc[~df["is_practice"], "block"].min())
        m1 = (df["block"] == first_exp).to_numpy() & (df["cue_modality"] == "audio").to_numpy()
        m2 = am & ~m1
        ver["audio_cue_detect"]["speakers_off_block"] = dict(
            n=int(m1.sum()), detected_rate=float(np.mean(np.isfinite(ac[m1]))) if m1.any() else None,
            detected_rate_other_blocks=float(np.mean(np.isfinite(ac[m2]))) if m2.any() else None,
            cue_minus_pre_db=float(np.nanmedian(df.loc[m1, "audio_db_cue"] - df.loc[m1, "audio_db_pre"])),
            cue_minus_pre_db_other_blocks=float(np.nanmedian(df.loc[m2, "audio_db_cue"] - df.loc[m2, "audio_db_pre"])))

    # ---------------- MNE cross-check of the EDF reader and annotations (short segment)
    mne_check = {}
    try:
        import mne

        rawm = mne.io.read_raw_edf(edf_path, preload=False, verbose="ERROR")
        s_chk = int(df["cue_sample_1000"].iat[min(10, n - 1)])
        dm = rawm.get_data(picks=list(range(len(sig_idx))), start=s_chk, stop=s_chk + 2000) * 1e6
        raw2 = np.fromfile(edf_path, dtype="<i2", offset=H["hdr_bytes"] + (s_chk // 1000) * rec_len * 2,
                           count=3 * rec_len).reshape(3, rec_len)
        mine = []
        for i in sig_idx:
            g = (H["physmax"][i] - H["physmin"][i]) / (H["digmax"][i] - H["digmin"][i])
            o = H["physmin"][i] - H["digmin"][i] * g
            mine.append(raw2[:, offs[i]:offs[i + 1]].reshape(-1)[s_chk % 1000: s_chk % 1000 + 2000] * g + o)
        mne_check["max_abs_diff_uV"] = float(np.max(np.abs(np.array(mine) - dm)))
        an = rawm.annotations
        ev_on = ev["onset"].to_numpy(dtype=float)
        mne_check["n_annotations"] = int(len(an))
        mne_check["n_events_tsv"] = int(len(ev_on))
        an_on, an_de = np.asarray(an.onset, dtype=float), list(an.description)
        tv_de = list(ev["trial_type"])
        i_a = i_t = 0
        diffs, extra = [], []
        while i_a < len(an_on) and i_t < len(ev_on):
            if an_de[i_a] == tv_de[i_t] and abs(an_on[i_a] - ev_on[i_t]) < 0.5:
                diffs.append(abs(an_on[i_a] - ev_on[i_t]))
                i_a += 1
                i_t += 1
            else:
                extra.append([an_de[i_a], round(float(an_on[i_a]), 3)])
                i_a += 1
        mne_check.update(n_matched=len(diffs), n_tsv_unmatched=int(len(ev_on) - i_t),
                         annot_vs_tsv_max_diff_ms=float(np.max(diffs) * 1000) if diffs else None,
                         extra_annotations=(extra + [[d, round(float(o), 3)] for d, o in
                                                     zip(an_de[i_a:], an_on[i_a:])])[:10])
        del rawm
    except Exception as e:  # noqa: BLE001
        mne_check["error"] = repr(e)

    # ---------------- save part
    PARTS.mkdir(parents=True, exist_ok=True)
    QC_DIR.mkdir(parents=True, exist_ok=True)
    np.save(PARTS / f"{key}.npy", X)
    df.to_parquet(PARTS / f"{key}.parquet", index=False)
    np.savez_compressed(QC_DIR / f"{key}_psd.npz", f=f.astype(np.float32), psd=psd, ch_names=np.array(ch_names))
    if (MIRROR / p["electrodes"]).exists():
        el = pd.read_csv(MIRROR / p["electrodes"], sep="\t", encoding="utf-8-sig", keep_default_na=False)
        el = el.to_dict(orient="list")
    else:
        el = None
    qc = dict(
        session=key, n_trials=int(n), n_excluded_no_cue=int(len(recs) - n), other_events=other_events,
        edf=dict(nrec=H["nrec"], recording_s=n_valid_1000 / SFREQ_IN, startdate=H["startdate"],
                 starttime=H["starttime"], reserved=H["reserved"], prefilter=sorted(set(H["prefilter"][k] for k in sig_idx)),
                 physmin=sorted(set(H["physmin"][k] for k in sig_idx)), physmax=sorted(set(H["physmax"][k] for k in sig_idx)),
                 uV_per_bit=float(np.median([c["gain_uV_per_bit"] for c in chq])),
                 quantization_noise_uV_rms=float(np.median([c["gain_uV_per_bit"] for c in chq]) / np.sqrt(12))),
        ch_names=ch_names, native_ch_names_renamed=renamed, eog_names=eog_names, channels=chq, bad_channels=bad_ch,
        reference_diag=dict(mean_over_good_channels_sd_ratio=ref_ratio, lowest_sd_good_channels=lowest_sd,
                            n_channels_in_mean=n_sum),
        eog_corr=eog_corr, eog_corr_as_recorded=eog_corr_asrec, lost_seconds=lost_sec.tolist()[:2000],
        n_lost_seconds=int(lost.sum()),
        audio=audio_qc, mne_check=mne_check, anti_alias=aa_info, provenance=prov,
        electrodes=el,
        timing=dict(t0_rounding_ms=df["t0_rounding_ms"].value_counts().to_dict(),
                    epoch_covers_production=float(df["epoch_covers_production"].mean())),
        counts=df.groupby(["block_kind", "condition"]).size().reset_index().values.tolist(),
        bad=df["bad_reason"].value_counts().to_dict(), verification=ver, session_note_checks=note_check,
        seconds=dict(download=round(t_dl, 1), total=round(time.time() - T0, 1)),
    )
    (QC_DIR / f"{key}.json").write_text(json.dumps(qc, indent=1, default=_json_default))
    vol.commit()
    return _plain(dict(session=key, n_trials=int(n), bad=qc["bad"], bad_channels=bad_ch,
                       uV_per_bit=qc["edf"]["uV_per_bit"], ref_ratio=ref_ratio, lowest_sd=lowest_sd, eog_corr=eog_corr,
                       audio={k2: v for k2, v in audio_qc.items() if k2 != "alignment"}
                       | {"alignment": {k2: v for k2, v in (audio_qc.get("alignment") or {}).items()
                                        if k2 not in ("blocks", "method")}},
                       mne_check=mne_check, hf=hfsum, cue=ver["audio_cue_detect"], notes_check=note_check,
                       eog_corr_as_recorded=eog_corr_asrec,
                       n_lost_seconds=int(lost.sum()), seconds=qc["seconds"], prov=prov))


def _plain(o):
    """Round-trip through JSON so remote results are plain Python types."""
    return json.loads(json.dumps(o, default=_json_default))


def _json_default(o):
    import numpy as np

    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


EOG_SLOT_RENAME = {"TP9": "EOG1", "TP10": "EOG2"}

# Session notes from Materials/Info_Session.xlsx that translate into trial flags (others -> meta notes)
SESSION_NOTES = {
    "sub-12_ses-02": {"speakers_off_first_block": True},
    "sub-15_ses-02": {"overt_speech_last_covert_block": True},
    "sub-13_ses-02": {"interruption_antepenultimate_block": True},
}


# Post-hoc trial flags confirmed against the data during QC (see README "Known problems").
# key -> list of (pandas query on the session's trials, reason)
POST_FLAGS: dict[str, list[tuple[str, str]]] = {
    # partial session (word part only, 263 trials): all 64 channels carry the same ~190 uV (1-40 Hz) signal
    # (across-channel mean / channel SD = 0.9999, 50-Hz line ~70 dB) -> reference/ground fault; every channel
    # fails channel QC, so per-trial covariates and ERPs are undefined. Kept, flagged bad.
    "sub-15_ses-02": [("index == index", "session_common_mode_fault_all_channels_bad")],
}


def _nan2none(o):
    import math

    if isinstance(o, float) and not math.isfinite(o):
        return None
    if isinstance(o, dict):
        return {k: _nan2none(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_nan2none(v) for v in o]
    return o


def _qc_usable(q: dict) -> bool:
    """Session QC usable for grand averages: some good EEG channel and finite ERPs."""
    import numpy as np

    if len(q["bad_channels"]) >= len(q["ch_names"]) - len(q["eog_names"]):
        return False
    return all(np.isfinite(v).all() for d in q["verification"]["erps"].values() for v in d["data"].values())


# ----------------------------------------------------------------------------------------------
# Step 3: assemble std dataset + aggregate verification
# ----------------------------------------------------------------------------------------------
def _ch_std_check(ch_names, eeg_names, el: dict) -> dict:
    """Nearest standard_1005 label for every CapTrak electrode (similarity-aligned)."""
    import mne
    import numpy as np

    mont = mne.channels.make_standard_montage("standard_1005")
    info = mne.create_info(mont.ch_names, 1000.0, "eeg")
    info.set_montage(mont)
    std = {c["ch_name"]: np.array(c["loc"][:3]) for c in info["chs"]}
    names = [n for n in eeg_names]
    cap = {}
    for nm, x, y, z in zip(el["name"], el["x"], el["y"], el["z"]):
        if str(x) != "n/a":
            cap[nm] = np.array([float(x), float(y), float(z)])
    common = [n for n in names if n in cap and n in std]
    A = np.array([cap[n] for n in common])
    B = np.array([std[n] for n in common])
    # similarity transform cap -> std (scale, rotation, translation; Umeyama)
    mu_a, mu_b = A.mean(0), B.mean(0)
    A0, B0 = A - mu_a, B - mu_b
    U, S, Vt = np.linalg.svd(B0.T @ A0)
    D = np.eye(3)
    D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt
    s = np.trace(np.diag(S) @ D) / (A0 ** 2).sum()
    std_names = list(std)
    std_pos = np.array([std[n] for n in std_names])
    res, nearest = {}, {}
    for n in names:
        if n not in cap:
            nearest[n] = None
            continue
        p_al = s * (R @ (cap[n] - mu_a)) + mu_b
        d = np.linalg.norm(std_pos - p_al, axis=1)
        k = int(np.argmin(d))
        nearest[n] = dict(nearest=std_names[k], dist_mm=float(d[k] * 1000),
                          dist_to_own_label_mm=float(np.linalg.norm(std[n] - p_al) * 1000) if n in std else None)
    n_match = sum(1 for n in names if nearest.get(n) and nearest[n]["nearest"] == n)
    res.update(n_eeg=len(names), n_with_position=len(cap), n_nearest_equals_label=n_match,
               mismatches={n: v for n, v in nearest.items() if v and v["nearest"] != n},
               median_dist_to_own_label_mm=float(np.median([v["dist_to_own_label_mm"] for v in nearest.values()
                                                            if v and v["dist_to_own_label_mm"] is not None])),
               similarity_scale=float(s),
               raw_rms_dist_mm_before_alignment=float(np.sqrt(((A - B) ** 2).sum(1).mean()) * 1000))
    return res


def _peak(t, y, lo, hi, sign):
    import numpy as np

    m = (t >= lo) & (t <= hi)
    k = np.argmin(y[m]) if sign < 0 else np.argmax(y[m])
    return float(t[m][k]), float(y[m][k])


@app.function(image=image, volumes={VOL: vol}, **CPU_M)
def assemble(sessions: list[str], csv_text: str = "") -> dict:
    import datetime as dt
    import importlib

    import numpy as np
    import pandas as pd

    from sdx.schema import StdWriter, validate_std

    vol.reload()
    qcs = {k: json.loads((QC_DIR / f"{k}.json").read_text()) for k in sessions}
    trials = {k: pd.read_parquet(PARTS / f"{k}.parquet") for k in sessions}
    for t in trials.values():  # canonical condition name for silence trials (native kept in condition_native)
        t["condition"] = t["condition"].replace({"cued_silence": "rest"})
        t["trial_group"] = t["trial_uid"]  # one epoch per trial (all stages in one epoch)
    # post-hoc flags
    applied = {}
    for k, rules in POST_FLAGS.items():
        if k not in trials:
            continue
        t = trials[k]
        for query, reason in rules:
            sel = t.query(query).index
            t.loc[sel, "bad"] = True
            t.loc[sel, "bad_reason"] = [(";".join([r for r in (x, reason) if r])) for x in t.loc[sel, "bad_reason"]]
            applied[f"{k}: {reason}"] = int(len(sel))
    ch_names = qcs[sessions[0]]["ch_names"] + [AUDIO_CH]
    for k in sessions:
        assert qcs[k]["ch_names"] + [AUDIO_CH] == ch_names, f"channel order differs in {k}"
    eog_names = qcs[sessions[0]]["eog_names"]
    eeg_names = [c for c in ch_names[:-1] if c not in eog_names]

    writer = StdWriter(DATASET_ID)
    subjects = sorted({k.split("_")[0] for k in sessions})
    for sub in subjects:
        ks = sorted(k for k in sessions if k.startswith(sub + "_"))
        X = np.concatenate([np.load(PARTS / f"{k}.npy", mmap_mode="r") for k in ks], axis=0)
        t = pd.concat([trials[k] for k in ks], ignore_index=True)
        writer.add_subject(sub, X, t)
        del X
    df = pd.concat(writer._trials, ignore_index=True)

    # ----- channels, positions, ch_std verification
    with_el = [k for k in sessions if qcs[k]["electrodes"] is not None]
    el0 = qcs[with_el[0]]["electrodes"]
    el_same = all(qcs[k]["electrodes"] == el0 for k in with_el)
    chk = _ch_std_check(ch_names, eeg_names, el0)
    pos = {}
    for nm, x, y, z in zip(el0["name"], el0["x"], el0["y"], el0["z"]):
        pos[nm] = None if str(x) == "n/a" else [float(x), float(y), float(z)]
    ch_types = ["eog" if c in eog_names else ("audio" if c == AUDIO_CH else "eeg") for c in ch_names]
    ch_std = [c if t == "eeg" else None for c, t in zip(ch_names, ch_types)]

    # ----- windows (relative to cue onset)
    win = {"pre_cue": [TMIN, -1.0], "baseline": [-1.0, 0.0]}
    per_set = {}
    for sset, g in df[~df["is_practice"]].groupby("stim_set"):
        per_set[sset] = {c: [round(float(g[c].min()), 3), round(float(g[c].median()), 3), round(float(g[c].max()), 3)]
                         for c in ["fix_on_rel", "cue_off_rel", "go_on_rel", "go_off_rel", "iti_off_rel"]}
        win[f"cue_{sset}_nominal"] = [0.0, 0.75 if sset == "syllables" else 1.0]
        win[f"production_{sset}_earliest"] = [per_set[sset]["go_on_rel"][0], per_set[sset]["go_off_rel"][0]]
        win[f"production_{sset}_latest"] = [per_set[sset]["go_on_rel"][2], per_set[sset]["go_off_rel"][2]]
        win[f"production_{sset}_union"] = [per_set[sset]["go_on_rel"][0], per_set[sset]["go_off_rel"][2]]

    # ----- verification aggregation
    qv = {k: q for k, q in qcs.items() if _qc_usable(q)}
    ver = _aggregate_verification(qv, df)
    ver["sessions_excluded_from_grand_averages"] = sorted(set(qcs) - set(qv))
    ver["ch_std_vs_captrak"] = chk
    ver["post_flags_applied"] = applied
    if csv_text:
        ver["research_csv_crosscheck"] = _csv_crosscheck(csv_text, df)

    pk = {}
    for m in ("numpy", "scipy", "pandas", "pyarrow", "mne", "requests"):
        try:
            pk[m] = importlib.import_module(m).__version__
        except Exception:  # noqa: BLE001
            pk[m] = None
    lst = _listing()
    raw_files = []
    for k in sessions:
        for kind in ("edf", "wav"):
            pv = qcs[k]["provenance"].get(kind)
            if pv:
                raw_files.append(dict(kind=kind, path=f"raw/{DATASET_ID}/osf/{pv['path']}", size=pv["size"],
                                      sha256=pv["sha256_osf"], sha256_verified_after_download=pv["sha256_verified"]))
    node = json.loads((RAW / "osf_node.json").read_text()) if (RAW / "osf_node.json").exists() else {}
    two = sorted({k.split("_")[0] for k in sessions if k.endswith("ses-02")})
    meta = dict(
        title="UGR-MINDVOICE: multimodal EEG-audio dataset of overt and covert (imagined) Iberian Spanish "
              "syllable and word production",
        source=dict(url="https://osf.io/6sh5d/", doi="10.2139/ssrn.5576287 (dataset paper, SSRN preprint)",
                    version=f"OSF node 6sh5d, date_modified {node.get('date_modified')}; files identified by sha256",
                    license="none declared (OSF node_license is null); Materials readme asks users to respect the "
                            "authors' rights and cite the source. Treat as research use with citation.",
                    citation="Cortina IV, Khanday OM, Ouellet M, Perez-Cordoba JL, San Esteban PR, Miccoli L, "
                             "Galdon A, Olivares Granados G, Gonzalez-Lopez JA (2025). UGR-MINDVOICE: A Multimodal "
                             "EEG-Audio Dataset for Overt and Covert Iberian Spanish Speech Production. SSRN 5576287.",
                    analysis_code="https://github.com/owaismujtaba/mind-voice"),
        sfreq=SFREQ, tmin=TMIN, n_times=N_TIMES,
        time_zero="cue onset = BIDS event 'StartStimulus' (LSL marker pushed immediately before the stimulus "
                  "routine; screen flip/sound start follow within ~1 frame + audio latency, see verification); "
                  "rounded to the 500-Hz grid (column t0_rounding_ms in {0,+1})",
        windows=win,
        windows_per_trial={"fixation": ["fix_on_rel", "fix_off_rel"], "cue": [0.0, "cue_off_rel"],
                           "isi": ["isi_on_rel", "isi_off_rel"], "production": ["go_on_rel", "go_off_rel"],
                           "iti": ["iti_on_rel", "iti_off_rel"]},
        timing_rel_cue_by_set_min_median_max=per_set,
        ch_names=ch_names, ch_types=ch_types, ch_std=ch_std, ch_pos=[pos.get(c) for c in ch_names],
        ch_pos_frame="BIDS CapTrak: origin midway LPA-RPA, +x through RPA, +y towards nasion, +z up; metres "
                     "(equivalent to MNE 'head' frame). Taken from the sessions that have a CapTrak electrodes.tsv (identical coordinates in all of them, i.e. a template, not per-subject digitization); 8 sessions have no electrodes.tsv.",
        ch_pos_identical_across_sessions=el_same,
        ch_pos_sessions_with_electrodes_tsv=with_el,
        channel_units={"eeg": "uV", "eog": "uV",
                       AUDIO_CH: "linear RMS of the 200-4000 Hz band-passed microphone signal (anonymized wav, "
                                 "full scale = 1.0), 10-ms window centred on each sample"},
        units="uV",
        reference="unknown: online reference not documented (BIDS EEGReference 'n/a', ground 'n/a'); data stored "
                  "as recorded, NOT re-referenced. See verification.reference_diag. The authors' own pipeline "
                  "re-references with PREP (robust average).",
        filters_applied=dict(
            source="none documented: EDF header 'HP:0.0Hz LP:500.0Hz', channels.tsv low_cutoff 0 / high_cutoff 500; "
                   "amplifier hardware filters unknown; DC-coupled (large electrode offsets present). The authors "
                   "converted LSL/XDF recordings to BIDS-EDF with mne-bids, resampling EEG to 1000 Hz.",
            this_conversion=anti_alias_filter()[1] | {"decimation": "1000 -> 500 Hz"},
            not_applied="no high-pass, notch, re-referencing, ICA, interpolation or artifact rejection"),
        conditions=["imagined", "overt", "rest"],
        conditions_desc={"imagined": "'Silent' blocks: imagine saying the item once at the go signal [ *** ] "
                                     "without activating any muscle",
                         "overt": "'Real' blocks: say the item aloud once at the go signal",
                         "rest": "'silence' trials inside both block types (cue 'silencio' text/audio or silence "
                                 "picture): produce nothing; block type in column block_condition"},
        design=dict(
            label_order="pre-randomized presentation list per participant/session (Materials/NNN_SSS.xlsx; "
                        "separate random orders for the imagined and overt lists), presented sequentially in "
                        "20-trial mini-blocks; PsychoPy fixation/ISI jitter U(1.0,1.5) s",
            condition_blocking="strongly blocked: each session = syllable part (practice 5 imagined + 5 overt, then "
                               "10 x [20 imagined, 20 overt]) followed by word part (practice 10 + 10, then 13 x "
                               "[20 imagined, 20 overt], last pair 15+15). Imagined always precedes overt within a "
                               "pair; syllables always precede words (time-on-task confound).",
            cue_modality={"syllables": ["audio", "text"], "words": ["audio", "text", "picture"],
                          "note": "each experimental syllable appears once per cue modality per block type "
                                  "(95 syllables x 2 cues + 10 rest = 200 trials per block type); words: 60 real "
                                  "words x 3 cues + 30 pseudowords x 2 cues + 15 rest = 255 per block type"},
            trial_structure={"syllables": "fixation '+' U(1,1.5) s -> cue 0.75 s (text in brackets, or sound with "
                                          "empty brackets) -> ISI U(1,1.5) s (empty brackets) -> go '[ *** ]' 1.5 s -> "
                                          "blank ITI 0.5 s",
                             "words": "same, cue 1.0 s (text, sound or picture), go 2.0 s"},
            sessions_per_subject={s: sorted(df.loc[df.subject == s, "session"].unique().tolist()) for s in subjects},
            subjects_with_two_sessions=two,
            trials_per_session=df.groupby(["subject", "session"]).size().reset_index().values.tolist(),
            language="Iberian Spanish (Granada, Spain)",
            instruction_language="Spanish; see README for translations",
            run_definition="run = chronological mini-block within the session (blkNN, 50 per complete session); "
                           "trial_in_run is 1-based; the whole session is one continuous BIDS run (bids_run=run-01)",
            label_definition="label = item as presented (syllables upper-case as in the events, e.g. 'BA'; words "
                             "as written, e.g. 'pantalón'); '' for rest/silence trials; text cues displayed the "
                             "lower-case syllable",
            phonetic_columns="consonant/vowel/onset_ipa/place/place_detail/manner/voicing from Spanish orthography "
                             "(syllable onset for syllables, word onset for words; phon_scope says which). "
                             "Single R in isolated syllables coded as the intended tap /ɾ/ (RR = trill); z = /θ/, "
                             "ll = y = /ʝ/ (yeísmo); contrast PT/BD only for experimental CV syllables."),
        notes=_notes(qcs, df),
        provenance=dict(script="datasets/ugr_mindvoice/app.py (Modal app sd-ingest-ugr)",
                        created_at=dt.datetime.now(dt.timezone.utc).isoformat(), raw_files=raw_files,
                        raw_listing=f"raw/{DATASET_ID}/osf_listing.json", packages=pk,
                        osf_files_mirrored=len(lst)),
        qc_sessions={k: dict(uV_per_bit=q["edf"]["uV_per_bit"], quantization_noise_uV_rms=q["edf"]["quantization_noise_uV_rms"],
                             recording_s=q["edf"]["recording_s"], bad_channels=q["bad_channels"],
                             n_lost_seconds=q["n_lost_seconds"], eog_corr=q["eog_corr"],
                             reference_diag=q["reference_diag"], audio=q["audio"], mne_check=q["mne_check"],
                             bad_trials=q["bad"], n_trials=q["n_trials"]) for k, q in qcs.items()},
        verification=ver,
    )
    QC_DIR.mkdir(parents=True, exist_ok=True)
    try:
        summary = writer.finalize(_nan2none(_plain(meta)))
        ok, err = True, None
    except ValueError as e:
        summary, ok, err = None, False, str(e)
    if ok:
        _figures(qv, ver)
    def _sk(o):  # tuple dict keys (validate_std summary) -> "a|b" strings
        if isinstance(o, dict):
            return {("|".join(map(str, k)) if isinstance(k, tuple) else k): _sk(v) for k, v in o.items()}
        return [_sk(v) for v in o] if isinstance(o, list) else o

    summary = _sk(summary)
    out = dict(ok=ok, error=err, validate=summary, verification=ver,
               n_trials=int(len(df)), by_condition=df.groupby("condition").size().to_dict(),
               by_kind=df.groupby(["block_kind"]).size().to_dict())
    (QC_DIR / "verification.json").write_text(json.dumps(out, indent=1, default=_json_default))
    vol.commit()
    return _plain(out)


def _csv_crosscheck(csv_text: str, df) -> dict:
    """Every row of research/ugr_mindvoice_trials.csv must match exactly one std trial
    (subject, session, syllable == label, cue modality, |onset diff| <= 10 ms).
    The CSV's onset_sec/event_row_1based are the go marker (StartSpeech, 7th of the trial's 10 events;
    end_sec - onset_sec = 1.5 s go duration), so it is matched to go_onset_s (= onset_s + go_on_rel)."""
    import io

    import numpy as np
    import pandas as pd

    c = pd.read_csv(io.StringIO(csv_text))
    g = {k: v for k, v in df.groupby(["subject", "session"])}
    n_match, bad, diffs, cond, contrast_ok, row_ok = [], [], [], [], 0, []
    for r in c.itertuples(index=False):
        t = g.get((r.subject, r.session))
        if t is None:
            n_match.append(0)
            bad.append(dict(row=r._asdict(), why="session missing"))
            continue
        m = t[(t["label"] == r.syllable) & (t["cue_modality"] == str(r.cue).lower())
              & ((t["go_onset_s"] - float(r.onset_sec)).abs() <= 0.010)]
        n_match.append(len(m))
        if len(m) == 1:
            x = m.iloc[0]
            diffs.append(float(x["go_onset_s"] - r.onset_sec))
            row_ok.append(int(x["events_row_go"]) == int(r.event_row_1based))
            cond.append(str(x["condition"]))
            contrast_ok += int(x["contrast"] == r.contrast and x["place"] == r.place
                               and x["vowel"].upper() == str(r.vowel).upper())
        else:
            bad.append(dict(row={k: str(v) for k, v in r._asdict().items()}, n=len(m)))
    n_match = np.array(n_match)
    sel = df[(df["contrast"] != "") & (df["condition"] == "imagined")]
    return dict(n_csv=int(len(c)), n_exactly_one=int((n_match == 1).sum()), n_zero=int((n_match == 0).sum()),
                n_multi=int((n_match > 1).sum()), all_ok=bool((n_match == 1).all()),
                max_abs_onset_diff_ms=float(np.max(np.abs(diffs)) * 1000) if diffs else None,
                matched_conditions=pd.Series(cond).value_counts().to_dict(),
                phonetic_columns_agree=int(contrast_ok), events_row_go_agree=int(np.sum(row_ok)),
                matched_on="go_onset_s (CSV onset = StartSpeech marker)",
                n_std_imagined_ptbd=int(len(sel)), n_std_imagined_ptbd_in_csv_sessions=int(
                    sel.merge(c[["subject", "session"]].drop_duplicates()).shape[0]),
                failures=bad[:20])


def _notes(qcs: dict, df) -> list[str]:
    import numpy as np

    q = {k: v["edf"]["uV_per_bit"] for k, v in qcs.items()}
    coarse = sorted(k for k, v in q.items() if v > 2)
    notes = [
        "EDF quantization differs strongly between sessions: the source EDFs store int16 with one physical range for "
        "all channels, set by the largest electrode DC offset. uV/bit per session: "
        + ", ".join(f"{k} {v:.2f}" for k, v in sorted(q.items()))
        + f". Coarse sessions (> 2 uV/bit): {coarse}. Quantization adds white noise of step/sqrt(12) uV RMS "
          "(up to ~3.7 uV RMS, ~0.03 uV^2/Hz), which dominates > ~60 Hz in coarse sessions; column edf_uV_per_bit "
          "carries it per trial. Treat it as a session-level nuisance in cross-session tests (e.g. sub-09 ses-01 "
          "~13 uV/bit vs ses-02 ~0.6 uV/bit).",
        "Data are DC-coupled with large per-channel offsets (up to hundreds of mV on poorly connected electrodes); "
        "always baseline-correct or high-pass before use. Channels flagged bad per session are listed in "
        "meta.qc_sessions[*].bad_channels (not removed).",
        "Blocked design: imagined and overt alternate in 20-trial mini-blocks (imagined first), syllables always "
        "precede words, rest trials are embedded. Labels are randomized within mini-blocks only, so slow drifts "
        "align with condition and stimulus set but not with syllable identity.",
        "Each syllable is cued once by audio and once by text per block type; cue_modality is perfectly crossed "
        "with label. Audio cues are spoken recordings of the same syllable (Materials/*.wav) and play while empty "
        "brackets are shown; text cues show the lower-case syllable. The cue period (0-0.75 s) therefore contains "
        "label-specific sensory evoked activity: use windows after go_on_rel for imagery decoding.",
        "Imagery/production window starts at the go signal, 1.7-2.4 s after cue onset (syllables; jittered by the "
        "ISI) - use per-trial go_on_rel/go_off_rel, not a fixed post-cue window.",
        "Overt trials contain speech EMG and acoustic feedback; imagined trials can still contain subvocal muscle "
        "activity. Per-trial muscle (hf_temporal_log10pow_*), eye (eog_ptp_uV_*) and audio (audio_db_*, "
        "voice_onset_from_go_s, vocalization_detected) covariates are provided; no lip/face EMG was recorded.",
        "EOG1/EOG2 occupy the TP9/TP10 amplifier slots of the actiCAP-64 layout; the session notes use TP9/TP10 and "
        "EOG1 interchangeably. Their exact face placement is undocumented; see verification.eog_identity.",
        "Audio is the authors' anonymized recording (pitch +5 semitones, formant ratio 1.3) at 16 kHz on the same "
        "time axis as the EDF (audio events.tsv onsets equal the EEG events to < 0.5 ms). The AUDIO_ENV channel "
        "and audio_* columns are derived from it; raw wav files are mirrored on the volume.",
        "Session notes (Materials/Info_Session.xlsx): " + "; ".join(f"{k}: {v}" for k, v in INFO_SESSION.items()),
        "The original participant codes (Materials/NNN_SSS.xlsx presentation lists, 31 codes) cannot be mapped to "
        "the BIDS subjects with the information on OSF; the event files are the authoritative trial order.",
        "BIDS 'value' codes in events.tsv are arbitrary per-description integers from MNE-BIDS and are ignored.",
    ]
    return notes


INFO_SESSION = {
    "sub-01_ses-01": "many blinks around minute 55; Fp1 and EOG1 noisy in the last 10 min; problems naming the pictures acordeón, clarinete, banjo; tired at the end",
    "sub-02_ses-01": "TP9, F7, AF3, F3 signal lost during session",
    "sub-03_ses-01": "all channels noisy",
    "sub-04_ses-01": "many blinks; Oz and POz lost during the experiment",
    "sub-04_ses-02": "everything OK",
    "sub-05_ses-01": "T7, TP10, P5 noisy",
    "sub-05_ses-02": "FCz noisy",
    "sub-06_ses-01": "O2, F4, P1 lost during experiment; F2 noisy",
    "sub-06_ses-02": "everything OK",
    "sub-07_ses-01": "FT10 lost during experiment (left-handed participant)",
    "sub-08_ses-01": "everything OK",
    "sub-09_ses-01": "O1, O7(sic), EOG1 noisy",
    "sub-09_ses-02": "everything OK",
    "sub-10_ses-01": "everything OK",
    "sub-11_ses-01": "many blinks during trials; tired; very long pauses; all channels noisy",
    "sub-12_ses-01": "everything OK",
    "sub-12_ses-02": "speakers turned off during the first block (first 20 trials)",
    "sub-13_ses-01": "everything OK",
    "sub-13_ses-02": "during the antepenultimate block someone entered the room and said something",
    "sub-14_ses-01": "long pauses",
    "sub-15_ses-01": "signal OK but noisy from time to time",
    "sub-15_ses-02": "all channels noisy; EEG lost for 2-3 min at 1 h 03 min (experimental error); participant spoke overtly during the last covert block",
}


def _aggregate_verification(qcs: dict, df) -> dict:
    import numpy as np

    out = {}
    # (a) cue-evoked responses
    fc = ["Fz", "FCz", "Cz", "FC1", "FC2", "C1", "C2"]
    occ = ["O1", "Oz", "O2", "PO7", "PO8", "PO3", "PO4", "POz"]
    t = np.array(next(iter(qcs.values()))["verification"]["erp_times"])
    grand, per_sess = {}, {}
    for k, q in qcs.items():
        for g, d in q["verification"]["erps"].items():
            fcw = np.mean([d["data"][c] for c in fc if c in d["data"]], axis=0)
            ocw = np.mean([d["data"][c] for c in occ if c in d["data"]], axis=0)
            grand.setdefault(g, {"fc": [], "occ": [], "n": []})
            grand[g]["fc"].append(fcw)
            grand[g]["occ"].append(ocw)
            grand[g]["n"].append(d["n"])
            per_sess.setdefault(k, {})[g] = dict(
                fc_n1=_peak(t, fcw, 0.07, 0.20, -1), occ_p1=_peak(t, ocw, 0.06, 0.16, +1),
                occ_n1=_peak(t, ocw, 0.12, 0.25, -1),
                fc_mean_80_160=float(fcw[(t >= 0.08) & (t <= 0.16)].mean()))
    ga = {}
    for g, d in grand.items():
        fcw, ocw = np.mean(d["fc"], axis=0), np.mean(d["occ"], axis=0)
        ga[g] = dict(n_sessions=len(d["fc"]), n_trials=int(np.sum(d["n"])),
                     fc_n1_latency_s_amp_uV=_peak(t, fcw, 0.07, 0.20, -1),
                     fc_p2_latency_s_amp_uV=_peak(t, fcw, 0.15, 0.30, +1),
                     occ_p1_latency_s_amp_uV=_peak(t, ocw, 0.06, 0.16, +1),
                     occ_n1_latency_s_amp_uV=_peak(t, ocw, 0.12, 0.25, -1),
                     fc_wave=fcw.astype(np.float32).tolist(), occ_wave=ocw.astype(np.float32).tolist())
    cmp_ = {}
    for sset in ("syllables", "words"):
        a, b = f"audio_{sset}", f"text_{sset}"
        if a in ga and b in ga:
            diff_fc = np.array(ga[a]["fc_wave"]) - np.array(ga[b]["fc_wave"])
            diff_occ = np.array(ga[b]["occ_wave"]) - np.array(ga[a]["occ_wave"])
            n_more_neg = sum(1 for k in per_sess if a in per_sess[k] and b in per_sess[k]
                             and per_sess[k][a]["fc_mean_80_160"] < per_sess[k][b]["fc_mean_80_160"])
            n_tot = sum(1 for k in per_sess if a in per_sess[k] and b in per_sess[k])
            cmp_[sset] = dict(audio_minus_text_fc_peak=_peak(t, diff_fc, 0.07, 0.20, -1),
                              text_minus_audio_occ_peak_pos=_peak(t, diff_occ, 0.06, 0.30, +1),
                              text_minus_audio_occ_peak_neg=_peak(t, diff_occ, 0.10, 0.30, -1),
                              sessions_audio_fc_more_negative_80_160ms=f"{n_more_neg}/{n_tot}")
    out["cue_evoked"] = dict(times=t.round(4).tolist(), clusters=dict(fc=fc, occ=occ), grand=ga, audio_vs_text=cmp_,
                             per_session={k: {g: {kk: vv for kk, vv in v.items()} for g, v in d.items()}
                                          for k, d in per_sess.items()})
    # (b) high-frequency (EMG) power overt vs imagined
    hf = {}
    for k, q in qcs.items():
        hs = q["verification"]["hf_summary"]
        hf[k] = {s: {kk: hs[s].get(kk) for kk in ("overt_over_imagined_prod_power_ratio", "overt_prod_over_base_ratio",
                                                   "imagined_prod_over_base_ratio")}
                 | {f"voice_rate_{g}": hs[s][g]["voice_rate"] for g in hs[s] if isinstance(hs[s][g], dict)}
                 | {f"voice_onset_median_{g}": hs[s][g]["voice_onset_median"] for g in hs[s] if isinstance(hs[s][g], dict)}
                 | {f"voice_dur_median_{g}": hs[s][g]["voice_dur_median"] for g in hs[s] if isinstance(hs[s][g], dict)}
                 for s in hs}
    summ = {}
    for s in ("syllables", "words"):
        r = np.array([hf[k][s]["overt_over_imagined_prod_power_ratio"] for k in hf
                      if s in hf[k] and hf[k][s]["overt_over_imagined_prod_power_ratio"] is not None])
        coarse = np.array([qcs[k]["edf"]["uV_per_bit"] > 2 for k in hf
                           if s in hf[k] and hf[k][s]["overt_over_imagined_prod_power_ratio"] is not None])
        vr = {g: float(np.nanmedian([hf[k][s].get(f"voice_rate_{g}") if hf[k][s].get(f"voice_rate_{g}") is not None
                                     else np.nan for k in hf if s in hf[k]]))
              for g in ("overt", "imagined", "silence_overt_block", "silence_imagined_block")}
        vo = {g: float(np.nanmedian([hf[k][s].get(f"voice_onset_median_{g}") if hf[k][s].get(f"voice_onset_median_{g}")
                                     is not None else np.nan for k in hf if s in hf[k]]))
              for g in ("overt", "silence_overt_block")}
        vd = {g: float(np.nanmedian([hf[k][s].get(f"voice_dur_median_{g}") if hf[k][s].get(f"voice_dur_median_{g}")
                                     is not None else np.nan for k in hf if s in hf[k]]))
              for g in ("overt", "silence_overt_block")}
        summ[s] = dict(n_sessions=int(r.size), median_ratio=float(np.median(r)), min_ratio=float(r.min()),
                       max_ratio=float(r.max()), n_ratio_gt_2=int((r > 2).sum()), n_ratio_gt_1=int((r > 1).sum()),
                       median_session_voice_rate=vr, median_session_voice_onset_s=vo, median_session_voice_dur_s=vd,
                       median_ratio_fine_quant=float(np.median(r[~coarse])) if (~coarse).any() else None,
                       median_ratio_coarse_quant=float(np.median(r[coarse])) if coarse.any() else None)
    out["hf_emg"] = dict(band="70-195 Hz excluding 96-104 and 146-154 Hz; channels FT9 FT10 T7 T8 FT7 FT8 TP7 TP8 "
                              "after average reference (good EEG channels); Welch 0.5 s; production window = "
                              "[go_on_rel, go_off_rel]; ratio = 10^(median log10 power overt - imagined), per session",
                         summary=summ, per_session=hf)
    tcs = {}
    for k, q in qcs.items():
        for g, d in q["verification"]["go_timecourses"].items():
            tcs.setdefault(g, {"hf": [], "au": []})
            tcs[g]["hf"].append(np.array(d["hf_log10"]) - d["hf_base_log10"])
            tcs[g]["au"].append(np.array(d["audio_rms"]))
    out["go_timecourses"] = dict(times=next(iter(qcs.values()))["verification"]["go_times"],
                                 grand={g: dict(hf_log10_rel_base=np.mean(v["hf"], 0).astype(np.float32).tolist(),
                                                audio_rms=np.mean(v["au"], 0).astype(np.float32).tolist(),
                                                n_sessions=len(v["hf"])) for g, v in tcs.items()})
    # audio cue detection / alignment
    out["audio_cue_detect"] = {k: q["verification"]["audio_cue_detect"] for k, q in qcs.items()}
    al = {}
    for k, q in qcs.items():
        a = (q.get("audio") or {}).get("alignment")
        if not a:
            al[k] = None
            continue
        al[k] = {kk: a.get(kk) for kk in ("status", "lag_median_s", "lag_iqr_s", "detection_rate", "drift_s_per_h",
                                          "drift_total_s", "lag_function", "resid_mad_ms", "block_median_range_s",
                                          "n_detected", "n_audio_cued_experimental", "missing_stimulus_files")}
        al[k]["digital_silence_frac"] = q["audio"].get("digital_silence_frac")
        al[k]["audio_minus_eeg_duration_s"] = q["audio"]["duration_s"] - q["audio"]["eeg_duration_s"]
    out["audio_alignment"] = al
    # (d) EOG identity, reference diagnostics
    eogk = sorted({kk for q in qcs.values() for kk in q["eog_corr"]})
    out["eog_identity"] = {
        "average_reference": {kk: float(np.median([q["eog_corr"][kk] for q in qcs.values() if kk in q["eog_corr"]]))
                              for kk in eogk},
        "as_recorded": {kk: float(np.median([q["eog_corr_as_recorded"][kk] for q in qcs.values()
                                             if kk in q.get("eog_corr_as_recorded", {})])) for kk in eogk},
        "per_session_average_reference": {k: {kk: round(v, 3) for kk, v in q["eog_corr"].items() if "~" in kk}
                                          for k, q in qcs.items()}}
    out["reference_diag"] = dict(
        median_sd_ratio_mean_over_channels=float(np.median([q["reference_diag"]["mean_over_good_channels_sd_ratio"]
                                                             for q in qcs.values()])),
        lowest_sd_channels_counts=_count([c for q in qcs.values() for c in q["reference_diag"]["lowest_sd_good_channels"][:3]]))
    # (c) label order inside mini-blocks
    lo = {}
    for (sset, cond), g in df[(~df["is_practice"]) & (df["label"] != "")].groupby(["stim_set", "condition"]):
        rr, ex = [], []
        for _, b in g.sort_values("order_in_session").groupby(["subject", "session", "block"]):
            lab = b["label"].to_numpy()
            if len(lab) > 2:
                rr.append(np.mean(lab[1:] == lab[:-1]))
                f = b["label"].value_counts(normalize=True).to_numpy()
                ex.append(np.sum(f ** 2))
        lo[f"{sset}_{cond}"] = dict(within_block_repeat_rate=float(np.mean(rr)), expected_random=float(np.mean(ex)))
    pt = df[(df["contrast"] != "") & (df["condition"] == "imagined")]
    place_runs = []
    for _, b in pt.sort_values("order_in_session").groupby(["subject", "session"]):
        pl = b["place"].to_numpy()
        place_runs.append(np.mean(pl[1:] == pl[:-1]))
    lo["imagined_PTBD_place_repeat_rate"] = float(np.mean(place_runs))
    out["label_order"] = lo
    return out


def _count(xs):
    d = {}
    for x in xs:
        d[x] = d.get(x, 0) + 1
    return dict(sorted(d.items(), key=lambda kv: -kv[1]))


def _figures(qcs: dict, ver: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    ce = ver["cue_evoked"]
    t = np.array(ce["times"])
    fig, ax = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    for j, sset in enumerate(("syllables", "words")):
        for g, col in (("audio", "#1f77b4"), ("text", "#d62728"), ("picture", "#2ca02c")):
            key = f"{g}_{sset}"
            if key not in ce["grand"]:
                continue
            ax[0, j].plot(t, ce["grand"][key]["fc_wave"], color=col, label=f"{g} (n={ce['grand'][key]['n_trials']})")
            ax[1, j].plot(t, ce["grand"][key]["occ_wave"], color=col, label=g)
        ax[0, j].set_title(f"{sset}: fronto-central cluster")
        ax[1, j].set_title(f"{sset}: occipital cluster")
        for a in ax[:, j]:
            a.axvline(0, color="k", lw=0.8)
            a.axhline(0, color="k", lw=0.5)
            a.set_xlim(-0.2, 0.6)
        ax[0, j].legend(fontsize=8)
        ax[1, j].set_xlabel("s from cue-onset marker")
    ax[0, 0].set_ylabel("uV (avg ref, LP 30 Hz)")
    ax[1, 0].set_ylabel("uV (avg ref, LP 30 Hz)")
    fig.suptitle(f"UGR-MINDVOICE cue-evoked grand averages ({len(qcs)} sessions)")
    fig.tight_layout()
    fig.savefig(QC_DIR / "erp_cue_audio_vs_text.png", dpi=110)
    plt.close(fig)

    gt = ver["go_timecourses"]
    tg = np.array(gt["times"])
    fig, ax = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    for j, sset in enumerate(("syllables", "words")):
        for cond, col in (("overt", "#d62728"), ("imagined", "#1f77b4"), ("silence_overt_block", "#ff9896"),
                          ("silence_imagined_block", "#aec7e8")):
            key = f"{sset}_{cond}"
            if key not in gt["grand"]:
                continue
            ax[0, j].plot(tg, gt["grand"][key]["hf_log10_rel_base"], color=col, label=cond)
            ax[1, j].plot(tg, gt["grand"][key]["audio_rms"], color=col, label=cond)
        ax[0, j].set_title(f"{sset}: 70-195 Hz power, temporal sites (log10 re pre-go)")
        ax[1, j].set_title(f"{sset}: microphone envelope (200-4000 Hz RMS)")
        for a in ax[:, j]:
            a.axvline(0, color="k", lw=0.8)
        ax[0, j].legend(fontsize=8)
        ax[1, j].set_xlabel("s from go signal")
    fig.tight_layout()
    fig.savefig(QC_DIR / "emg_audio_go_locked.png", dpi=110)
    plt.close(fig)


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=7200)
def run_all(sessions: list[str], csv_text: str = "") -> dict:
    res = list(convert_session.starmap([tuple(k.split("_")) for k in sessions], return_exceptions=True,
                                       order_outputs=True))
    out = {}
    failed = []
    for k, r in zip(sessions, res):
        if isinstance(r, Exception):
            out[k] = f"ERR {r!r}"
            failed.append(k)
        else:
            out[k] = r
    vol.reload()
    (QC_DIR).mkdir(parents=True, exist_ok=True)
    (QC_DIR / "convert_results.json").write_text(json.dumps(out, indent=1, default=_json_default))
    vol.commit()
    if failed:
        return dict(failed=failed, results=out)
    summ = assemble.remote(sessions, csv_text)
    return dict(failed=[], assemble=summ)


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def cleanup() -> dict:
    import shutil

    vol.reload()
    n = len(list(PARTS.glob("*"))) if PARTS.exists() else 0
    if PARTS.exists():
        shutil.rmtree(PARTS)
    vol.commit()
    return dict(removed_part_files=n)


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def list_sessions() -> list[str]:
    vol.reload()
    return sorted({"_".join(p.split("/")[1:3]) for p in _listing() if p.startswith("Data/sub-") and p.endswith("_eeg.edf")})


# ----------------------------------------------------------------------------------------------
# Audio helpers: generic wav reader, band-limited RMS envelopes, cue-playback lag estimation
# ----------------------------------------------------------------------------------------------
def read_wav(path: Path):
    """PCM wav (16/32-bit int) -> (float64 mono in [-1, 1], sr)."""
    import numpy as np

    wi = read_wav_info(path)
    dtype = {16: "<i2", 32: "<i4"}[wi["bits"]]
    a = np.fromfile(path, dtype=dtype, offset=wi["data_offset"], count=wi["n"] * wi["channels"])
    a = a.reshape(-1, wi["channels"]).astype(np.float64).mean(axis=1) / float(2 ** (wi["bits"] - 1))
    return a, wi["sr"]


def session_envelope(wav_path: Path, fs_env: int, band=(200.0, 4000.0), win_s: float = 0.01,
                     chunk_s: int = 120) -> tuple:
    """RMS envelope of the band-passed session audio sampled at k/fs_env s (k = 0, 1, ...)."""
    import numpy as np
    from scipy import signal as ss

    wi = read_wav_info(wav_path)
    assert wi["channels"] == 1 and wi["bits"] == 16 and wi["sr"] % fs_env == 0
    a = np.memmap(wav_path, dtype="<i2", mode="r", offset=wi["data_offset"], shape=(wi["n"],))
    sr = wi["sr"]
    step = sr // fs_env
    sos = ss.butter(4, list(band), btype="bandpass", fs=sr, output="sos")
    n_env = int(np.ceil(wi["n"] / step))
    env = np.zeros(n_env, dtype=np.float64)
    half = int(round(win_s / 2 * sr))
    chunk, pad = chunk_s * sr, 2 * sr
    for s0 in range(0, wi["n"], chunk):
        lo, hi = max(0, s0 - pad), min(wi["n"], s0 + chunk + pad)
        seg = ss.sosfiltfilt(sos, np.asarray(a[lo:hi], dtype=np.float64) / 32768.0)
        cs = np.concatenate([[0.0], np.cumsum(seg * seg)])
        k0, k1 = int(np.ceil(s0 / step)), int(np.ceil(min(wi["n"], s0 + chunk) / step))
        centers = np.arange(k0, k1) * step - lo
        a_lo = np.clip(centers - half, 0, len(seg))
        a_hi = np.clip(centers + half, 0, len(seg))
        env[k0:k1] = np.sqrt((cs[a_hi] - cs[a_lo]) / np.maximum(a_hi - a_lo, 1))
    del a
    return env, dict(sr=sr, n=wi["n"], duration_s=wi["n"] / sr)


def stimulus_envelope(path: Path, fs_env: int, dur_s: float, band=(200.0, 4000.0), win_s: float = 0.01):
    import numpy as np
    from scipy import signal as ss

    x, sr = read_wav(path)
    y = ss.sosfiltfilt(ss.butter(4, list(band), btype="bandpass", fs=sr, output="sos"), x)
    cs = np.concatenate([[0.0], np.cumsum(y * y)])
    t = np.arange(int(round(dur_s * fs_env))) / fs_env
    c = np.round(t * sr).astype(int)
    half = int(round(win_s / 2 * sr))
    lo, hi = np.clip(c - half, 0, len(y)), np.clip(c + half, 0, len(y))
    return np.sqrt((cs[hi] - cs[lo]) / np.maximum(hi - lo, 1))


def stimulus_files() -> dict:
    """normalized lower-case stem -> mirrored Materials wav path."""
    out = {}
    for f in (MIRROR / "Materials").glob("*.wav"):
        out[unicodedata.normalize("NFC", f.stem.lower())] = f
    return out


def cue_stem(label: str, stim_set: str, word_audio: dict) -> str:
    """Stimulus-file stem played for an audio cue."""
    if label == "":
        return "silencio"
    if stim_set == "syllables":
        return unicodedata.normalize("NFC", label.lower())
    return word_audio.get(_norm_word(label), _strip_accents(_norm_word(label)))


def estimate_audio_lag(env1k, df, stim_files: dict, word_audio: dict, thr_db: float = 12.0,
                       min_run_ms: int = 20) -> dict:
    """Offset of the microphone wav relative to the EEG clock, from the audio-cue playbacks it captured.
    Per audio-cued trial: onset of the cue sound in the wav relative to its StartStimulus marker = first
    >= 20-ms run of the 10-ms RMS envelope (200-4000 Hz) above the trial's own noise floor + 12 dB (noise
    floor = median level 1.2-0.6 s before the marker; search window -0.6..+0.8 s), minus the stimulus
    file's own onset (first 10-ms RMS above 12 % of its peak, i.e. -18 dB). Session lag = median over
    the experimental audio-cued trials; per-block medians and a Theil-Sen drift are reported; if the
    drift over the session exceeds 50 ms the lag function is the piecewise-linear interpolation of the
    per-block medians (>= 3 detections per block), otherwise a constant."""
    import numpy as np
    from scipy import stats

    n = len(df)
    raw_on = np.full(n, np.nan)
    lag = np.full(n, np.nan)
    cue_on = df["cue_on_s"].to_numpy(dtype=float)
    aud = np.flatnonzero((df["cue_modality"] == "audio").to_numpy() & np.isfinite(cue_on))
    res = dict(method=" ".join(estimate_audio_lag.__doc__.split()), n_audio_cued=int(len(aud)))
    empty = dict(summary=res, lag=lag, raw_onset=raw_on, fn=None)
    if len(aud) == 0:
        res["status"] = "no_audio_cues"
        return empty
    stim_on, missing = {}, set()
    mr = int(min_run_ms)
    for k in aud:
        stem = cue_stem(df["label"].iat[k], df["stim_set"].iat[k], word_audio)
        cands = [unicodedata.normalize("NFC", c.lower()) for c in
                 (stem, _strip_accents(stem), df["label"].iat[k] or "silencio", _strip_accents(df["label"].iat[k]))]
        f = next((stim_files[c] for c in cands if c in stim_files), None)
        if f is None:
            missing.add(stem)
            continue
        if f not in stim_on:
            e = stimulus_envelope(f, 1000, 1.0)
            stim_on[f] = float(np.flatnonzero(e > 0.125 * e.max())[0]) / 1000.0
        c = int(round(cue_on[k] * 1000))
        if c - 1200 < 0 or c + 800 > len(env1k):
            continue
        edb = 20 * np.log10(env1k[c - 1200:c + 800] + 1e-7)
        noise = np.median(edb[:600])
        msk = (edb[600:] > noise + thr_db).astype(int)
        run = np.convolve(msk, np.ones(mr, int), "valid")
        w = np.flatnonzero(run == mr)
        if w.size:
            raw_on[k] = -0.6 + w[0] / 1000.0
            lag[k] = raw_on[k] - stim_on[f]
    res["missing_stimulus_files"] = sorted(missing)
    res["stimulus_onset_s_median"] = float(np.median(list(stim_on.values()))) if stim_on else None
    exp = (~df["is_practice"]).to_numpy()
    ok = np.isfinite(lag) & exp
    res["n_detected"] = int(ok.sum())
    res["n_audio_cued_experimental"] = int(exp[aud].sum())
    if ok.sum() < 20:
        res["status"] = "too_few_detections"
        return empty
    L0 = float(np.median(lag[ok]))
    blocks = df["block"].to_numpy()
    rows = []
    for b in np.unique(blocks[aud]):
        mb = ok & (blocks == b)
        if mb.sum() >= 3:
            rows.append((float(np.median(cue_on[mb])), float(np.median(lag[mb])), int(b), int(mb.sum())))
    tb = np.array([r[0] for r in rows])
    lb_raw = np.array([r[1] for r in rows])
    # running median over 5 blocks: keeps drifts/steps, removes isolated mis-detected blocks
    lb = np.array([np.median(lb_raw[max(0, i - 2):i + 3]) for i in range(len(lb_raw))])
    sl, ic, lo, hi = stats.theilslopes(lag[ok], cue_on[ok])
    span = float(cue_on[ok].max() - cue_on[ok].min())
    drift_total = float(sl * span)
    piecewise = bool(abs(drift_total) > 0.05 and len(rows) >= 3)
    if piecewise:
        def fn(t):
            return np.interp(t, tb, lb)
    else:
        def fn(t):
            return np.full(np.shape(t), L0, dtype=float)
    resid = lag[ok] - fn(cue_on[ok])
    res.update(status="ok", lag_median_s=L0, lag_iqr_s=[float(np.percentile(lag[ok], 25)), float(np.percentile(lag[ok], 75))],
               detection_rate=float(ok.sum() / max(exp[aud].sum(), 1)),
               drift_s_per_h=float(sl * 3600), drift_ci_s_per_h=[float(lo * 3600), float(hi * 3600)],
               drift_total_s=drift_total, lag_function="piecewise_block_medians" if piecewise else "constant",
               resid_mad_ms=float(1000 * 1.4826 * np.median(np.abs(resid - np.median(resid)))),
               block_median_range_s=[float(lb_raw.min()), float(lb_raw.max())] if len(lb_raw) else None,
               blocks=[dict(block=r[2], t_s=round(r[0], 1), lag_s=round(r[1], 4), lag_smoothed_s=round(float(v), 4), n=r[3])
                       for r, v in zip(rows, lb)])
    return dict(summary=res, lag=lag, raw_onset=raw_on, fn=fn, tb=tb if piecewise else np.array([0.0]),
                lb=lb if piecewise else np.array([L0]))


def aligned_envelope(env1k, t_eeg, fn):
    """Microphone envelope (1 kHz grid, audio clock) evaluated at EEG-clock times t_eeg using
    audio_time = t_eeg + fn(t_eeg); NaN outside the recording."""
    import numpy as np

    ta = (t_eeg + (fn(t_eeg) if fn is not None else 0.0)) * 1000.0
    out = np.interp(ta, np.arange(len(env1k)), env1k)
    out[(ta < 0) | (ta > len(env1k) - 1)] = np.nan
    return out


def voice_metrics(envk, tt, df, stage_rel: dict, noise_win=(-1.0, 0.0), min_run_s=0.03, fs=1000.0):
    """envk: (n_trials, n_t) aligned linear envelope on times tt (s rel. cue). Returns dict of arrays
    + thresholds. Voice onset = first >= 30-ms run above threshold inside the go window."""
    import numpy as np

    n = envk.shape[0]
    edb = 20 * np.log10(np.maximum(envk, 1e-7))
    ok = np.isfinite(envk).all(axis=1)

    def wi(a, b):
        return int(np.clip(np.searchsorted(tt, a), 0, len(tt))), int(np.clip(np.searchsorted(tt, b), 0, len(tt)))

    a0, a1 = wi(*noise_win)
    noise_db = float(np.median(np.percentile(edb[ok, a0:a1], 20, axis=1))) if ok.any() else np.nan
    go_on, go_off = stage_rel["go_on"], stage_rel["go_off"]
    ov = ok & (df["block_condition"] == "overt").to_numpy() & (df["stim_type"] != "silence").to_numpy() & np.isfinite(go_on)
    p95 = [np.percentile(edb[k, slice(*wi(go_on[k], go_off[k]))], 95) for k in np.flatnonzero(ov)]
    speech_db = float(np.median(p95)) if p95 else noise_db + 20
    thr = noise_db + max(10.0, 0.3 * (speech_db - noise_db))
    mr = int(round(min_run_s * fs))
    vo = np.full(n, np.nan)
    vd = np.full(n, np.nan)
    for k in np.flatnonzero(ok & np.isfinite(go_on) & np.isfinite(go_off)):
        s0, s1 = wi(go_on[k], go_off[k])
        msk = edb[k, s0:s1] > thr
        vd[k] = msk.mean() * (go_off[k] - go_on[k])
        if msk.size >= mr:
            c = np.convolve(msk.astype(int), np.ones(mr, int), "valid")
            w = np.flatnonzero(c == mr)
            if w.size:
                vo[k] = w[0] / fs
    return dict(voice_onset=vo, voice_dur=vd, available=ok, noise_db=noise_db, speech_db=speech_db, thr=thr, edb=edb)


def word_audio_map() -> dict:
    sheets = read_xlsx(MIRROR / "Materials" / "Materials characteristics.xlsx")
    rows = sheets["Words and Pseudowords"]
    hdr = [h.strip() for h in rows[0]]
    out = {}
    for r in rows[1:]:
        d = dict(zip(hdr, [c.strip() for c in r]))
        if d.get("Spanish word") and d.get("Audio Document"):
            out[_norm_word(d["Spanish word"])] = unicodedata.normalize("NFC", d["Audio Document"].rsplit(".", 1)[0])
    return out


@app.function(image=image, volumes={VOL: vol}, max_containers=4, **CPU_M)
def diag_audio(sub: str, ses: str) -> dict:
    """Audio-only diagnostic: download the session wav, estimate the mic-vs-EEG lag, check go-locked voice
    onsets after alignment. Writes qc/<key>_audio_lag.json."""
    import numpy as np
    import pandas as pd

    vol.reload()
    key = f"{sub}_{ses}"
    p = _session_paths(sub, ses)
    r = _listing().get(p["wav"])
    if r is None:
        return dict(session=key, error="no wav in listing")
    _download(r["download"], MIRROR / p["wav"], r["size"], r.get("sha256"))
    vol.commit()
    ev = pd.read_csv(MIRROR / p["events"], sep="\t", encoding="utf-8-sig", keep_default_na=False, dtype={"trial_type": str})
    recs, _ = parse_events(ev)
    df = build_trials(recs, sub, ses, load_word_table(MIRROR / "Materials" / "Materials characteristics.xlsx"))
    env, ainfo = session_envelope(MIRROR / p["wav"], 1000)
    est = estimate_audio_lag(env, df, stimulus_files(), word_audio_map())
    summ = est["summary"]
    summ.update(session=key, audio_duration_s=ainfo["duration_s"],
                eeg_last_event_s=float(ev["onset"].astype(float).max()))
    out = dict(summary=summ)
    tt = np.arange(-1.5, 5.5, 0.001)
    for nm, fn in (("raw", lambda t: 0.0 * t), ("aligned", est["fn"])):
        if fn is None:
            continue
        envk = np.stack([aligned_envelope(env, df["cue_on_s"].iat[k] + tt, fn) for k in range(len(df))])
        vm = voice_metrics(envk, tt, df, dict(go_on=df["go_on_rel"].to_numpy(float), go_off=df["go_off_rel"].to_numpy(float)))
        exp = (~df["is_practice"]).to_numpy()
        grp = {}
        for bc in ("overt", "imagined"):
            for st in ("syllable", "word", "pseudoword", "silence"):
                msk = exp & vm["available"] & (df["block_condition"] == bc).to_numpy() & (df["stim_type"] == st).to_numpy()
                if msk.sum() == 0:
                    continue
                vo = vm["voice_onset"][msk]
                grp[f"{bc}_{st}"] = dict(n=int(msk.sum()), voice_rate=round(float(np.mean(np.isfinite(vo))), 3),
                                         onset_median_s=round(float(np.nanmedian(vo)), 3) if np.isfinite(vo).any() else None,
                                         onset_p10_p90=[round(float(np.nanpercentile(vo, 10)), 3), round(float(np.nanpercentile(vo, 90)), 3)]
                                         if np.isfinite(vo).sum() > 2 else None,
                                         dur_median_s=round(float(np.nanmedian(vm["voice_dur"][msk])), 3))
        # cue-window energy for audio vs text cues (relative to pre-cue), median dB
        edb = vm["edb"]
        pre = np.nanmedian(edb[:, (tt >= -1.0) & (tt < -0.05)], axis=1)
        early = np.nanmedian(edb[:, (tt >= -0.3) & (tt < 0.0)], axis=1)
        cue = np.nanmedian(edb[:, (tt >= 0.0) & (tt < 0.5)], axis=1)
        cuegrp = {}
        for cm in ("audio", "text", "picture"):
            msk = exp & vm["available"] & (df["cue_modality"] == cm).to_numpy()
            if msk.any():
                cuegrp[cm] = dict(n=int(msk.sum()), early_minus_pre_db=round(float(np.median(early[msk] - pre[msk])), 2),
                                  cue_minus_pre_db=round(float(np.median(cue[msk] - pre[msk])), 2))
        out[nm] = dict(noise_db=vm["noise_db"], speech_db=vm["speech_db"], thr_db=vm["thr"], voice=grp, cue_energy=cuegrp)
    trials = dict(cue_on_s=df["cue_on_s"].round(4).tolist(), block=df["block"].tolist(),
                  cue_modality=df["cue_modality"].tolist(), stim_set=df["stim_set"].tolist(),
                  block_condition=df["block_condition"].tolist(), label=df["label"].tolist(),
                  lag_s=[None if not np.isfinite(v) else round(float(v), 4) for v in est["lag"]],
                  raw_onset_s=[None if not np.isfinite(v) else round(float(v), 4) for v in est["raw_onset"]])
    QC_DIR.mkdir(parents=True, exist_ok=True)
    (QC_DIR / f"{key}_audio_lag.json").write_text(json.dumps(dict(out, trials=trials), default=_json_default))
    vol.commit()
    return _plain(out)


@app.function(image=image, volumes={VOL: vol}, max_containers=4, **CPU_M)
def diag_profiles(sub: str, ses: str, single: bool = False) -> dict:
    """Median microphone-envelope profiles (raw wav time = EEG time, 10-ms bins, dB):
    cue-locked for audio- and text-cued imagined-block trials, go-locked for text-cued overt trials."""
    import numpy as np
    import pandas as pd

    vol.reload()
    key = f"{sub}_{ses}"
    p = _session_paths(sub, ses)
    ev = pd.read_csv(MIRROR / p["events"], sep="\t", encoding="utf-8-sig", keep_default_na=False, dtype={"trial_type": str})
    recs, _ = parse_events(ev)
    df = build_trials(recs, sub, ses, load_word_table(MIRROR / "Materials" / "Materials characteristics.xlsx"))
    env, ainfo = session_envelope(MIRROR / p["wav"], 1000)
    n100 = len(env) // 10
    e100 = np.sqrt(np.mean(env[: n100 * 10].reshape(n100, 10) ** 2, axis=1))
    edb = 20 * np.log10(e100 + 1e-7)
    out = dict(session=key, t_cue=[-3.0, 6.0], t_go=[-4.0, 3.0])

    def prof(times, lo, hi):
        idx = np.round(times * 100).astype(int)[:, None] + np.arange(int(lo * 100), int(hi * 100))[None, :]
        okr = (idx[:, 0] >= 0) & (idx[:, -1] < len(edb))
        return np.median(edb[idx[okr]], axis=0).round(1).tolist(), int(okr.sum())

    exp = (~df["is_practice"]).to_numpy() & (df["stim_type"] != "silence").to_numpy()
    if single:
        # single-trial envelopes for a few trials (diagnostic plots)
        ex = {}
        for nm, m, tcol in (("audio_imagined_cue", (df["cue_modality"] == "audio") & (df["block_condition"] == "imagined"), "cue_on_s"),
                            ("text_overt_go", (df["cue_modality"] == "text") & (df["block_condition"] == "overt"), "go_on_s"),
                            ("audio_overt_cue", (df["cue_modality"] == "audio") & (df["block_condition"] == "overt"), "cue_on_s")):
            ks = np.flatnonzero(m.to_numpy() & exp)[10:16]
            ex[nm] = [dict(label=df["label"].iat[k], t=float(df[tcol].iat[k]),
                           go_rel=float(df["go_on_rel"].iat[k]),
                           env=edb[int(df[tcol].iat[k] * 100) - 100: int(df[tcol].iat[k] * 100) + 400].round(1).tolist())
                      for k in ks]
        out["single"] = ex
    for nm, m in (("audio_imagined", (df["cue_modality"] == "audio") & (df["block_condition"] == "imagined")),
                  ("text_imagined", (df["cue_modality"] == "text") & (df["block_condition"] == "imagined")),
                  ("audio_overt", (df["cue_modality"] == "audio") & (df["block_condition"] == "overt")),
                  ("text_overt", (df["cue_modality"] == "text") & (df["block_condition"] == "overt"))):
        mm = m.to_numpy() & exp
        out[f"cue_{nm}"], out[f"n_cue_{nm}"] = prof(df["cue_on_s"].to_numpy()[mm], -3.0, 6.0)
        out[f"go_{nm}"], _ = prof(df["go_on_s"].to_numpy()[mm], -4.0, 3.0)
    return out


@app.function(image=image, volumes={VOL: vol}, cpu=0.25, memory=1024, timeout=3600)
def diag_all(sessions: list[str]) -> dict:
    res = list(diag_audio.starmap([tuple(k.split("_")) for k in sessions], return_exceptions=True, order_outputs=True))
    out = {k: (r if not isinstance(r, Exception) else f"ERR {r!r}") for k, r in zip(sessions, res)}
    vol.reload()
    (QC_DIR / "audio_lag_diag.json").write_text(json.dumps(out, indent=1, default=_json_default))
    vol.commit()
    return out


@app.local_entrypoint()
def main(step: str = "survey", sessions: str = ""):
    import time

    t0 = time.time()
    if step == "listing":
        res = fetch_listing.remote()
    elif step == "small":
        res = fetch_small.remote()
    elif step == "survey":
        res = survey.remote()
    elif step == "convert":
        ks = [s for s in sessions.split(",") if s]
        res = list(convert_session.starmap([tuple(k.split("_")) for k in ks], return_exceptions=True))
        res = [r if not isinstance(r, Exception) else repr(r) for r in res]
    elif step == "assemble":
        ks = [s for s in sessions.split(",") if s] or list_sessions.remote()
        res = assemble.remote(ks, Path("research/ugr_mindvoice_trials.csv").read_text())
    elif step == "all":
        ks = [s for s in sessions.split(",") if s] or list_sessions.remote()
        res = run_all.remote(ks, Path("research/ugr_mindvoice_trials.csv").read_text())
    elif step == "cleanup":
        res = cleanup.remote()
    elif step == "diag_profiles":
        ks = [s for s in sessions.split(",") if s] or list_sessions.remote()
        sg = bool(os.environ.get("SD_SINGLE", ""))
        res = list(diag_profiles.starmap([tuple(k.split("_")) + (sg,) for k in ks], return_exceptions=True))
        res = [r if not isinstance(r, Exception) else repr(r) for r in res]
        Path(os.environ.get("PROFILES_OUT", "/dev/null")).write_text(json.dumps(res))
        res = [r["session"] if isinstance(r, dict) else r for r in res]
    elif step == "diag_audio":
        ks = [s for s in sessions.split(",") if s] or list_sessions.remote()
        res = diag_all.remote(ks)
    else:
        raise SystemExit(f"unknown step {step}")
    print(json.dumps(res, indent=1, default=str, ensure_ascii=False)[:200000])
    print(f"[{step}] done in {time.time() - t0:.0f} s")
