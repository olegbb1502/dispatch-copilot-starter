"""Штраф рахує код, а не модель."""
from decimal import ROUND_HALF_UP, Decimal


def calculate(price: int, delay_hours: float, rules: list[dict]) -> dict | None:
    """rules: чинні правила договору {clause, min_delay_hours, percent}."""
    matched = [r for r in rules if delay_hours > float(r["min_delay_hours"])]
    if not matched:
        return None
    rule = max(matched, key=lambda r: float(r["min_delay_hours"]))
    percent = Decimal(str(rule["percent"]))
    amount = (Decimal(price) * percent / 100).quantize(Decimal(1), ROUND_HALF_UP)
    return {"percent": float(percent), "amount_uah": int(amount), "clause": rule["clause"]}
