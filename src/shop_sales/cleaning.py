"""Tidy the raw daily sales before anything is calculated from them."""

import pandas as pd


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Return a tidy copy of the raw daily sales.

    Two kinds of bad row are removed:

    * exact duplicates, which appear when an export is run twice
    * rows with a negative sales figure, which are typing errors

    Rows with no sales figure are kept, because a day without a figure is
    worth knowing about. They appear when a till was offline. The result has
    one extra column, ``missing``, which is true on those rows and false on
    every other row. The sales figure itself stays blank on them.

    A blank row is only kept when it is the one thing we know about that day.
    It is removed when the same shop and day also has a row with a figure, or
    already has a blank row.

    The result is sorted by shop and then by date.
    """
    out = df.drop_duplicates()

    # A blank figure is not negative, so blank rows pass this test. Writing
    # it as "keep what is zero or more" would throw them away.
    out = out[~(out["sales"] < 0)]

    out = out.assign(missing=out["sales"].isna())

    # Work out which days have a usable figure. ``dropna=False`` makes sure
    # a row with a blank shop or date is still looked at.
    same_day = [out["shop"], out["date"]]
    day_has_figure = (~out["missing"]).groupby(same_day, dropna=False).transform("any")
    out = out[~(out["missing"] & day_has_figure)]

    # After that, the only rows that can share a shop and a day with a blank
    # row are other blank rows. One of them is enough.
    out = out[~(out["missing"] & out.duplicated(["shop", "date"]))]

    return out.sort_values(["shop", "date"]).reset_index(drop=True)
