"""Tidy the raw daily sales before anything is calculated from them."""

import pandas as pd


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Return a tidy copy of the raw daily sales.

    Three kinds of bad row are removed:

    * exact duplicates, which appear when an export is run twice
    * rows with no sales figure, which appear when a till was offline
    * rows with a negative sales figure, which are typing errors

    The result is sorted by shop and then by date.
    """
    out = df.drop_duplicates()
    out = out.dropna(subset=["sales"])
    out = out[out["sales"] >= 0]
    return out.sort_values(["shop", "date"]).reset_index(drop=True)
