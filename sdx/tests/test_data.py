import numpy as np
import pytest

from sdx import data
from sdx.tests.synth import make_trials, std_meta, write_std

CH = ["Fz", "FC5", "FC6", "C3", "Cz", "C4", "Pz", "Oz", "HEOG", "EMG1"]
TYPES = ["eeg"] * 8 + ["eog", "emg"]
STD = ["Fz", "FC5", "FC6", "C3", "Cz", "C4", "Pz", "Oz", None, None]
SF, TMIN, T = 250.0, -0.5, 750


@pytest.fixture
def dataset(tmp_path):
    t = make_trials(n_subjects=2, n_sessions=2, n_runs=2, n_per_run=8, classes=("a", "b"), seed=3)
    t.loc[3, "bad"] = True
    rng = np.random.default_rng(0)
    times = TMIN + np.arange(T) / SF
    Xs = {}
    for s in t.subject.unique():
        n = int((t.subject == s).sum())
        X = rng.normal(0, 5, size=(n, len(CH), T))
        X[:, 3, :] += 20 * np.sin(2 * np.pi * 5 * times) + 20 * np.sin(2 * np.pi * 40 * times)
        X[:, 0, :] = np.arange(n)[:, None] + 1000.0 * (s == "S02")  # encodes (subject, row)
        Xs[s] = X.astype(np.float32)
    meta = std_meta(CH, TYPES, STD, SF, TMIN, T)
    return write_std(tmp_path, "toy", t, Xs, meta), t


def test_select_filters_sort_and_defaults(dataset):
    d, t = dataset
    sel = data.select(d)
    assert len(sel) == len(t) - 1 and not sel["bad"].any()
    assert list(sel.index) == list(range(len(sel)))
    assert {"trial_group", "condition_native"} <= set(sel.columns)
    assert (sel["trial_group"] == sel["trial_uid"]).all()
    assert len(data.select(d, include_bad=True)) == len(t)
    s1 = data.select(d, subjects="S01", labels=["a"])
    assert set(s1.subject) == {"S01"} and set(s1.label) == {"a"}
    for _, g in sel.groupby(["subject", "session"]):
        assert g["order_in_session"].is_monotonic_increasing


def test_load_epochs_preserves_trial_order(dataset):
    d, _ = dataset
    sel = data.select(d, subjects=["S02", "S01"])
    shuffled = sel.sample(frac=1.0, random_state=1).reset_index(drop=True)
    X, info = data.load_epochs(d, shuffled, picks=["Fz"])
    expect = shuffled["row"].to_numpy() + 1000.0 * (shuffled["subject"] == "S02").to_numpy()
    assert np.allclose(X[:, 0, 0], expect)
    assert X.dtype == np.float32 and info["ch_names"] == ["Fz"]
    assert info["trial_uid"] == shuffled["trial_uid"].tolist()


def test_picks(dataset):
    d, _ = dataset
    sel = data.select(d, subjects="S01")
    X, info = data.load_epochs(d, sel)  # default = EEG only
    assert info["ch_names"] == CH[:8] and X.shape[1] == 8
    assert data.load_epochs(d, sel, picks="eog")[1]["ch_names"] == ["HEOG"]
    assert data.load_epochs(d, sel, picks=["std:C3", "Cz", "emg"])[1]["ch_names"] == ["C3", "Cz", "EMG1"]
    with pytest.raises(ValueError):
        data.load_epochs(d, sel, picks=["Cz", "Cz"])
    with pytest.raises(ValueError):
        data.load_epochs(d, sel, picks=["std:O1"])  # no channel within 20 mm of O1


def test_window_band_resample(dataset):
    d, _ = dataset
    sel = data.select(d, subjects="S01")
    X, info = data.load_epochs(d, sel, picks=["C3"], window="imagery")
    assert X.shape[-1] == 500 and info["times"][0] == pytest.approx(0.5) and info["times"][-1] < 2.5
    Xr, ir = data.load_epochs(d, sel, picks=["C3"], window="imagery", sfreq=125)
    assert Xr.shape[-1] == 250 and ir["sfreq"] == 125.0 and ir["times"][0] == pytest.approx(0.5)
    Xf, _ = data.load_epochs(d, sel, picks=["C3"], window="imagery", band=(1, 20))

    def amp(x, f, sf):
        spec = np.abs(np.fft.rfft(x[:, 0], axis=-1)).mean(0)
        freqs = np.fft.rfftfreq(x.shape[-1], 1 / sf)
        return spec[np.argmin(np.abs(freqs - f))]

    assert amp(Xf, 40, 250) < 0.01 * amp(X, 40, 250)  # 40 Hz removed by the 20 Hz low-pass
    assert amp(Xf, 5, 250) > 0.9 * amp(X, 5, 250)  # 5 Hz kept
    assert amp(Xr, 5, 125) == pytest.approx(amp(X, 5, 250) / 2, rel=0.05)  # same amplitude after resampling
    with pytest.raises(ValueError):
        data.load_epochs(d, sel, window=(-1.0, 0.0))
    with pytest.raises(ValueError):
        data.load_epochs(d, sel, window="nope")


def test_resample_is_antialiased():
    sf = 500.0
    t = np.arange(1500) / sf
    X = np.sin(2 * np.pi * 100 * t)[None, None, :]  # would alias to 25 Hz at 125 Hz without AA
    Y, sf2 = data.resample_epochs(X, sf, 125.0)
    assert sf2 == 125.0 and Y.shape[-1] == 375
    assert np.sqrt(np.mean(Y[..., 50:-50] ** 2)) < 0.01


def test_encode_labels():
    y, cls = data.encode_labels(["b", "a", "c", "a"])
    assert cls == ["a", "b", "c"] and list(y) == [1, 0, 2, 0]
    y2, cls2 = data.encode_labels(["b", "a"], classes=["b", "a", "z"])
    assert cls2 == ["b", "a", "z"] and list(y2) == [0, 1]
    with pytest.raises(ValueError):
        data.encode_labels(["q"], classes=["a"])


def test_crop_slice_half_open():
    sl = data.crop_slice(-0.5, 125.0, 375, (0.5, 2.5))
    assert sl.stop - sl.start == 250
    times = data.epoch_times(-0.5, 125.0, 375)[sl]
    assert times[0] >= 0.5 - 1e-9 and times[-1] < 2.5
