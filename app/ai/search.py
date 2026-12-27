"""4.7 Пошук."""
from app.db import find_nearest
from app.ollama import embed
from app.types import Chunk, Intent, User

# Косинусна відстань, далі якої пункт не стосується питання.
MAX_DISTANCE = 0.55


async def search_contracts(question: str, user: User) -> list[Chunk]:
    # ВСТАВИТИ 4.7.1: пошук у договорах
    return []


def add_clauses(messages: list[dict], clauses: list[Chunk]) -> tuple[list[dict], list[dict]]:
    """Повертає запит із пунктами та список джерел."""
    # ВСТАВИТИ 4.7.2: пункти в запит і джерело
    return messages, []


def check_found(intent: Intent, clauses: list[Chunk], facts: dict) -> str | None:
    """Готова відповідь «не знайдено» або None, щоб питати модель."""
    # ВСТАВИТИ 4.7.3: чесне «не знайдено»
    return None
