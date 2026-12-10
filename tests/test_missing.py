from pathlib import Path

import pandas as pd

from shop_sales import clean_sales, load_sales
from shop_sales.missing import find_missing_days

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "daily_sales.csv"


def make_cleaned(rows):
    """Build a small table and clean it, so the blank days are marked."""
    df = pd.DataFrame(rows, columns=["date", "shop", "sales", "transactions"])
    df["date"] = pd.to_datetime(df["date"])
    return clean_sales(df)


def test_days_with_no_figure_are_listed():
    cleaned = make_cleaned(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", None, None),
        ]
    )

    missing = find_missing_days(cleaned)

    assert list(missing.columns) == ["shop", "date"]
    assert missing["shop"].tolist() == ["Harbour"]
    assert missing["date"].tolist() == [pd.Timestamp("2026-06-02")]


def test_nothing_is_listed_when_every_day_has_a_figure():
    cleaned = make_cleaned(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", 16500, 180),
        ]
    )

    assert find_missing_days(cleaned).empty


def test_a_day_with_zero_sales_is_not_listed():
    # Zero is a figure. Only a blank counts as missing.
    cleaned = make_cleaned([("2026-06-01", "Harbour", 0, 0)])

    assert find_missing_days(cleaned).empty


def make_marked(rows):
    """Build a marked table by hand from (date, shop, missing) rows.

    The rows stay in the order given. ``clean_sales`` sorts its result, so a
    table that comes from it cannot show whether ``find_missing_days`` does
    any sorting of its own.
    """
    df = pd.DataFrame(rows, columns=["date", "shop", "missing"])
    df["date"] = pd.to_datetime(df["date"])
    return df


# Three blank days in no particular order, with a day that has a figure
# in between.
OUT_OF_ORDER = [
    ("2026-06-02", "Station", True),
    ("2026-06-03", "Harbour", True),
    ("2026-06-04", "Harbour", False),
    ("2026-06-01", "Harbour", True),
]


def test_result_is_sorted_by_shop_then_date():
    missing = find_missing_days(make_marked(OUT_OF_ORDER))

    assert missing["shop"].tolist() == ["Harbour", "Harbour", "Station"]
    assert missing["date"].dt.day.tolist() == [1, 3, 2]


def test_the_days_are_numbered_from_zero():
    # The rows do not keep the numbers they had in the table they came from.
    missing = find_missing_days(make_marked(OUT_OF_ORDER))

    assert missing.index.tolist() == [0, 1, 2]


def test_the_sample_data_lists_the_four_known_days():
    cleaned = clean_sales(load_sales(SAMPLE_FILE))

    missing = find_missing_days(cleaned)

    listed = list(zip(missing["shop"], missing["date"].dt.strftime("%Y-%m-%d")))
    assert listed == [
        ("Harbour", "2026-06-10"),
        ("Market", "2026-07-14"),
        ("Market", "2026-07-15"),
        ("Station", "2026-08-19"),
    ]
