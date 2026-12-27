import numpy as np
import pytest

from sdx import data, montage

LEFT = {"F7", "FC5", "T7", "C3", "CP5"}


def _mne_meta(kind):
    import mne

    mont = mne.channels.make_standard_montage(kind)
    info = mne.create_info(mont.ch_names, 1000.0, "eeg")
    info.set_montage(mont)
    pos = [[float(v) for v in ch["loc"][:3]] for ch in info["chs"]]
    names = list(mont.ch_names)
    return {"ch_names": names, "ch_types": ["eeg"] * len(names), "ch_std": montage.nearest_std_labels(pos), "ch_pos": pos}


@pytest.fixture(scope="module")
def biosemi():
    return _mne_meta("biosemi128")


def test_biosemi128_maps_speech_montage(biosemi):
    labels = montage.EEG8_SPEECH8
    idx, dist = montage.pick_std(biosemi, labels, max_dist_mm=20)
    names = [biosemi["ch_names"][i] for i in idx]
    print(dict(zip(labels, zip(names, np.round(dist, 1)))))
    assert max(dist) <= 20 and len(set(idx)) == len(idx)
    assert names[labels.index("Cz")] == "A1"  # BioSemi ABC layouts put A1 at the vertex
    for lab, i in zip(labels, idx):
        x = biosemi["ch_pos"][i][0]
        assert (x < 0) if lab in LEFT else (x > 0 or lab == "Cz")
    assert names[labels.index("C3")] != "C3"  # BioSemi channel "C3" is not 10-20 C3
    pidx, pdist = montage.pick_std(biosemi, montage.EEG8_PILOT5)
    assert max(pdist) <= 20


def test_biosemi_name_trap_in_resolve_picks(biosemi):
    with pytest.raises(ValueError, match="std:"):
        data.resolve_picks(biosemi, ["C3"])
    assert biosemi["ch_names"][data.resolve_picks(biosemi, ["name:C3"])[0]] == "C3"
    assert data.resolve_picks(biosemi, ["std:C3"]) == montage.pick_std(biosemi, ["C3"])[0]


def test_standard_cap_exact_and_label_only():
    t = montage._template()
    names = ["Fp1", "Fp2", "F7", "F3", "Fz", "F4", "F8", "FC5", "FC1", "FC2", "FC6", "T7", "C3", "Cz", "C4", "T8",
             "CP5", "CP1", "CP2", "CP6", "P7", "P3", "Pz", "P4", "P8", "O1", "Oz", "O2"]
    pos = [t.head[t.lut[n.lower()]].tolist() for n in names]
    meta = {"ch_names": names, "ch_types": ["eeg"] * len(names), "ch_std": names, "ch_pos": pos}
    idx, dist = montage.pick_std(meta, montage.EEG8_SPEECH8)
    assert [names[i] for i in idx] == montage.EEG8_SPEECH8 and max(dist) < 1e-6
    meta_nopos = {"ch_names": [n.upper() for n in names], "ch_types": ["eeg"] * len(names), "ch_std": names}
    idx2, dist2 = montage.pick_std(meta_nopos, ["cz", "C3"])
    assert [names[i] for i in idx2] == ["Cz", "C3"] and max(dist2) == 0.0
    frontal = {"ch_names": names[:7], "ch_types": ["eeg"] * 7, "ch_std": names[:7]}
    with pytest.raises(ValueError, match="O1"):
        montage.pick_std(frontal, ["O1"])
    with pytest.raises(ValueError):
        montage.pick_std(frontal, ["NotALabel"])


def test_nearest_std_labels_roundtrip():
    t = montage._template()
    labs = ["Cz", "FC5", "TP9", "Oz", "AFF1h"]
    pos = [t.head[t.lut[s.lower()]].tolist() for s in labs] + [None]
    out, dist = montage.nearest_std_labels(pos, return_dist=True)
    assert out[:-1] == labs and out[-1] is None and max(dist[:-1]) < 1e-6
    out10 = montage.nearest_std_labels(pos[:-1], labels=montage.std_labels("1010"))
    assert all(montage._RE_1010.match(s) for s in out10)


def test_spread_and_random_subsets(biosemi):
    s8 = montage.spread_subset(biosemi, 8, seed=0)
    s9 = montage.spread_subset(biosemi, 9, seed=0)
    assert s9[:8] == s8 and len(set(s9)) == 9
    idx, D = montage.channel_distances_mm(biosemi)
    pos = {c: i for i, c in enumerate(idx)}

    def min_gap(sub):
        j = [pos[c] for c in sub]
        d = D[np.ix_(j, j)]
        return d[np.triu_indices(len(j), 1)].min()

    rs = montage.random_subsets(biosemi, 8, 20, seed=1)
    assert len(rs) == 20 and len({tuple(r) for r in rs}) == 20 and all(r == sorted(r) and len(r) == 8 for r in rs)
    assert min_gap(s8) > np.mean([min_gap(r) for r in rs]) * 1.5


