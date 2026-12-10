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
