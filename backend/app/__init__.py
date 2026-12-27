"""MathVerse Backend Application Package."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
_keras_cache = BACKEND_DIR / ".keras_cache"
_keras_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("KERAS_HOME", str(_keras_cache))
