"""9.6 Реліз."""
import os

from app import db


async def find_by_request_id(request_id: str) -> list[dict]:
    # ВСТАВИТИ 9.6.1: що зламалось, за request_id
    return []


def active_prompt_version() -> str:
    # ВСТАВИТИ 9.6.2: відкат промпту одним налаштуванням
    return "v1"
