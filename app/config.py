"""Application configuration for DeepShield."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    deepshield_env: str = "development"
    deepshield_secret_key: str = "deepshield-dev-secret-key"
    database_url: str = "sqlite:///./storage/deepshield.db"
    storage_root: Path = Path("./storage")
    reports_dir: Path = Path("./reports")
    max_upload_size_mb: int = 200
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_base_url: str = "http://127.0.0.1:8000"

    @property
    def originals_dir(self) -> Path:
        return self.storage_root / "originals"

    @property
    def working_dir(self) -> Path:
        return self.storage_root / "working"

    @property
    def artifacts_dir(self) -> Path:
        return self.storage_root / "artifacts"

    def ensure_directories(self) -> None:
        for directory in (
            self.storage_root,
            self.originals_dir,
            self.working_dir,
            self.artifacts_dir,
            self.reports_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
