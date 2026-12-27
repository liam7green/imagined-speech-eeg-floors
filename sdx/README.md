# sdx: shared research library

Library for the imagined-speech EEG program. Code runs in the Modal image (`cloud.common.image`),
and data sits on the volume under `/vol/std/<dataset_id>` (see `sdx/schema.py`). Tests use synthetic
data only:

```bash
cd speech-decoding-paper
PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py                # full pytest suite (53 tests, ~2 min, CPU_M)
PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --k montage    # pytest -k filter
PYTHONPATH=. .venv/bin/modal run cloud/test_sdx.py --smoke ds003626 --ref EXG1  # read-only real-data check
```

## Evaluation rules (non-negotiable)

1. **Ground truth is the instructed label.** Compliance is unknown, so report it that way.
2. **No trial on both sides of a split.** Epochs or crops of one trial, and stage-epochs sharing a
   `trial_group`, stay on one side. `check_split` enforces this on every fold of `cross_validate`.
3. **Headline numbers never use random trial-level CV.** Use `cross_session`,
   `leave_one_run_out`/`leave_one_group_out`, `contiguous_kfold` (optionally with `gap`) or
   `cross_subject`. `leaky_random_kfold` exists only to show leakage: in the test suite, slow
   drift plus blocked labels gives 0.53 balanced accuracy under it and chance under proper splits.
4. **Fit everything inside the training fold.** Scaling, channel selection
   (`select_channels_nested`, `make_decoder(..., select_k=k)`), regularization (inner contiguous
   CV) and calibration (temperature) are fitted on training rows only. Only per-trial, label-free
   transforms (filters, per-trial covariances, band power) are computed on all rows.
5. **Report information in bits.** `info_bits = prior_ce_bits - ce_bits`, where the prior is the
   Laplace-smoothed class prior of the *training fold*. 0 means no better than the base rate.
   Report accuracy too, but never on its own. Use `paired_bits` for model-vs-model differences on
   identical trials.
6. **Measure confounds.** These include EOG/EMG channels, high-frequency power (EMG proxy),
   cue-locked windows, and trial timing (`timing_only_features`), all under the same splits.
7. **Keep null results and failures.** For a null, report `subject_level(...)["upper95"]` as "at
   most X bits/trial". A positive result is a reason to replicate on new days.

## Modules

