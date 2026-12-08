"""Async SQLAlchemy session management with one engine per event loop.

Engines are cached per event loop because async drivers bind connections to the
loop they were created on. The cache is weak-keyed so engines are released as
old loops are garbage collected.
"""

import asyncio
import weakref

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from ..config.settings import settings

_engines: weakref.WeakKeyDictionary = weakref.WeakKeyDictionary()


def get_engine() -> AsyncEngine:
    """Return the engine for the running event loop, creating it on first use."""
    loop = asyncio.get_running_loop()
    engine = _engines.get(loop)
    if engine is None:
        engine = create_async_engine(settings.database_url, pool_pre_ping=True)
        _engines[loop] = engine
    return engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return a session factory bound to the current event loop's engine."""
    return async_sessionmaker(bind=get_engine(), expire_on_commit=False)
