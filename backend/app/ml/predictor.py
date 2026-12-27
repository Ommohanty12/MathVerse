"""Reusable CNN inference utility for preprocessed 28x28 grayscale digits."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from tensorflow import keras

from app.config import settings


class DigitPredictor:
    """Loads the trained MNIST CNN model and predicts single or batched 28x28 digits."""

    def __init__(
        self,
        model_path: Optional[Path] = None,
        metrics_path: Optional[Path] = None,
    ) -> None:
        self.model_path = model_path or settings.resolved_model_path
        self.metrics_path = metrics_path or settings.resolved_metrics_path
        self._model: Optional[keras.Model] = None
        self._metrics: Optional[Dict[str, Any]] = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        """Load the saved Keras model and training metrics if present."""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Trained CNN model not found at {self.model_path}. "
                "Run `python -m app.ml.train_cnn` first."
            )
        self._model = keras.models.load_model(self.model_path)

        if self.metrics_path.exists():
            with open(self.metrics_path, "r", encoding="utf-8") as f:
                self._metrics = json.load(f)

    def ensure_loaded(self) -> None:
        if self._model is None:
            self.load()

    @property
    def test_accuracy(self) -> Optional[float]:
        if self._metrics and "test_accuracy" in self._metrics:
            return float(self._metrics["test_accuracy"])
        return None

    def predict_batch(
        self, digit_arrays: List[np.ndarray]
    ) -> List[Tuple[int, float, List[Dict[str, float]]]]:
        """Predict digits for a batch of normalized (28, 28) float32 arrays in [0, 1].

        Returns a list of (predicted_digit, confidence, top_alternatives).
        """
        if not digit_arrays:
            return []

        self.ensure_loaded()
        assert self._model is not None

        batch = np.stack(
            [arr.astype("float32").reshape(28, 28, 1) for arr in digit_arrays],
            axis=0,
        )
        probs_batch = self._model.predict(batch, verbose=0)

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
