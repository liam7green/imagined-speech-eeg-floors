"""Frozen EEG foundation-model embeddings behind one API (experiment X6).

Runs inside the Modal image (torch, braindecode 2.1, mne, scipy). Weights come from the
Hugging Face Hub and are cached under $HF_HOME (= /vol/models/hf on the volume).

    from sdx import foundation as fm
    fm.available_models()                                   # benchmarked registry names
    fm.model_info("cbramod")                                # weights, licenses, pretraining data, input contract
    Z = fm.embed("cbramod", X, sfreq=125, ch_names=["F7", "FC5", "T7", "C3", "CP5", "FC6", "C4", "Cz"])
    Zd = fm.embed("labram", X, 125, chs, pooling=("mean", "concat"))   # dict pooling -> [n_trials, d]
    T = fm.embed("reve_base", X, 125, chs, pooling="tokens")           # [n_trials, S, P, D]

Input contract: X is float [n_trials, n_channels, n_times] in MICROVOLTS (sdx std format),
`ch_names` are standard 10-05 labels (case-insensitive; T3/T4/T5/T6 accepted as T7/T8/P7/P8),
`sfreq` is the sampling rate of X. Per model, `prepare()` then
  1. maps names to the model's vocabulary / 3-D positions and raises ValueError if the model
     cannot take them (fixed vocabularies, max channel counts);
  2. resamples with scipy.signal.resample_poly (anti-aliased polyphase) to the rate the
     weights were trained at. Upsampling (e.g. 125 -> 200 Hz) adds no bandwidth: the model
     sees nothing above the source Nyquist (62.5 Hz for the consumer board);
  3. crops each trial to the longest length on the model's token grid that fits in the
     requested window (default: the whole trial, capped at `max_window_s`); it zero-pads
     only when the trial is shorter than one token (`min_window_s`). Cropping drops < 1 token
     from the END of the window;
  4. applies the amplitude convention of the pretraining code (verified against the official
     repositories, see SPECS[...].scaling and the X6 report).
Pooling of the encoder tokens, normalised to [batch, S, P, D] (S spatial tokens = input
channels, virtual channels or learned summary queries; P = time patches):
  "mean"   mean over S and P                            -> D
  "concat" mean over P, concatenate the S spatial tokens -> S*D  (keeps channel identity,
           e.g. hemispheric lateralisation, which "mean" averages away)
  "tokens" the [n, S, P, D] array itself
`finetune()` is a small hook for head-only or full fine-tuning with blocked early stopping.

None of these weights may be redistributed in modified form without checking SPECS[...].
"""

from __future__ import annotations

import dataclasses
import functools
import math
import warnings
from fractions import Fraction
from typing import Any, Iterable, Sequence

import numpy as np

# --------------------------------------------------------------------------------------
# Channel names
# --------------------------------------------------------------------------------------
_LEGACY = {"T3": "T7", "T4": "T8", "T5": "P7", "T6": "P8"}


@functools.lru_cache(maxsize=1)
def _std_1005() -> dict[str, tuple[str, np.ndarray]]:
    """upper-case name -> (canonical 10-05 name, position in the MNE head frame, metres)."""
    import mne

    try:
        from braindecode.util import resolve_montage_name

        mname = resolve_montage_name("standard_1005")
    except Exception:  # noqa: BLE001
        mname = "standard_1005"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mont = mne.channels.make_standard_montage(mname)
        mont.apply_trans(mne.channels.compute_native_head_t(mont))
    pos = mont.get_positions()["ch_pos"]
    return {n.upper(): (n, np.asarray(p, float)) for n, p in pos.items()}


