"""3.4 Промпт."""
import json
import re

from app import ollama
from app.ai import release
from app.config import ROOT, settings
from app.types import Intent, Turn

INTENTS = ["penalty", "status", "find_delays", "contract", "reschedule", "other"]


def load_system_prompt() -> tuple[str, str]:
    """Текст системного промпту та його версія."""
    # ВСТАВИТИ 3.4.1: системний промпт з файлу
    return "", "none"


def build_messages(turn: Turn) -> list[dict]:
    # ВСТАВИТИ 3.4.2: складаємо запит
    return [*turn.history, {"role": "user", "content": turn.question}]


async def understand(question: str, history: list[dict]) -> Intent | None:
    # ВСТАВИТИ 3.4.3: розуміємо питання
    return None
