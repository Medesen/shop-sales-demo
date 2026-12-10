"""Turn cleaned daily sales into one row per shop per week."""

import pandas as pd


def _ws(dates: pd.Series) -> pd.Series:
    """Return the Monday of the week each date falls in."""
    return dates - pd.to_timedelta(dates.dt.weekday, unit="D")


def weekly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarise cleaned daily sales by shop and week.

    Weeks run from Monday to Sunday. Each row of the result describes one
    shop in one week:

    * ``total_sales``: the week's sales added up
    * ``avg_daily_sales``: the total divided by the number of days we have
      figures for
    * ``days_reported``: how many days we have figures for (7 in a full week)
    * ``transactions``: the number of purchases that week
    * ``best_day``: the date with the highest sales that week
    """
    tmp = df.copy()
    tmp["week_start"] = _ws(tmp["date"])
    grouped = tmp.groupby(["shop", "week_start"])

    res = grouped.agg(
        total_sales=("sales", "sum"),
        avg_daily_sales=("sales", "mean"),
        days_reported=("sales", "count"),
        transactions=("transactions", "sum"),
    ).reset_index()

    best = tmp.loc[grouped["sales"].idxmax(), ["shop", "week_start", "date"]]
    best = best.rename(columns={"date": "best_day"})

    return res.merge(best, on=["shop", "week_start"])