def test_emulate_eeg8(biosemi):
    rng = np.random.default_rng(0)
    sf, n, T = 500.0, 4, 1500
    t = np.arange(T) / sf
    common = 50.0 * np.sin(2 * np.pi * 7 * t)
    X = rng.normal(0, 10, (n, 128, T)) + common
    names = biosemi["ch_names"]
    Xe, sfo, info = montage.emulate_eeg8(X, sf, names, biosemi, picks_out=montage.EEG8_PILOT5, tmin=-0.5)
    assert sfo == 125.0 and Xe.shape == (n, 5, 375) and Xe.dtype == np.float32
    assert info["ref_channels"] and np.isfinite(info["ref_dist_mm"][0]) and info["ref_channels"][0] not in info["ch_names"]
    assert np.allclose(Xe / 0.128, np.round(Xe / 0.128), atol=1e-3)  # 0.128 uV quantization step
    assert len(info["times"]) == 375 and info["times"][0] == -0.5
    freqs = np.fft.rfftfreq(375, 1 / 125)
    k7 = np.argmin(np.abs(freqs - 7))
    a7 = np.abs(np.fft.rfft(Xe, axis=-1))[..., k7].mean()
    assert a7 < 0.05 * (50 * 375 / 2)  # common-mode 7 Hz removed by the ear re-reference
    Xc = X.copy()
    Xc[0] += 1e5
    Xq, _, iq = montage.emulate_eeg8(Xc, sf, names, biosemi, ref="none", picks_out=["Cz"], highpass=None)
    assert iq["clip_fraction"] > 0 and np.abs(Xq).max() <= 32768 * 0.128 + 1e-6
    Z = np.zeros((20, 128, 2500))
    for color in ("white", "pink"):
        Xn, _, _ = montage.emulate_eeg8(Z, sf, names, biosemi, picks_out=["Cz", "C3"], noise_uv_rms=2.0, noise_color=color, seed=3)
        assert np.sqrt(np.mean(Xn**2)) == pytest.approx(2.0, rel=0.1)
    _, _, ig = montage.emulate_eeg8(Z[:2], sf, names, biosemi, picks_out=["Cz"], gain=24)
    assert ig["lsb_uv"] == pytest.approx(0.064)


def test_emulate_with_mastoid_channel():
    t = montage._template()
    names = ["Cz", "C3", "C4", "FC5", "FC6", "M1", "M2"]
    pos = [t.head[t.lut[s.lower()]].tolist() for s in names]
    meta = {"ch_names": names, "ch_types": ["eeg"] * 5 + ["misc", "misc"], "ch_std": names, "ch_pos": pos}
    X = np.random.default_rng(1).normal(size=(3, 7, 750))
    X[:, :, :] += X[:, 5:6, :]  # everything contains the left-mastoid signal
    Xe, _, info = montage.emulate_eeg8(X, 250.0, names, meta, highpass=None, target_sfreq=250.0)
    assert info["ref_channels"] == ["M1"] and info["ref_dist_mm"][0] < 1.0
    _, _, il = montage.emulate_eeg8(X, 250.0, names, meta, ref="linked_ears", target_sfreq=250.0)
    assert sorted(il["ref_channels"]) == ["M1", "M2"] and set(il["ch_names"]) == set(names[:5])


def test_select_channels_nested():
    from sdx.tests.synth import make_epochs

    y = np.repeat(np.arange(3), 40)
    X = make_epochs(y, n_channels=12, sfreq=125.0, induced=14.0, signal_channels=[2, 7], seed=4)
    for method in ("fisher", "univariate", "riemann"):
        sel = montage.select_channels_nested(X, y, 2, method=method, sfreq=125.0)
        assert set(sel) == {2, 7}, (method, sel)


def test_explicit_reference_channels_and_load_emulated(tmp_path):
    from sdx.tests.synth import make_trials, std_meta, write_std

    t = montage._template()
    names = ["Cz", "C3", "C4", "FC5", "FC6", "M1", "M2"]
    pos = [t.head[t.lut[s.lower()]].tolist() for s in names]
    meta = {"ch_names": names, "ch_types": ["eeg"] * 5 + ["misc", "misc"], "ch_std": names, "ch_pos": pos}
    X = np.random.default_rng(2).normal(size=(3, 7, 500))
    a, _, ia = montage.emulate_eeg8(X, 250.0, names, meta, ref=["M1", "M2"], highpass=None)
    b, _, ib = montage.emulate_eeg8(X, 250.0, names, meta, ref="linked_ears", highpass=None)
    assert np.allclose(a, b) and ia["ref_channels"] == ["M1", "M2"]
    with pytest.raises(ValueError):
        montage.emulate_eeg8(X, 250.0, names, meta, ref="NOPE")
    # dataset whose real earlobe electrode has no position / ch_std (like EXG1 in ds003626)
    chs = ["FC5", "FC6", "C3", "C4", "Cz", "EAR_L"]
    tr = make_trials(n_runs=1, n_per_run=4, classes=("a", "b"))
    Xd = np.random.default_rng(3).normal(0, 5, size=(4, 6, 750)).astype(np.float32)
    md = std_meta(chs, ["eeg"] * 5 + ["misc"], chs[:5] + [None], 250.0, -0.5, 750)
    d = write_std(tmp_path, "toyear", tr, {"S01": Xd}, md)
    Xe, ie = montage.load_emulated(str(d), tr, labels=montage.EEG8_PILOT5, ref="EAR_L", window=(0.0, 2.0), highpass=None)
    assert ie["ref_channels"] == ["EAR_L"] and Xe.shape == (4, 5, 250)
    from sdx.data import resample_epochs

    manual, _ = resample_epochs(Xd[:, :5].astype(np.float64) - Xd[:, 5:6], 250.0, 125.0)
    assert np.allclose(Xe, manual[..., 63:313], atol=0.128)  # equal up to quantization; first sample >= 0 s is #63
