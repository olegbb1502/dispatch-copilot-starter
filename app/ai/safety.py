"""7.5 Коли спрацював фільтр."""
from app import access, db, domain
from app.ai import filters
from app.types import Turn


async def safe_answer(reason: str, turn: Turn) -> str:
    # ВСТАВИТИ 7.5.1: безпечна відповідь
    return "Не можу відповісти на цей запит."


async def save_event(turn: Turn, reason: str) -> None:
    # ВСТАВИТИ 7.5.2: зберігаємо подію
    return None
