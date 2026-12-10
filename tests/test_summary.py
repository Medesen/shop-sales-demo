import pandas as pd

from shop_sales.summary import weekly_summary


def make_clean(rows):
    """Build a small cleaned table from (date, shop, sales, transactions) rows."""
    df = pd.DataFrame(rows, columns=["date", "shop", "sales", "transactions"])
    df["date"] = pd.to_datetime(df["date"])
    return df


# 2026-06-01 is a Monday, so 1 to 7 June is one full week.
ONE_SHOP_TWO_WEEKS = [
    ("2026-06-01", "Harbour", 100, 10),
    ("2026-06-03", "Harbour", 300, 30),
    ("2026-06-07", "Harbour", 200, 20),
    ("2026-06-08", "Harbour", 400, 40),
]


def test_one_row_per_shop_per_week():
    rows = ONE_SHOP_TWO_WEEKS + [("2026-06-02", "Station", 500, 50)]

    summary = weekly_summary(make_clean(rows))

    assert len(summary) == 3


def test_weeks_start_on_monday():
    summary = weekly_summary(make_clean(ONE_SHOP_TWO_WEEKS))

    assert summary["week_start"].dt.strftime("%Y-%m-%d").tolist() == [
        "2026-06-01",
        "2026-06-08",
    ]


def test_totals_and_transactions_are_added_up():
    summary = weekly_summary(make_clean(ONE_SHOP_TWO_WEEKS))

    first_week = summary.iloc[0]
    assert first_week["total_sales"] == 600
    assert first_week["transactions"] == 60


def test_average_only_counts_days_with_figures():
    # The first week has figures for three days, not seven.
    summary = weekly_summary(make_clean(ONE_SHOP_TWO_WEEKS))

    first_week = summary.iloc[0]
    assert first_week["days_reported"] == 3
    assert first_week["avg_daily_sales"] == 200


def test_best_day_is_the_day_with_the_highest_sales():
    summary = weekly_summary(make_clean(ONE_SHOP_TWO_WEEKS))

    assert summary.iloc[0]["best_day"] == pd.Timestamp("2026-06-03")
