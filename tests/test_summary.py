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


# The same two weeks, with a day that has no sales figure added to the first.
WITH_A_BLANK_DAY = ONE_SHOP_TWO_WEEKS + [("2026-06-04", "Harbour", None, None)]


def test_a_day_with_no_figure_does_not_change_the_weekly_figures():
    without = weekly_summary(make_clean(ONE_SHOP_TWO_WEEKS))

    with_blank = weekly_summary(make_clean(WITH_A_BLANK_DAY))

    pd.testing.assert_frame_equal(with_blank, without, check_dtype=False)


def test_a_day_with_no_figure_is_not_counted_as_a_day_with_zero_sales():
    # Counted as zero, the blank day would pull the average down from 200
    # to 150 and push the day count up from 3 to 4.
    summary = weekly_summary(make_clean(WITH_A_BLANK_DAY))

    first_week = summary.iloc[0]
    assert first_week["days_reported"] == 3
    assert first_week["avg_daily_sales"] == 200
    assert first_week["total_sales"] == 600


def test_a_week_with_no_figures_keeps_its_row_with_blank_figures():
    rows = [
        ("2026-06-01", "Harbour", 100, 10),
        ("2026-06-08", "Harbour", None, None),
        ("2026-06-09", "Harbour", None, None),
    ]

    summary = weekly_summary(make_clean(rows))

    assert len(summary) == 2
    empty_week = summary.iloc[1]
    assert empty_week["week_start"] == pd.Timestamp("2026-06-08")
    assert empty_week["days_reported"] == 0
    # Blank, not zero: a total of zero would read as a week with no sales.
    assert pd.isna(empty_week["total_sales"])
    assert pd.isna(empty_week["avg_daily_sales"])
    assert pd.isna(empty_week["transactions"])
    assert pd.isna(empty_week["best_day"])
