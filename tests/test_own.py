"""My own tests for the tricky cases: dates, duplicates, ties and days with no orders."""
from datetime import datetime

from canteen.analysis import busiest_hour, clean, top_items
from canteen.forecast import forecast

MENU = {"Samosa": {"category": "Snacks", "price": 15.0}, "Lassi": {"category": "Drinks", "price": 35.0}}


def row(order_id, ts="2026-08-14 12:05", item="Samosa", qty="1", payment="upi"):
    return {"order_id": order_id, "timestamp": ts, "student_id": "S001", "item": item, "qty": qty,
            "price": "15", "payment": payment, "feedback": ""}


def order(ts, item="Samosa", qty=1):
    return {"order_id": "O1", "ts": ts, "student_id": "S001", "item": item, "qty": qty,
            "payment": "upi", "price": 15.0}


def test_impossible_date_is_dropped():
    assert clean([row("A", ts="32/13/2026 25:61")], MENU) == []


def test_unknown_payment_and_blank_qty_are_dropped():
    assert clean([row("A", payment="cheque"), row("B", qty="")], MENU) == []


def test_later_copy_of_a_broken_row_is_still_a_duplicate():
    assert clean([row("A", qty="0"), row("A", qty="1")], MENU) == []


def test_item_tie_is_alphabetical():
    orders = [order(datetime(2026, 8, 14, 12), "Samosa", 2), order(datetime(2026, 8, 14, 13), "Lassi", 2)]
    assert top_items(orders, 2) == [("Lassi", 2), ("Samosa", 2)]


def test_hour_tie_gives_earlier_hour():
    orders = [order(datetime(2026, 8, 14, 17)), order(datetime(2026, 8, 14, 9))]
    assert busiest_hour(orders) == 9


def test_day_with_no_orders_counts_as_zero():
    # Sold 8 on two of the last four Mondays and nothing on the other two, so Monday averages 4.
    mondays = [datetime(2026, 8, 3, 12), datetime(2026, 8, 17, 12)]
    orders = [order(day, qty=8) for day in mondays] + [order(datetime(2026, 8, 30, 12))]
    assert forecast(orders, days=1) == {"2026-08-31": {"Samosa": 4}}
    
def test_row_with_missing_field_is_dropped():
    assert clean([row("A", payment=None)], MENU) == []


def test_api_returns_404_for_item_not_on_menu():
    from fastapi.testclient import TestClient
    from api.app import app

    assert TestClient(app).get("/items/pizza").status_code == 404