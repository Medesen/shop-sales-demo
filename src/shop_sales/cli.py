"""Command line entry point: daily sales file in, weekly report out.

The report ends with a list of unusual days, meaning days where a shop's
sales are far from normal for that shop.
"""

import argparse
import sys
from pathlib import Path

from shop_sales.cleaning import clean_sales
from shop_sales.loader import load_sales
from shop_sales.report import format_report, write_report
from shop_sales.summary import weekly_summary
from shop_sales.unusual import find_unusual_days


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shop-sales",
        description="Turn a daily sales file into a weekly report.",
    )
    parser.add_argument(
        "sales_file",
        type=Path,
        help="CSV file with one row per shop per day",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="where to write the report (it is printed on screen if left out)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    raw = load_sales(args.sales_file)
    cleaned = clean_sales(raw)
    res = weekly_summary(cleaned)
    unusual = find_unusual_days(cleaned)

    if args.out is None:
        print(format_report(res, unusual), end="")
    else:
        write_report(res, args.out, unusual)
        print(f"Report written to {args.out}")

    dropped = len(raw) - len(cleaned)
    print(f"{dropped} of {len(raw)} rows were left out during cleaning", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
