# Code and derived data: imagined-speech EEG detection floors and dataset audits

Code and derived data for the preprint **The loudest signal in imagined-speech EEG is the clock**
(Liam Green, 2026): [paper (PDF)](paper/the_loudest_signal_in_imagined_speech_eeg_is_the_clock.pdf) ·
[project page](https://liam7green.github.io/imagined-speech-eeg-floors/) ·
[archive](https://doi.org/10.5281/zenodo.25771070).

## Layout

No raw recordings are included; all source datasets are public (see below).

| Path | Contents | Paper |
|---|---|---|
| `paper/` | The preprint (PDF, with the supplement). | — |
| `docs/` | Project page (GitHub Pages), built output. | — |
| `site/` | Source for the project page (TypeScript + Vite; `cd site && npm install && npm run build` writes `docs/`). | — |
| `sdx/` | Shared library: dataset loading, leak-safe splits, decoders, calibrated information metrics (bits/trial), permutation statistics, montages, 8-channel headset emulation. Tests in `sdx/tests/`. | Methods |
| `cloud/` | Cloud-compute setup (Modal): container image, storage volume, resource presets. | — |
| `datasets/<name>/` | Ingestion scripts converting each public dataset to the standard format. | Methods |
| `experiments/x1_capacity`, `x2_confounds`, `x6_foundation`, `x7_intent`, `x8_redteam` | Replication and confound analyses on the public imagined-speech datasets. | Results (replication and audits) |
| `experiments/x5_info_budget` | Language-model requirement model (bits/s needed for a given typing rate). | Results (requirement model) |
| `experiments/r2_d5_forward_ceiling` | Forward model: intracranial word responses projected to EEG/MEG layouts. | Results (physical ceiling) |
| `experiments/r2_d3_eeg_potential` | Perceived-speech positive control; planted-signal sensitivity. | Results, Limitations |
| `experiments/p0_step2_detection_floor` | Detection-floor simulation (projected sources in real EEG noise); `bootstrap.py` re-aggregates the saved rows into participant-bootstrap ranges (`results/bootstrap/`). | Results (detection floors); Table 1; Tables S3, S3b |
| `experiments/p0_step4_chisco` | Chisco audit (trigger timing, split leakage, leave-one-day-out decoding); `nested.py` nuisance-vs-EEG nested test; `recheck.py` category clustering of the presentation order and truncated-file check, run locally against OpenNeuro (`results/order_clustering.json`, `results/edf_truncation.csv`). | Results (Chisco audit); Methods (Chisco); Table S2b |

In each experiment folder, `app.py` is the entry point; `results/` holds its outputs.

## Reproducing

Python 3.12. Install the packages in `requirements.txt` (unpinned; see the note there).

- **Unit tests (no data needed):** `PYTHONPATH=. python -m pytest sdx/tests`, or on Modal
  `PYTHONPATH=. modal run cloud/test_sdx.py`.
- **Analyses:** heavy computation ran on [Modal](https://modal.com). Run from the archive root,  
first the ingestion for the datasets you need, then the experiment, for example
  `PYTHONPATH=. modal run datasets/ds003626/app.py` and
  `PYTHONPATH=. modal run experiments/p0_step2_detection_floor/app.py`.
  Ingestion downloads each dataset into a Modal volume named `speech-decoding`;
  experiments read from and write to that volume.
- **Participant-bootstrap re-analysis (local, from the included result rows):**
  `python experiments/p0_step2_detection_floor/bootstrap.py`.
- **Chisco order clustering and truncated files (local, downloads only the 45 sentence lists
  and the EDF headers from OpenNeuro):** `python experiments/p0_step4_chisco/recheck.py`.

Some large intermediates (per-epoch features, forward-model matrices) were kept only on
the cloud volume and are not included; the scripts above regenerate them.

## Source datasets

| Dataset | Source | Licence |
|---|---|---|
| Thinking Out Loud (Nieto et al. 2022) | OpenNeuro ds003626 v2.1.2 | CC0 |
| Chisco (Zhang et al. 2024) | OpenNeuro ds005170 v1.1.2; code github.com/zhangzihan-is-good/Chisco (commit 255ad747eb34) | CC0 (data) |
| Broderick et al. audiobook EEG | OpenNeuro ds004408 | CC0 |
| FEIS (Wellington & Clayton 2019) | Zenodo record | ODC-BY 1.0 |
| KaraOne (Zhao & Rudzicz 2015) | Project page, University of Toronto | none stated |
| UGR-MINDVOICE | OSF project 6sh5d | none stated |
| Verwoert et al. 2022 stereo-EEG | OSF project nrgx6 | CC BY 4.0 |

For KaraOne and UGR-MINDVOICE, which state no licence, only derived statistics and
model outputs are included.

## Licence

Code: MIT (`LICENSE`). Derived data and figures: CC BY 4.0
(`LICENSE-DATA.md`).
