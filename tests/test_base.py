"""Тести звичайного коду: без моделі, бази та Redis."""
from app import access, auth, contracts, domain, penalty
from app.textutil import money_in
from app.types import User

RULES = [{"clause": "5.3", "min_delay_hours": 2, "percent": 5},
         {"clause": "5.4", "min_delay_hours": 12, "percent": 15}]


def test_penalty_main_case():
    assert penalty.calculate(48000, 3, RULES) == {"percent": 5.0, "amount_uah": 2400, "clause": "5.3"}


def test_penalty_thresholds():
    assert penalty.calculate(48000, 2, RULES) is None
    assert penalty.calculate(48000, 12, RULES)["clause"] == "5.3"
    assert penalty.calculate(62000, 13, RULES)["amount_uah"] == 9300


def test_access_by_role():
    trip = {"client_id": 1, "driver_login": "driver"}
    assert access.can_see(User("d", "dispatcher"), trip)
    assert access.can_see(User("m", "manager", client_id=1), trip)
    assert not access.can_see(User("m", "manager", client_id=2), trip)
    assert access.can_see(User("driver", "driver"), trip)
    assert not access.can_see(User("driver2", "driver"), trip)


def test_driver_card_has_no_money():
    card = {"trip": "UA-1042", "price_uah": 48000, "penalty": {}, "contract": "ПМ-17"}
    assert access.public_card(card, User("driver", "driver")) == {"trip": "UA-1042"}


def test_password():
    stored = auth.hash_password("demo")
    assert auth.check_password("demo", stored)
    assert not auth.check_password("Demo", stored)


def test_money_in():
    assert money_in("штраф 2 400,00 грн з **48,000 UAH**") == {2400, 48000}


def test_delivery_window():
    assert str(domain.next_delivery_slot("2026-12-27 14:00", 3)) == "2026-12-27 17:00:00"
    assert str(domain.next_delivery_slot("2026-12-27 19:00", 5)) == "2026-12-28 07:00:00"


def test_contract_headers():
    loaded = {(c.number, c.version): c.active for c in contracts.load_all()}
    assert loaded == {("ДТ-04", 1): True, ("ПМ-17", 1): False, ("ПМ-17", 2): True}


def test_money_does_not_glue_numbers():
    assert money_in("п. 5.3, 2 400 грн") == {2400}
    assert money_in("рейс UA-1042, 48 000 грн") == {48000}
    assert money_in("UAH 9999 та 9 300,50 грн") == {9999, 9300}
