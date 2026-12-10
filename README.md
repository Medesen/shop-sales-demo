# shop-sales

A small tool that turns a daily sales file into a weekly report for a chain of
three shops: Harbour, Market and Station.

## What it does

The tool works in four steps.

1. **Load.** It reads a CSV file with one row per shop per day.
2. **Clean.** It removes rows that cannot be trusted: exact duplicates, rows
   with no sales figure, and rows with a negative sales figure.
3. **Summarise.** It adds the days up into weeks (Monday to Sunday) and writes
   one line per shop per week.
4. **Point out unusual days.** It lists the days where a shop's sales are far
   from what is normal for that shop.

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

## Unusual days

The report ends with a section called "Unusual days". It is always there, so
there is nothing extra to type.

Each shop is measured against itself, in three steps.

1. **The typical day.** Line the shop's days up from lowest sales to highest
   and take the one in the middle. This is called the median.
2. **The typical gap.** Measure how far each day is from the median. Line
   those gaps up and take the middle one. This is called the median absolute
   deviation.
3. **The spread.** Multiply the typical gap by 1.4826. For ordinary figures
   this makes it match the standard deviation, which is the usual measure of
   how much a set of figures varies.

A day is flagged when it is more than three spreads above or below the shop's
median.

For each flagged day the report shows the shop, the date, the day's sales, the
shop's typical day, and how many spreads away the day is.

### Why the median and not the average

One extreme figure can pull an average a long way, and it stretches a standard
deviation even more.

The sample data shows this. Station on 8 July reads 231,400 kroner, which is a
typing error with an extra zero. Measured with the average and the standard
deviation, that one figure made every other Station day look normal. Two days
that really were unusual went unflagged: 16 June, when the shop closed at noon
after a signal failure, and 31 July, when there was a rail anniversary event.

The median does not have this weakness. An extreme figure sits at the end of
the line and does not move the middle.

### What the sample data shows

Five days are flagged:

- Harbour, 25 July: 44,351
- Market, 23 June: 4,224
- Station, 16 June: 10,385
- Station, 8 July: 231,400 (the typing error)
- Station, 31 July: 48,005

A flagged day is a day worth a second look. It can be a real event or a
mistake in the file, and the tool cannot tell which.

### What the rule can get wrong

- **It does not know about weekdays.** Saturday is the busiest day at every
  shop, so a very good Saturday sits well above the median without being odd
  for a Saturday. On the full sample file no ordinary Saturday is flagged, but
  only just: Market's two best Saturdays are 2.9 spreads out. On a shorter
  slice of the same file, such as eight weeks, they cross the line.
- **It needs variation to measure against.** If more than half of a shop's
  days have exactly the same sales, the typical gap is zero and nothing is
  flagged for that shop.
- **It does not correct the weekly figures.** The typing error on 8 July is
  flagged, but it is still added into Station's total for that week.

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
- `src/shop_sales/unusual.py` finds the unusual days.
- `src/shop_sales/report.py` lays the figures out as text.
- `src/shop_sales/cli.py` is the command line tool that ties the steps together.
- `notebooks/demo.ipynb` walks through the same steps with the sample data.
- `tests/` holds the tests.

## Tests

```bash
uv run pytest
```
