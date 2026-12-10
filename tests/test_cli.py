from shop_sales.cli import main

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
    assert "None in this file." in captured.out
