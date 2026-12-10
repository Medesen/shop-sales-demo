"""The first version of the report. Kept for reference only.

Nothing imports this module any more. ``report.py`` replaced it when the
report changed from one line per shop to one line per shop per week.
"""

import pandas as pd


def print_totals(df: pd.DataFrame) -> None:
    """Print one line per shop with its total sales over the whole file."""
    totals = df.groupby("shop")["sales"].sum()
    for shop, total in totals.items():
        print(f"{shop}: {total:,.0f}")
