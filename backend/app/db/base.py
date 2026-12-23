"""Database layer with a dialect registry.

MySQL is the required database, but the engine is created from a registry keyed
on the URL scheme so other databases (SQLite is registered for tests, PostgreSQL
can be added later) can be plugged in without touching models or repositories.
"""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Scheme -> driver marker. Adding a database means adding one line here plus its
# driver dependency; ORM models and repositories stay untouched.
DIALECT_DRIVERS: dict[str, str] = {
    "mysql+aiomysql": "mysql+aiomysql",
    "sqlite+aiosqlite": "sqlite+aiosqlite",
}

_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def create_engine_for(url: str) -> AsyncEngine:
    """Create an async engine, rejecting dialects that are not registered."""
    scheme = url.split("://", 1)[0]
    if scheme not in DIALECT_DRIVERS:
        raise ValueError(
            f"unsupported database dialect: {scheme!r}. "
            f"registered: {sorted(DIALECT_DRIVERS)}"
        )
    kwargs: dict = {"echo": False, "future": True}
    if scheme.startswith("sqlite"):
        # SQLite ignores ON DELETE CASCADE unless foreign keys are switched on
        # per connection. MySQL enforces them natively; without this hook the
        # two dialects behave differently when a conversation is deleted.
        kwargs["connect_args"] = {}
    else:
        kwargs["pool_pre_ping"] = True
        kwargs["pool_recycle"] = 3600

    engine = create_async_engine(url, **kwargs)

    if scheme.startswith("sqlite"):
        from sqlalchemy import event

        @event.listens_for(engine.sync_engine, "connect")
        def _enable_sqlite_fk(dbapi_connection, _record):  # pragma: no cover
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def init_engine(url: str) -> AsyncEngine:
    global _engine, _session_factory
    _engine = create_engine_for(url)
    _session_factory = async_sessionmaker(
        _engine, expire_on_commit=False, class_=AsyncSession
    )
    return _engine


def get_engine() -> AsyncEngine:
    if _engine is None:
        raise RuntimeError("database engine not initialised; call init_engine() first")
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    if _session_factory is None:
        raise RuntimeError("database engine not initialised; call init_engine() first")
    return _session_factory


async def create_all() -> None:
    """Create tables that do not exist yet."""
    from app.db import models  # noqa: F401  (registers mappings on Base)

    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding a request-scoped session."""
    async with get_session_factory()() as session:
        yield session
