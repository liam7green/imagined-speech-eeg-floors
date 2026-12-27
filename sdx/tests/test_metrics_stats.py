import math

import numpy as np
import pytest

from sdx import metrics, stats
from sdx.decoders import contiguous_folds  # noqa: F401  (import check)
from sdx.splits import leave_one_run_out
from sdx.tests.synth import make_trials


def test_prior_and_scores_basics():
    pr = metrics.prior_from_labels([0, 0, 1], 3, alpha=1)
    assert np.allclose(pr, [3 / 6, 2 / 6, 1 / 6])
    y = np.array([0, 1, 2, 2])
    s = metrics.scores(y, np.tile(pr, (4, 1)), pr)
    assert abs(s["info_bits"]) < 1e-12 and s["n"] == 4
    P = np.eye(3)[y] * 0.97 + 0.01
    s2 = metrics.scores(y, P, pr)
    assert s2["acc"] == 1.0 and s2["bal_acc"] == 1.0 and s2["info_bits"] > 1.0 and s2["top2"] == 1.0
    assert s2["prior_ce_bits"] == pytest.approx(np.mean(-np.log2(pr[y])))


def test_expand_proba_reproduces_prior():
    ytr = np.array([0, 0, 1, 1, 1])
    K = 3
    pr = metrics.prior_from_labels(ytr, K)
    seen = metrics.prior_from_labels(ytr, 2)  # prior decoder over seen classes only
    full = metrics.expand_proba(np.tile(seen, (2, 1)), [0, 1], K, pr)
    assert np.allclose(full, np.tile(pr, (2, 1)))
    assert np.allclose(full.sum(1), 1)


def test_itr_bits_mi():
    assert metrics.itr_wolpaw(1.0, 4) == pytest.approx(2.0)
    assert metrics.itr_wolpaw(0.25, 4) == 0.0
    assert metrics.itr_wolpaw(0.5, 2) == 0.0
    assert metrics.itr_wolpaw(0.75, 2) == pytest.approx(1 + 0.75 * math.log2(0.75) + 0.25 * math.log2(0.25))
    assert metrics.bits_per_min(0.5, 6.0) == pytest.approx(5.0)
    y = np.repeat(np.arange(4), 50)
    assert metrics.plugin_mi_bits(y, y, 4, bias_correct=False) == pytest.approx(2.0)
    rng = np.random.default_rng(0)
    mis = [metrics.plugin_mi_bits(y, rng.integers(0, 4, len(y)), 4) for _ in range(200)]
    assert abs(np.mean(mis)) < 0.01  # bias-corrected MI of independent labels ~ 0


def test_fuse_trials_naive_bayes():
    P = np.array([[0.6, 0.4]])
    out = metrics.fuse_trials([P, P, P], np.array([0.5, 0.5]))
    assert out[0, 0] == pytest.approx(0.6**3 / (0.6**3 + 0.4**3))
    # with a non-uniform prior, the prior is counted once
    pr = np.array([0.8, 0.2])
    out2 = metrics.fuse_trials([pr[None, :], pr[None, :]], pr)
    assert np.allclose(out2, pr[None, :])


def test_temperature_recovers_scale():
    rng = np.random.default_rng(1)
    z = rng.normal(size=(3000, 4)) * 2.0
    y = np.array([rng.choice(4, p=metrics.softmax(r)) for r in z])
    assert metrics.fit_temperature(z, y) == pytest.approx(1.0, abs=0.12)
    assert metrics.fit_temperature(3 * z, y) == pytest.approx(3.0, rel=0.12)


def test_ece_perfectly_calibrated_is_small():
    rng = np.random.default_rng(2)
    p = rng.uniform(0.5, 1.0, 20000)
    y = (rng.uniform(size=p.size) > p).astype(int)  # class 0 with probability p
    P = np.c_[p, 1 - p]
    assert metrics.ece_score(y, P) < 0.02


def test_binomial_holm_bh():
    assert stats.binomial_p(7, 10, 0.5) == pytest.approx(0.171875)
    assert stats.binomial_p(0, 10, 0.3) == 1.0
    assert stats.binomial_p(11, 10, 0.3) == 0.0
    from scipy.stats import binomtest

    assert stats.binomial_p(37, 100, 0.25) == pytest.approx(binomtest(37, 100, 0.25, alternative="greater").pvalue, rel=1e-9)
    assert np.allclose(stats.holm([0.01, 0.04, 0.03, 0.5]), [0.04, 0.09, 0.09, 0.5])
    from statsmodels.stats.multitest import multipletests

    p = np.random.default_rng(3).uniform(size=25) ** 2
    assert np.allclose(stats.bh_fdr(p), multipletests(p, method="fdr_bh")[1])
    assert np.allclose(stats.holm(p), multipletests(p, method="holm")[1])


