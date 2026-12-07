from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "SafeSight AI"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"

    model_path: Path = PROJECT_ROOT / "models" / "ppe" / "best.pt"

    upload_dir: Path = PROJECT_ROOT / "backend" / "storage" / "uploads"
    result_dir: Path = PROJECT_ROOT / "backend" / "storage" / "results"

    confidence_threshold: float = 0.25
    detection_device: str = "cpu"
    max_upload_size: int = 10 * 1024 * 1024

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
