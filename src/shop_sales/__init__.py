"""Weekly sales summaries for a small chain of shops."""

from shop_sales.cleaning import clean_sales
from shop_sales.loader import load_sales
from shop_sales.summary import weekly_summary

__all__ = ["clean_sales", "load_sales", "weekly_summary"]
__version__ = "0.1.0"