| module | key API |
|---|---|
| `data` | `select(ds, subjects, conditions, labels, include_bad=False, sessions)` → chronologically sorted trials (RangeIndex, adds `trial_group`, `condition_native`); `load_epochs(ds, trials, picks="eeg", window=None, band=None, sfreq=None)` → `(X float32 [n,ch,t] µV, info)`; `encode_labels(labels, classes=None)`; `resolve_picks`, `filter_epochs`, `resample_epochs`, `crop_epochs`, `sub_meta` |
| `montage` | `EEG8_PILOT5`, `EEG8_SPEECH8`, `EEG8` (hardware constants); `pick_std(meta, labels, max_dist_mm=20)` → `(indices, mm)`; `nearest_std_labels(ch_pos)`; `spread_subset(meta, n, seed)` (nested farthest-point subsets); `random_subsets(meta, n, n_draws, seed)`; `select_channels_nested(X_tr, y_tr, k, method="fisher"/"univariate"/"riemann", sfreq)`; `emulate_eeg8(X, sfreq, ch_names, meta, ref="ear" | channel(s), ...)`; `load_emulated(ds, trials, labels, window, ref)`; `find_ear_proxy` |
| `splits` | `leave_one_group_out(trials, col)`, `leave_one_run_out`, `cross_session`, `cross_subject`, `contiguous_kfold(trials, n_splits=5, gap=0)`, `leaky_random_kfold` (demo only), `check_split(trials, tr, te)` → diagnostics or `SplitError` |
| `metrics` | `scores(y, P, prior)` → acc, bal_acc, top2, ce_bits, prior_ce_bits, info_bits, ece, n; `prior_from_labels`, `clip_probs`, `expand_proba`, `true_class_bits`, `itr_wolpaw`, `bits_per_min`, `plugin_mi_bits`, `fuse_trials`, `fit_temperature`, `apply_temperature`, `confusion` |
| `stats` | `permutation_test(model, X, y, trials, splits, n_perm=200, metric="info_bits", permute_within="run")` (refits, labels shuffled within runs or trial groups, p = (1+#null≥obs)/(1+n_perm)); `test_label_permutation` (fast, no refit); `subject_level(values)` → mean, bootstrap CI, sign-flip p, `upper95`; `paired_bits(P_a, P_b, y, clusters=None)`; `bootstrap_ci`, `binomial_p`, `holm`, `bh_fdr` |
| `decoders` | `make_decoder(name, sfreq, select_k=None, **kw)`, `decoder_factory(...)`; names: `prior, bandpower_lr, riemann_ts_lr, fb_riemann_ts_lr, csp_lda, erp_slda, xdawn_ts_lr, shallow_net, eegnet, flat_lr` |
| `confounds` | `crop`, `logpower_features(X, sfreq, bands)`, `highfreq_power(X, sfreq, (55, 95))`, `timing_only_features(trials)`, `DEFAULT_BANDS`, `psd` |
| `evaluate` | `cross_validate(model, X, y, trials, splits, n_classes)` → `(fold_records, predictions)`; `pooled_scores(predictions)`; `summarize_folds`; `proba_matrix` |
| `results` | `RECORD_COLUMNS`, `make_record`, `records_from_cv`, `write_records(records, experiment, name)` → `/vol/results/<exp>/<name>.parquet` + `.csv`, `write_predictions`, `collect(experiment)`, `code_version()` |
| `tests.synth` | `make_trials`, `make_epochs` (planted induced/evoked class signals), `add_drift` (walk / slow), `write_std` (for simulations and leakage demos) |

## Minimal experiment

```python
from sdx import data, decoders, evaluate, results, splits, stats

ds = "ds003626"
trials = data.select(ds, subjects=["01"], conditions=["imagined"])
X, info = data.load_epochs(ds, trials, picks="eeg", window="imagery", band=(1, 40), sfreq=125)
y, classes = data.encode_labels(trials["label"])
folds = splits.cross_session(trials)                       # or leave_one_run_out / contiguous_kfold
model = decoders.decoder_factory("riemann_ts_lr", info["sfreq"])
recs, preds = evaluate.cross_validate(model, X, y, trials, folds, n_classes=len(classes), classes=classes)
pooled = evaluate.pooled_scores(preds)                     # info_bits vs training-fold priors
perm = stats.permutation_test(model, X, y, trials, folds, n_perm=200, permute_within="run")
results.write_records(results.records_from_cv(recs, experiment="x1", dataset=ds, subject="01",
                      decoder="riemann_ts_lr", montage="all", perm_p=perm["p"], n_perm=200), "x1", "s01_riemann")
results.write_predictions(preds, "x1", "s01_riemann", decoder="riemann_ts_lr")
# in a Modal function: vol.commit()
```

Use `stats.subject_level(per_subject_info_bits)` for the group summary.

## Montage mapping and EEG-8 emulation

- `pick_std` matches requested 10-05 labels to channels by **position**: `meta["ch_pos"]` (MNE head
  coords, metres) or the template position of `meta["ch_std"]`. It never matches on channel
  names, because BioSemi "C3" is not 10-20 C3. In `data.resolve_picks`, use `"std:C3"` or
  `"name:C3"` when a string is ambiguous. Ambiguous bare strings raise an error.
- Spherical template caps (≥ 8 positions on a sphere, e.g. MNE `biosemi128`) are compared in an
  idealized spherical 10-05 frame derived from MNE's `colin27_1005`/`standard_1005`. In that
  frame Cz is the pole and the 10-10 ring is the equator. The resulting BioSemi-128 mapping:
  FC5→D10, FC6→B29, C3→D19, C4→B22, Cz→A1, F7→D7, T7→D23, CP5→D26, all ≤ 6 mm. Other positions
  use head-frame Euclidean distance. Distances are in mm, and the default tolerance is 20 mm.
- **Use a recorded earlobe channel when one exists.** In ds003626, EXG1/EXG2 are the left/right
  earlobes and the data are referenced to their mean. They are typed `misc` without positions, so
  pass `ref="EXG1"` (or `ref=["EXG1", "EXG2"]`). With `ref="ear"`, the library falls back to the
  nearest *positioned* channel to A1/M1/TP9 (D24, about 32 mm from TP9).
- `emulate_eeg8` runs: re-reference (an explicit channel, or the ear proxy reported in
  `info`) → keep
  `picks_out` → anti-alias + resample to 125 Hz → 1 Hz zero-phase high-pass → optional white or
  1/f noise (input-referred, RMS in µV) → 16-bit quantization at 1.536/gain µV per count (0.128 at
  gain 12), clipped at ±32768 counts (±4194 µV). Pass the full, wide epoch and crop afterwards;
  `load_emulated` does this for you.

## Decoders (all `fit(X, y)` / `predict_proba(X)` on [n, ch, t])

- LR models standardize their features and fit an L2 logistic regression. Regularization
  `alpha` (= 1/C, scikit-learn 1.10 API) is chosen from `DEFAULT_ALPHAS` by log-loss in inner
  **contiguous** folds. Then a temperature is fitted on the inner out-of-fold predictions. Pass
  `alphas=(1.0,), calibrate=False` for a fixed model.
- `csp_lda` filters 8–30 Hz by default, then OAS covariance → multiclass CSP (pyriemann, AJD) →
  shrinkage LDA, plus a temperature. `erp_slda` low-passes at 8 Hz, decimates to about 20 Hz and
  uses shrinkage LDA, plus a temperature.
- `shallow_net` (braindecode `ShallowFBCSPNet`) and `eegnet` (braindecode 2.1 `EEGNet`; there is
  no `EEGNetv4`) train with a plain CPU torch loop. Kernels scale with sfreq. They use per-channel
  standardization, AdamW, and early stopping on the last 20% of training rows (contiguous). Best
  weights are restored, a temperature is fitted, and seeds make runs deterministic.
- Decoders treat row order as time, so pass chronologically ordered rows (`data.select` does).
  Classes absent from a training fold get their smoothed prior probability (`expand_proba`).

## Caveats

- Filters inside decoders act on the window you pass. Filtering the full epoch in `load_epochs`
  avoids edge effects.
- `permutation_test` tests association under the chosen split. It cannot rescue a leaky split,
  and it cannot tell brain activity from EMG/EOG.
- The net-temperature is fitted on the same validation block that chose the stopping epoch,
  which is slightly optimistic.
- The EEG-8 model assumes the 1 Hz high-pass happens before quantization and has no DC
  offsets. Gains other than 12 are extrapolated.
