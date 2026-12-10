import pandas as pd

from shop_sales.report import format_report, write_report

SUMMARY = pd.DataFrame(
    {
        "shop": ["Harbour"],
        "week_start": pd.to_datetime(["2026-06-01"]),
        "total_sales": [32500.0],
        "avg_daily_sales": [16250.0],
        "days_reported": [2],
        "transactions": [350.0],
        "best_day": pd.to_datetime(["2026-06-02"]),
    }
)

UNUSUAL_COLUMNS = ["shop", "date", "sales", "shop_median", "shop_spread", "distance"]


def make_unusual(rows):
    """Build a table of flagged days in the shape ``find_unusual_days`` returns."""
    df = pd.DataFrame(rows, columns=UNUSUAL_COLUMNS)
    df["date"] = pd.to_datetime(df["date"])
    return df


TWO_UNUSUAL_DAYS = make_unusual(
    [
        ("Harbour", "2026-07-25", 44351.0, 18067.0, 2166.0, 12.13),
        ("Market", "2026-06-23", 4224.0, 12650.0, 1400.0, -6.02),
    ]
)


def test_unusual_days_are_listed_with_their_figures():
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS)

    assert "Unusual days" in report
    assert "Harbour  Sat 25 Jul 2026      44,351     18,067  12.1 above" in report
    assert "Market   Tue 23 Jun 2026       4,224     12,650  6.0 below" in report


def test_unusual_days_come_after_the_weekly_figures():
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS)

    assert report.index("All weeks") < report.index("Unusual days")


def test_the_report_says_so_when_no_day_is_unusual():
    report = format_report(SUMMARY, make_unusual([]))

    assert "Unusual days" in report
    assert "None in this file." in report


def test_the_section_quotes_the_threshold_it_is_given():
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS, threshold=2.5)

    assert "distance above 2.5" in report


def test_a_long_shop_name_does_not_run_into_the_date():
    unusual = make_unusual(
        [("Central Station Kiosk", "2026-07-25", 44351.0, 18067.0, 2166.0, 12.13)]
    )

    report = format_report(SUMMARY, unusual)

    assert "Central Station Kiosk  Sat 25 Jul 2026" in report


def test_the_section_is_left_out_when_no_unusual_days_are_passed():
    report = format_report(SUMMARY)

    assert "Unusual days" not in report


def test_write_report_includes_the_unusual_days(tmp_path):
    path = write_report(SUMMARY, tmp_path / "report.txt", TWO_UNUSUAL_DAYS)

    assert "Sat 25 Jul 2026" in path.read_text(encoding="utf-8")


def test_write_report_quotes_the_threshold_it_is_given(tmp_path):
    path = write_report(
        SUMMARY, tmp_path / "report.txt", TWO_UNUSUAL_DAYS, threshold=2.5
    )

    assert "distance above 2.5" in path.read_text(encoding="utf-8")


def make_missing(rows):
    """Build a table of blank days in the shape ``find_missing_days`` returns."""
    df = pd.DataFrame(rows, columns=["shop", "date"])
    df["date"] = pd.to_datetime(df["date"])
    return df


TWO_MISSING_DAYS = make_missing(
    [
        ("Harbour", "2026-06-10"),
        ("Market", "2026-07-14"),
    ]
)


def test_days_with_no_figure_are_listed():
    report = format_report(SUMMARY, missing=TWO_MISSING_DAYS)

    assert "Days with no sales figure" in report
    assert "Harbour  Wed 10 Jun 2026" in report
    assert "Market   Tue 14 Jul 2026" in report


def test_the_report_says_so_when_every_day_has_a_figure():
    report = format_report(SUMMARY, missing=make_missing([]))

    assert "Days with no sales figure" in report
    assert "None in this file." in report


def test_a_long_shop_name_does_not_run_into_the_date_of_a_day_with_no_figure():
    missing = make_missing([("Central Station Kiosk", "2026-06-10")])

    report = format_report(SUMMARY, missing=missing)

    assert "Central Station Kiosk  Wed 10 Jun 2026" in report


def test_a_short_shop_name_leaves_room_for_the_column_name():
    # "Bo" is shorter than the column name "Shop". The column must still be
    # wide enough for the name, so that "Date" sits above the dates.
    missing = make_missing([("Bo", "2026-06-10")])

    report = format_report(SUMMARY, missing=missing)

    assert "Shop  Date\nBo    Wed 10 Jun 2026\n" in report


def test_the_missing_section_is_left_out_when_no_days_are_passed():
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS)

    assert "Days with no sales figure" not in report


def test_the_sections_come_in_a_fixed_order():
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS, missing=TWO_MISSING_DAYS)

    weekly = report.index("All weeks")
    missing = report.index("Days with no sales figure")
    unusual = report.index("Unusual days")
    assert weekly < missing < unusual


def test_the_whole_report_reads_as_expected():
    # This test pins the report from top to bottom: the titles, the lines of
    # column names, the explanations and the empty lines between the
    # sections. The other tests each look at one detail.
    #
    # When the wording is changed on purpose, change it here too.
    report = format_report(SUMMARY, TWO_UNUSUAL_DAYS, missing=TWO_MISSING_DAYS)

    assert report == (
        "Weekly sales report\n"
        "===================\n"
        "\n"
        "Harbour\n"
        "Week starting         Total   Daily avg  Days  Best day\n"
        "2026-06-01           32,500      16,250     2  Tue 02 Jun\n"
        "All weeks            32,500\n"
        "\n"
        "Days with no sales figure\n"
        "=========================\n"
        "These days are in the file without a sales figure. They are not\n"
        "counted as zero: they are left out of the totals and averages.\n"
        "\n"
        "Shop     Date\n"
        "Harbour  Wed 10 Jun 2026\n"
        "Market   Tue 14 Jul 2026\n"
        "\n"
        "Unusual days\n"
        "============\n"
        "Days where sales are far from the shop's typical day.\n"
        "Typical is the median: the middle of the shop's days by sales.\n"
        "Distance is measured against how much the shop's sales usually\n"
        "vary. Days with a distance above 3 are listed.\n"
        "\n"
        "Shop     Date                  Sales    Typical  Distance\n"
        "Harbour  Sat 25 Jul 2026      44,351     18,067  12.1 above\n"
        "Market   Tue 23 Jun 2026       4,224     12,650  6.0 below\n"
    )


def test_write_report_includes_the_days_with_no_figure(tmp_path):
    path = write_report(SUMMARY, tmp_path / "report.txt", missing=TWO_MISSING_DAYS)

    assert "Wed 10 Jun 2026" in path.read_text(encoding="utf-8")


def test_a_week_with_no_figures_is_shown_with_dashes():
    summary = pd.DataFrame(
        {
            "shop": ["Harbour", "Harbour"],
            "week_start": pd.to_datetime(["2026-06-01", "2026-06-08"]),
            "total_sales": [32500.0, float("nan")],
            "avg_daily_sales": [16250.0, float("nan")],
            "days_reported": [2, 0],
            "transactions": [350.0, float("nan")],
            "best_day": pd.to_datetime(["2026-06-02", None]),
        }
    )

    report = format_report(summary)

    assert "2026-06-08                -           -     0  -" in report
    # The week with figures is laid out as before, and the total ignores
    # the empty week.
    assert "2026-06-01           32,500      16,250     2  Tue 02 Jun" in report
    assert "All weeks            32,500" in report
