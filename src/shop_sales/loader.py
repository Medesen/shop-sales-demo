"""Read the raw daily sales file."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["date", "shop", "sales", "transactions"]


def load_sales(path: str | Path) -> pd.DataFrame:
    """Read the daily sales file at ``path``.

    The file has one row per shop per day. Nothing is cleaned here: blank
    figures come back as missing values, and any bad rows are still present.

    Raises ``ValueError`` if a column we rely on is not in the file.
    """
    df = pd.read_csv(path)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"{path} is missing columns: {', '.join(missing)}")

    df["date"] = pd.to_datetime(df["date"])
    return df[REQUIRED_COLUMNS]