def standardize_ch_names(ch_names: Sequence[str]) -> list[str]:
    """Map labels to canonical standard 10-05 names; raise ValueError for unknown labels."""
    table = _std_1005()
    out, bad = [], []
    for raw in ch_names:
        n = str(raw).strip().replace(".", "").upper()
        for pre in ("EEG ", "EEG-", "EEG"):
            if n.startswith(pre) and n[len(pre):].upper() in {**table, **_LEGACY}:
                n = n[len(pre):]
        for suf in ("-REF", "-LE", "-AR", "-A1", "-A2", "-M1", "-M2"):
            if n.endswith(suf):
                n = n[: -len(suf)]
        n = _LEGACY.get(n, n)
        if n not in table:
            bad.append(raw)
        else:
            out.append(table[n][0])
    if bad:
        raise ValueError(f"not standard 10-05 electrode labels: {bad}")
    if len(set(out)) != len(out):
        raise ValueError(f"duplicate channels after standardisation: {out}")
    return out


def chs_info(ch_names: Sequence[str], sfreq: float = 200.0) -> list[dict]:
    """MNE `info['chs']` with standard 10-05 positions (head frame), as braindecode expects."""
    import mne

    names = standardize_ch_names(ch_names)
    info = mne.create_info(names, float(sfreq), "eeg")
    table = _std_1005()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mont = mne.channels.make_dig_montage(
            ch_pos={n: table[n.upper()][1] for n in names}, coord_frame="head"
        )
        info.set_montage(mont)
    return info["chs"]


# --------------------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------------------
def _bcpd(t):  # already (B, C, P, D)
    return t


@dataclasses.dataclass(frozen=True)
class FMSpec:
    name: str
    cls: str  # braindecode.models class
    repo: str  # Hugging Face repo with the weights
    sfreq: float  # rate the weights were trained at
    patch: int  # samples per token at `sfreq`
    step: int  # token stride (patch - overlap)
    scaling: str  # amplitude convention, see _scale()
    channels: str  # "names" (forward ch_names) | "positions" | "slots" | "interp" | "vocab"
    tokens_key: str  # output key holding the tokens
    layout: str  # how to reach (B, S, P, D) from out[tokens_key]
    weights_license: str
    pretraining: str
    eegbci_overlap: str  # does the pretraining corpus contain PhysioNet EEGMMIDB (our sanity set)?
    build: dict = dataclasses.field(default_factory=dict)  # extra from_pretrained kwargs
    max_chans: int | None = None
    max_window_s: float = 30.0
    min_window_s: float = 1.0
    lowpass: float | None = None  # Hz, applied before resampling (pretraining band)
    vocab_attr: str | None = None  # model attribute listing accepted channel names
    params_m: float = 0.0
    year: str = ""
    notes: str = ""


