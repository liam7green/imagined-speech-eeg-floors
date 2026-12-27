import numpy as np
import pandas as pd
import pytest

from sdx import splits
from sdx.tests.synth import make_trials


def _all_valid(trials, folds):
    for tr, te, info in folds:
        splits.check_split(trials, tr, te)
        assert set(tr).isdisjoint(te)


def test_leave_one_run_out_composite_key():
    t = make_trials(n_sessions=2, n_runs=3, n_per_run=8, classes=("a", "b"))
    folds = splits.leave_one_run_out(t)
    assert len(folds) == 6  # run labels repeat across sessions: (session, run) is the unit
    _all_valid(t, folds)
    tested = np.concatenate([te for _, te, _ in folds])
    assert sorted(tested) == list(range(len(t)))
    for tr, te, info in folds:
        key = t.iloc[te][["session", "run"]].drop_duplicates()
        assert len(key) == 1


def test_cross_session_and_subject():
    t = make_trials(n_subjects=2, n_sessions=2, n_runs=2, n_per_run=8, classes=("a", "b"))
    folds = splits.cross_session(t)
    assert len(folds) == 4
    _all_valid(t, folds)
    with pytest.raises(ValueError):
        splits.cross_session(t[t.session == "ses-1"])
    xs = splits.cross_subject(t)
    assert len(xs) == 2
    _all_valid(t, xs)
    with pytest.raises(ValueError):
        splits.cross_subject(t[t.subject == "S01"])


def test_contiguous_kfold_blocks_and_gap():
    t = make_trials(n_sessions=2, n_runs=2, n_per_run=20, classes=("a", "b"))
    folds = splits.contiguous_kfold(t, n_splits=4)
    _all_valid(t, folds)
    order = splits.chronological_order(t)
    pos = np.empty(len(t), int)
    pos[order] = np.arange(len(t))
    for tr, te, _ in folds:
        p = np.sort(pos[te])
        assert np.all(np.diff(p) == 1), "test block must be contiguous in time"
    tested = np.concatenate([te for _, te, _ in folds])
    assert sorted(tested) == list(range(len(t)))
    gap = splits.contiguous_kfold(t, n_splits=4, gap=5)
    for (tr0, te0, _), (tr1, te1, info) in zip(folds, gap):
        assert np.array_equal(te0, te1)
        removed = np.setdiff1d(tr0, tr1)
        assert len(removed) == info["n_gap_removed"] > 0
        # removed rows are the temporal neighbours of the test block
        d = np.min(np.abs(pos[removed][:, None] - pos[te1][None, :]), axis=1)
        assert d.max() <= 5


def test_groups_kept_together_everywhere():
    t = make_trials(n_runs=4, n_per_run=12, classes=("a", "b", "c"))
    # stage-epochs: every parent trial has 3 epochs (perceive / imagine / speak), adjacent in time
    t3 = pd.concat([t.assign(condition=c, order_in_session=t.order_in_session * 3 + i,
                             trial_uid=t.trial_uid + f"/{c}", trial_group=t.trial_uid)
                    for i, c in enumerate(["perceived", "imagined", "overt"])], ignore_index=True)
    for folds in (splits.leave_one_run_out(t3), splits.contiguous_kfold(t3, 5), splits.leaky_random_kfold(t3, 5),
                  splits.contiguous_kfold(t3, 5, gap=2)):
        _all_valid(t3, folds)
        for tr, te, _ in folds:
            assert set(t3.trial_group.iloc[tr]).isdisjoint(set(t3.trial_group.iloc[te]))


def test_group_spanning_runs_is_dropped_from_train():
    t = make_trials(n_runs=2, n_per_run=4, classes=("a", "b"))
    t["trial_group"] = t["trial_uid"]
    t.loc[4, "trial_group"] = t.loc[0, "trial_group"]  # same parent trial in run-1 and run-2
    folds = splits.leave_one_run_out(t)
    _all_valid(t, folds)
    assert folds[0][2]["n_group_overlap_dropped"] == 1


def test_check_split_catches_violations():
    t = make_trials(n_runs=2, n_per_run=4, classes=("a", "b"))
    with pytest.raises(splits.SplitError):
        splits.check_split(t, [0, 1, 2], [2, 3])  # shared row
    t2 = t.copy()
    t2.loc[1, "trial_uid"] = t2.loc[0, "trial_uid"]
    with pytest.raises(splits.SplitError):
        splits.check_split(t2, [0], [1])  # shared trial_uid
    t3 = t.copy()
    t3["trial_group"] = "g" + (t3.index // 2).astype(str)
    with pytest.raises(splits.SplitError):
        splits.check_split(t3, [0], [1])  # shared trial_group
    with pytest.raises(splits.SplitError):
        splits.check_split(t, [], [1])
    d = splits.check_split(t, [0, 1, 2, 3], [4, 5, 6, 7])
    assert d["n_train"] == 4 and d["n_test"] == 4 and "train_counts" in d
    d2 = splits.check_split(t, np.flatnonzero(t.label == "a"), np.flatnonzero(t.label == "b"))
    assert d2["classes_missing_in_train"] == ["b"]


def test_leaky_random_kfold_is_marked():
    t = make_trials(n_runs=2, n_per_run=10, classes=("a", "b"))
    folds = splits.leaky_random_kfold(t, 5, seed=1)
    assert all("warning" in info for *_, info in folds)
    _all_valid(t, folds)
