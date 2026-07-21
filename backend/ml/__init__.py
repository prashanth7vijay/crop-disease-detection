"""
ml/

Inference-only module. Loads a trained EfficientNetB0 `.keras` model,
preprocesses incoming images to match its expected input shape, and runs
prediction — returning a disease label and confidence score.

IMPORTANT: This module deliberately contains NO training code. A
placeholder model-loading strategy is used so that once the real trained
model (produced by the separate ML training pipeline, ml-training/, per
the architecture doc) is dropped into ml/artifacts/, the rest of the
application requires zero changes — `predict.py`'s function signature and
return shape are the stable contract the rest of the backend depends on.
"""