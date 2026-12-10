from pathlib import Path

import pandas as pd

from shop_sales.cli import main

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "daily_sales.csv"


def read_unusual_days(path):
    """Read the unusual days file the way Excel with Danish settings reads it.

    That means a semicolon between the values and a comma as the decimal mark.
    The dates are left as text, written year-month-day.
    """
    return pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig")

SMALL_FILE = (
    "date,shop,sales,transactions\n"
    "2026-06-01,Harbour,16000,170\n"
    "2026-06-02,Harbour,16500,180\n"
    "2026-06-02,Harbour,,\n"
)


def test_report_is_written_to_the_chosen_file(tmp_path):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(SMALL_FILE, encoding="utf-8")
    report_file = tmp_path / "report.txt"

    exit_code = main([str(sales_file), "--out", str(report_file)])

    assert exit_code == 0
    report = report_file.read_text(encoding="utf-8")
    assert "Harbour" in report
    assert "32,500" in report


def test_report_is_printed_when_no_file_is_given(tmp_path, capsys):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(SMALL_FILE, encoding="utf-8")

    main([str(sales_file)])

    captured = capsys.readouterr()
    assert "Weekly sales report" in captured.out
    assert "1 of 3 rows were left out" in captured.err


def file_with_one_unusual_day():
    """Return a sales file with twenty ordinary days and one very high day."""
    lines = ["date,shop,sales,transactions"]
    for day in range(1, 21):
        sales = 16000 if day % 2 == 0 else 16500
        lines.append(f"2026-06-{day:02d},Harbour,{sales},170")
    lines.append("2026-06-21,Harbour,48000,175")
    return "\n".join(lines) + "\n"


def test_unusual_days_are_printed_with_the_report(tmp_path, capsys):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(file_with_one_unusual_day(), encoding="utf-8")

    main([str(sales_file)])

    captured = capsys.readouterr()
    assert "Unusual days" in captured.out
    assert "Sun 21 Jun 2026" in captured.out
    assert "48,000" in captured.out


def test_unusual_days_are_written_to_the_chosen_file(tmp_path):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(file_with_one_unusual_day(), encoding="utf-8")
    report_file = tmp_path / "report.txt"

    main([str(sales_file), "--out", str(report_file)])

    report = report_file.read_text(encoding="utf-8")
    assert "Unusual days" in report
    assert "Sun 21 Jun 2026" in report


def test_the_report_says_so_when_the_file_has_no_unusual_days(tmp_path, capsys):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(SMALL_FILE, encoding="utf-8")

    main([str(sales_file)])

    captured = capsys.readouterr()
    unusual_section = captured.out.split("Unusual days")[1]
    assert "None in this file." in unusual_section


FILE_WITH_A_BLANK_DAY = (
    "date,shop,sales,transactions\n"
    "2026-06-01,Harbour,16000,170\n"
    "2026-06-02,Harbour,,\n"
    "2026-06-03,Harbour,16500,180\n"
)


def test_days_with_no_figure_are_printed_with_the_report(tmp_path, capsys):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(FILE_WITH_A_BLANK_DAY, encoding="utf-8")

    main([str(sales_file)])

    captured = capsys.readouterr()
    assert "Days with no sales figure" in captured.out
    assert "Harbour  Tue 02 Jun 2026" in captured.out
    # The blank day is kept, so no row is left out, and the weekly figures
    # only count the two days that have a figure.
    assert "0 of 3 rows were left out" in captured.err
    assert "32,500      16,250     2" in captured.out


def test_days_with_no_figure_are_written_to_the_chosen_file(tmp_path):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(FILE_WITH_A_BLANK_DAY, encoding="utf-8")
    report_file = tmp_path / "report.txt"

    main([str(sales_file), "--out", str(report_file)])

    report = report_file.read_text(encoding="utf-8")
    assert "Days with no sales figure" in report
    assert "Harbour  Tue 02 Jun 2026" in report


def test_a_blank_row_is_not_listed_when_the_day_also_has_a_figure(tmp_path, capsys):
    # SMALL_FILE has two rows for 2 June: one with a figure and one blank.
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(SMALL_FILE, encoding="utf-8")

    main([str(sales_file)])

    captured = capsys.readouterr()
    missing_section = captured.out.split("Days with no sales figure")[1]
    missing_section = missing_section.split("Unusual days")[0]
    assert "None in this file." in missing_section


def test_unusual_days_are_saved_as_csv_next_to_the_report(tmp_path, capsys):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(file_with_one_unusual_day(), encoding="utf-8")
    report_file = tmp_path / "report.txt"

    main([str(sales_file), "--out", str(report_file)])

    csv_file = tmp_path / "report.unusual.csv"
    days = read_unusual_days(csv_file)
    assert len(days) == 1
    assert days.loc[0, "shop"] == "Harbour"
    assert days.loc[0, "date"] == "2026-06-21"
    assert days.loc[0, "sales"] == 48000
    # Ten days at 16,000, ten at 16,500 and one at 48,000: the middle one
    # of the 21 is 16,500.
    assert days.loc[0, "shop_median"] == 16500
    assert f"Unusual days written to {csv_file}" in capsys.readouterr().out


def test_the_csv_file_is_written_even_when_no_day_is_unusual(tmp_path):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(SMALL_FILE, encoding="utf-8")
    report_file = tmp_path / "report.txt"

    main([str(sales_file), "--out", str(report_file)])

    # The file holds the line of column names and no days.
    days = read_unusual_days(tmp_path / "report.unusual.csv")
    assert len(days) == 0
    assert list(days.columns) == [
        "shop",
        "date",
        "sales",
        "shop_median",
        "shop_spread",
        "distance",
    ]


def test_no_file_is_written_when_the_report_is_printed(tmp_path, monkeypatch):
    sales_file = tmp_path / "sales.csv"
    sales_file.write_text(file_with_one_unusual_day(), encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    main([str(sales_file)])

    assert [path.name for path in tmp_path.iterdir()] == ["sales.csv"]


def test_the_sample_data_saves_the_same_days_the_report_lists(tmp_path):
    report_file = tmp_path / "report.txt"

    main([str(SAMPLE_FILE), "--out", str(report_file)])

    days = read_unusual_days(tmp_path / "report.unusual.csv")
    saved = list(zip(days["shop"], days["date"]))
    assert saved == [
        ("Harbour", "2026-07-25"),
        ("Market", "2026-06-23"),
        ("Station", "2026-06-16"),
        ("Station", "2026-07-08"),
        ("Station", "2026-07-31"),
    ]
    # The report shows the same figures, rounded for reading.
    report = report_file.read_text(encoding="utf-8")
    assert "Station  Wed 08 Jul 2026     231,400     27,374  66.0 above" in report
