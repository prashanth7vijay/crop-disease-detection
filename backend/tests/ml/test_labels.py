import numpy as np

from ml.labels import CLASS_LABELS, NUM_CLASSES, decode_top_k


def test_num_classes_matches_label_list_length():
    assert NUM_CLASSES == len(CLASS_LABELS)


def test_decode_top_k_returns_correct_top_1():
    probabilities = np.zeros(NUM_CLASSES, dtype=np.float32)
    tomato_early_blight_index = CLASS_LABELS.index("Tomato___Early_blight")
    probabilities[tomato_early_blight_index] = 0.95

    results = decode_top_k(probabilities, k=3)

    assert results[0]["label"] == "Early Blight"
    assert results[0]["crop_type"] == "Tomato"
    assert results[0]["confidence"] == 0.95


def test_decode_top_k_orders_by_descending_confidence():
    probabilities = np.array(
        [0.1 if i != 0 else 0.0 for i in range(NUM_CLASSES)], dtype=np.float32
    )
    probabilities[0] = 0.5
    probabilities[1] = 0.3
    probabilities[2] = 0.2

    results = decode_top_k(probabilities, k=3)
    confidences = [r["confidence"] for r in results]

    assert confidences == sorted(confidences, reverse=True)


def test_decode_top_k_humanizes_healthy_label_correctly():
    probabilities = np.zeros(NUM_CLASSES, dtype=np.float32)
    healthy_index = CLASS_LABELS.index("Tomato___healthy")
    probabilities[healthy_index] = 0.99

    results = decode_top_k(probabilities, k=1)

    assert results[0]["label"] == "Healthy"
    assert results[0]["crop_type"] == "Tomato"


def test_decode_top_k_respects_k_limit():
    probabilities = np.full(NUM_CLASSES, 1.0 / NUM_CLASSES, dtype=np.float32)
    results = decode_top_k(probabilities, k=1)
    assert len(results) == 1