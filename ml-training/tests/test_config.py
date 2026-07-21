from src.config import EXPECTED_CLASS_NAMES, NUM_CLASSES, cfg


def test_num_classes_matches_list_length():
    assert NUM_CLASSES == len(EXPECTED_CLASS_NAMES)
    assert cfg.NUM_CLASSES == NUM_CLASSES


def test_class_names_are_unique():
    assert len(EXPECTED_CLASS_NAMES) == len(set(EXPECTED_CLASS_NAMES))


def test_class_names_are_sorted_alphabetically():
    assert EXPECTED_CLASS_NAMES == sorted(EXPECTED_CLASS_NAMES)


def test_train_val_test_split_sums_to_one():
    total = cfg.TRAIN_SPLIT + cfg.VAL_SPLIT + cfg.TEST_SPLIT
    assert abs(total - 1.0) < 1e-9


def test_image_size_matches_efficientnetb0_expected_input():
    assert cfg.IMAGE_SIZE == (224, 224)
    assert cfg.CHANNELS == 3