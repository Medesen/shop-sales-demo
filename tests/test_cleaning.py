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


def test_rows_without_a_sales_figure_are_kept_and_marked():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["date"].dt.day.tolist() == [1, 2]
    assert cleaned["missing"].tolist() == [False, True]


def test_the_sales_figure_stays_blank_on_a_marked_row():
    # A blank must not turn into a zero, which would read as a day of no sales.
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-02", "Harbour", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["sales"].isna().tolist() == [False, True]


def test_a_blank_row_is_dropped_when_the_day_also_has_a_figure():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-01", "Harbour", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["sales"].tolist() == [16000]
    assert cleaned["missing"].tolist() == [False]


def test_a_blank_row_is_dropped_when_it_comes_before_the_figure():
    # The same day as in the test above, with the two rows the other way
    # round. The rule must not depend on the order of the rows.
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", None, None),
            ("2026-06-01", "Harbour", 16000, 170),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["sales"].tolist() == [16000]
    assert cleaned["missing"].tolist() == [False]


def test_two_different_figures_for_one_day_are_both_kept():
    # They are not exact duplicates, so cleaning leaves them alone. The rule
    # for blank rows must only ever remove blank rows.
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-01", "Harbour", 16500, 180),
        ]
    )

    cleaned = clean_sales(raw)

    assert sorted(cleaned["sales"].tolist()) == [16000, 16500]
    assert cleaned["missing"].tolist() == [False, False]


def test_a_figure_at_one_shop_does_not_cover_a_blank_at_another():
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", 16000, 170),
            ("2026-06-01", "Market", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["shop"].tolist() == ["Harbour", "Market"]
    assert cleaned["missing"].tolist() == [False, True]


def test_repeated_blank_rows_for_one_day_are_kept_once():
    # The two rows differ in their purchase count, so they are not exact
    # duplicates. The day should still be listed only once.
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", None, None),
            ("2026-06-01", "Harbour", None, 5),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["missing"].tolist() == [True]


def test_a_blank_row_is_kept_when_the_only_other_figure_is_negative():
    # The negative figure is thrown away, so the blank row is all we have.
    raw = make_raw(
        [
            ("2026-06-01", "Harbour", -16000, 170),
            ("2026-06-01", "Harbour", None, None),
        ]
    )

    cleaned = clean_sales(raw)

    assert cleaned["missing"].tolist() == [True]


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
    assert "missing" not in raw.columns
