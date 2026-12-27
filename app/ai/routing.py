"""8.5 Маршрутизація."""
import re

from app import access, domain
from app.types import Intent, Turn, User

NEEDS_MODEL = re.compile(r"штраф|клієнт|сказати|написати|договор|чому", re.IGNORECASE)


async def quick_answer(intent: Intent, user: User) -> str | None:
    # ВСТАВИТИ 8.5.1: прості питання без моделі
    return None


async def fallback_answer(turn: Turn) -> str | None:
    # ВСТАВИТИ 8.5.2: картка рейсу, якщо модель не працює
    return None
