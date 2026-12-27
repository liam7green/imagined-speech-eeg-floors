"""sdx: shared library for the imagined-speech decoding research program.

Modules (see sdx/README.md for the API and the evaluation rules)
- paths      storage locations on the Modal volume
- schema     standardized dataset contract (StdWriter, validate_std, load_trials, load_X)
- data       select trials, load epochs (picks, filter, resample, crop), encode labels
- montage    10-05 mapping (pick_std, nearest_std_labels), channel subsets, nested channel
             selection, 8-channel consumer headset emulation (emulate_eeg8, load_emulated)
- splits     leakage-safe CV splits (cross_session, leave_one_run_out, contiguous_kfold, ...)
- metrics    scores in bits (info_bits vs training prior), ITR, MI, fusion, temperature
- stats      blocked permutation tests, subject-level bootstrap / sign-flip, paired bits
- decoders   make_decoder(name, sfreq): prior, bandpower_lr, riemann_ts_lr, fb_riemann_ts_lr,
             csp_lda, erp_slda, xdawn_ts_lr, shallow_net, eegnet, flat_lr
- confounds  log band power, high-frequency (EMG) power, timing-only features, cropping
- evaluate   cross_validate with check_split on every fold, pooled scores
- results    standard records, write/collect under /vol/results/<experiment>/
- tests      pytest suite + synthetic generators (sdx.tests.synth); run cloud/test_sdx.py
"""
