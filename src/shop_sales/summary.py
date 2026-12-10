"""Turn cleaned daily sales into one row per shop per week."""

import pandas as pd


def _week_start(dates: pd.Series) -> pd.Series:
    """Return the Monday of the week each date falls in."""
    return dates - pd.to_timedelta(dates.dt.weekday, unit="D")


def _total(figures: pd.Series) -> float:
    """Add the figures up, leaving the answer blank if there are none.

    A plain sum of nothing is zero, which would read as a week with no sales.
    """
    return figures.sum(min_count=1)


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

    Days with no sales figure are not counted as days with zero sales. They
    add nothing to the total, they are left out of the average, and they are
    not counted in ``days_reported``.

    A week in which no day has a figure still gets a row, so the gap can be
    seen. Its ``days_reported`` is 0 and its other figures are blank.
    """
    daily = df.copy()
    daily["week_start"] = _week_start(daily["date"])
    grouped = daily.groupby(["shop", "week_start"])

    summary = grouped.agg(
        total_sales=("sales", _total),
        avg_daily_sales=("sales", "mean"),
        days_reported=("sales", "count"),
        transactions=("transactions", _total),
    ).reset_index()

    # The best day is picked among the days that have a figure. A week with
    # no figures has no best day, and the left merge keeps its row anyway.
    with_figures = daily.dropna(subset=["sales"])
    best_rows = with_figures.groupby(["shop", "week_start"])["sales"].idxmax()
    best = with_figures.loc[best_rows, ["shop", "week_start", "date"]]
    best = best.rename(columns={"date": "best_day"})

    return summary.merge(best, on=["shop", "week_start"], how="left")
