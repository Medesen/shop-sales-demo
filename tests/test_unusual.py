from pathlib import Path

import pandas as pd
import pytest

from shop_sales import clean_sales, load_sales
from shop_sales.unusual import MAD_TO_STD, find_unusual_days

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "daily_sales.csv"


def make_clean(rows):
    """Build a small cleaned table from (date, shop, sales, transactions) rows."""
    df = pd.DataFrame(rows, columns=["date", "shop", "sales", "transactions"])
    df["date"] = pd.to_datetime(df["date"])
    return df


def ordinary_days(shop, typical, step=10, days=20):
    """Return rows for ``days`` ordinary days spread evenly around ``typical``.

    The sales walk through five levels: two steps below ``typical``, one
    below, ``typical`` itself, one above and two above. With twenty days the
    median is ``typical`` and the typical gap is one ``step``. Both stay put
    when a few odd days are added, which keeps the sums in the tests easy.

    A ``step`` of zero gives a shop with the same sales every day.
    """
    dates = pd.date_range("2026-06-01", periods=days)
    return [
        (f"{date:%Y-%m-%d}", shop, typical + step * (i % 5 - 2), 10)
        for i, date in enumerate(dates)
    ]


def test_a_day_far_above_normal_is_flagged():
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 2000, 10)]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["date"].tolist() == [pd.Timestamp("2026-07-01")]
    assert unusual.iloc[0]["distance"] > 3


def test_a_day_far_below_normal_is_flagged():
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 100, 10)]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["date"].tolist() == [pd.Timestamp("2026-07-01")]
    assert unusual.iloc[0]["distance"] < -3


def test_ordinary_days_are_not_flagged():
    unusual = find_unusual_days(make_clean(ordinary_days("Harbour", 1000)))

    assert unusual.empty
    assert list(unusual.columns) == [
        "shop",
        "date",
        "sales",
        "shop_median",
        "shop_spread",
        "distance",
    ]


def test_one_extreme_value_does_not_hide_other_unusual_days():
    # This is the case the median was chosen for. The first figure is a typing
    # error with an extra zero. Measured with an average and a standard
    # deviation, it made the half day and the event day look normal.
    rows = ordinary_days("Station", 27000, step=1000) + [
        ("2026-07-08", "Station", 231400, 481),
        ("2026-06-16", "Station", 10385, 220),
        ("2026-07-31", "Station", 48005, 1035),
    ]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["date"].dt.strftime("%Y-%m-%d").tolist() == [
        "2026-06-16",
        "2026-07-08",
        "2026-07-31",
    ]
    assert (unusual["shop_median"] == 27000).all()


def test_each_shop_is_measured_against_its_own_normal():
    # 10,000 is an ordinary day at Station but far too much for Market.
    rows = (
        ordinary_days("Market", 1000)
        + ordinary_days("Station", 10000, step=100)
        + [("2026-07-01", "Market", 10000, 10)]
    )

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["shop"].tolist() == ["Market"]
    assert unusual["sales"].tolist() == [10000]


def test_the_median_the_spread_and_the_distance_are_reported():
    # The median is 1,000 and the typical gap is one step of 10.
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 2000, 10)]

    flagged = find_unusual_days(make_clean(rows)).iloc[0]

    assert flagged["shop_median"] == 1000
    assert flagged["shop_spread"] == pytest.approx(MAD_TO_STD * 10)
    assert flagged["distance"] == pytest.approx(1000 / (MAD_TO_STD * 10))


def test_a_lower_threshold_flags_more_days():
    # 1,040 is 40 above the median, which is about 2.7 spreads.
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 1040, 10)]
    cleaned = make_clean(rows)

    assert find_unusual_days(cleaned).empty
    assert len(find_unusual_days(cleaned, threshold=2)) == 1


def test_the_cut_off_is_three_when_none_is_given():
    # 1,040 is about 2.7 spreads above the median and 1,050 is about 3.4.
    rows = ordinary_days("Harbour", 1000) + [
        ("2026-07-01", "Harbour", 1040, 10),
        ("2026-07-02", "Harbour", 1050, 10),
    ]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["sales"].tolist() == [1050]


