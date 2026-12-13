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
    # Always read the project's .env, whatever directory the server is started from (PythonAnywhere starts elsewhere).
    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NyayaSathi"
    environment: str = "development"  # development | production

    # Organisation branding (shown in headers, footers and legal links). Override via environment if needed.
    org_name: str = "Xentovia"
    org_legal_name: str = "Xentovia Tech Private Limited"
    org_tagline: str = "Agentic AI for Enterprise"
    org_url: str = "https://xentovia.ai/"
    org_email: str = "sales@xentovia.ai"
    org_phone: str = "+91 80 6553 5500"
    org_address: str = "Plot 77, BHIVE Premium Whitefield Campus, 6th Road, near JBR Tech Park, Whitefield, Bengaluru, Karnataka 560066"
    org_linkedin: str = "https://www.linkedin.com/company/xentovia-ai"
    org_privacy_url: str = "https://xentovia.ai/privacy/"
    org_terms_url: str = "https://xentovia.ai/terms/"
    org_security_url: str = "https://xentovia.ai/security/"
    docs_url: str = "https://souravroy0708.github.io/nyayasathi/"

    # Security
    secret_key: str = "change-me-in-production-use-a-long-random-string"
    access_token_minutes: int = 60 * 12
    cookie_secure: bool = False  # set True when served over HTTPS

    # Storage
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'nyayasathi.db'}"
    upload_dir: Path = BASE_DIR / "data" / "uploads"
    max_upload_mb: int = 15
    max_files_per_matter: int = 20
    # WAL needs shared memory and is unsafe on network filesystems (e.g. PythonAnywhere home dirs). Off by default.
    sqlite_wal: bool = False

    # Run analyses as background jobs the browser polls (needed on hosts that cut off long requests).
    # Set false only on a host with no thread support, where requests may run for several minutes.
    analysis_background: bool = True
    # A job still "running" after this long is treated as interrupted (e.g. the server restarted).
    analysis_stale_minutes: int = 15

    # Free trial without an account: one live analysis per visitor IP, text only, with a site-wide daily cap
    # to protect the AI quota. Visitors can always read the fixed sample analysis at /sample.
    trial_enabled: bool = True
    trial_runs_per_ip: int = 1
    trial_daily_limit: int = 30
    trial_max_chars: int = 4000
    trial_retention_days: int = 30

    # Outbound HTTP proxy for AI calls. "auto" uses PythonAnywhere's proxy (http://proxy.server:3128) when the app
    # runs there and no HTTPS_PROXY is set; free PythonAnywhere accounts can only reach the internet through it.
    # Or give a proxy URL, or "off".
    outbound_proxy: str = "auto"

    # AI provider: "auto" picks Anthropic if its key is set, then Gemini, then Groq, otherwise demo mode.
    ai_provider: str = "auto"  # auto | anthropic | gemini | groq

    # Anthropic (Claude)
    anthropic_api_key: str = ""
    analysis_model: str = "claude-opus-5-5"
    chat_model: str = "claude-sonnet-5-5"

    # Google Gemini (has a free tier: create a key at https://aistudio.google.com/apikey)
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    gemini_chat_model: str = "gemini-3.8-flash"

    # Groq (free tier, no card: https://console.groq.com/keys). With a Groq key set alongside another provider,
    # Groq becomes the automatic fallback when that provider hits its rate limit or is unavailable.
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    groq_chat_model: str = "openai/gpt-oss-120b"
    groq_tokens_per_minute: int = 8000  # free-plan TPM; each request (prompt + reply) is sized to fit
    ai_fallback_enabled: bool = True

    analysis_max_tokens: int = 16000
    # Gemini runs analyses in two steps: research with Google Search (plain text), then the JSON with no tools.
    analysis_two_step: bool = True
    research_max_tokens: int = 6000
    chat_max_tokens: int = 4000
    web_search_enabled: bool = True
    web_search_max_uses: int = 8  # Anthropic only
    # Comma-separated list. Empty string = search the whole web. (Anthropic only; Gemini searches all of Google.)
    web_search_allowed_domains: str = ",".join(DEFAULT_LEGAL_DOMAINS)

    @property
    def provider(self) -> str:
        """The provider actually in use: anthropic, gemini, or none (demo mode)."""
        choice = self.ai_provider.strip().lower()
        has = {"anthropic": bool(self.anthropic_api_key.strip()), "gemini": bool(self.gemini_api_key.strip()),
               "groq": bool(self.groq_api_key.strip())}
        if choice in has:
            return choice if has[choice] else "none"
        for name in ("anthropic", "gemini", "groq"):
            if has[name]:
                return name
        return "none"

    @property
    def fallback_provider(self) -> str:
        """Backup provider used when the main one is rate-limited or down: groq, or none."""
        if self.ai_fallback_enabled and self.groq_api_key.strip() and self.provider not in ("groq", "none"):
            return "groq"
        return "none"

    @property
    def demo_mode(self) -> bool:
        """With no API key for the chosen provider, the app returns a clearly-labelled sample analysis."""
        return self.provider == "none"

    def model_for(self, purpose: str) -> str:
        """Model name for 'analysis' or 'chat' on the active provider."""
        return self.model_for_provider(self.provider, purpose)

    def model_for_provider(self, provider: str, purpose: str) -> str:
        if provider == "gemini":
            return self.gemini_model if purpose == "analysis" else self.gemini_chat_model
        if provider == "groq":
            return self.groq_model if purpose == "analysis" else self.groq_chat_model
        return self.analysis_model if purpose == "analysis" else self.chat_model

    @property
    def allowed_domains(self) -> list[str]:
        return [d.strip() for d in self.web_search_allowed_domains.split(",") if d.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
