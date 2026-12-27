"""Рейси та доставка. Звичайний код без AI."""
from datetime import datetime, time, timedelta

from app import access, db, penalty
from app.textutil import format_money
from app.types import User

WINDOW_START, WINDOW_END = time(7, 0), time(21, 0)
TRIP_SQL = """SELECT t.*, c.name AS client FROM trips t JOIN clients c ON c.id = t.client_id"""


async def _card(trip: dict) -> dict:
    rules = await db.fetch(
        "SELECT clause, min_delay_hours, percent, version FROM penalty_rules WHERE contract=$1 AND active",
        trip["contract"])
    fine = penalty.calculate(trip["price_uah"], float(trip["delay_hours"]), rules)
    if fine:
        # Готове речення: модель не має вирішувати, хто кому платить.
        fine["summary"] = (
            f"Штраф є: {fine['percent']:g}% від {format_money(trip['price_uah'])} = "
            f"{format_money(fine['amount_uah'])} (договір {trip['contract']}, п. {fine['clause']}). "
            "Платить перевізник, тобто ми.")
    else:
        fine = {"summary": "Штрафу немає: затримка не перевищує поріг за договором."}
    return {
        "trip": trip["number"], "client": trip["client"], "client_id": trip["client_id"],
        "origin": trip["origin"], "destination": trip["destination"], "status": trip["status"],
        "planned_delivery": trip["planned_at"].isoformat(sep=" ", timespec="minutes"),
        "delay_hours": float(trip["delay_hours"]),
        "rescheduled_to": trip["rescheduled_to"] and trip["rescheduled_to"].isoformat(sep=" ", timespec="minutes"),
        "price_uah": trip["price_uah"],
        "contract": trip["contract"], "contract_version": max((r["version"] for r in rules), default=0),
        "trip_version": trip["version"], "delivery_window": "07:00–21:00", "penalty": fine,
    }


async def shipment_card(number: str, user: User | None) -> dict:
    """user=None: без перевірки прав."""
    trip = await db.fetch_one(TRIP_SQL + " WHERE t.number = $1", number.upper())
    # Чужий рейс і неіснуючий виглядають однаково.
    if not trip or (user and not access.can_see(user, trip)):
        return {"error": f"Рейс {number.upper()} не знайдено."}
    return await _card(trip)


async def delayed_shipments(min_hours: float, user: User | None) -> dict:
    trips = await db.fetch(
        TRIP_SQL + " WHERE t.delay_hours > $1 AND t.status <> 'доставлено' ORDER BY t.number", min_hours)
    return {"delayed": [await _card(t) for t in trips if not user or access.can_see(user, t)]}


def trip_card_text(card: dict) -> str:
    """Картка рейсу готовим текстом, без моделі."""
    lines = [
        f"Рейс {card['trip']}: {card['origin']} → {card['destination']}, клієнт {card['client']}.",
        f"Статус: {card['status']}, затримка {card['delay_hours']:g} год, планова доставка {card['planned_delivery']}.",
    ]
    if card.get("rescheduled_to"):
        lines.append(f"Нова домовлена доставка: {card['rescheduled_to']}.")
    if "price_uah" in card:
        fine = card.get("penalty")
        lines.append(f"Вартість: {format_money(card['price_uah'])}.")
        lines.append(
            f"Штраф: {fine['percent']:g}% = {format_money(fine['amount_uah'])} "
            f"(договір {card['contract']}, п. {fine['clause']})." if fine and "amount_uah" in fine else "Штрафу немає.")
    return "\n".join(lines)


def next_delivery_slot(planned: str, delay_hours: float) -> datetime:
    """Новий час доставки в межах вікна 07:00–21:00."""
    new = datetime.fromisoformat(planned) + timedelta(hours=delay_hours)
    if new.time() < WINDOW_START:
        return datetime.combine(new.date(), WINDOW_START)
    if new.time() > WINDOW_END:
        return datetime.combine(new.date() + timedelta(days=1), WINDOW_START)
    return new
