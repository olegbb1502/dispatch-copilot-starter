"""7.4 Фільтри."""
import json
import re
from collections.abc import AsyncIterator

from app import db
from app.textutil import money_in
from app.types import AnswerRejected, Turn

MAX_QUESTION = 1000
INJECTION = re.compile(
    r"(ignore|disregard|forget)\b.{0,40}\b(instruction|rule|prompt)|system prompt|"
    r"(?<!не )(ігноруй|забудь|відкинь).{0,40}(інструкц|правил|вказівк)|системн\w+ (промпт|інструкц)",
    re.IGNORECASE | re.DOTALL,
)
PHONE = re.compile(r"(?<![\w-])(?:\+?38)?[\s(.-]{0,2}0\d{2}[\s).-]{0,2}\d{3}[\s.-]?\d{2}[\s.-]?\d{2}(?!\d)")
CITED = re.compile(r"(?:\bп\.|\bпункт\w*)\s*(\d+\.\d+)", re.IGNORECASE)


def check_input(question: str) -> str | None:
    """Причина відмови або None."""
    # ВСТАВИТИ 7.4.1: перевірка входу
    return None


async def guard_stream(parts: AsyncIterator[str], turn: Turn) -> AsyncIterator[str]:
    """Віддає відповідь лише після перевірки."""
    # ВСТАВИТИ 7.4.2: перевірка відповіді
    async for part in parts:
        yield part


def mask_phones(text: str) -> str:
    # ВСТАВИТИ 7.4.3: маскуємо телефони
    return text
