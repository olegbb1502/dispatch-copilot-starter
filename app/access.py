"""Права доступу перевіряє код, а не промпт."""
from app.types import User

FULL_ACCESS = ("dispatcher", "admin")
PRIVATE_FIELDS = ("price_uah", "penalty", "contract", "contract_version")


def can_see(user: User, trip: dict) -> bool:
    if user.role in FULL_ACCESS:
        return True
    if user.role == "manager":
        return trip["client_id"] == user.client_id
    if user.role == "driver":
        return trip["driver_login"] == user.login
    return False


def public_card(card: dict, user: User) -> dict:
    """Картка рейсу для показу людині: водій не бачить цін і штрафів."""
    if user.role != "driver":
        return card
    return {k: v for k, v in card.items() if k not in PRIVATE_FIELDS}
