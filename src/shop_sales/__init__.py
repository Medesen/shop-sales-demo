"""Weekly sales summaries for a small chain of shops."""

from shop_sales.cleaning import clean_sales
from shop_sales.loader import load_sales
from shop_sales.missing import find_missing_days
from shop_sales.summary import weekly_summary
from shop_sales.unusual import find_unusual_days

__all__ = [
    "clean_sales",
    "find_missing_days",
    "find_unusual_days",
    "load_sales",
    "weekly_summary",
]
__version__ = "0.1.0"
