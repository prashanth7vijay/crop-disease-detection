# CropCare AI — ML Training Pipeline

Trains the EfficientNetB0 crop-disease classifier deployed by the existing
Flask backend. **This project is fully independent of the backend and
frontend** — its only contract with the rest of the system is the artifact
bundle it produces in `artifacts/final_model/`.

---

## ⚠️ Backend Compatibility Contract — Read First

The deployed Flask backend's `ml/` inference module already expects:

| Contract point | Requirement |
|---|---|
| Model input | `(N, 224, 224, 3)` float32, preprocessed via `tf.keras.applications.efficientnet.preprocess_input` (NOT `/255`) |
| Model output | Flat softmax vector `(N, 38)` — a plain `Dense(38, activation="softmax")` final layer |
| Class order | Output neuron `i` must correspond to `config.EXPECTED_CLASS_NAMES[i]` exactly |
| File format | `.keras`, loadable via `tf.keras.models.load_model(path)` with **no** `custom_objects` |

This pipeline enforces all four automatically:
- `dataset.py` **fails training immediately** if the dataset's discovered class
  order doesn't exactly match `config.EXPECTED_CLASS_NAMES`.
- `model.py` never adds an internal Rescaling layer or custom/Lambda layers.
- `inference_validator.py` is the final gate — it loads the exported model
  exactly the way the backend does and runs a full end-to-end prediction
  before you should ever copy it to the backend.

**Deploying a new model requires zero backend code changes** — just copy
`artifacts/final_model/best_model.keras` to the path in the backend's
`MODEL_PATH` environment variable.

---

## Installation

```bash
pip install -r requirements.txt
```

