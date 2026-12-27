"""Train and evaluate a custom Keras CNN on the MNIST handwritten digit dataset."""

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

_keras_cache = BACKEND_DIR / ".keras_cache"
_keras_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("KERAS_HOME", str(_keras_cache))

import cv2
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers

from app.config import settings


class ProgressLogger(keras.callbacks.Callback):
    """Print unbuffered per-epoch and batch progress for reliable terminal visibility."""

    def on_epoch_begin(self, epoch, logs=None):
        self.epoch_start = time.time()
        print(f"Starting Epoch {epoch + 1}...", flush=True)

    def on_train_batch_end(self, batch, logs=None):
        if (batch + 1) % 60 == 0:
            acc = logs.get("accuracy", 0.0) if logs else 0.0
            loss = logs.get("loss", 0.0) if logs else 0.0
            print(
                f"  batch {batch + 1} - loss: {loss:.4f} - acc: {acc:.4f}",
                flush=True,
            )

    def on_epoch_end(self, epoch, logs=None):
        dt = time.time() - self.epoch_start
        logs = logs or {}
        print(
            f"Epoch {epoch + 1} done in {dt:.1f}s - "
            f"loss: {logs.get('loss', 0):.4f} - acc: {logs.get('accuracy', 0):.4f} - "
            f"val_loss: {logs.get('val_loss', 0):.4f} - val_acc: {logs.get('val_accuracy', 0):.4f}",
            flush=True,
        )


def build_mnist_cnn() -> keras.Model:
    """Build a custom convolutional neural network for 28x28 grayscale digits."""
    inputs = keras.Input(shape=(28, 28, 1), name="digit_image")

    x = layers.Conv2D(24, (3, 3), padding="same", use_bias=False)(inputs)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.15)(x)

    x = layers.Conv2D(48, (3, 3), padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Flatten()(x)
    x = layers.Dense(96, use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(10, activation="softmax", name="digit_probs")(x)

    model = keras.Model(inputs=inputs, outputs=outputs, name="mathverse_mnist_cnn")
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1.2e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def compute_confusion_matrix(
    y_true: np.ndarray, y_pred: np.ndarray, num_classes: int = 10
) -> np.ndarray:
    """Compute a num_classes x num_classes confusion matrix using NumPy."""
    matrix = np.zeros((num_classes, num_classes), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        matrix[int(t), int(p)] += 1
    return matrix


def create_augmented_samples(
    x_train: np.ndarray, y_train: np.ndarray, seed: int = 42
) -> tuple[np.ndarray, np.ndarray]:
    """Generate mild affine-augmented training samples using OpenCV for canvas robustness."""
    rng = np.random.default_rng(seed)
    n_aug = len(x_train) // 4  # +13,500 mildly rotated/shifted/scaled copies
    indices = rng.choice(len(x_train), size=n_aug, replace=False)

    aug_images = np.empty((n_aug, 28, 28, 1), dtype=np.float32)
    for out_i, src_i in enumerate(indices):
        img = x_train[src_i, :, :, 0]
        angle = float(rng.uniform(-9.0, 9.0))
        scale = float(rng.uniform(0.92, 1.08))
        tx = float(rng.uniform(-2.0, 2.0))
        ty = float(rng.uniform(-2.0, 2.0))
        mat = cv2.getRotationMatrix2D((14.0, 14.0), angle, scale)
        mat[0, 2] += tx
        mat[1, 2] += ty
        warped = cv2.warpAffine(
            img, mat, (28, 28), flags=cv2.INTER_LINEAR, borderValue=0.0
        )
        aug_images[out_i, :, :, 0] = warped

    x_combined = np.concatenate([x_train, aug_images], axis=0)
    y_combined = np.concatenate([y_train, y_train[indices]], axis=0)
    perm = rng.permutation(len(x_combined))
    return x_combined[perm], y_combined[perm]


def train_and_evaluate(epochs: int = 6, batch_size: int = 256) -> Dict[str, Any]:
    """Load MNIST, train the custom CNN, evaluate on test data, and save artifacts."""
    keras.utils.set_random_seed(42)

    print("Loading Keras MNIST dataset...", flush=True)
    (x_train_full, y_train_full), (x_test, y_test) = keras.datasets.mnist.load_data()

    x_train_full = (x_train_full.astype("float32") / 255.0)[..., np.newaxis]
    x_test = (x_test.astype("float32") / 255.0)[..., np.newaxis]

    val_split = 6000
    x_val, y_val = x_train_full[-val_split:], y_train_full[-val_split:]
    x_train, y_train = x_train_full[:-val_split], y_train_full[:-val_split]

    print("Creating mild OpenCV handwriting augmentations...", flush=True)
    x_train_aug, y_train_aug = create_augmented_samples(x_train, y_train)
    print(
        f"Dataset shapes -> train: {x_train_aug.shape}, val: {x_val.shape}, test: {x_test.shape}",
        flush=True,
    )

    model = build_mnist_cnn()
    model.summary()

    callbacks = [
        ProgressLogger(),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_accuracy", factor=0.5, patience=2, min_lr=1e-5, verbose=1
        ),
        keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=3,
            restore_best_weights=True,
            verbose=1,
        ),
    ]

    print(f"Training CNN for up to {epochs} epochs...", flush=True)
    history = model.fit(
        x_train_aug,
        y_train_aug,
        validation_data=(x_val, y_val),
        batch_size=batch_size,
        epochs=epochs,
        callbacks=callbacks,
        verbose=0,
    )

    print("Evaluating on MNIST test set (10,000 images)...", flush=True)
    test_loss, test_accuracy = model.evaluate(x_test, y_test, verbose=0)
    print(
        f"Test Loss: {test_loss:.4f} | Test Accuracy: {test_accuracy * 100:.2f}%",
        flush=True,
    )

    y_probs = model.predict(x_test, batch_size=256, verbose=0)
    y_pred = np.argmax(y_probs, axis=1)
    cm = compute_confusion_matrix(y_test, y_pred, num_classes=10)

    print("\nConfusion Matrix (rows=true, cols=pred):", flush=True)
    print(cm, flush=True)

    per_class_accuracy = {}
    for digit in range(10):
        total = int(cm[digit].sum())
        correct = int(cm[digit, digit])
        per_class_accuracy[str(digit)] = round(correct / total, 4) if total else 0.0

    model_path = settings.resolved_model_path
    metrics_path = settings.resolved_metrics_path
    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    model.save(model_path)
    print(f"\nSaved trained CNN model to: {model_path}", flush=True)

    tflite_path = model_path.with_suffix(".tflite")
    export_tflite_from_model(model, tflite_path)
    print(f"Saved lightweight TFLite model to: {tflite_path}", flush=True)

    metrics_payload: Dict[str, Any] = {
        "model_name": model.name,
        "dataset": "keras.datasets.mnist",
        "train_samples": int(len(x_train_aug)),
        "val_samples": int(len(x_val)),
        "test_samples": int(len(x_test)),
        "epochs_completed": len(history.history["loss"]),
        "test_loss": round(float(test_loss), 5),
        "test_accuracy": round(float(test_accuracy), 5),
        "history": {
            key: [round(float(v), 5) for v in vals]
            for key, vals in history.history.items()
        },
        "per_class_accuracy": per_class_accuracy,
        "confusion_matrix": cm.tolist(),
    }

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)
    print(f"Saved evaluation metrics to: {metrics_path}", flush=True)

    return metrics_payload


