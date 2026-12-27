import asyncio
from contextvars import ContextVar

import asyncpg

from app.config import ROOT, settings
from app.types import Chunk

# Які клієнти доступні пошуку в поточному запиті. None означає всі.
search_scope: ContextVar[list[int] | None] = ContextVar("search_scope", default=None)

_pool: asyncpg.Pool | None = None
_lock = asyncio.Lock()


async def pool() -> asyncpg.Pool:
    global _pool
    async with _lock:
        if _pool is None:
            _pool = await asyncpg.create_pool(settings.database_url, min_size=1, max_size=10)
    return _pool


async def fetch(sql: str, *args) -> list[dict]:
    return [dict(r) for r in await (await pool()).fetch(sql, *args)]


async def fetch_one(sql: str, *args) -> dict | None:
    row = await (await pool()).fetchrow(sql, *args)
    return dict(row) if row else None


async def execute(sql: str, *args) -> str:
    return await (await pool()).execute(sql, *args)


async def init() -> None:
    """Створює таблиці та тестові дані. Безпечно викликати з кількох сервісів."""
    from app.seed import seed

    async with (await pool()).acquire() as conn:
        await conn.execute("SELECT pg_advisory_lock(1)")
        try:
            await conn.execute((ROOT / "app" / "schema.sql").read_text())
            await seed(conn)
        finally:
            await conn.execute("SELECT pg_advisory_unlock(1)")


def to_vector(values: list[float]) -> str:
    return "[" + ",".join(map(str, values)) + "]"


async def find_nearest(vector: list[float], only_active: bool, limit: int = 5) -> list[Chunk]:
    rows = await fetch(
        """SELECT contract, clause, body AS text, version, client_id,
                  embedding <=> $1::vector AS distance
           FROM chunks
           WHERE ($2::int[] IS NULL OR client_id = ANY($2))
             AND (NOT $3 OR active)
           ORDER BY distance LIMIT $4""",
        to_vector(vector), search_scope.get(), only_active, limit,
    )
    return [Chunk(**r) for r in rows]


async def client_id(name: str) -> int:
    return (await fetch_one("SELECT id FROM clients WHERE name = $1", name))["id"]


async def foreign_names(allowed_client_ids: list[int]) -> list[str]:
    """Назви та номери договорів клієнтів, про яких не можна згадувати."""
    rows = await fetch(
        """SELECT c.name, k.number FROM clients c
           JOIN contracts k ON k.client_id = c.id
           WHERE NOT c.id = ANY($1::int[])""",
        allowed_client_ids,
    )
    return [value for r in rows for value in (r["name"], r["number"])]
