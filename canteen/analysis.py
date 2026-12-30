"""Part A: clean the canteen's orders and answer the manager's questions.

Write each function so it does exactly what its docstring says. `load_menu` is done for you.
You may use the standard library, or pandas if you prefer (add it to requirements.txt).
"""
from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime
from collections import Counter

PAYMENTS = ("cash", "upi", "card")

def parse_timestamp(text: str) -> datetime | None:
    """The date and time in `text`, or None if it matches neither format."""
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return None

def parse_qty(text: str) -> int | None:
    """The quantity as a whole number above 0, or None if it isn't one."""
    try:
        qty = int(text)
    except ValueError:
        return None
    if qty > 0:
        return qty
    return None


def tidy_name(text: str) -> str:
    """The name with single spaces and Title Case."""
    return " ".join(text.split()).title()

def clean_row(row: dict, menu: dict[str, dict]) -> dict | None:
    """One raw row as a clean order, or None if it is broken."""
    if None in row.values():
        return None
    ts = parse_timestamp(row["timestamp"])
    qty = parse_qty(row["qty"])
    item = tidy_name(row["item"])
    payment = row["payment"].strip().lower()
    if ts is None or qty is None or item not in menu or payment not in PAYMENTS:
        return None
    return {"order_id": row["order_id"], "ts": ts, "student_id": row["student_id"],
            "item": item, "qty": qty, "payment": payment, "price": menu[item]["price"]}
    

def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}. Done for you."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["item"]: {"category": r["category"], "price": float(r["price"])} for r in csv.DictReader(f)}


def load_orders(path: str | Path) -> list[dict]:
    """Every row of the raw orders CSV as a dict of strings (keys = the CSV's header), in file order."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """The orders you can trust, in file order. For each raw row:

    - an order_id seen before is a duplicate: keep only the first;
    - the timestamp is "YYYY-MM-DD HH:MM" or "DD/MM/YYYY HH:MM"; anything else: drop the row;
    - qty must be a whole number above 0, else drop the row;
    - the item name may have extra spaces or odd capitals ("  SAMOSA", "vada  pav"): tidy it to the menu's name
      (single spaces, Title Case); an item not on the menu: drop the row;
    - payment is cash, upi or card in any case, with spaces around it: store it lower case; anything else: drop;
    - ignore the raw price column: the price is the menu's.

    Each clean order is a dict with exactly these keys:
    {"order_id": str, "ts": datetime, "student_id": str, "item": str, "qty": int, "payment": str, "price": float}
    """
    seen_ids = set()
    orders = []
    for row in rows:
        if row["order_id"] in seen_ids:
            continue
        seen_ids.add(row["order_id"])
        order = clean_row(row, menu)
        if order is not None:
            orders.append(order)
    return orders

def order_value(order: dict) -> float:
    """The money taken for one order."""
    return order["qty"] * order["price"]

def total_revenue(orders: list[dict]) -> float:
    """The money taken: the sum of qty * price, rounded to 2 decimals."""
    return round(sum((order_value(o) for o in orders), 0.0), 2)


def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    """The n items sold most, as (item, total quantity), most first; a tie goes in alphabetical order."""
    totals = Counter()
    for o in orders:
        totals[o["item"]] += o["qty"]
    return sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))[:n]


def busiest_hour(orders: list[dict]) -> int:
    """The hour of the day (0-23) with the most orders (count orders, not quantity); a tie gives the earlier hour."""
    counts = Counter(o["ts"].hour for o in orders)
    return max(sorted(counts), key=counts.get)


def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    """Money taken per day as {"YYYY-MM-DD": revenue rounded to 2 decimals}, in date order."""
    totals = {}
    for o in orders:
        day = o["ts"].strftime("%Y-%m-%d")
        totals[day] = totals.get(day, 0.0) + order_value(o)
    return {day: round(totals[day], 2) for day in sorted(totals)}