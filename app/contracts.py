"""Читання файлів договорів та запуск індексації."""
import logging

from app.ai import documents
from app.config import ROOT
from app.types import Contract

log = logging.getLogger("contracts")


def parse(text: str) -> Contract:
    head, _, body = text.partition("\n\n")
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    return Contract(number=meta["Договір"], client=meta["Клієнт"], version=int(meta["Версія"]),
                    active=meta["Статус"] == "чинний", text=body)


def load_all() -> list[Contract]:
    found = [parse(p.read_text()) for p in (ROOT / "data" / "contracts").glob("*.md")]
    return sorted(found, key=lambda c: (c.number, c.version))


async def index_all() -> None:
    for contract in load_all():
        chunks = documents.split_contract(contract)
        await documents.replace_version(contract)
        await documents.save_chunks(contract, chunks)
        log.info("Договір %s v%s: пунктів %s", contract.number, contract.version, len(chunks))
