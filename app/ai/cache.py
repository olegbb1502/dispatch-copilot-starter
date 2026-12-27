"""8.4 Кеш."""
import hashlib
import json

from app.ai import release
from app.auth import store
from app.config import settings
from app.types import Turn

CACHE_SECONDS = 600


def cache_key(turn: Turn) -> str | None:
    """None означає, що відповідь не кешуємо."""
    # ВСТАВИТИ 8.4.1: ключ кешу
    return None


async def use_cache(key: str, answer: dict | None = None) -> dict | None:
    """Без answer читає, з answer записує."""
    # ВСТАВИТИ 8.4.2: читання і запис у Redis
    return None
