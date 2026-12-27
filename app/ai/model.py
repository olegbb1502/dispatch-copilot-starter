"""1.6 Модель."""
import json
import logging
import time
from collections.abc import AsyncIterator

import httpx

from app.config import settings

log = logging.getLogger("model")
NOT_CONNECTED = "Модель ще не підключена"


def model_options() -> dict:
    # ВСТАВИТИ 1.6.2: налаштування моделі
    return {}


def record_metrics(final: dict, stats: dict) -> None:
    # ВСТАВИТИ 1.6.3: метрики
    return None


async def stream_model(messages: list[dict]) -> AsyncIterator[str]:
    """Відповідь моделі частинами."""
    # ВСТАВИТИ 1.6.1: виклик моделі
    yield NOT_CONNECTED
