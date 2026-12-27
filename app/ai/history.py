"""2.4 Історія чату."""
import hashlib
import json

from app.ai import model

HISTORY_TOKENS = 600
_summaries: dict[str, str] = {}


def estimate_tokens(text: str) -> int:
    """Груба оцінка для українського тексту."""
    return len(text) // 3 + 1


def recent_messages(messages: list[dict]) -> list[dict]:
    # ВСТАВИТИ 2.4.1: останні повідомлення в межах бюджету
    return []


async def summarize(older: list[dict]) -> str:
    # ВСТАВИТИ 2.4.2: підсумок старих повідомлень
    return ""
