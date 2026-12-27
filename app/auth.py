import hashlib
import hmac
import os
import secrets

import redis.asyncio as redis

from app import db
from app.config import settings
from app.types import User

SESSION_SECONDS = 8 * 3600
store = redis.from_url(settings.redis_url, decode_responses=True)


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"{salt.hex()}${digest.hex()}"


def check_password(password: str, stored: str) -> bool:
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


async def load_user(login: str) -> User | None:
    row = await db.fetch_one(
        """SELECT u.login, u.role, u.client_id, c.name AS client_name, u.driver_name
           FROM users u LEFT JOIN clients c ON c.id = u.client_id WHERE u.login = $1""", login)
    return User(**row) if row else None


async def login(username: str, password: str) -> str | None:
    row = await db.fetch_one("SELECT password_hash FROM users WHERE login = $1", username)
    if not row or not check_password(password, row["password_hash"]):
        return None
    token = secrets.token_urlsafe(32)
    await store.setex(f"session:{token}", SESSION_SECONDS, username)
    return token


async def user_for(token: str | None) -> User | None:
    username = await store.get(f"session:{token}") if token else None
    return await load_user(username) if username else None


async def logout(token: str) -> None:
    await store.delete(f"session:{token}")
