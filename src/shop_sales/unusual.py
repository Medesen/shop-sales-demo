"""Point out days where a shop's sales are far from normal for that shop."""

import pandas as pd

# How far from the shop's typical day a day must be before it is flagged,
# counted in spreads. The spread is explained in ``find_unusual_days``.
DEFAULT_THRESHOLD = 3.0

# The typical gap is multiplied by this number to give the spread. For
# ordinary, bell-shaped figures the result matches the standard deviation, so
# a threshold of 3 means what "three standard deviations" usually means.
MAD_TO_STD = 1.4826


def find_unusual_days(
    df: pd.DataFrame, threshold: float = DEFAULT_THRESHOLD
) -> pd.DataFrame:
    """Return the days where a shop's sales are far from normal for that shop.

    Each shop is measured against itself, in three steps.

    1. The typical day. Line the shop's days up from lowest sales to highest
       and take the one in the middle. This is the median.
    2. The typical gap. Measure how far each day is from the median, line
       those gaps up, and take the middle one. This is the median absolute
       deviation.
    3. The spread. Multiply the typical gap by ``MAD_TO_STD``.

    A day is flagged when its sales are more than ``threshold`` spreads above
    or below the shop's median.

    The median is used instead of the average on purpose. One extreme figure,
    such as a typing error with an extra zero, sits at the end of the line and
    does not move the middle. An average and a standard deviation would be
    stretched by it, and the shop's other odd days would be hidden.

    ``df`` should be the cleaned daily sales. Days with no sales figure are
    ignored: they are never flagged and they do not affect what counts as
    normal. Each row of the result is one flagged day:

    * ``shop``, ``date`` and ``sales``: copied from the input
    * ``shop_median``: the shop's typical day
    * ``shop_spread``: the shop's spread
    * ``distance``: how many spreads the day is from the median, positive
      when it is above and negative when it is below

    The result is sorted by shop and then by date. It is empty when nothing
    is flagged.

    Two limits are worth knowing:

    * The rule does not know about weekdays. A shop's busiest weekday sits
      above its median every week, so a very good Saturday can come close to
      the threshold without being odd for a Saturday.
    * If more than half of a shop's days have exactly the same sales, the
      typical gap is zero and there is nothing to measure against. Nothing is
      flagged for that shop.

    Raises ``ValueError`` if ``threshold`` is not above zero.
    """
    if threshold <= 0:
        raise ValueError(f"threshold must be above zero, got {threshold}")

    out = df.loc[df["sales"].notna(), ["shop", "date", "sales"]].copy()
    out["shop_median"] = out.groupby("shop")["sales"].transform("median")

    gap = (out["sales"] - out["shop_median"]).abs()
    typical_gap = gap.groupby(out["shop"]).transform("median")
    out["shop_spread"] = MAD_TO_STD * typical_gap

    out["distance"] = (out["sales"] - out["shop_median"]) / out["shop_spread"]

    # A spread of zero means there is nothing to measure against, so those
    # shops are skipped. Without this check, dividing by zero would give an
    # endless distance and flag every day that differs at all.
    has_spread = out["shop_spread"] > 0

    flagged = out[has_spread & (out["distance"].abs() > threshold)]
    return flagged.sort_values(["shop", "date"]).reset_index(drop=True)
