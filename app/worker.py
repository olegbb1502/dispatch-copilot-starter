"""Фоновий обробник: бере завдання з черги Redis."""
import asyncio
import logging

from app import contracts, db
from app.auth import store

log = logging.getLogger("worker")


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    await db.init()
    await store.lpush("jobs", "reindex")
    while True:
        job = await store.brpop("jobs", timeout=2)
        if not job or job[1] != "reindex":
            continue
        try:
            await contracts.index_all()
            log.info("Індексацію завершено")
        except Exception as error:
            log.error("Індексація не вдалася (%r), повторю за 15 секунд", error)
            await asyncio.sleep(15)
            await store.lpush("jobs", "reindex")


if __name__ == "__main__":
    asyncio.run(main())
