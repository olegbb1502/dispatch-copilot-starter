"""5.4 Дії."""
import json
import secrets
from datetime import datetime

from app import db, domain
from app.access import FULL_ACCESS
from app.auth import store
from app.types import Intent, User


async def propose_reschedule(intent: Intent, user: User, facts: dict) -> dict | None:
    # ВСТАВИТИ 5.4.1: пропозиція перенести доставку
    return None


async def run_confirmed(action_id: str, user: User) -> str | None:
    # ВСТАВИТИ 5.4.2: виконання після підтвердження, один раз
    return None
