"""List the days that have no sales figure."""

import pandas as pd


def find_missing_days(df: pd.DataFrame) -> pd.DataFrame:
    """Return the days that have no sales figure, one row per shop and day.

    ``df`` should be the cleaned daily sales. ``clean_sales`` marks these days
    in a column called ``missing``, and this function reads that mark.

    The result has two columns, ``shop`` and ``date``, and is sorted by shop
    and then by date. It is empty when every day has a figure.

    Only days that are in the file with a blank figure are found. A day that
    has no row in the file at all is not noticed.
    """
    out = df.loc[df["missing"], ["shop", "date"]]
    return out.sort_values(["shop", "date"]).reset_index(drop=True)