Requires a Kaggle API token for automatic dataset download (`~/.kaggle/kaggle.json`,
or the `KAGGLE_USERNAME`/`KAGGLE_KEY` environment variables) — see
[Kaggle's API documentation](https://www.kaggle.com/docs/api) for how to
generate one. Alternatively, manually download the
[PlantVillage dataset](https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset)
and place the `color/` folder at `data/raw/color/`.

---

## Running the Full Pipeline

```bash
# 1. Train (both phases — automatically resumes if checkpoints already exist)
python -m src.trainer

# 2. Evaluate on the held-out test set
python -m src.evaluator

# 3. Export the final artifact bundle
python -m src.export

# 4. Validate backend compatibility (the deployability gate)
python -m src.inference_validator
```

Each script is independently runnable and reads all configuration from
`src/config.py` — no CLI arguments required for a standard run.

### What each step produces

| Step | Output |
|---|---|
| `trainer.py` | `artifacts/checkpoints/best_model_phase{1,2}.keras`, TensorBoard logs, CSV logs, `artifacts/training_logs/training_history.json` |
| `evaluator.py` | `artifacts/evaluation/evaluation_metrics.json`, `per_class_report.json`, `classification_report.txt`, `confusion_matrix.png`, `accuracy_curve.png`, `loss_curve.png` |
| `export.py` | `artifacts/final_model/best_model.keras`, `class_names.json`, `model_metadata.json`, `training_history.json` |
| `inference_validator.py` | Console pass/fail report — raises `InferenceContractError` on any incompatibility |

### Monitoring training

```bash
tensorboard --logdir artifacts/training_logs/tensorboard
```

---

## Folder Structure

```
ml-training/
├── src/
│   ├── config.py               # Single source of truth — paths, hyperparameters,
│   │                              and the backend compatibility contract
│   ├── logging_config.py       # Console + rotating file logging setup
│   ├── dataset.py               # Download, load, split, tf.data pipeline construction
│   ├── preprocessing.py         # Resize, RGB conversion, EfficientNet normalization
│   ├── augmentation.py          # Training-only augmentation (flip/rotate/zoom/contrast/etc.)
│   ├── model.py                  # EfficientNetB0 architecture, freeze/unfreeze logic
│   ├── callbacks.py             # EarlyStopping, ModelCheckpoint, ReduceLROnPlateau, TensorBoard, CSVLogger
│   ├── trainer.py                # Two-phase training orchestration, GPU/mixed-precision setup
│   ├── metrics.py                # Classification metrics, confusion matrix, training curve plots
│   ├── evaluator.py             # Test-set evaluation orchestrator
│   ├── export.py                 # Final artifact bundle export
│   └── inference_validator.py    # Backend-compatibility deployability gate
│
├── data/
│   ├── raw/                     # Downloaded PlantVillage dataset (gitignored)
│   └── processed/               # Reserved for any cached intermediate data
│
├── artifacts/
│   ├── checkpoints/              # Per-phase best model checkpoints
│   ├── final_model/               # Exported deployment-ready bundle
│   ├── training_logs/             # TensorBoard logs, CSV logs, training_history.json
│   └── evaluation/                # Evaluation metrics, plots, reports
│
├── tests/                       # pytest suite (offline-runnable — no dataset/network required)
├── notebooks/                   # Exploratory analysis (not part of the pipeline itself)
├── requirements.txt
└── pytest.ini
```

---

## Why Two Training Phases?

**Phase 1 (feature extraction):** the EfficientNetB0 base is frozen; only the
newly-initialized classification head trains. This lets the head's random
weights settle into something reasonable before touching the pretrained
base's carefully-tuned weights — training everything at once from the start
risks large early gradients from the random head corrupting the pretrained
features.

**Phase 2 (fine-tuning):** the top `FINE_TUNE_UNFREEZE_LAYERS` layers of the
base unfreeze, and the whole model trains end-to-end at a much lower learning
rate (`1e-5` vs `1e-3`). This lets the base's higher-level features adapt
specifically to crop-leaf imagery, while the lower learning rate and frozen
BatchNorm layers prevent destructively overwriting what ImageNet pretraining
already learned. See `model.py`'s docstrings for the full reasoning on which
layers unfreeze and why BatchNorm specifically stays frozen throughout.

---

## Testing

```bash
pytest tests/ -v
```

The suite runs entirely offline — no PlantVillage dataset or ImageNet weight
download required, via an `offline_efficientnet` fixture (`weights=None`)
that tests architecture/shape/freezing correctness independent of pretrained
weight values. Includes:
- A **regression test** (`test_get_layer_finds_base_model_by_name`) guarding
  against a real bug found during development (see Troubleshooting below).
- **Negative-path tests** for `inference_validator.py` — verifying it
  actually rejects a scrambled class order and a wrong output shape, not
  just that it passes on a valid bundle.

Actual model accuracy validation happens via a real training run followed by
`evaluator.py`'s test-set metrics — that's a data/compute question, not
something a fast offline unit test can meaningfully assert.

---

## Troubleshooting

**"Discovered dataset class order does NOT match the backend's expected
class order"** — the dataset's folder names don't exactly match
`config.EXPECTED_CLASS_NAMES`. Check for typos, different capitalization, or
a differently-versioned PlantVillage download. Do not bypass this check —
see the compatibility contract above for why.

**`ValueError: No such layer: efficientnetb0`** — if you've modified
`model.py`, make sure `EfficientNetB0` is built with `input_shape=` (a
standalone model) and connected via `base_model(inputs)`, NOT built with
`input_tensor=inputs`. The latter flattens the base model's internal layers
into the outer model, breaking `get_layer(BASE_MODEL_LAYER_NAME)` — this is
a real bug encountered during this project's own development; `tests/test_model.py`
has a regression test for it.

**Training is extremely slow / stuck at low GPU utilization** — check
`configure_hardware()`'s log output for GPU detection. On CPU-only hardware,
expect hours rather than minutes per epoch; consider a cloud GPU instance
(Colab, a rented GPU VM) for the actual training run, using this same code
unmodified.

**Out of memory during training** — lower `cfg.BATCH_SIZE` in `config.py`.

**`InferenceContractError` during `inference_validator.py`** — this means the
export was NOT successful and the model must not be deployed. The error
message identifies exactly which check failed; fix the underlying issue
(usually a class-order or architecture change) and re-run the full pipeline.

---

## Deployment Notes

1. Run the full pipeline (`trainer.py` → `evaluator.py` → `export.py` →
   `inference_validator.py`) and confirm `inference_validator.py` reports
   `ALL CHECKS PASSED`.
2. Review `artifacts/evaluation/evaluation_metrics.json` and
   `classification_report.txt` — confirm accuracy/F1 are acceptable,
   especially per-class recall for any disease you'd consider critical.
3. Copy `artifacts/final_model/best_model.keras` to the backend's configured
   `MODEL_PATH` location (e.g. `backend/ml/artifacts/crop_disease_efficientnetb0.keras`).
4. Restart the backend service so it loads the new model at boot (the
   backend's `ml/load_model.py` loads once at process startup, not per-request).
5. Optionally, retain `artifacts/final_model/model_metadata.json` alongside
   the deployed model for version auditability.