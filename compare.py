"""Compares the forecasting methods on weeks hidden from them."""
from datetime import timedelta

from canteen.analysis import clean, load_menu, load_orders
from canteen.forecast import mae
from canteen.methods import blend, daily_table, last_week, to_forecast, trend_regression, weekday_average

first, items, table = daily_table(clean(load_orders("data/orders.csv"), load_menu("data/menu.csv")))

for weeks_back in (0, 1, 2):
    end = len(table) - 7 * weeks_back
    train, hidden = table[:end - 7], table[end - 7:end]
    start = first + timedelta(days=end - 7)
    actual = to_forecast(start, items, hidden)
    print(f"\nHidden week starting {start}")
    for method in (last_week, weekday_average, trend_regression, blend):
        error = mae(to_forecast(start, items, method(train, 7)), actual)
        print(f"  {method.__name__}: MAE {error:.2f}")