SPECS: dict[str, FMSpec] = {
    "labram": FMSpec(
        "labram", "Labram", "braindecode/labram-pretrained", 200, 200, 200, "uV/100", "names", "tokens", "BCPD",
        "BSD-3 re-host of MIT LaBraM-base weights (github 935963004/LaBraM)",
        "~2,535 h, ~20 datasets incl. TUH (TUAR/TUEP/TUSZ/TUSL), SEED family (non-commercial licence), "
        "EEGMMIDB, BCI-IV-1, Siena, 342 h private self-collected EEG",
        "YES (EEGMMIDB in pretraining, self-supervised)", params_m=5.8, year="ICLR 2024",
        max_window_s=16.0, notes="128-name channel vocabulary with learned position embeddings; any subset.",
    ),
    "cbramod": FMSpec(
        "cbramod", "CBraMod", "braindecode/cbramod-pretrained", 200, 200, 200, "uV/100", "slots", "tokens", "BCPD",
        "BSD-3 re-host of MIT CBraMod weights (github wjq-learning/CBraMod)",
        "TUEG only (>9,000 h, 19 ch, 30-s samples, 0.3-75 Hz)", "no", params_m=4.9, year="ICLR 2025",
        max_window_s=30.0, notes="no channel identity: convolutional positional encoding over the channel ARRAY "
        "order (keep a spatially sensible order); any channel count.",
    ),
    "eegpt": FMSpec(
        "eegpt", "EEGPT", "braindecode/eegpt-pretrained", 256, 64, 32, "mV", "vocab", "tokens", "BPSD",
        "BSD-3 re-host of Apache-2.0 EEGPT-large (github BINE022/EEGPT)",
        "EEGMMIDB (all 109 subj), HGD, Tsinghua SSVEP, SEED (non-commercial), M3CV; 58 ch, 256 Hz, 4 s",
        "YES (all 109 EEGMMIDB subjects in pretraining, self-supervised)", build={"chan_proj_type": "none"},
        params_m=25.3, year="NeurIPS 2024", max_window_s=4.0, min_window_s=4.0, vocab_attr="eegpt",
        notes="62-name channel embedding table (AF7/AF8/PO5/PO6 never trained); trained on exactly 4 s windows; "
        "outputs 4 learned summary tokens per patch (no per-channel tokens).",
    ),
    "biot": FMSpec(
        "biot", "BIOT", "braindecode/biot-pretrained-shhs-prest-18chs", 200, 200, 100, "q95", "interp", "tokens",
        "BCPD", "BSD-3 re-host of MIT BIOT weights (github ycq091044/BIOT)",
        "PREST (MGH clinical resting EEG, private, ~5M 10-s samples) + SHHS sleep EEG (C3-A2, C4-A1)",
        "no", build={"channel_strategy": "spline"}, params_m=3.2, year="NeurIPS 2023", max_window_s=30.0,
        notes="18 fixed bipolar slots (TCP montage + C3-A2/C4-A1); our unipolar channels are mapped onto them "
        "with braindecode's spherical-spline ChannelLayer (no information added; far electrodes extrapolated).",
    ),
    "reve_base": FMSpec(
        "reve_base", "REVE", "brain-bzh/reve-base", 200, 200, 180, "zscore_clip15", "positions", "tokens", "BCPD",
        "REVE Responsible Use License v1.0 (commercial use allowed; bans re-identification/surveillance); "
        "gated on HF (accept data-usage terms)",
        "60k h, 92 datasets, 25k subjects: TUH, 25 MOABB sets (incl. Lee2019MI, Cho2017, Schirrmeister2017), "
        "Siena, I-CARE, ~60 OpenNeuro, NMT, HMS, SparrKULee, THINGS2, TDBRAIN; 200 Hz, 0.5-99.5 Hz, z-score + "
        "clip 15 SD (arXiv:2510.21585)", "no (paper removed recordings used in downstream tasks; PhysioNet-MI is "
        "one)", build={"on_non_divisible": "crop"},
        params_m=69.2, year="NeurIPS 2025", notes="4-D Fourier positional encoding from 3-D electrode positions.",
    ),
    "zuna": FMSpec(
        "zuna", "ZUNA", "braindecode/ZUNA", 256, 32, 32, "car_zscore", "positions", "features", "BC1D",
        "Apache-2.0 (Zyphra ZUNA1.1 encoder)", "~3.5M channel-hours: TUEG + ~200 OpenNeuro datasets (list incomplete)",
        "unknown", params_m=172.1, year="2026", max_window_s=30.0, min_window_s=0.5,
        notes="diffusion-autoencoder encoder; per-channel 32-d latents averaged over time by the model; "
        "upstream preprocessing = 0.5 Hz high-pass, average reference, per-channel z-score.",
    ),
    "luna_base": FMSpec(
        "luna_base", "LUNA", "PulpBio/LUNA", 256, 40, 40, "uV", "positions", "features", "BPD",
        "CC BY-ND 4.0 (use/fine-tune internally; no redistribution of modified weights)",
        "TUEG + Siena (pretraining); 256 Hz, 5-s windows", "no", build={"filename": "LUNA_base.safetensors",
        "embed_dim": 64, "num_queries": 4, "depth": 8}, params_m=6.6, year="NeurIPS 2025",
        notes="topology-agnostic: channels -> 4 learned latent queries (cross-attention); no per-channel tokens.",
    ),
    "eegdino_small": FMSpec(
        "eegdino_small", "EEGDINO", "braindecode/eegdino-small-pretrained", 200, 200, 200, "uV/100", "slots",
        "features", "B(CP)D", "BSD-3 (braindecode re-host; upstream huggingface eegdino/EEG-DINO)",
        "TUEG (CBraMod preprocessing, 19 ch, 30 s)", "no", max_chans=19, params_m=4.5, year="MICCAI 2025",
        notes="channel embeddings indexed by ARRAY position (<= 19 channels), not by electrode name.",
    ),
    "signaljepa": FMSpec(
        "signaljepa", "SignalJEPA", "braindecode/signal-jepa", 128, 152, 128, "uV", "positions", "features",
        "B(CP)D", "MIT", "Lee2019 (54-subject MI/ERP/SSVEP, 62 ch) subjects 1-40, unlabeled", "no",
        build={"channel_embedding": "pretrain_aligned"}, lowpass=40.0, params_m=3.5, year="2024",
        min_window_s=1.2, notes="0.5-40 Hz, 128 Hz, uV; conv feature encoder ~1 token/s per channel; uses the "
        "PRETRAINED channel-embedding rows, so channels must be in Lee2019's 62-channel set.",
    ),
    "guetschel2026": FMSpec(
        "guetschel2026", "Guetschel2026", "PierreGtch/eeg-fm-masking_jepa_r9cm_L2", 200, 200, 180, "V",
        "positions", "features", "BCPD", "CC BY 4.0 (code MIT)",
        "openly-licensed subset of the REVE corpus (323 recordings); JEPA, 9-cm x 2-patch block masks "
        "(arXiv:2609.33487)", "no (REVE corpus excludes PhysioNet-MI)", params_m=12.7, year="2026", notes="model scales volts -> uV and median-std-clips internally.",
    ),
    "axon": FMSpec(
        "axon", "AXON", "MannasAI/axon-eeg", 200, 200, 180, "none", "positions", "tokens", "BCPD",
        "Apache-2.0", "masked autoencoding on the TUH EEG corpus (TUEG; model card), arXiv:2609.08788",
        "no (PhysioNet-MI is a downstream eval in the card)", params_m=118.6,
        year="2026", notes="axis-factorised attention; per-channel z-score inside the model.",
    ),
    "steegformer_small": FMSpec(
        "steegformer_small", "STEEGFormer", "braindecode/STEEGFormer-small", 128, 16, 16, "clip500", "positions",
        "features", "B(PC)D", "MIT", "MAE on 11 public BCI datasets (Cho2017, HGD, BNCI2014_001 train, ...) "
        "+ in-house", "no (not listed)", params_m=25.3, year="ICLR 2026", max_window_s=6.0,
        notes="145-slot electrode vocabulary (nearest position for others); uV clipped at +-500.",
    ),
}
# loadable but not benchmarked (see X6 report for why)
EXTRA_SPECS: dict[str, FMSpec] = {
    "pratibha2": FMSpec(
        "pratibha2", "Pratibha2", "braindecode/pratibha2-pretrained", 200, 200, 180, "none", "positions", "tokens",
        "BCPD", "Apache-2.0", "TUH + I-CARE", "no", params_m=92.9, year="2026"),
    "biot_six18": FMSpec(
        "biot_six18", "BIOT", "braindecode/biot-pretrained-six-datasets-18chs", 200, 200, 100, "q95", "interp",
        "tokens", "BCPD", "BSD-3/MIT", "PREST+SHHS then SUPERVISED on CHB-MIT, IIIC, TUAB, TUEV", "no",
        build={"channel_strategy": "spline"}, params_m=3.2, year="NeurIPS 2023"),
}
ALL_SPECS = {**SPECS, **EXTRA_SPECS}


