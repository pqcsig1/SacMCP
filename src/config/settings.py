"""Application settings managed with pydantic-settings."""

import os

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# ENV_FILE_PATH lets MCP client configs point at a specific .env file (the course
# template pattern); defaults to .env in the working directory.
ENV_FILE = os.environ.get("ENV_FILE_PATH", ".env")


class Settings(BaseSettings):
    """Settings for the SAC Agent MCP server, loaded from the environment or a .env file."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    server_name: str = "SAC Agent"
    version: str = "0.1.0"

    # Audit log storage. SQLite by default; use postgresql+asyncpg://... in production.
    database_url: str = "sqlite+aiosqlite:///./data/sacmcp.db"

    # Per-agent rate limit, enforced fail-closed. 0 disables the limit (not recommended in production).
    rate_limit_requests_per_minute: int = 60

    # Web discovery via Tavily (optional): extends research with live web results.
    tavily_api_key: SecretStr | None = None
    tavily_max_results: int = 5

    # YouTube transcription via Gemini (optional); shares GOOGLE_API_KEY with the eval judge.
    google_api_key: SecretStr | None = None
    youtube_transcription_model: str = "gemini-2.5-flash"

    # x402 monetization (optional): paid tools require a verified USDC payment per call.
    x402_enabled: bool = False
    x402_paid_tools: str = "get_security_recommendations,transcribe_youtube"
    x402_network: str = "base"
    x402_price_per_call: str = "0.01"
    x402_pay_to: str | None = None
    # USDC contract address for the chosen network; falls back to the ticker when empty.
    x402_asset_address: str = ""
    x402_facilitator_url: str | None = None

    # Opik observability (optional): tool inputs and outputs are traced when the API key is set.
    opik_api_key: SecretStr | None = None
    opik_workspace: str | None = None
    opik_project_name: str = "sac-agent"

    # LLM judge for the evaluation harness (optional).
    judge_model: str = "gemini-2.5-flash"

    @field_validator("tavily_api_key", "google_api_key", "opik_api_key", mode="before")
    @classmethod
    def _blank_keys_become_none(cls, value):
        """Treat empty key strings as unset so blank .env values disable cleanly."""
        return value or None


settings = Settings()
