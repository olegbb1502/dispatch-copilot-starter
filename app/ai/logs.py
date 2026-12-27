"""9.4 Логи."""
import json

from app import db
from app.ai import filters
from app.types import Turn


async def log_step(turn: Turn, step: str, data: dict) -> None:
    # ВСТАВИТИ 9.4.1: кожен крок зі спільним request_id
    return None


async def daily_report() -> list[dict]:
    # ВСТАВИТИ 9.4.2: денний звіт на SQL
    return []
