import json

import numpy as np
import pytest

from sdx import decoders, evaluate, results, splits
from sdx.tests.synth import make_epochs, make_trials


def test_records_roundtrip(tmp_path):
    recs = [results.make_record(experiment="e1", dataset="synth", subject="S01", decoder="prior", fold=i, info_bits=0.0,
                                acc=0.25, extra_list=[1, 2], n_classes=np.int64(4)) for i in range(3)]
    p = results.write_records(recs, "e1", "prior_test", root=tmp_path)
    assert p.exists() and p.with_suffix(".csv").exists()
    df = results.collect("e1", root=tmp_path)
    assert list(df.columns[: len(results.RECORD_COLUMNS)]) == results.RECORD_COLUMNS
    assert len(df) == 3 and (df["code_version"] == results.code_version()).all()
    assert json.loads(df["extra_list"].iloc[0]) == [1, 2] and df["source"].iloc[0] == "prior_test.parquet"
    with pytest.raises(ValueError):
        results.write_records(recs, "e1", "../escape", root=tmp_path)
    assert results.collect("missing", root=tmp_path).empty


def test_code_version_and_predictions(tmp_path):
    v = results.code_version()
    assert len(v) == 12 and int(v, 16) >= 0 and v == results.code_version()
    t = make_trials(n_runs=2, n_per_run=8, classes=("a", "b"))
    y = np.array([ord(c) - ord("a") for c in t.label])
    X = make_epochs(y, n_channels=4, seed=1)
    recs, preds = evaluate.cross_validate(decoders.decoder_factory("prior"), X, y, t, splits.leave_one_run_out(t), n_classes=2, classes=["a", "b"])
    results.write_records(results.records_from_cv(recs, experiment="e2", dataset="synth", decoder="prior"), "e2", "prior", root=tmp_path)
    results.write_predictions(preds, "e2", "prior", root=tmp_path, decoder="prior")
    pr = results.collect("e2", root=tmp_path, predictions=True)
    assert {"trial_uid", "fold", "y_true", "p_0", "p_1", "prior_0", "decoder", "classes"} <= set(pr.columns)
    assert json.loads(pr["classes"].iloc[0]) == ["a", "b"]
    rec = results.collect("e2", root=tmp_path)
    assert set(rec["split"]) == {"leave_one_run_out"} and len(rec) == 2
