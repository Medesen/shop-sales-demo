import pandas as pd
import pytest

from shop_sales.loader import load_sales


def test_dates_are_parsed_and_blanks_become_missing(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text(
        "date,shop,sales,transactions\n"
        "2026-06-01,Harbour,16000,170\n"
        "2026-06-02,Harbour,,\n",
        encoding="utf-8",
    )

    df = load_sales(path)

    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert df["sales"].isna().tolist() == [False, True]


def test_missing_column_is_reported_by_name(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text("date,shop,sales\n2026-06-01,Harbour,16000\n", encoding="utf-8")

    with pytest.raises(ValueError, match="transactions"):
        load_sales(path)
