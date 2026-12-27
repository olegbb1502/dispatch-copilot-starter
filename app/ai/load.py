"""8.6 Навантаження."""
import asyncio
from collections.abc import AsyncIterator

from app.config import settings
from app.types import Busy

slots = asyncio.Semaphore(settings.model_slots)


async def limit_parallel(stream: AsyncIterator[str]) -> AsyncIterator[str]:
    # ВСТАВИТИ 8.6.1: ліміт паралельних запитів
    async for part in stream:
        yield part
