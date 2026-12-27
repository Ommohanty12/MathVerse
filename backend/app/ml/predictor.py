"""Reusable CNN inference utility supporting lightweight LiteRT/TFLite and Keras."""

import json
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from app.config import settings


def _load_tflite_interpreter(tflite_path: Path):
    """Load TFLite interpreter using ai-edge-litert (prod) or tensorflow.lite (dev)."""
    try:
        from ai_edge_litert.interpreter import Interpreter  # type: ignore

        interp = Interpreter(model_path=str(tflite_path))
        interp.allocate_tensors()
        return interp
    except ImportError:
        import tensorflow as tf  # type: ignore

        interp = tf.lite.Interpreter(model_path=str(tflite_path))
        interp.allocate_tensors()
        return interp


class DigitPredictor:
    """Loads the trained MNIST CNN (.tflite preferred, .keras fallback) and predicts 28x28 digits."""

    def __init__(
        self,
        model_path: Optional[Path] = None,
        tflite_path: Optional[Path] = None,
        metrics_path: Optional[Path] = None,
    ) -> None:
        self.model_path = model_path or settings.resolved_model_path
        self.tflite_path = tflite_path or settings.resolved_tflite_model_path
        self.metrics_path = metrics_path or settings.resolved_metrics_path
        self._keras_model: Optional[Any] = None
        self._tflite_interpreter: Optional[Any] = None
        self._tflite_input_index: int = 0
        self._tflite_output_index: int = 0
        self._lock = threading.Lock()
        self._metrics: Optional[Dict[str, Any]] = None

    @property
    def is_loaded(self) -> bool:
        return (
            self._tflite_interpreter is not None or self._keras_model is not None
        )

    def load(self) -> None:
        """Load the lightweight TFLite model (preferred) or Keras model, plus metrics."""
        if self.tflite_path.exists():
            interp = _load_tflite_interpreter(self.tflite_path)
            self._tflite_interpreter = interp
            self._tflite_input_index = interp.get_input_details()[0]["index"]
            self._tflite_output_index = interp.get_output_details()[0]["index"]
        elif self.model_path.exists():
            from tensorflow import keras  # type: ignore

            self._keras_model = keras.models.load_model(self.model_path)
        else:
            raise FileNotFoundError(
                f"Trained CNN model not found at {self.tflite_path} or {self.model_path}. "
                "Run `python -m app.ml.train_cnn` first."
            )

        if self.metrics_path.exists():
            with open(self.metrics_path, "r", encoding="utf-8") as f:
                self._metrics = json.load(f)

    def ensure_loaded(self) -> None:
        if not self.is_loaded:
            self.load()

    @property
    def test_accuracy(self) -> Optional[float]:
        if self._metrics and "test_accuracy" in self._metrics:
            return float(self._metrics["test_accuracy"])
        return None

    def predict_batch(
        self, digit_arrays: List[np.ndarray]
    ) -> List[Tuple[int, float, List[Dict[str, float]]]]:
        """Predict digits for a batch of normalized (28, 28) float32 arrays in [0, 1]."""
        if not digit_arrays:
            return []

        self.ensure_loaded()

        if self._tflite_interpreter is not None:
            probs_list: List[np.ndarray] = []
            with self._lock:
                for arr in digit_arrays:
                    sample = arr.astype(np.float32).reshape(1, 28, 28, 1)
                    self._tflite_interpreter.set_tensor(
                        self._tflite_input_index, sample
                    )
                    self._tflite_interpreter.invoke()
                    out = self._tflite_interpreter.get_tensor(
                        self._tflite_output_index
                    )[0]
                    probs_list.append(np.array(out, dtype=np.float32))
            probs_batch = np.stack(probs_list, axis=0)
        else:
            assert self._keras_model is not None
            batch = np.stack(
                [arr.astype("float32").reshape(28, 28, 1) for arr in digit_arrays],
                axis=0,
            )
            probs_batch = self._keras_model.predict(batch, verbose=0)

        results: List[Tuple[int, float, List[Dict[str, float]]]] = []
        for probs in probs_batch:
            sorted_indices = np.argsort(probs)[::-1]
            best_digit = int(sorted_indices[0])
            best_conf = float(probs[best_digit])
            top_alts = [
                {"digit": int(idx), "confidence": round(float(probs[idx]), 4)}
                for idx in sorted_indices[:3]
            ]
            results.append((best_digit, round(best_conf, 4), top_alts))
        return results

    def predict_single(
        self, digit_array: np.ndarray
    ) -> Tuple[int, float, List[Dict[str, float]]]:
        """Predict a single normalized (28, 28) digit image."""
        return self.predict_batch([digit_array])[0]


digit_predictor = DigitPredictor()
