"""Спільні типи даних та помилки."""
from dataclasses import dataclass, field


@dataclass
class User:
    login: str
    role: str
    client_id: int | None = None
    client_name: str | None = None
    driver_name: str | None = None


@dataclass
class Chunk:
    contract: str
    clause: str
    text: str
    version: int
    client_id: int
    distance: float = 0.0


@dataclass
class Contract:
    number: str
    client: str
    version: int
    active: bool
    text: str


@dataclass
class Intent:
    intent: str = "other"
    trip: str | None = None
    min_hours: float | None = None
    question: str = ""


@dataclass
class Turn:
    """Усе, що відомо про один запит користувача."""

    request_id: str
    user: User
    question: str
    history: list[dict] = field(default_factory=list)
    intent: Intent = field(default_factory=Intent)
    facts: dict = field(default_factory=dict)
    clauses: list[Chunk] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)


class ModelError(Exception):
    """Модель недоступна. Текст помилки показуємо користувачу."""


class Busy(Exception):
    """Забагато паралельних запитів."""


class AnswerRejected(Exception):
    """Відповідь моделі не пройшла перевірку."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason
