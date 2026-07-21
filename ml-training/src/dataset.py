import os
from typing import Tuple

import tensorflow as tf

from src.augmentation import apply_augmentation, build_augmentation_pipeline
from src.config import cfg
from src.logging_config import get_logger
from src.preprocessing import apply_efficientnet_preprocessing, resize_and_convert

logger = get_logger(__name__)


def ensure_dataset_downloaded() -> str:
    color_dir = os.path.join(cfg.RAW_DATA_DIR, cfg.DATASET_SUBDIR)

    if os.path.isdir(color_dir) and len(os.listdir(color_dir)) > 0:
        logger.info("Dataset already present at '%s' — skipping download.", color_dir)
        return color_dir

    logger.info("Dataset not found locally. Downloading PlantVillage via kagglehub...")
    import kagglehub

    downloaded_path = kagglehub.dataset_download("abdallahalidev/plantvillage-dataset")

    discovered_color_dir = os.path.join(downloaded_path, "plantvillage dataset", cfg.DATASET_SUBDIR)
    if not os.path.isdir(discovered_color_dir):
        for root, dirs, _ in os.walk(downloaded_path):
            if os.path.basename(root).lower() == cfg.DATASET_SUBDIR:
                discovered_color_dir = root
                break
        else:
            raise FileNotFoundError(
                f"Could not locate a '{cfg.DATASET_SUBDIR}' directory inside the "
                f"downloaded dataset at '{downloaded_path}'. The dataset's internal "
                f"layout may have changed — inspect it manually and update "
                f"ensure_dataset_downloaded()."
            )

    logger.info("Dataset downloaded and located at '%s'.", discovered_color_dir)
    return discovered_color_dir


def _validate_class_order(discovered_class_names: list) -> None:
    from src.config import EXPECTED_CLASS_NAMES

    if discovered_class_names != EXPECTED_CLASS_NAMES:
        missing = set(EXPECTED_CLASS_NAMES) - set(discovered_class_names)
        unexpected = set(discovered_class_names) - set(EXPECTED_CLASS_NAMES)
        raise ValueError(
            "Discovered dataset class order does NOT match the backend's "
            "expected class order (config.EXPECTED_CLASS_NAMES). Training "
            "would produce a model whose output indices don't match the "
            "deployed backend's label mapping.\n"
            f"Missing classes (expected but not found): {missing or 'none'}\n"
            f"Unexpected classes (found but not expected): {unexpected or 'none'}\n"
            "If this is intentional (e.g. the backend's class list was "
            "deliberately updated), update config.EXPECTED_CLASS_NAMES to "
            "match — and update the backend's ml/labels.py identically."
        )
    logger.info("Class order validated: matches backend's expected %d classes exactly.", len(EXPECTED_CLASS_NAMES))


def load_raw_datasets() -> Tuple[tf.data.Dataset, tf.data.Dataset, tf.data.Dataset, list]:
    data_dir = ensure_dataset_downloaded()

    train_and_val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=cfg.TEST_SPLIT,
        subset="training",
        seed=cfg.RANDOM_SEED,
        image_size=cfg.IMAGE_SIZE,
        batch_size=None,  # unbatched here; batching happens after augmentation/preprocessing
        label_mode="int",
    )
    test_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=cfg.TEST_SPLIT,
        subset="validation",
        seed=cfg.RANDOM_SEED,
        image_size=cfg.IMAGE_SIZE,
        batch_size=None,
        label_mode="int",
    )

    class_names = train_and_val_ds.class_names
    _validate_class_order(class_names)

    relative_val_fraction = cfg.VAL_SPLIT / (cfg.TRAIN_SPLIT + cfg.VAL_SPLIT)

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=cfg.TEST_SPLIT,
        subset="training",
        seed=cfg.RANDOM_SEED,
        image_size=cfg.IMAGE_SIZE,
        batch_size=None,
        label_mode="int",
    )
    n_train_and_val = tf.data.experimental.cardinality(train_ds).numpy()
    n_val = int(n_train_and_val * relative_val_fraction)

    train_ds = train_ds.shuffle(cfg.SHUFFLE_BUFFER_SIZE, seed=cfg.RANDOM_SEED, reshuffle_each_iteration=False)
    val_ds = train_ds.take(n_val)
    train_ds = train_ds.skip(n_val)

    logger.info(
        "Dataset split — train: %d, val: %d, test: %d (approx, pre-batching)",
        int(n_train_and_val - n_val),
        n_val,
        int(tf.data.experimental.cardinality(test_ds).numpy()),
    )

    return train_ds, val_ds, test_ds, class_names


def _one_hot_encode_label(image: tf.Tensor, label: tf.Tensor) -> Tuple[tf.Tensor, tf.Tensor]:
    label = tf.one_hot(label, depth=cfg.NUM_CLASSES)
    return image, label


def build_eval_pipeline(ds: tf.data.Dataset) -> tf.data.Dataset:
    ds = ds.map(resize_and_convert, num_parallel_calls=1)
    ds = ds.map(apply_efficientnet_preprocessing, num_parallel_calls=1)
    ds = ds.map(_one_hot_encode_label, num_parallel_calls=1)
    ds = ds.batch(cfg.BATCH_SIZE)
    #ds = ds.cache()
    ds = ds.prefetch(tf.data.AUTOTUNE)
    return ds


def build_pipelines() -> Tuple[tf.data.Dataset, tf.data.Dataset, tf.data.Dataset, list]:
    
    train_ds, val_ds, test_ds, class_names = load_raw_datasets()
    augmentation_pipeline = build_augmentation_pipeline()

    # --- Train: resize -> cache -> shuffle -> augment -> preprocess -> batch -> prefetch
    train_ds = train_ds.map(resize_and_convert, num_parallel_calls=1)
    #train_ds = train_ds.cache()
    train_ds = train_ds.shuffle(cfg.SHUFFLE_BUFFER_SIZE, seed=cfg.RANDOM_SEED)
    train_ds = train_ds.map(
        lambda img, lbl: apply_augmentation(img, lbl, augmentation_pipeline),
        num_parallel_calls=1,
    )
    train_ds = train_ds.map(apply_efficientnet_preprocessing, num_parallel_calls=1)
    train_ds = train_ds.map(_one_hot_encode_label, num_parallel_calls=1)
    train_ds = train_ds.batch(cfg.BATCH_SIZE)
    train_ds = train_ds.prefetch(1)

    # --- Val/Test: deterministic evaluation pipeline (see build_eval_pipeline
    # docstring — no augmentation, no shuffling: metrics must be computed
    # on stable data to be comparable across epochs/runs).
    val_ds = build_eval_pipeline(val_ds)
    test_ds = build_eval_pipeline(test_ds)

    logger.info("tf.data pipelines built: train (augmented+shuffled), val, test (deterministic).")
    return train_ds, val_ds, test_ds, class_names