import numpy as np
import pytest

from sdx import confounds, decoders, evaluate, splits
from sdx.tests.synth import add_drift, make_epochs, make_trials

SF = 125.0


def _y(t):
    return np.array([ord(c) - ord("a") for c in t.label])


@pytest.fixture(scope="module")
def drift_task():
    # 4 runs x 40 trials, labels in 10-trial blocks (block order random per run), no class signal;
    # a slow per-channel gain drift (periods 30-120 trials) makes temporal neighbours look alike.
    t = make_trials(n_runs=4, n_per_run=40, order="blocked", block_len=10, seed=5)
    y = _y(t)
    X = make_epochs(y, n_channels=32, sfreq=SF, tmin=0.0, tmax=2.0, seed=6)
    return t, y, add_drift(X, t, seed=7, kind="slow", amp=0.6), X


def test_drift_confound_leaky_vs_proper_splits(drift_task):
    t, y, Xd, Xclean = drift_task
    fixed = decoders.decoder_factory("bandpower_lr", SF, alphas=(1.0,), calibrate=False)
    res = {}
    plans = {
        "leaky": splits.leaky_random_kfold(t, 5, seed=0),
        "loro": splits.leave_one_run_out(t),
        "contig4": splits.contiguous_kfold(t, 4),
        "contig5_gap": splits.contiguous_kfold(t, 5, gap=10),
    }
    for k, folds in plans.items():
        res[k] = evaluate.pooled_scores(evaluate.cross_validate(fixed, Xd, y, t, folds, n_classes=4)[1])
    print({k: (round(v["bal_acc"], 3), round(v["info_bits"], 3)) for k, v in res.items()})
    assert res["leaky"]["bal_acc"] > 0.45 and res["leaky"]["info_bits"] > 0.2  # drift + blocked labels look "decodable"
    for k in ("loro", "contig4", "contig5_gap"):
        assert res[k]["bal_acc"] < 0.35 and res[k]["info_bits"] < 0.05, k
    # default decoder (inner contiguous CV + temperature) on proper splits: no information
    dflt = decoders.decoder_factory("bandpower_lr", SF)
    r = evaluate.pooled_scores(evaluate.cross_validate(dflt, Xd, y, t, plans["loro"], n_classes=4)[1])
    assert r["info_bits"] < 0.05
    # without drift the leak disappears: leakage needs a slow confound
    c = evaluate.pooled_scores(evaluate.cross_validate(fixed, Xclean, y, t, plans["leaky"], n_classes=4)[1])
    assert c["bal_acc"] < 0.4


def test_timing_only_features_flag_fixed_label_order():
    fac = decoders.decoder_factory("flat_lr")
    t_fixed = make_trials(n_runs=5, n_per_run=40, order="blocked", block_len=10, fixed_block_order=True, seed=1)
    F = confounds.timing_only_features(t_fixed).to_numpy()
    r_fixed = evaluate.pooled_scores(evaluate.cross_validate(fac, F, _y(t_fixed), t_fixed, splits.leave_one_run_out(t_fixed), n_classes=4)[1])
    t_rand = make_trials(n_runs=5, n_per_run=40, order="random", seed=2)
    F2 = confounds.timing_only_features(t_rand).to_numpy()
    r_rand = evaluate.pooled_scores(evaluate.cross_validate(fac, F2, _y(t_rand), t_rand, splits.leave_one_run_out(t_rand), n_classes=4)[1])
    print("timing-only", r_fixed["bal_acc"], r_rand["bal_acc"])
    assert r_fixed["bal_acc"] > 0.6  # same label sequence every run: timing predicts the label
    assert r_rand["bal_acc"] < 0.4 and r_rand["info_bits"] < 0.05
    cols = list(confounds.timing_only_features(t_rand).columns)
    assert cols == ["order_in_session", "session_index", "run_index", "trial_in_run", "onset_s", "relative_position"]


def test_feature_primitives():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(10, 3, 250))
    F, names = confounds.logpower_features(X, 125.0, return_names=True)
    assert F.shape == (10, 12) and names[:2] == ["ch0_theta", "ch0_alpha"]
    assert confounds.logpower_features(X, 50.0).shape == (10, 9)  # low-gamma dropped below Nyquist
    t = np.arange(500) / 250.0
    Xh = rng.normal(size=(20, 2, 500))
    Xh[10:, 0] += 3 * np.sin(2 * np.pi * 70 * t)  # EMG-like 70 Hz in half the trials
    hp = confounds.highfreq_power(Xh, 250.0)
    assert hp.shape == (20, 2) and hp[10:, 0].min() > hp[:10, 0].max()
    with pytest.raises(ValueError):
        confounds.highfreq_power(Xh, 100.0)
    Xc, tc = confounds.crop(X, -0.5 + np.arange(250) / 125.0, (0.0, 1.0))
    assert Xc.shape[-1] == 125 and tc[0] >= 0
