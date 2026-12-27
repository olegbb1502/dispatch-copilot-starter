"""5.3 Виклик інструментів MCP з API."""
import logging

from mcp.client import Client

from app.ai import identity
from app.config import settings
from app.types import Intent, User

log = logging.getLogger("tools")


async def gather_facts(intent: Intent, user: User) -> dict:
    # ВСТАВИТИ 5.3.2: код обирає інструмент
    return {}
