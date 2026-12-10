# shop-sales

A small tool that turns a daily sales file into a weekly report for a chain of
three shops: Harbour, Market and Station.

## What it does

The tool works in five steps.

1. **Load.** It reads a CSV file with one row per shop per day.
2. **Clean.** It removes rows that cannot be trusted: exact duplicates and
   rows with a negative sales figure. Rows with no sales figure are kept and
   marked, so they can be reported.
3. **Summarise.** It adds the days up into weeks (Monday to Sunday) and writes
   one line per shop per week.
4. **List days with no sales figure.** It names each day that is in the file
   without a figure.
5. **Point out unusual days.** It lists the days where a shop's sales are far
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

This also saves the unusual days in a second file next to the report: a table
that opens in Excel. See "The unusual days as a file" below.

## Days with no sales figure

After the weekly figures, the report has a section called "Days with no sales
figure". It names each shop and day that is in the file with a blank figure.
The sample data has four: Harbour on 10 June, Market on 14 and 15 July, and
Station on 19 August.

A blank is not the same as zero. A day with no figure is left out of the
weekly figures instead of being counted as a day with no sales:

- It adds nothing to the week's total.
- It is left out of the daily average, so it does not pull the average down.
- It is not counted in the "Days" column. A week with one blank day shows 6.

So a week with a blank day has a lower total than its neighbours, and the
"Days" column and this section together say why.

A week in which no day has a figure is still shown, with 0 in the "Days"
column and dashes in place of the figures.

Three details:

- A blank row is ignored when the same shop and day also has a row with a
  figure. The day has a figure, so there is nothing to report.
- Only days that are in the file are checked. A day with no row at all is not
  noticed.
- A row with a negative figure is still removed without being listed. The
  sample data has one: Harbour on 4 August.

## Unusual days

The report ends with a section called "Unusual days". It is always there, so
there is nothing extra to type.

Each shop is measured against itself, in three steps. Days with no sales
figure are left out of this altogether.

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

## The unusual days as a file

When the report is written to a file with `--out`, the unusual days are also
saved in a file of their own. It sits next to the report and borrows its name:
`report.txt` gives `report.unusual.csv`.

The file is CSV: plain text with one line per day, and a mark between the
values on each line. Excel opens it as a table with one row per day. As text
it looks like this:

```text
shop;date;sales;shop_median;shop_spread;distance
Harbour;2026-07-25;44351,0;18067,0;2166,0786;12,134370377880101
```

The first line holds the column names:

- `shop` and `date` say which day it is. The date is written as
  year-month-day, which Excel recognises as a date.
- `sales` is the day's sales figure.
- `shop_median` is the shop's typical day and `shop_spread` is its spread, as
  described under "Unusual days".
- `distance` is how many spreads the day is from the median. It is positive
  when the day is above the median and negative when it is below.

The days are in the same order as the report. The figures are written in
full, without the rounding the report uses.

### Written for Excel with Danish settings

Excel reads a CSV file by the regional settings of the computer it runs on.
The file is written the way Excel expects with Danish settings, which is also
the way most of Europe uses:

- a semicolon between the values
- a comma as the decimal mark, so `2166,0786` is a little over 2,166

With UK or US settings, Excel expects a comma between the values and a full
stop as the decimal mark. On such a computer this file opens with each line
squeezed into the first column. To write that form instead, change `SEPARATOR`
and `DECIMAL_MARK` at the top of `src/shop_sales/export.py`.

The file also starts with a short invisible marker (a byte order mark). Excel
needs it to show letters such as ø and å correctly in shop names.

### Reading the file with other tools

Other tools can read the file too. They need to be told about the semicolon,
the decimal comma and the marker. In pandas:

```python
pd.read_csv("report.unusual.csv", sep=";", decimal=",", encoding="utf-8-sig")
```

### Four things to know

- The file is written every time `--out` is used. If no day is unusual, it
  holds the line of column names and nothing else.
- No file is written when the report is printed on screen.
- The file holds the unusual days only. The days with no sales figure are in
  the report but not in this file.
- The cut-off is not in the file. It is 3, and the report states it.

## The sample data

`data/daily_sales.csv` is an export from the till system. It covers 1 June to
30 August 2026. Each row has four columns:

- `date`: the day, written as year-month-day
- `shop`: the name of the shop
- `sales`: the day's takings in whole kroner
- `transactions`: the number of purchases that day

The export is not perfect. Some figures are blank and a few rows are wrong,
which is why the cleaning step exists.

## The notebook

`notebooks/demo.ipynb` is a quick tour of the tool. A notebook is a document
that mixes text, code and the results of running the code.

This one runs the five steps from "What it does" on the sample data, one at a
time, and shows what comes out of each:

1. the file as it is loaded
2. the rows that cleaning removes, and the ones it keeps and marks
3. the weekly figures
4. the four days with no sales figure, and what one of them does to its week
5. the five unusual days, with the figures each one was measured against

The results are saved in the notebook, so it can be read in any editor that
shows notebooks, without running anything. To run every step again and save
the new results:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/demo.ipynb
```

The tests run the notebook's code as well. If a change to the tool breaks the
notebook, `uv run pytest` says so.

## Layout

- `src/shop_sales/loader.py` reads the file.
- `src/shop_sales/cleaning.py` removes the bad rows and marks the days with
  no sales figure.
- `src/shop_sales/summary.py` builds the weekly figures.
- `src/shop_sales/missing.py` lists the days with no sales figure.
- `src/shop_sales/unusual.py` finds the unusual days.
- `src/shop_sales/report.py` lays the figures out as text.
- `src/shop_sales/export.py` saves the unusual days as a CSV file for Excel.
- `src/shop_sales/cli.py` is the command line tool that ties the steps together.
- `notebooks/demo.ipynb` walks through the five steps with the sample data.
  See "The notebook" above.
- `tests/` holds the tests.

## Tests

```bash
uv run pytest
```