def test_a_day_exactly_at_the_cut_off_is_not_flagged():
    # The rule says "more than". The cut-off is set to the exact distance of
    # the odd day, and then to a little less.
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 2000, 10)]
    cleaned = make_clean(rows)
    distance = find_unusual_days(cleaned).iloc[0]["distance"]

    assert find_unusual_days(cleaned, threshold=distance).empty
    assert len(find_unusual_days(cleaned, threshold=distance - 0.001)) == 1


def test_the_flagged_days_are_numbered_from_zero():
    # The odd day is row 20 of the table it comes from. It does not keep
    # that number.
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 2000, 10)]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual.index.tolist() == [0]


def test_result_is_sorted_by_shop_then_date():
    rows = (
        ordinary_days("Station", 10000, step=100)
        + ordinary_days("Harbour", 1000)
        + [
            ("2026-08-02", "Station", 90000, 10),
            ("2026-08-02", "Harbour", 9000, 10),
            ("2026-08-01", "Harbour", 9000, 10),
        ]
    )

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["shop"].tolist() == ["Harbour", "Harbour", "Station"]
    assert unusual["date"].dt.day.tolist() == [1, 2, 2]


@pytest.mark.parametrize("sales", [16000, 0.1, 3333333.33])
def test_a_shop_with_the_same_sales_every_day_has_nothing_flagged(sales):
    # Decimal figures are included because the rounding a computer does with
    # them must not turn a steady shop into an unusual one.
    rows = ordinary_days("Harbour", sales, step=0)

    unusual = find_unusual_days(make_clean(rows))

    assert unusual.empty


def test_nothing_is_flagged_when_most_days_have_the_same_sales():
    # A known limit. More than half the days are identical, so the typical
    # gap is zero and there is nothing to measure the odd day against.
    rows = ordinary_days("Harbour", 1000, step=0) + [
        ("2026-07-01", "Harbour", 1001, 10),
        ("2026-07-02", "Harbour", 5000, 10),
    ]

    unusual = find_unusual_days(make_clean(rows))

    assert unusual.empty


def test_days_with_no_figure_are_ignored():
    rows = ordinary_days("Harbour", 1000) + [("2026-07-01", "Harbour", 2000, 10)]
    blank_days = [
        ("2026-07-02", "Harbour", None, None),
        ("2026-07-03", "Harbour", None, None),
    ]
    without = find_unusual_days(make_clean(rows))

    with_blanks = find_unusual_days(make_clean(rows + blank_days))

    # The blank days are not flagged, and what counts as normal is unchanged.
    pd.testing.assert_frame_equal(with_blanks, without, check_dtype=False)


def test_a_shop_with_a_single_day_has_nothing_flagged():
    unusual = find_unusual_days(make_clean([("2026-06-01", "Harbour", 16000, 170)]))

    assert unusual.empty


def test_a_steady_shop_does_not_hide_an_unusual_day_elsewhere():
    rows = (
        ordinary_days("Market", 1000, step=0)
        + ordinary_days("Harbour", 1000)
        + [("2026-07-01", "Harbour", 2000, 10)]
    )

    unusual = find_unusual_days(make_clean(rows))

    assert unusual["shop"].tolist() == ["Harbour"]


def test_the_input_table_is_left_untouched():
    cleaned = make_clean(ordinary_days("Harbour", 1000))
    columns_before = list(cleaned.columns)

    find_unusual_days(cleaned)

    assert list(cleaned.columns) == columns_before


@pytest.mark.parametrize("threshold", [0, -3])
def test_threshold_must_be_above_zero(threshold):
    cleaned = make_clean(ordinary_days("Harbour", 1000))

    with pytest.raises(ValueError, match="threshold"):
        find_unusual_days(cleaned, threshold=threshold)


def test_the_sample_data_flags_the_five_known_days():
    # The README lists these days. Station on 8 July is the typing error. The
    # two Station days around it are the ones the first version of the rule
    # missed.
    cleaned = clean_sales(load_sales(SAMPLE_FILE))

    unusual = find_unusual_days(cleaned)

    flagged = list(zip(unusual["shop"], unusual["date"].dt.strftime("%Y-%m-%d")))
    assert flagged == [
        ("Harbour", "2026-07-25"),
        ("Market", "2026-06-23"),
        ("Station", "2026-06-16"),
        ("Station", "2026-07-08"),
        ("Station", "2026-07-31"),
    ]
