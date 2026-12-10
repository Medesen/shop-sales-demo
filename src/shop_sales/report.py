"""Write the weekly summary as a plain text report."""

from pathlib import Path

import pandas as pd

HEADER = f"{'Week starting':<15}{'Total':>12}{'Daily avg':>12}{'Days':>6}  Best day"


def format_report(summary: pd.DataFrame) -> str:
    """Lay out the weekly summary as text, with one block per shop."""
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

    return "\n".join(lines) + "\n"


def write_report(summary: pd.DataFrame, path: str | Path) -> Path:
    """Write the text report to ``path`` and return the path."""
    path = Path(path)
    path.write_text(format_report(summary), encoding="utf-8")
    return path