def available_models(include_extra: bool = False) -> list[str]:
    return list(ALL_SPECS if include_extra else SPECS)


def model_info(name: str) -> dict:
    return dataclasses.asdict(_spec(name))


def _spec(name: str) -> FMSpec:
    if name not in ALL_SPECS:
        raise KeyError(f"unknown model {name!r}; available: {available_models(True)}")
    return ALL_SPECS[name]


# --------------------------------------------------------------------------------------
# Preprocessing
# --------------------------------------------------------------------------------------
def _grid_len(n: int, patch: int, step: int) -> int:
    """Longest length <= n that the token grid tiles exactly (0 if n < patch)."""
    if n < patch:
        return 0
    return patch + ((n - patch) // step) * step


def target_n_times(name: str, n_avail: int, window_s: float | None = None) -> int:
    s = _spec(name)
    n = n_avail if window_s is None else min(n_avail, int(round(window_s * s.sfreq)))
    n = min(n, int(round(s.max_window_s * s.sfreq)))
    n_min = max(int(math.ceil(s.min_window_s * s.sfreq)), s.patch)
    g = _grid_len(n, s.patch, s.step)
    return g if g >= n_min else _grid_len(n_min + s.step - 1, s.patch, s.step) or n_min


def _resample(X: np.ndarray, sfreq: float, target: float) -> np.ndarray:
    from scipy.signal import resample_poly

    if abs(sfreq - target) < 1e-9:
        return X
    fr = Fraction(target / sfreq).limit_denominator(1000)
    return resample_poly(X, fr.numerator, fr.denominator, axis=-1).astype(np.float32)


def _scale(X: np.ndarray, how: str) -> np.ndarray:
    X = X.astype(np.float32, copy=False)
    if how == "uV/100":  # LaBraM / CBraMod / EEG-DINO: microvolts / 100
        return X / 100.0
    if how == "mV":  # EEGPT pretraining: volts * 1e3
        return X / 1000.0
    if how in ("uV", "none"):
        return X
    if how == "V":
        return X * 1e-6
    if how == "clip500":  # ST-EEGFormer pretraining loader
        return np.clip(X, -500.0, 500.0)
    if how == "q95":  # BIOT: per-channel 95th percentile of |x|
        return X / (np.quantile(np.abs(X), 0.95, axis=-1, keepdims=True) + 1e-8)
    if how in ("zscore_clip15", "car_zscore"):
        if how == "car_zscore":  # ZUNA upstream: average reference, then per-channel z-score
            X = X - X.mean(axis=1, keepdims=True)
        mu = X.mean(axis=-1, keepdims=True)
        sd = X.std(axis=-1, keepdims=True) + 1e-6
        Z = (X - mu) / sd
        return np.clip(Z, -15, 15) if how == "zscore_clip15" else Z
    raise ValueError(f"unknown scaling {how!r}")


def check_channels(name: str, ch_names: Sequence[str]) -> list[str]:
    """Standardise names and raise ValueError if `name` cannot take these channels."""
    s = _spec(name)
    names = standardize_ch_names(ch_names)
    if s.max_chans is not None and len(names) > s.max_chans:
        raise ValueError(f"{name} accepts at most {s.max_chans} channels (got {len(names)})")
    if s.name == "labram":
        from braindecode.models.labram import _LABRAM_CANONICAL_INDEX

        miss = [n for n in names if n.upper() not in _LABRAM_CANONICAL_INDEX]
        if miss:
            raise ValueError(f"labram has no position embedding for {miss}")
    if s.name == "signaljepa":
        from braindecode.models.signal_jepa import _PRETRAIN_CHS_INFO

        vocab = {c["ch_name"].upper() for c in _PRETRAIN_CHS_INFO}
        miss = [n for n in names if n.upper() not in vocab]
        if miss:
            raise ValueError(f"signaljepa has no pretrained channel embedding for {miss}")
    if s.name == "eegpt":
        vocab = _eegpt_vocab()
        miss = [n for n in names if n.upper() not in vocab]
        untrained = [n for n in names if n.upper() in {"AF7", "AF8", "PO5", "PO6"}]
        if miss:
            raise ValueError(f"eegpt has no channel embedding for {miss}")
        if untrained:
            raise ValueError(f"eegpt embeddings for {untrained} were never trained (not in its 58-ch montage)")
    return names


@functools.lru_cache(maxsize=1)
def _eegpt_vocab() -> set[str]:
    import json

    from huggingface_hub import hf_hub_download

    cfg = json.loads(open(hf_hub_download("braindecode/eegpt-pretrained", "config.json")).read())
    return {c["ch_name"].upper() for c in cfg["chs_info"]}


def supported_channels(name: str, ch_names: Sequence[str]) -> list[str]:
    """The subset of `ch_names` (standardised) that `name` accepts, in input order."""
    keep = []
    for n in standardize_ch_names(ch_names):
        try:
            check_channels(name, keep + [n])
            keep.append(n)
        except ValueError:
            pass
    return keep


def prepare(name: str, X: np.ndarray, sfreq: float, ch_names: Sequence[str],
            window_s: float | None = None) -> tuple[np.ndarray, list[str]]:
    """Channels check, (low-pass,) resample, crop/pad to the token grid, amplitude scaling."""
    s = _spec(name)
    names = check_channels(name, ch_names)
    X = np.asarray(X, dtype=np.float32)
    if X.ndim != 3 or X.shape[1] != len(names):
        raise ValueError(f"X must be [n_trials, {len(names)}, n_times], got {X.shape}")
    if not np.isfinite(X).all():
        raise ValueError("X contains non-finite values")
    if s.lowpass is not None and s.lowpass < sfreq / 2:
        from scipy.signal import butter, sosfiltfilt

        sos = butter(4, s.lowpass, btype="low", fs=sfreq, output="sos")
        X = sosfiltfilt(sos, X, axis=-1).astype(np.float32)
    X = _resample(X, sfreq, s.sfreq)
    n = target_n_times(name, X.shape[-1], window_s)
    if n <= X.shape[-1]:
        X = X[..., :n]
    else:
        X = np.concatenate([X, np.zeros(X.shape[:-1] + (n - X.shape[-1],), np.float32)], axis=-1)
    return np.ascontiguousarray(_scale(X, s.scaling)), names


# --------------------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=8)
def _load(name: str, names: tuple[str, ...], n_times: int, device: str):
    import braindecode.models as bm
    import torch

    s = _spec(name)
    kw: dict[str, Any] = dict(s.build)
    kw.update(n_times=n_times, sfreq=s.sfreq)
    if s.channels in ("positions", "interp", "vocab"):
        kw["chs_info"] = chs_info(names, s.sfreq)
    elif s.channels == "slots":
        kw["n_chans"] = len(names)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = getattr(bm, s.cls).from_pretrained(s.repo, **kw)
    model.eval().to(device)
    for p in model.parameters():
        p.requires_grad_(False)
    pct = float(model._pretrained_summary()["percent"])
    if pct < 95:
        raise RuntimeError(f"{name}: only {pct:.1f}% of parameters came from {s.repo}")
    model._sdx_loaded_pct = pct
    return model


def load(name: str, ch_names: Sequence[str], n_times: int, device: str = "cpu"):
    """The frozen braindecode model built for this montage and window (cached)."""
    return _load(name, tuple(check_channels(name, ch_names)), int(n_times), device)


def _to_bspd(s: FMSpec, out: dict, n_ch: int):
    t = out[s.tokens_key]
    if s.layout == "BCPD":
        return t
    if s.layout == "BPSD":  # EEGPT: (B, P, summary, D)
        return t.permute(0, 2, 1, 3)
    if s.layout == "BC1D":  # ZUNA: per-channel latents, already time-averaged
        return t.unsqueeze(2)
    if s.layout == "BPD":  # LUNA: (B, P, queries*D) -> one spatial slot
        return t.unsqueeze(1)
    if s.layout == "B(CP)D":  # channel-major flattened
        return t.unflatten(1, (n_ch, -1))
    if s.layout == "B(PC)D":  # time-major flattened (ST-EEGFormer)
        return t.unflatten(1, (-1, n_ch)).permute(0, 2, 1, 3)
    raise ValueError(s.layout)


def _pool(T, how: str):
    if how == "mean":
        return T.mean(dim=(1, 2))
    if how == "concat":
        return T.mean(dim=2).flatten(1)
    if how == "tokens":
        return T
    raise ValueError(f"unknown pooling {how!r} (mean | concat | tokens)")


def embed(name: str, X: np.ndarray, sfreq: float, ch_names: Sequence[str], device: str = "cpu",
          batch_size: int = 32, pooling: str | Iterable[str] = "mean", window_s: float | None = None,
          amp: bool = False) -> np.ndarray | dict[str, np.ndarray]:
    """Frozen embeddings [n_trials, d] (or a dict when `pooling` is a tuple)."""
    import torch

    s = _spec(name)
    Xp, names = prepare(name, X, sfreq, ch_names, window_s)
    model = _load(name, tuple(names), Xp.shape[-1], device)
    poolings = [pooling] if isinstance(pooling, str) else list(pooling)
    fkw = {"ch_names": names} if s.channels == "names" else {}
    outs: dict[str, list[np.ndarray]] = {p: [] for p in poolings}
    with torch.inference_mode():
        for i in range(0, len(Xp), batch_size):
            xb = torch.from_numpy(Xp[i: i + batch_size]).to(device)
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=amp and device.startswith("cuda")):
                out = model(xb, return_features=True, **fkw)
            T = _to_bspd(s, out, len(names)).float()
            for p in poolings:
                outs[p].append(_pool(T, p).cpu().numpy())
    res = {p: np.concatenate(v).astype(np.float32) for p, v in outs.items()}
    return res[poolings[0]] if isinstance(pooling, str) else res


