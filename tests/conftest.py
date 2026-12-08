"""Shared test fixtures."""

import asyncio
import os

import pytest

# Keep the suite hermetic: never ship traces or call keyed APIs from tests, even
# when the developer has a populated .env. Env vars outrank .env in pydantic-settings.
os.environ["OPIK_API_KEY"] = ""
os.environ["GOOGLE_API_KEY"] = ""
os.environ["TAVILY_API_KEY"] = ""
os.environ["X402_ENABLED"] = "false"

from src.config.settings import settings  # noqa: E402
from src.db.models import Base  # noqa: E402
from src.db.session import get_engine  # noqa: E402


@pytest.fixture
def audit_db(tmp_path, monkeypatch):
    """Point the audit log at a temporary SQLite database with tables created."""
    db_path = tmp_path / "audit.db"
    monkeypatch.setattr(settings, "database_url", f"sqlite+aiosqlite:///{db_path}")

    async def create_tables() -> None:
        engine = get_engine()
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    asyncio.run(create_tables())
    return db_path
