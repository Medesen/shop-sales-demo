from pathlib import Path

import pandas as pd

from shop_sales.export import unusual_days_csv, unusual_days_path, write_unusual_days

UNUSUAL_COLUMNS = ["shop", "date", "sales", "shop_median", "shop_spread", "distance"]

COLUMN_NAMES_LINE = "shop;date;sales;shop_median;shop_spread;distance\n"


def make_unusual(rows):
    """Build a table of flagged days in the shape ``find_unusual_days`` returns."""
    df = pd.DataFrame(rows, columns=UNUSUAL_COLUMNS)
    df["date"] = pd.to_datetime(df["date"])
    return df


def read_back(path):
    """Read the file the way Excel with Danish settings reads it.

    That means a semicolon between the values and a comma as the decimal mark.
    """
    return pd.read_csv(
        path, sep=";", decimal=",", encoding="utf-8-sig", parse_dates=["date"]
    )


TWO_UNUSUAL_DAYS = make_unusual(
    [
        ("Harbour", "2026-07-25", 44351.0, 18067.0, 2166.0786, 12.134370377880101),
        ("Market", "2026-06-23", 4224.0, 12650.5, 1400.0, -6.02),
    ]
)


def test_each_unusual_day_is_one_line_under_the_column_names():
    # Semicolons between the values, commas as the decimal mark, the date as
    # year-month-day, and the figures in full.
    assert unusual_days_csv(TWO_UNUSUAL_DAYS) == (
        COLUMN_NAMES_LINE
        + "Harbour;2026-07-25;44351,0;18067,0;2166,0786;12,134370377880101\n"
        + "Market;2026-06-23;4224,0;12650,5;1400,0;-6,02\n"
    )


def test_no_unusual_days_gives_the_column_names_and_nothing_else():
    assert unusual_days_csv(make_unusual([])) == COLUMN_NAMES_LINE


def test_the_file_sits_next_to_the_report_and_borrows_its_name():
    assert unusual_days_path("out/report.txt") == Path("out/report.unusual.csv")
    assert unusual_days_path("weekly") == Path("weekly.unusual.csv")


def test_the_file_never_has_the_same_name_as_the_report():
    # Otherwise writing one would wipe out the other.
    for report in ["report.txt", "report.csv", "report.unusual.csv", "report"]:
        assert unusual_days_path(report) != Path(report)


def test_write_unusual_days_writes_a_file_that_reads_back_the_same(tmp_path):
    path = write_unusual_days(TWO_UNUSUAL_DAYS, tmp_path / "days.csv")

    days = read_back(path)
    assert list(days.columns) == UNUSUAL_COLUMNS
    assert days["shop"].tolist() == ["Harbour", "Market"]
    assert days["date"].tolist() == TWO_UNUSUAL_DAYS["date"].tolist()
    assert days["sales"].tolist() == [44351.0, 4224.0]
    assert days["shop_median"].tolist() == [18067.0, 12650.5]
    assert days["shop_spread"].tolist() == [2166.0786, 1400.0]
    assert days["distance"].tolist() == [12.134370377880101, -6.02]


def test_write_unusual_days_takes_the_path_as_text_too(tmp_path):
    path = write_unusual_days(TWO_UNUSUAL_DAYS, str(tmp_path / "days.csv"))

    assert path == tmp_path / "days.csv"
    assert read_back(path)["shop"].tolist() == ["Harbour", "Market"]


def test_the_file_starts_with_the_marker_excel_needs_for_danish_letters(tmp_path):
    unusual = make_unusual([("Østerbro", "2026-07-25", 44351.0, 18067.0, 2166.0, 12.13)])

    path = write_unusual_days(unusual, tmp_path / "days.csv")

    content = path.read_bytes()
    # These three bytes are the byte order mark. Without them Excel shows
    # "Østerbro" as "Ã˜sterbro".
    assert content.startswith(b"\xef\xbb\xbf")
    assert "Østerbro" in content.decode("utf-8")
    assert read_back(path)["shop"].tolist() == ["Østerbro"]


def test_a_shop_name_with_a_semicolon_stays_in_one_cell(tmp_path):
    unusual = make_unusual(
        [("Harbour; east side", "2026-07-25", 44351.0, 18067.0, 2166.0, 12.13)]
    )

    path = write_unusual_days(unusual, tmp_path / "days.csv")

    # The name is wrapped in quotation marks, so its semicolon is not taken
    # for the mark between two values.
    assert '"Harbour; east side";2026-07-25;' in path.read_text(encoding="utf-8-sig")
    days = read_back(path)
    assert days["shop"].tolist() == ["Harbour; east side"]
    assert list(days.columns) == UNUSUAL_COLUMNS
