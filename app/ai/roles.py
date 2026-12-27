"""6.4 Дані за роллю."""
from app.access import PRIVATE_FIELDS
from app.types import Chunk, User


def contract_scope(user: User) -> list[int] | None:
    """Чиї договори можна шукати. None означає всі."""
    # ВСТАВИТИ 6.4.1: фільтр договорів до пошуку
    return None


def hide_for_role(user: User, facts: dict, clauses: list[Chunk]) -> tuple[dict, list[Chunk]]:
    # ВСТАВИТИ 6.4.2: водій без цін і штрафів
    return facts, clauses
