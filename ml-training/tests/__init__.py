"""
tests/

pytest suite for the ML training pipeline. Tests are written to run
WITHOUT requiring the actual PlantVillage dataset or internet access to
download ImageNet weights — anything touching `EfficientNetB0(weights=...)`
uses `weights=None` (a monkeypatch fixture, see conftest.py), since these
tests validate architecture/logic correctness, not final model accuracy
(that's what evaluator.py's real metrics are for, after a real training
run). This keeps the suite fast and runnable in any CI environment.
"""