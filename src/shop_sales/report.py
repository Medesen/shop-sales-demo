"""Write the weekly summary as a plain text report."""

from pathlib import Path

import pandas as pd

from shop_sales.unusual import DEFAULT_THRESHOLD

HEADER = f"{'Week starting':<15}{'Total':>12}{'Daily avg':>12}{'Days':>6}  Best day"


def _figure(value: float, width: int) -> str:
    """Lay out a figure in a column, with a dash when there is no figure."""
    if pd.isna(value):
        return f"{'-':>{width}}"
    return f"{value:>{width},.0f}"


def _shop_width(shops: pd.Series) -> int:
    """Return a column width that fits the longest shop name.

    This stops a long name from pushing the rest of the line out of place.
    """
    return max(len("Shop"), *(len(str(shop)) for shop in shops)) + 2


def _missing_section(missing: pd.DataFrame) -> list[str]:
    """Lay out the days with no sales figure as the lines of their own section."""
    lines = [
        "",
        "Days with no sales figure",
        "=========================",
        "These days are in the file without a sales figure. They are not",
        "counted as zero: they are left out of the totals and averages.",
        "",
    ]

    if missing.empty:
        lines.append("None in this file.")
        return lines

    shop_width = _shop_width(missing["shop"])
    lines.append(f"{'Shop':<{shop_width}}Date")
    for row in missing.itertuples():
        lines.append(f"{str(row.shop):<{shop_width}}{row.date:%a %d %b %Y}")

    return lines


def _unusual_section(unusual: pd.DataFrame, threshold: float) -> list[str]:
    """Lay out the flagged days as the lines of their own section."""
    lines = [
        "",
        "Unusual days",
        "============",
        "Days where sales are far from the shop's typical day.",
        "Typical is the median: the middle of the shop's days by sales.",
        "Distance is measured against how much the shop's sales usually",
        f"vary. Days with a distance above {threshold:g} are listed.",
        "",
    ]

    if unusual.empty:
        lines.append("None in this file.")
        return lines

    shop_width = _shop_width(unusual["shop"])
    lines.append(
        f"{'Shop':<{shop_width}}{'Date':<15}{'Sales':>12}{'Typical':>11}  Distance"
    )
    for row in unusual.itertuples():
        side = "above" if row.distance > 0 else "below"
        lines.append(
            f"{str(row.shop):<{shop_width}}"
            f"{row.date:%a %d %b %Y}"
            f"{row.sales:>12,.0f}"
            f"{row.shop_median:>11,.0f}"
            f"  {abs(row.distance):.1f} {side}"
        )

    return lines


def format_report(
    summary: pd.DataFrame,
    unusual: pd.DataFrame | None = None,
    threshold: float = DEFAULT_THRESHOLD,
    missing: pd.DataFrame | None = None,
) -> str:
    """Lay out the weekly summary as text, with one block per shop.

    Two more sections follow the weekly figures when their data is given.

    * ``missing``: the days with no sales figure. Pass the result of
      ``find_missing_days``.
    * ``unusual``: the days far from normal for their shop. Pass the result
      of ``find_unusual_days``, and pass the same ``threshold`` that was used
      to find them, because the section quotes it.

    A section is left out when its data is left out.

    A week with no figures at all is shown with dashes in place of figures.
    """
    lines = ["Weekly sales report", "==================="]

    for shop, rows in summary.groupby("shop"):
        lines.append("")
        lines.append(str(shop))
        lines.append(HEADER)
        for row in rows.itertuples():
            best_day = "-" if pd.isna(row.best_day) else f"{row.best_day:%a %d %b}"
            lines.append(
                f"{row.week_start:%Y-%m-%d}     "
                f"{_figure(row.total_sales, 12)}"
                f"{_figure(row.avg_daily_sales, 12)}"
                f"{row.days_reported:>6}"
                f"  {best_day}"
            )
        lines.append(f"{'All weeks':<15}{rows['total_sales'].sum():>12,.0f}")

    if missing is not None:
        lines.extend(_missing_section(missing))

    if unusual is not None:
        lines.extend(_unusual_section(unusual, threshold))

    return "\n".join(lines) + "\n"


def write_report(
    summary: pd.DataFrame,
    path: str | Path,
    unusual: pd.DataFrame | None = None,
    threshold: float = DEFAULT_THRESHOLD,
    missing: pd.DataFrame | None = None,
) -> Path:
    """Write the text report to ``path`` and return the path.

    ``unusual``, ``threshold`` and ``missing`` mean the same as in
    ``format_report``.
    """
    path = Path(path)
    report = format_report(summary, unusual, threshold, missing)
    path.write_text(report, encoding="utf-8")
    return path
