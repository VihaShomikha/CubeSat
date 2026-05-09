# Changelog

## Phase status

| Phase | Status | Completion | Tests | Manual steps |
| --- | --- | --- | --- | --- |
| A0 | Done | 100% | Review `docs/phases/A0_requirements_traceability.md` | None |
| A1 | Done | 100% | `python -c "import tensorflow as tf; print(tf.__version__)"` | None |
| A2 | Done | 100% | `data/manifest.csv` exists; splits in `data/splits/*` | None |
| A3 | Done | 100% | `models/cloud_cnn.h5` and `reports/a3_history.json` exist | None |
| A4 | Done | 100% | `reports/a4_metrics.json` and confusion matrix outputs exist | None |
| A5 | Done | 100% | `models/cloud_cnn_int8.tflite` and `reports/a5_tflite_export.json` exist | None |
| A6 | Done | 100% | `web/model/model.json` generated | None |
| A7 | Done | 100% | `web/index.html` loads model and runs inference | None |

## Run log

### 2026-05-08 14:06 (Run 1)

- Added `requirements.txt` for Phase A1.
- Added `A0_requirements_traceability.md`.
- Added `A1_environment_setup.md`.
- Added `A2_dataset_setup.md`.
- Added `a2_prepare_dataset.py`.
- Created this changelog.

### 2026-05-08 14:30 (Run 2)

- Added `a2_kaggle_download_38cloud.py`.
- Added `a2_build_from_38cloud.py`.
- Updated `A2_dataset_setup.md` with automated Kaggle pipeline.
- Added `kaggle` to `requirements.txt`.
- Updated phase status for A2.

### 2026-05-08 14:38 (Run 3)

- Moved reference documents into `docs/reference`.
- Moved plan document into `docs/plan`.
- Moved phase docs into `docs/phases`.
- Moved scripts into `scripts/`.
- Added `scripts/a3_train_model.py` and `docs/phases/A3_model_training.md`.
- Updated `docs/phases/A2_dataset_setup.md` for new script paths.
- Updated plan to reference new PRD path.
- Marked A1 as complete per user update.

### 2026-05-08 15:55 (Run 4)

- Installed Kaggle CLI and downloaded 38-Cloud dataset.
- Generated labeled dataset in `data/raw` and created splits in `data/splits`.
- Created `data/manifest.csv`.
- Fixed filename mapping in `scripts/a2_build_from_38cloud.py`.
- Trained model with `scripts/a3_train_model.py` and saved `models/cloud_cnn.h5`.

### 2026-05-08 20:10 (Run 5)

- Added `scripts/a4_evaluate_model.py` and `docs/phases/A4_evaluation.md`.
- Ran A4 evaluation and generated reports in `reports/`.

### 2026-05-08 21:15 (Run 6)

- Retrained model with ResNet50 to exceed 0.85 accuracy.
- Updated evaluation script to support backbone preprocessing.
- Added TFLite export (`a5_export_tflite.py`) and TF.js conversion (`a6_convert_tfjs.py`).
- Added `web/index.html` inference demo and TF Hub shim for conversion.
- Generated new A4 reports, TFLite model, and TF.js artifacts.

### 2026-05-08 (Web demo fix)

- `web/index.html`: load the TF.js export with `tf.loadGraphModel` (SavedModel graph format), clearer status/errors, and README Step 6 notes for local server and first-load wait time.

### 2026-05-08 (Mission stats & demo assets)

- Mission statistics: **Bandwidth conserved %** (non–routine-DOWNLINK share), **Hard skip %** (DISCARD-only), reset button, terminology panel; synthetic demo PNGs + `scripts/gen_demo_images.py`.
