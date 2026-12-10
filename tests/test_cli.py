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
