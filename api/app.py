"""Part C (stretch): a small API over your cleaned data.

    uvicorn api.app:app --reload      then open http://127.0.0.1:8000/docs
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException

from canteen.analysis import busiest_hour, clean, load_menu, load_orders, tidy_name, top_items, total_revenue

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="Canteen")


def orders() -> list[dict]:
    menu = load_menu(ROOT / "data" / "menu.csv")
    return clean(load_orders(ROOT / "data" / "orders.csv"), menu)


@app.get("/summary")
def summary() -> dict:
    """{"total_revenue": float, "busiest_hour": int, "top_items": [{"item": str, "qty": int}, ...] (the top 3)}"""
    sold = orders()
    top = [{"item": name, "qty": qty} for name, qty in top_items(sold, 3)]
    return {"total_revenue": total_revenue(sold), "busiest_hour": busiest_hour(sold), "top_items": top}


@app.get("/items/{name}")
def item(name: str) -> dict:
    """{"item": str, "qty": int, "revenue": float} for one menu item (any capitals); 404 when it isn't on the menu."""
    item_name = tidy_name(name)
    if item_name not in load_menu(ROOT / "data" / "menu.csv"):
        raise HTTPException(404, "item is not on the menu")
    sold = [o for o in orders() if o["item"] == item_name]
    return {"item": item_name, "qty": sum(o["qty"] for o in sold), "revenue": total_revenue(sold)}

@app.get("/")
def home():
    return {"message": "Canteen API is running", "try": ["/summary", "/items/samosa", "/docs"]}
