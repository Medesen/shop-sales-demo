"""Save the unusual days in a file that opens in Excel.

The file is CSV: plain text with one line per day, and a mark between the
values on each line. Excel opens it as a table, and most other tools can read
it too.
"""

from pathlib import Path

import pandas as pd

# Excel reads a CSV file by the regional settings of the computer it runs on.
#
# With Danish settings (and most other European ones) Excel expects a
# semicolon between the values and a comma as the decimal mark. With UK or US
# settings it expects a comma between the values and a full stop as the
# decimal mark. A file in the wrong form opens with each line squeezed into
# the first column.
#
# These two lines choose the Danish form. For the UK form, set SEPARATOR to
# "," and DECIMAL_MARK to ".".
SEPARATOR = ";"
DECIMAL_MARK = ","

# "utf-8-sig" is UTF-8, the usual way to store text, with a short marker at
# the very start of the file (a byte order mark). Excel needs the marker to
# show letters such as ø and å correctly in shop names.
ENCODING = "utf-8-sig"


def unusual_days_path(report_path: str | Path) -> Path:
    """Return where the unusual days are saved for a report at ``report_path``.

    The file sits next to the report and borrows its name, so two reports in
    the same folder do not share one file. ``report.txt`` gives
    ``report.unusual.csv``.
    """
    return Path(report_path).with_suffix(".unusual.csv")


def unusual_days_csv(unusual: pd.DataFrame) -> str:
    """Return the unusual days as CSV text.

    Pass the result of ``find_unusual_days``. The text starts with a line of
    column names, followed by one line per day in the same order as
    ``unusual``. When no day was flagged, the line of column names is all
    there is.

    The date is written as year-month-day, which Excel recognises as a date.
    The figures are written in full, without rounding.
    """
    return unusual.to_csv(
        index=False,
        sep=SEPARATOR,
        decimal=DECIMAL_MARK,
        date_format="%Y-%m-%d",
        lineterminator="\n",
    )


def write_unusual_days(unusual: pd.DataFrame, path: str | Path) -> Path:
    """Write the unusual days to ``path`` as a CSV file and return the path.

    The file is written even when no day was flagged, so anyone who looks for
    it can count on it being there.
    """
    path = Path(path)
    path.write_text(unusual_days_csv(unusual), encoding=ENCODING)
    return path
