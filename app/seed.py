"""Тестові дані. Усі компанії, люди, телефони та суми вигадані."""
from datetime import datetime

from app.auth import hash_password

CLIENTS = ["Приклад-Маркет", "Демо-Техніка"]
CONTRACTS = {"ПМ-17": "Приклад-Маркет", "ДТ-04": "Демо-Техніка"}
# договір, версія, чинна, пункт, понад скільки годин, відсоток
RULES = [
    ("ПМ-17", 1, False, "5.3", 4, 3),
    ("ПМ-17", 2, True, "5.3", 2, 5),
    ("ПМ-17", 2, True, "5.4", 12, 15),
    ("ДТ-04", 1, True, "5.3", 4, 4),
    ("ДТ-04", 1, True, "5.4", 12, 10),
]
USERS = [
    ("dispatcher", "dispatcher", None, None),
    ("admin", "admin", None, None),
    ("manager", "manager", "Приклад-Маркет", None),
    ("driver", "driver", None, "Водій Перший"),
    ("driver2", "driver", None, "Водій Другий"),
]
# номер, договір, водій, звідки, куди, план, затримка, ціна, статус
TRIPS = [
    ("UA-1042", "ПМ-17", "driver", "Київ", "Львів", "2026-12-27 14:00", 3, 48000, "в дорозі"),
    ("UA-1043", "ПМ-17", "driver2", "Київ", "Одеса", "2026-12-27 12:00", 0, 39000, "в дорозі"),
    ("UA-1044", "ПМ-17", "driver2", "Харків", "Львів", "2026-12-26 10:00", 13, 62000, "в дорозі"),
    ("UA-1045", "ПМ-17", "driver", "Дніпро", "Київ", "2026-12-28 09:00", 1.5, 27000, "в дорозі"),
    ("UA-1046", "ДТ-04", "driver2", "Львів", "Харків", "2026-12-27 18:00", 6, 55000, "в дорозі"),
    ("UA-1047", "ДТ-04", "driver2", "Одеса", "Вінниця", "2026-12-28 11:00", 0, 21000, "заплановано"),
    ("UA-1048", "ПМ-17", "driver", "Львів", "Київ", "2026-12-29 08:00", 0, 46000, "заплановано"),
    ("UA-1049", "ДТ-04", "driver", "Київ", "Полтава", "2026-12-27 16:00", 2, 18000, "в дорозі"),
    ("UA-1050", "ПМ-17", "driver2", "Київ", "Ужгород", "2026-12-27 19:00", 5, 71000, "в дорозі"),
    ("UA-1051", "ДТ-04", "driver2", "Запоріжжя", "Луцьк", "2026-12-26 15:00", 14, 64000, "в дорозі"),
    ("UA-1052", "ПМ-17", "driver2", "Чернігів", "Київ", "2026-12-26 13:00", 0, 12000, "доставлено"),
    ("UA-1053", "ДТ-04", "driver2", "Суми", "Київ", "2026-12-27 20:00", 3, 23000, "в дорозі"),
]


async def seed(conn) -> None:
    if await conn.fetchval("SELECT count(*) FROM users"):
        return
    async with conn.transaction():
        ids = {}
        for name in CLIENTS:
            ids[name] = await conn.fetchval("INSERT INTO clients (name) VALUES ($1) RETURNING id", name)
        for login, role, client, driver in USERS:
            await conn.execute("INSERT INTO users VALUES ($1,$2,$3,$4,$5)",
                               login, hash_password("demo"), role, ids.get(client), driver)
        for number, client in CONTRACTS.items():
            await conn.execute("INSERT INTO contracts VALUES ($1,$2)", number, ids[client])
        await conn.executemany("INSERT INTO penalty_rules VALUES ($1,$2,$3,$4,$5,$6)", RULES)
        for i, (number, contract, driver, origin, dest, planned, delay, price, status) in enumerate(TRIPS):
            await conn.execute(
                """INSERT INTO trips (number, client_id, contract, driver_login, origin, destination,
                   planned_at, delay_hours, price_uah, status, contact_phone)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)""",
                number, ids[CONTRACTS[contract]], contract, driver, origin, dest,
                datetime.fromisoformat(planned), delay, price, status, f"+38 (000) 000-00-{i:02d}")
