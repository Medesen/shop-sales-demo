# shop-sales

A small tool that turns a daily sales file into a weekly report for a chain of
three shops: Harbour, Market and Station.

## What it does

The tool works in three steps.

1. **Load.** It reads a CSV file with one row per shop per day.
2. **Clean.** It removes rows that cannot be trusted: exact duplicates, rows
   with no sales figure, and rows with a negative sales figure.
3. **Summarise.** It adds the days up into weeks (Monday to Sunday) and writes
   one line per shop per week.

## Setting up

The project uses [uv](https://docs.astral.sh/uv/), a tool that installs Python
packages and keeps them in a private folder (`.venv`) inside the project.

```bash
uv sync
```

## Running it

Print the report on screen:

```bash
uv run shop-sales data/daily_sales.csv
```

Write it to a file instead:

```bash
uv run shop-sales data/daily_sales.csv --out report.txt
```

## The sample data

`data/daily_sales.csv` is an export from the till system. It covers 1 June to
30 August 2026. Each row has four columns:

- `date`: the day, written as year-month-day
- `shop`: the name of the shop
- `sales`: the day's takings in whole kroner
- `transactions`: the number of purchases that day

The export is not perfect. Some figures are blank and a few rows are wrong,
which is why the cleaning step exists.

## Layout

- `src/shop_sales/loader.py` reads the file.
- `src/shop_sales/cleaning.py` removes the bad rows.
- `src/shop_sales/summary.py` builds the weekly figures.
- `src/shop_sales/report.py` lays the figures out as text.
- `src/shop_sales/cli.py` is the command line tool that ties the steps together.
- `notebooks/demo.ipynb` walks through the same steps with the sample data.
- `tests/` holds the tests.

## Tests

```bash
uv run pytest
```
