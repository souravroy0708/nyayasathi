"""Application settings, loaded from environment variables or a .env file."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_LEGAL_DOMAINS = [
    "indiacode.nic.in",
    "indiankanoon.org",
    "sci.gov.in",
    "egazette.gov.in",
    "mha.gov.in",
    "prsindia.org",
    "livelaw.in",
    "barandbench.com",
    "scconline.com",
    "latestlaws.com",
    "lawcommissionofindia.nic.in",
    "ecourts.gov.in",
    "nalsa.gov.in",
]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NyayaSathi"
    environment: str = "development"  # development | production

    # Security
    secret_key: str = "change-me-in-production-use-a-long-random-string"
    access_token_minutes: int = 60 * 12
    cookie_secure: bool = False  # set True when served over HTTPS

    # Storage
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'nyayasathi.db'}"
    upload_dir: Path = BASE_DIR / "data" / "uploads"
    max_upload_mb: int = 15
    max_files_per_matter: int = 20

    # AI
    anthropic_api_key: str = ""
    analysis_model: str = "claude-opus-5-5"
    chat_model: str = "claude-sonnet-5-5"
    analysis_max_tokens: int = 16000
    chat_max_tokens: int = 4000
    web_search_enabled: bool = True
    web_search_max_uses: int = 8
    # Comma-separated list. Empty string = search the whole web.
    web_search_allowed_domains: str = ",".join(DEFAULT_LEGAL_DOMAINS)

    @property
    def demo_mode(self) -> bool:
        """With no API key, the app returns a clearly-labelled sample analysis."""
        return not self.anthropic_api_key.strip()

    @property
    def allowed_domains(self) -> list[str]:
        return [d.strip() for d in self.web_search_allowed_domains.split(",") if d.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
