from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), str(BACKEND_DIR.parent / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:3100,http://127.0.0.1:3100"
    )

    model_path: str = "artifacts/mnist_cnn.keras"
    tflite_model_path: str = "artifacts/mnist_cnn.tflite"
    metrics_path: str = "artifacts/training_metrics.json"

    @property
    def cors_origin_list(self) -> List[str]:
        return [
            origin.strip().rstrip("/")
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def resolved_model_path(self) -> Path:
        p = Path(self.model_path)
        return p if p.is_absolute() else BACKEND_DIR / p

    @property
    def resolved_tflite_model_path(self) -> Path:
        p = Path(self.tflite_model_path)
        return p if p.is_absolute() else BACKEND_DIR / p

    @property
    def resolved_metrics_path(self) -> Path:
        p = Path(self.metrics_path)
        return p if p.is_absolute() else BACKEND_DIR / p


settings = Settings()
