"""4.6 Документи."""
import re

from app import db, ollama
from app.types import Chunk, Contract

CLAUSE = re.compile(r"^(\d+\.\d+)\.\s+", re.MULTILINE)


def split_contract(contract: Contract) -> list[tuple[str, str]]:
    """Пари (номер пункту, текст)."""
    # ВСТАВИТИ 4.6.1: ділимо договір за пунктами
    return []


async def save_chunks(contract: Contract, chunks: list[tuple[str, str]]) -> None:
    # ВСТАВИТИ 4.6.2: ембедінги
    return None


async def replace_version(contract: Contract) -> None:
    # ВСТАВИТИ 4.6.3: заміна версії без дублів
    return None
