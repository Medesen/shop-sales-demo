import pandas as pd

from shop_sales.cleaning import clean_sales


def make_raw(rows):
    """Build a small raw table from (date, shop, sales, transactions) rows."""
    df = pd.DataFrame(rows, columns=["date", "shop", "sales", "transactions"])
    df["date"] = pd.to_datetime(df["date"])
    return df


def test_duplicate_rows_are_removed():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", 16500, 180),
        ]
    )

    cleaned = clean_sales(raw)

    assert len(cleaned) == 2


def test_rows_without_a_sales_figure_are_dropped():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["date"].dt.day.tolist() == [1]


def test_negative_sales_are_dropped():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", -16500, 180),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["sales"].tolist() == [16000]


def test_result_is_sorted_by_shop_then_date():
    raw = make_raw(
        [
            ("2026-06-02", "Station", 25000, 520),
            ("2026-06-01", "Station", 24000, 500),
            ("2026-06-01", "Harbour", 16000, 170),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["shop"].tolist() == ["Harbour", "Station", "Station"]
    assert cleaned["date"].dt.day.tolist() == [1, 1, 2]


def test_the_input_table_is_left_untouched():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", None, None),
        ]
    )

    clean_sales(raw)

    assert len(raw) == 2
