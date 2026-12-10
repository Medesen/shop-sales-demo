import shop_sales

# The five steps. The notebook imports them from the package itself, as in
# ``from shop_sales import find_unusual_days``, and not from the files inside
# it. The other tests import most of them from the files, so they would not
# notice if one went missing here.
STEPS = [
    "clean_sales",
    "find_missing_days",
    "find_unusual_days",
    "load_sales",
    "weekly_summary",
]


def test_each_step_can_be_imported_from_the_package_itself():
    for name in STEPS:
        assert callable(getattr(shop_sales, name)), name


def test_the_package_lists_exactly_these_steps():
    assert sorted(shop_sales.__all__) == STEPS