# --------------------------------------------------------------------------------------
# Fine-tuning hook (cheap; not part of the frozen benchmark)
# --------------------------------------------------------------------------------------
class Finetuned:
    def __init__(self, name, model, head, names, n_times, sfreq_in, pooling, fkw, device):
        self.name, self.model, self.head, self.names = name, model, head, names
        self.n_times, self.sfreq_in, self.pooling, self.fkw, self.device = n_times, sfreq_in, pooling, fkw, device

    def predict_proba(self, X: np.ndarray, batch_size: int = 64) -> np.ndarray:
        import torch

        Xp, _ = prepare(self.name, X, self.sfreq_in, self.names)
        self.model.eval(), self.head.eval()
        out = []
        with torch.inference_mode():
            for i in range(0, len(Xp), batch_size):
                xb = torch.from_numpy(Xp[i: i + batch_size]).to(self.device)
                z = _pool(_to_bspd(_spec(self.name), self.model(xb, return_features=True, **self.fkw),
                                   len(self.names)), self.pooling)
                out.append(torch.softmax(self.head(z.float()), -1).cpu().numpy())
        return np.concatenate(out)


def finetune(name: str, X: np.ndarray, y: np.ndarray, sfreq: float, ch_names: Sequence[str],
             X_val: np.ndarray | None = None, y_val: np.ndarray | None = None, mode: str = "head",
             pooling: str = "mean", epochs: int = 50, lr: float = 1e-3, encoder_lr_scale: float = 0.1,
             weight_decay: float = 1e-2, batch_size: int = 32, device: str = "cpu", patience: int = 8,
             seed: int = 0) -> Finetuned:
    """Train a linear head ("head") or head + encoder ("full", encoder lr x `encoder_lr_scale`).

    Early stopping on (X_val, y_val) log-loss: pass a BLOCKED validation split (other runs or
    sessions), never random epochs. Returns an object with predict_proba(X).
    """
    import copy

    import torch

    torch.manual_seed(seed)
    s = _spec(name)
    Xp, names = prepare(name, X, sfreq, ch_names)
    base = _load(name, tuple(names), Xp.shape[-1], device)
    model = copy.deepcopy(base) if mode == "full" else base
    fkw = {"ch_names": names} if s.channels == "names" else {}
    classes = np.unique(y)
    yi = np.searchsorted(classes, y)
    with torch.inference_mode():
        d = _pool(_to_bspd(s, model(torch.from_numpy(Xp[:2]).to(device), return_features=True, **fkw),
                           len(names)), pooling).shape[-1]
    head = torch.nn.Sequential(torch.nn.LayerNorm(d), torch.nn.Linear(d, len(classes))).to(device)
    groups = [{"params": head.parameters(), "lr": lr}]
    if mode == "full":
        for p in model.parameters():
            p.requires_grad_(True)
        groups.append({"params": [p for p in model.parameters()], "lr": lr * encoder_lr_scale})
    elif mode != "head":
        raise ValueError("mode must be 'head' or 'full'")
    opt = torch.optim.AdamW(groups, weight_decay=weight_decay)
    Xt, yt = torch.from_numpy(Xp), torch.from_numpy(yi).long()
    if X_val is not None:
        Xv, _ = prepare(name, X_val, sfreq, ch_names)
        Xv, yv = torch.from_numpy(Xv), torch.from_numpy(np.searchsorted(classes, y_val)).long()
    best, best_state, bad = np.inf, None, 0
    lossf = torch.nn.CrossEntropyLoss()

    def enc(xb, train):
        model.train(train and mode == "full")
        ctx = torch.enable_grad() if (train and mode == "full") else torch.no_grad()
        with ctx:
            return _pool(_to_bspd(s, model(xb, return_features=True, **fkw), len(names)), pooling).float()

    def enc_all(Xa):  # frozen features, computed once (head mode)
        return torch.cat([enc(Xa[i: i + 64].to(device), False) for i in range(0, len(Xa), 64)])

    if mode == "head":  # encoder frozen: embed once, then train only the head
        Xt = enc_all(Xt)
        if X_val is not None:
            Xv = enc_all(Xv)

    def fwd(xb, train):
        return head(xb.to(device) if mode == "head" else enc(xb.to(device), train))

    for _ep in range(epochs):
        perm = torch.randperm(len(Xt))
        head.train()
        for i in range(0, len(perm), batch_size):
            idx = perm[i: i + batch_size]
            loss = lossf(fwd(Xt[idx], True), yt[idx].to(device))
            opt.zero_grad()
            loss.backward()
            opt.step()
        if X_val is not None:
            head.eval()
            with torch.no_grad():
                vl = float(lossf(torch.cat([fwd(Xv[i: i + 64], False) for i in range(0, len(Xv), 64)]),
                                 yv.to(device)))
            if vl < best - 1e-4:
                best, bad = vl, 0
                best_state = (copy.deepcopy(head.state_dict()),
                              copy.deepcopy(model.state_dict()) if mode == "full" else None)
            else:
                bad += 1
                if bad >= patience:
                    break
    if best_state is not None:
        head.load_state_dict(best_state[0])
        if best_state[1] is not None:
            model.load_state_dict(best_state[1])
    for p in model.parameters():
        p.requires_grad_(False)
    ft = Finetuned(name, model, head, names, Xp.shape[-1], sfreq, pooling, fkw, device)
    ft.classes_ = classes
    return ft


__all__ = ["available_models", "model_info", "standardize_ch_names", "chs_info", "check_channels",
           "supported_channels", "prepare",
           "target_n_times", "load", "embed", "finetune", "SPECS", "EXTRA_SPECS"]