def export_tflite_from_model(model: keras.Model, tflite_path: Path) -> Path:
    """Convert a trained Keras model into a compact TFLite FlatBuffer for lightweight inference."""
    import tensorflow as tf

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    tflite_bytes = converter.convert()
    tflite_path.parent.mkdir(parents=True, exist_ok=True)
    with open(tflite_path, "wb") as f:
        f.write(tflite_bytes)
    return tflite_path


def export_saved_keras_to_tflite_and_verify() -> None:
    """Convert the saved .keras model to .tflite and verify 10k MNIST test parity."""
    import tensorflow as tf

    model_path = settings.resolved_model_path
    tflite_path = model_path.with_suffix(".tflite")
    model = keras.models.load_model(model_path)
    export_tflite_from_model(model, tflite_path)

    (_, _), (x_test, y_test) = keras.datasets.mnist.load_data()
    x_test = (x_test.astype("float32") / 255.0)[..., np.newaxis]

    keras_probs = model.predict(x_test, batch_size=256, verbose=0)
    interp = tf.lite.Interpreter(model_path=str(tflite_path))
    interp.allocate_tensors()
    in_idx = interp.get_input_details()[0]["index"]
    out_idx = interp.get_output_details()[0]["index"]

    correct = 0
    max_diff = 0.0
    for i in range(len(x_test)):
        interp.set_tensor(in_idx, x_test[i : i + 1])
        interp.invoke()
        p = interp.get_tensor(out_idx)[0]
        max_diff = max(max_diff, float(np.max(np.abs(p - keras_probs[i]))))
        if int(np.argmax(p)) == int(y_test[i]):
            correct += 1

    print(
        f"TFLite size: {tflite_path.stat().st_size} bytes | "
        f"10k Test Accuracy: {correct / len(x_test) * 100:.2f}% | "
        f"Max abs diff vs Keras: {max_diff:.2e}",
        flush=True,
    )


if __name__ == "__main__":
    train_and_evaluate()
