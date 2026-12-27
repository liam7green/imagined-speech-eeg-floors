import time

import numpy as np
import pytest
from sklearn.base import clone

from sdx import decoders, evaluate, splits, stats
from sdx.tests.synth import make_epochs, make_trials

SF = 125.0
NETS = {"shallow_net": dict(max_epochs=60, patience=12), "eegnet": dict(max_epochs=100, patience=25)}
ALL = ["bandpower_lr", "riemann_ts_lr", "fb_riemann_ts_lr", "csp_lda", "erp_slda", "xdawn_ts_lr", "shallow_net", "eegnet"]


@pytest.fixture(scope="module")
def task():
    t = make_trials(n_runs=4, n_per_run=40, seed=11)
    y = np.array([ord(c) - ord("a") for c in t.label])
    Xs = make_epochs(y, n_channels=8, sfreq=SF, induced=12.0, evoked=12.0, seed=1)
    Xn = make_epochs(y, n_channels=8, sfreq=SF, seed=2)
    return t, y, Xs, Xn, splits.leave_one_run_out(t)


@pytest.mark.parametrize("name", ALL)
def test_signal_beats_chance_and_noise_is_null(task, name):
    t, y, Xs, Xn, folds = task
    fac = decoders.decoder_factory(name, SF, **NETS.get(name, {}))
    t0 = time.time()
    _, ps = evaluate.cross_validate(fac, Xs, y, t, folds, n_classes=4)
    _, pn = evaluate.cross_validate(fac, Xn, y, t, folds, n_classes=4)
    sig, noi = evaluate.pooled_scores(ps), evaluate.pooled_scores(pn)
    pb = stats.paired_bits(evaluate.proba_matrix(pn), evaluate.proba_matrix(pn, "prior_"), pn["y_true"].to_numpy(), n_boot=2000)
    print(f"{name}: {time.time() - t0:.1f}s signal bal_acc={sig['bal_acc']:.3f} info={sig['info_bits']:.3f} | "
          f"noise bal_acc={noi['bal_acc']:.3f} info={noi['info_bits']:.4f} CI=[{pb['ci_low']:.4f}, {pb['ci_high']:.4f}]")
    net = name in NETS
    assert sig["bal_acc"] > (0.35 if net else 0.45)
    assert sig["info_bits"] > (0.0 if net else 0.1)
    assert noi["bal_acc"] < 0.40
    assert pb["ci_low"] <= 0.0  # no false-positive information on noise
    assert noi["info_bits"] > -0.15  # and no harmful overconfidence


def test_prior_decoder_has_zero_info(task):
    t, y, Xs, _, folds = task
    recs, preds = evaluate.cross_validate(decoders.decoder_factory("prior"), Xs, y, t, folds, n_classes=4)
    assert all(abs(r["info_bits"]) < 1e-12 for r in recs)
    assert abs(evaluate.pooled_scores(preds)["info_bits"]) < 1e-12


def test_missing_class_and_column_expansion(task):
    t, y, Xs, _, _ = task
    tr = np.flatnonzero((y != 3) & (np.arange(len(y)) < 120))
    te = np.arange(120, 160)
    for name in ("bandpower_lr", "riemann_ts_lr", "csp_lda", "prior"):
        recs, preds = evaluate.cross_validate(decoders.decoder_factory(name, SF), Xs, y, t, [(tr, te, {"fold": 0})], n_classes=4)
        P = evaluate.proba_matrix(preds)
        assert P.shape == (40, 4) and np.allclose(P.sum(1), 1)
        assert recs[0]["train_classes_missing"] == 1
        assert np.allclose(P[:, 3], 1 / (len(tr) + 4))  # unseen class gets its Laplace prior


def test_binary_two_channels_and_flat_features(task):
    t, y, Xs, _, _ = task
    m = y < 2
    Xb, yb, tb = Xs[m][:, :2], y[m], t[m].reset_index(drop=True)
    folds = splits.contiguous_kfold(tb, 4)
    for name in ("bandpower_lr", "riemann_ts_lr", "fb_riemann_ts_lr", "csp_lda", "erp_slda", "xdawn_ts_lr"):
        _, p = evaluate.cross_validate(decoders.decoder_factory(name, SF), Xb, yb, tb, folds, n_classes=2)
        assert evaluate.proba_matrix(p).shape == (len(yb), 2)
    F = Xs.reshape(len(Xs), 8, -1).var(-1)  # [n, f] precomputed features
    _, p = evaluate.cross_validate(decoders.decoder_factory("flat_lr"), F, y, t, splits.leave_one_run_out(t), n_classes=4)
    assert evaluate.pooled_scores(p)["bal_acc"] > 0.3


def test_many_channels_is_fast():
    t = make_trials(n_runs=2, n_per_run=40, classes=("a", "b"), seed=3)
    y = np.array([ord(c) - ord("a") for c in t.label])
    X = make_epochs(y, n_channels=64, sfreq=SF, induced=10.0, seed=5)
    for name in ("riemann_ts_lr", "csp_lda", "xdawn_ts_lr", "bandpower_lr"):
        t0 = time.time()
        est = decoders.make_decoder(name, SF).fit(X[:60], y[:60])
        assert est.predict_proba(X[60:]).shape == (20, 2)
        assert time.time() - t0 < 30, name


def test_clone_determinism_and_selection(task):
    t, y, Xs, _, _ = task
    for name in ALL + ["prior", "flat_lr"]:
        est = decoders.make_decoder(name, SF)
        clone(est)
    a = decoders.make_decoder("shallow_net", SF, max_epochs=5, seed=3).fit(Xs[:100], y[:100]).predict_proba(Xs[100:])
    b = decoders.make_decoder("shallow_net", SF, max_epochs=5, seed=3).fit(Xs[:100], y[:100]).predict_proba(Xs[100:])
    assert np.allclose(a, b)
    sel = decoders.make_decoder("bandpower_lr", SF, select_k=3)
    clone(sel)
    sel.fit(Xs[:120], y[:120])
    assert len(sel.channels_) == 3 and sel.predict_proba(Xs[120:]).shape == (40, 4)
    with pytest.raises(ValueError):
        decoders.make_decoder("nope", SF)
