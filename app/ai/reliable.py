"""2.3 Надійний клієнт."""
import asyncio
import logging
from collections.abc import AsyncIterator, Awaitable, Callable

import httpx

from app.config import settings
from app.types import ModelError

log = logging.getLogger("reliable")


async def with_timeout(stream: AsyncIterator[str]) -> AsyncIterator[str]:
    # ВСТАВИТИ 2.3.1: тайм-аут і зрозуміла помилка
    async for part in stream:
        yield part


async def with_retry(start: Callable[[], AsyncIterator[str]]) -> AsyncIterator[str]:
    # ВСТАВИТИ 2.3.2: повтор
    async for part in start():
        yield part


async def stop_if_disconnected(
    stream: AsyncIterator[str], is_disconnected: Callable[[], Awaitable[bool]]
) -> AsyncIterator[str]:
    # ВСТАВИТИ 2.3.3: зупинка генерації
    async for part in stream:
        yield part
