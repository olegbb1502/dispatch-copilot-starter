import re

NUMBER = r"(?<![\d.,])(?:\d{1,3}(?:[\u00a0\u202f ,.'’]\d{3})+|\d+)(?:[.,]\d{1,2})?(?!\d)"
CURRENCY = r"(?:грн|гривень|гривні|гривня|гривнях|UAH|₴)"
MONEY = re.compile(rf"({NUMBER})\s*\**\s*{CURRENCY}|(?:UAH|₴)\s*({NUMBER})", re.IGNORECASE)


def money_in(text: str) -> set[int]:
    """Суми в гривнях, згадані в тексті: «2 400,00 грн» -> 2400."""
    amounts = set()
    for after, before in MONEY.findall(text):
        whole = re.sub(r"[.,]\d{1,2}$", "", after or before)
        amounts.add(int(re.sub(r"\D", "", whole)))
    return amounts


def format_money(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " грн"
