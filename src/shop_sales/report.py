"""Write the weekly summary as a plain text report."""

from pathlib import Path

import pandas as pd

from shop_sales.unusual import DEFAULT_THRESHOLD

HEADER = f"{'Week starting':<15}{'Total':>12}{'Daily avg':>12}{'Days':>6}  Best day"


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

    # The shop column is as wide as the longest shop name, so long names
    # do not push the figures out of line.
    shop_width = max(len("Shop"), *(len(str(shop)) for shop in unusual["shop"])) + 2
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
) -> str:
    """Lay out the weekly summary as text, with one block per shop.

    If ``unusual`` is given, the report ends with a section listing those
    days. Pass the result of ``find_unusual_days``, and pass the same
    ``threshold`` that was used to find them, because the section quotes it.
    If ``unusual`` is left out, the section is left out too.
    """
    lines = ["Weekly sales report", "==================="]

    for shop, rows in summary.groupby("shop"):
        lines.append("")
        lines.append(str(shop))
        lines.append(HEADER)
        for row in rows.itertuples():
            lines.append(
                f"{row.week_start:%Y-%m-%d}     "
                f"{row.total_sales:>12,.0f}"
                f"{row.avg_daily_sales:>12,.0f}"
                f"{row.days_reported:>6}"
                f"  {row.best_day:%a %d %b}"
            )
        lines.append(f"{'All weeks':<15}{rows['total_sales'].sum():>12,.0f}")

    if unusual is not None:
        lines.extend(_unusual_section(unusual, threshold))

    return "\n".join(lines) + "\n"


def write_report(
    summary: pd.DataFrame,
    path: str | Path,
    unusual: pd.DataFrame | None = None,
    threshold: float = DEFAULT_THRESHOLD,
) -> Path:
    """Write the text report to ``path`` and return the path.

    ``unusual`` and ``threshold`` mean the same as in ``format_report``.
    """
    path = Path(path)
    path.write_text(format_report(summary, unusual, threshold), encoding="utf-8")
    return path
