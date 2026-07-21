"""
tests/

pytest suite mirroring the application's layered structure:
    tests/test_routes/    — HTTP-level tests via Flask's test client,
                             with services mocked at their module boundary.
    tests/test_services/  — business logic tests calling service
                             functions directly, with Firestore/Storage/ML
                             mocked at their module boundary.
    tests/test_ml/        — pure-function tests for label decoding and
                             preprocessing shape logic.

Firebase and the ML model are never actually invoked in this suite —
everything runs under TestingConfig (see conftest.py), which skips real
Firebase/model initialization at app boot, combined with per-test
monkeypatching of the specific functions each test needs to control.
"""