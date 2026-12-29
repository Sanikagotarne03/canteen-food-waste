"""Forecasting methods. Each takes a (days x items) table and returns the next `days` rows."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np


def daily_table(orders: list[dict]) -> tuple[date, list[str], np.ndarray]:
    """The first date, the item names and the quantity sold per day and item."""
    first = min(o["ts"] for o in orders).date()
    last = max(o["ts"] for o in orders).date()
    items = sorted({o["item"] for o in orders})
    table = np.zeros(((last - first).days + 1, len(items)))
    for o in orders:
        table[(o["ts"].date() - first).days, items.index(o["item"])] += o["qty"]
    return first, items, table


def last_week(table: np.ndarray, days: int) -> np.ndarray:
    """The simple guess: the same as the same weekday last week."""
    return table[-7:][np.arange(days) % 7]


def weekday_average(table: np.ndarray, days: int, weeks: int = 4) -> np.ndarray:
    """The average of the same weekday over the last few weeks."""
    if len(table) < 7:
        return np.tile(table.mean(axis=0), (days, 1))
    weeks = min(weeks, len(table) // 7)
    pattern = table[-7 * weeks:].reshape(weeks, 7, -1).mean(axis=0)
    return pattern[np.arange(days) % 7]

def trend_regression(table: np.ndarray, days: int) -> np.ndarray:
    """A straight-line trend plus a separate level for each weekday."""
    def features(t: np.ndarray) -> np.ndarray:
        return np.column_stack([t, np.eye(7)[t % 7]])

    past = np.arange(len(table))
    weights = np.linalg.lstsq(features(past), table, rcond=None)[0]
    return features(np.arange(len(table), len(table) + days)) @ weights
    
def blend(table: np.ndarray, days: int) -> np.ndarray:
    """Half weekday average, half trend regression."""
    return (weekday_average(table, days) + trend_regression(table, days)) / 2
    


def to_forecast(start: date, items: list[str], values: np.ndarray) -> dict[str, dict[str, int]]:
    """Turn a table of numbers into {"YYYY-MM-DD": {item: whole quantity}}."""
    return {str(start + timedelta(days=d)): {item: max(0, round(float(v))) for item, v in zip(items, row)}
            for d, row in enumerate(values)}