def test_subject_level_summary():
    v = np.array([0.05, 0.1, 0.02, 0.08, 0.12, 0.07])
    s = stats.subject_level(v, n_boot=4000)
    assert s["n"] == 6 and s["mean"] == pytest.approx(v.mean())
    assert s["ci_low"] < s["mean"] < s["ci_high"]
    assert s["p_signflip"] == pytest.approx(1 / 64)  # all positive: only the identity is as extreme
    assert s["upper95"] >= max(s["upper95_t"], s["upper95_boot"]) - 1e-12
    null = stats.subject_level(np.array([0.01, -0.02, 0.015, -0.01, 0.0, -0.005]), n_boot=4000)
    assert null["p_signflip"] > 0.2 and null["ci_low"] < 0 < null["ci_high"]
    big = stats.subject_level(np.random.default_rng(4).normal(0.1, 0.05, 30), n_boot=2000)
    assert big["p_signflip"] < 0.01


def test_paired_bits_and_bootstrap():
    rng = np.random.default_rng(5)
    y = rng.integers(0, 2, 400)
    Pa = np.where(np.eye(2)[y] == 1, 0.7, 0.3)
    Pb = np.full((400, 2), 0.5)
    pb = stats.paired_bits(Pa, Pb, y, n_boot=2000)
    assert pb["mean"] == pytest.approx(np.log2(0.7 / 0.5))
    assert pb["ci_low"] <= pb["mean"] <= pb["ci_high"]
    pc = stats.paired_bits(Pa, np.array([0.5, 0.5]), y, n_boot=2000, clusters=np.arange(400) // 40)
    assert pc["n_clusters"] == 10 and pc["mean"] == pytest.approx(pb["mean"])


def _nearest_centroid(Xtr, ytr, Xte):
    K = 4
    F, Ft = Xtr.reshape(len(Xtr), -1), Xte.reshape(len(Xte), -1)
    mu = np.stack([F[ytr == k].mean(0) if np.any(ytr == k) else F.mean(0) for k in range(K)])
    d = -((Ft[:, None, :] - mu[None]) ** 2).sum(-1) / F.shape[1]
    return metrics.softmax(4.0 * d)


def test_permutation_pvalues_uniform_under_null():
    t = make_trials(n_runs=4, n_per_run=20)
    y = np.array([ord(c) - ord("a") for c in t.label])
    folds = leave_one_run_out(t)
    ps = []
    for i in range(30):
        X = np.random.default_rng(100 + i).normal(size=(len(t), 6, 1))
        res = stats.permutation_test(_nearest_centroid, X, y, t, folds, n_perm=19, seed=i, n_classes=4)
        assert len(res["null"]) == 19 and res["p"] >= 1 / 20
        ps.append(res["p"])
    ps = np.array(ps)
    assert np.sum(ps <= 0.05) <= 5, ps
    assert 0.33 < ps.mean() < 0.67, ps


def test_permutation_detects_signal_and_blocks():
    t = make_trials(n_runs=4, n_per_run=20)
    y = np.array([ord(c) - ord("a") for c in t.label])
    X = np.random.default_rng(0).normal(size=(len(t), 6, 1))
    X[np.arange(len(t)), y, 0] += 2.0
    res = stats.permutation_test(_nearest_centroid, X, y, t, leave_one_run_out(t), n_perm=19, seed=0)
    assert res["p"] == pytest.approx(1 / 20) and res["observed"] > 0.3
    # within-run permutation preserves each run's label multiset
    blocks = stats.block_ids(t, "run")
    yp = stats.permute_labels(y, blocks, None, np.random.default_rng(1))
    for b in np.unique(blocks):
        m = blocks == b
        assert sorted(yp[m]) == sorted(y[m])
    assert not np.array_equal(yp, y)
    res_ce = stats.permutation_test(_nearest_centroid, X, y, t, leave_one_run_out(t), n_perm=9, metric="ce_bits", seed=0)
    assert res_ce["observed"] < np.min(res_ce["null"])  # lower CE than every permutation


def test_fast_test_label_permutation_uniform():
    rng = np.random.default_rng(7)
    ps = []
    for i in range(200):
        y = rng.integers(0, 3, 60)
        P = rng.dirichlet(np.ones(3), 60)
        ps.append(stats.test_label_permutation(y, P, np.full(3, 1 / 3), n_perm=99, seed=i)["p"])
    ps = np.array(ps)
    assert 0.0 <= np.mean(ps <= 0.05) <= 0.1
    assert 0.42 < ps.mean() < 0.58
