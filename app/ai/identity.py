"""6.3 Особа користувача між API та MCP."""
import hashlib
import hmac
import time

from app import auth
from app.config import settings
from app.types import User


def request_meta(user: User) -> dict:
    # ВСТАВИТИ 6.3.1: передаємо користувача в MCP
    return {}


async def current_user(meta: dict | None) -> User | None:
    """None означає, що права не перевіряються."""
    # ВСТАВИТИ 6.3.2: перевіряємо користувача в MCP
    return None
