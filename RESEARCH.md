# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

My data covers 56 days (10 July to 3 September 2026), with no day missing. Weekdays differ a lot:
Wednesday averages 123.2 items and Sunday only 28.6. Demand is growing: the last 4 weeks averaged about
641 items against 557 for the first 4 (about 15% more), with some ups and downs.

## 2. The methods I compared

I hid my last 7 days (28 August to 3 September), forecast them from the earlier weeks, and measured the
error with `mae()`. I repeated this for two earlier weeks. `python compare.py` reproduces the weekly numbers, and `python avg.py` adds the averages.

| Method | How it works | 28 Aug | 21 Aug | 14 Aug | Average |
| --- | --- | --- | --- | --- | --- |
| Simple guess | Same day last week | 4.30 | 4.22 | 3.51 | 4.01 |
| Weekday average | Average of the last 4 same weekdays | 3.35 | 3.37 | 2.79 | 3.17 |
| Trend regression | Straight-line trend plus a level per weekday | 3.42 | 3.30 | 2.91 | 3.21 |
| Blend | Half of each of the two above | 3.38 | 3.34 | 2.81 | 3.18 |

## 3. What I chose and why

I chose the weekday average. It was best on the last week and, narrowly, on average. The differences
between it, the regression and the blend are too small to prove it is truly better. It is also the easiest
to explain to the manager: "next Wednesday will be like the average of the last four Wednesdays".

## 4. One number that shows it works

On the last hidden week, its error is about 22% lower than the simple guess (3.35 against 4.30).

## 5. Limitations and what I would try next

An average of past weeks can lag behind growth, so it may forecast too little. It also knows nothing about
holidays or exams. I chose using only three test weeks. With more data I would test more weeks and add a
college calendar.