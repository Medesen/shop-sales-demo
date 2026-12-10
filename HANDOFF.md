# Handoff: unusual days, days with no sales figure, and the CSV file

Last updated late on 10 December 2026. After the feature work came a tidy-up,
and then an update of the notebook, the README and the tests. It holds what is
needed to pick the work up again without the earlier messages.

## Where things stand

- **Nothing is half done.** Every request so far has been built, tested and
  reported to Mikkel.
- **Branch:** `flag-unusual-days`. Nothing has been pushed. The repository has
  no remote set up, so there is nowhere to push to yet.
- **Committed:** `93911ff`, "Flag unusual days in the weekly report". This is
  the unusual days feature in its final form (the median version).
- **Not committed:** two finished and tested features. They are waiting for
  Mikkel to say "commit".
  - Feature 2: days with no sales figure are kept, marked and listed.
  - Feature 3: the unusual days are also saved as a CSV file for Excel.
- **Also not committed:** a small tidy-up that Mikkel asked for. See "Tidy-up"
  below.
- **Also not committed:** the notebook now shows the two new features, the
  README describes the notebook, and 14 tests were added. See "Notebook,
  README and test check" below.
- **Tests:** 90 pass with `uv run pytest`.
- **This file** is untracked. It is a working note, so do not include it in a
  commit unless Mikkel asks.

## Where to start next time

1. Run `uv run pytest` and check that 90 tests pass.
2. Read "Open questions for Mikkel" below. The first one, about Excel, is the
   only one that could change code that is already written.
3. Wait for Mikkel to say what comes next. Do not commit until asked.

## Files with uncommitted changes

Feature 2 only (days with no sales figure):

- `src/shop_sales/cleaning.py`, `summary.py`, `unusual.py`, `report.py`,
  `__init__.py`
- `src/shop_sales/missing.py` (new)
- `tests/test_cleaning.py`, `test_summary.py`, `test_unusual.py`,
  `test_report.py`
- `tests/test_missing.py` (new)
- `notebooks/demo.ipynb`

Feature 3 only (the CSV file):

- `src/shop_sales/export.py` (new)
- `tests/test_export.py` (new)
- `.gitignore`

Both features:

- `src/shop_sales/cli.py`
- `tests/test_cli.py`
- `README.md`

Tidy-up only:

- `src/shop_sales/legacy_report.py` (deleted)

The tidy-up also renamed a few names in `src/shop_sales/summary.py` and
`src/shop_sales/cli.py`, which already hold feature changes.

Notebook, README and test check only:

- `tests/test_package.py` (new)
- `tests/test_notebook.py` (new)

That work also changed `notebooks/demo.ipynb`, `README.md`,
`tests/test_cleaning.py`, `test_missing.py`, `test_unusual.py`,
`test_report.py` and `test_export.py`, which already hold feature changes. No
file under `src/` was touched.

Because files are shared, splitting the work into separate commits would take
some care. Ask Mikkel how many commits are wanted.

## What the project is

A small tool that turns a daily sales file into a weekly text report for three
shops: Harbour, Market and Station. The sample file is `data/daily_sales.csv`,
covering 1 June to 30 August 2026.

The steps are: load (`loader.py`), clean (`cleaning.py`), summarise by week
(`summary.py`), find days worth a second look (`missing.py`, `unusual.py`),
lay it all out as text (`report.py`), and save the unusual days as a table
for Excel (`export.py`). `cli.py` runs the steps in order.

Useful commands:

```bash
uv run pytest
uv run shop-sales data/daily_sales.csv
uv run shop-sales data/daily_sales.csv --out report.txt
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/demo.ipynb
```

The third command writes `report.txt` and `report.unusual.csv` in the project
folder. Git ignores both, so they do not show up as changes.

## Feature 1: unusual days (committed)

### What Mikkel asked for

Point out days where a shop's sales are far from normal for that shop. The
first request was the simple rule: average and standard deviation per shop,
flag anything more than three standard deviations out.

### Why the simple rule was replaced

It flagged three days and missed two that Mikkel knows were unusual. These
facts about the sample data come from Mikkel:

- **Station, 8 July (231,400):** a typing error. Someone added a zero.
- **Station, 16 June (10,385):** the shop closed at noon after a signal
  failure.
- **Station, 31 July (48,005):** a rail anniversary event.

The typing error stretched Station's standard deviation from about 4,000 to
21,837, so the other two days looked normal. Mikkel does not want bad figures
removed by hand. The method itself should cope with one extreme value.

### The rule now

Each shop is measured against itself:

1. The typical day is the median: the middle one when the days are lined up
   by sales.
2. The typical gap is the median absolute deviation: the middle-sized gap
   between a day and that median.
3. The spread is the typical gap times 1.4826. For ordinary figures this
   matches the standard deviation, so "three" keeps its meaning.
4. A day is flagged when it is more than 3 spreads from the median.

Mikkel approved this, with the cut-off kept at 3.

In code: `find_unusual_days(df, threshold=3.0)` in `unusual.py`. It returns
the columns `shop`, `date`, `sales`, `shop_median`, `shop_spread` and
`distance`. The constants are `DEFAULT_THRESHOLD` and `MAD_TO_STD`.

### What it flags on the sample data

- Harbour, Sat 25 July: 44,351 (12.1 above)
- Market, Tue 23 June: 4,224 (6.0 below)
- Station, Tue 16 June: 10,385 (5.5 below)
- Station, Wed 8 July: 231,400 (66.0 above)
- Station, Fri 31 July: 48,005 (6.7 above)

The same five come out at any cut-off from 3 to 5. A test checks for exactly
these five on the real sample file.

### Alternatives that were tried and rejected

- **Flag, set aside, recalculate, repeat.** Finds the five, then also flags
  two ordinary Market Saturdays (4 July and 1 August).
- **Quartile fences**, the box plot rule. Flags the same two extra Saturdays.

### Known weakness: Saturdays

The rule does not know about weekdays, and Saturday is the busiest day at
every shop.

- On the full 13-week file no ordinary Saturday is flagged, but only just.
  Market's two best Saturdays sit at 2.88 and 2.90.
- On shorter slices of the same file, four ordinary Saturdays get flagged in
  at least one slice: Harbour on 20 June and 4 July, Market on 4 July and
  1 August. Even a 12-week slice flags the two Market Saturdays.

The natural fix is to compare each day with the same weekday at the same shop.
A quick trial of that is **not ready**. It finds the five days but also flags
four ordinary ones (Harbour Mon 22 June, Harbour Sun 30 August, Market Sun
19 July, Station Mon 6 July), because 12 or 13 days per weekday is too few to
measure against. Mikkel has been told and has not asked for a fix.

### Other limits

- If more than half of a shop's days have exactly the same sales, the typical
  gap is zero and nothing is flagged for that shop.
- The weekly table is not protected. The 231,400 is still added into Station's
  total for the week of 6 July, which shows as 399,826.

## Feature 2: days with no sales figure (not committed)

### What Mikkel asked for

Days with no sales figure used to be thrown away during cleaning. Cleaning
should keep them and mark them, and the report should list them. The weekly
figures must still make sense.

### How it works

- **Cleaning** keeps rows with a blank sales figure and adds a column called
  `missing`, true on those rows. The figure itself stays blank. Exact
  duplicates and negative figures are still removed.
- **`find_missing_days(df)`** in `missing.py` reads that mark and returns
  `shop` and `date`.
- **The report** has a new section, "Days with no sales figure", between the
  weekly figures and the unusual days.
- **The command line tool** shows it every time. No new option.

The sample data lists four days: Harbour 10 June, Market 14 and 15 July,
Station 19 August.

### How the weekly figures are kept right

A blank day is treated as unknown, not as zero. It adds nothing to the total,
it is left out of the average, and it is not counted in the "Days" column.

The weekly table for the sample data is identical before and after the change.
All 39 rows were compared. The tests also fail if a blank day is counted as
zero, which was checked by breaking the code on purpose.

`find_unusual_days` ignores blank days too.

### Decisions made without asking, all reported to Mikkel

- **A blank row next to a real figure is dropped.** If the same shop and day
  has one row with a figure and one without, the day has a figure. Repeated
  blank rows for one day are kept once.
- **A week with no figures at all still gets a row**, with 0 days and dashes.
  A total of zero would read as a week with no sales. `weekly_summary` leaves
  the total blank for such a week. The sample data has no such week.
- **The "rows left out" message** now says 2 of 274. It said 6 before.
- **The notebook** had two text cells saying blank rows are removed. They were
  corrected and the notebook was re-run. Apart from timestamps, the one output
  that changed is the row count.

### Function signatures that changed

```python
format_report(summary, unusual=None, threshold=DEFAULT_THRESHOLD, missing=None)
write_report(summary, path, unusual=None, threshold=DEFAULT_THRESHOLD, missing=None)
```

A section is left out when its data is left out.

## Feature 3: the unusual days as a CSV file (not committed)

### What Mikkel asked for

First: the flagged days saved in a file of their own as well, next to the
report, so other tools can read them. JSON was named as fine, and JSON was
built.

Then, the same day: "my colleagues will open this file in Excel. Make it a CSV
file instead of JSON." The JSON version is gone. It was never committed.

### How it works

- With `--out report.txt`, the tool also writes `report.unusual.csv` in the
  same folder. The name is borrowed from the report, so two reports in one
  folder do not share a file.
- The tool prints a second line: "Unusual days written to ...".
- The code is in `export.py`: `unusual_days_path`, `unusual_days_csv` and
  `write_unusual_days`. Three constants at the top set the form of the file:
  `SEPARATOR`, `DECIMAL_MARK` and `ENCODING`.

The file has a line of column names and then one line per day:

```text
shop;date;sales;shop_median;shop_spread;distance
Harbour;2026-07-25;44351,0;18067,0;2166,0786;12,134370377880101
```

### The form of the file is a guess that Mikkel should confirm

Excel reads a CSV file by the regional settings of the computer it runs on.

- With Danish settings it expects a semicolon between the values and a comma
  as the decimal mark.
- With UK or US settings it expects a comma between the values and a full
  stop as the decimal mark.

A file in the wrong form opens with each line squeezed into the first column.

Mikkel did not say which settings the colleagues use. I chose the Danish form
for two reasons. The README says the sales are in kroner. And this computer
uses Danish number formats: `locale decimal_point` prints a comma.

Mikkel has been told this is a guess. To switch, change `SEPARATOR` to `","`
and `DECIMAL_MARK` to `"."` in `export.py`. Then update the expected text in
`tests/test_export.py`, the reading helper there (`read_back`), the one in
`tests/test_cli.py` (`read_unusual_days`), and the README section.

**The file has not been opened in Excel.** There is no Excel on this
computer. Mikkel has been told. What was checked instead:

- Reading the file back with pandas, told about the semicolon and the decimal
  comma, gives exactly the figures the tool worked out.
- The tests fail if the marker at the start of the file is removed, and they
  fail if the file is written in the UK form. I checked this by changing the
  constants in memory, without editing `export.py`.
- A shop name with a semicolon in it stays in one cell.

I gave Mikkel a copy of the file to try in Excel. It was in a temporary folder
that may be gone by now. To make a new one, run the tool with
`--out report.txt` and open `report.unusual.csv`.

If more files are added for the colleagues, write them in the same form, so
that they all open the same way.

### Decisions made without asking, all reported to Mikkel

- **"Flagged days" was read as the unusual days only.** The days with no sales
  figure are not in the file. Throughout the conversation "flagged" has meant
  the unusual days, and the blank days have been "listed".
- **No new option.** The file is written whenever `--out` is used.
- **Nothing is written when the report is printed on screen.** There is no
  report file for it to sit next to.
- **The file is written even when no day is unusual.** It then holds the line
  of column names and nothing else.
- **Figures are not rounded.** The report rounds for reading. The file keeps
  the full figures, and Excel can round them for display.
- **Dates are written as year-month-day**, which Excel recognises as a date.
- **The file starts with a byte order mark**, a short invisible marker. Excel
  needs it to show letters such as ø and å correctly. In code this is the
  encoding called `utf-8-sig`.
- **The cut-off is no longer in the file.** JSON had a place for one value
  that belongs to the whole file. A table does not. The cut-off is always 3
  and the report states it. It could be added as a column.
- **`report.unusual.csv` is in `.gitignore`**, next to `report.txt`.

## Tidy-up (not committed)

### What Mikkel asked for

Remove `legacy_report.py`, which nothing used any more. And give better names
to names in the code that are hard to understand.

### What was done

- **`src/shop_sales/legacy_report.py` is deleted.** Nothing imported it, and
  no test, notebook cell or README section mentioned it. The file is still in
  the git history, in commit `9c7f80e`.
- **Three names were changed.** None of them can be seen from outside the
  file it is in.
  - `_ws` is now `_week_start`, in `summary.py`. It works out the Monday of
    the week a date falls in.
  - `tmp` is now `daily`, in `summary.py`. It is the daily sales with the
    week added.
  - `res` is now `summary`, in `summary.py` and in `cli.py`. It is the weekly
    summary.

The 76 tests of that time passed. The tool's output on the sample data was the
same as before, byte for byte: the report on screen, `report.txt` and
`report.unusual.csv`.

### Names left alone, reported to Mikkel

These can be seen from outside the code, so a new name could break something
that uses the old one. Mikkel has not asked for them to be changed.

- `MAD_TO_STD` in `unusual.py`. It is short for "median absolute deviation to
  standard deviation". A test imports it by name.
- `df`, the name of the table passed to `clean_sales`, `weekly_summary`,
  `find_missing_days` and `find_unusual_days`. It is the usual pandas short
  form of "data frame", which is what pandas calls a table.
- The column names, such as `avg_daily_sales` and `shop_median`. Some of them
  are the column names in the CSV file the colleagues open.

## Notebook, README and test check (not committed)

### What Mikkel asked for

Update the demo notebook so it shows the unusual days and the days with no
figure. Update the README to match. Check that the tests cover everything new.

### The notebook

- It now walks through five steps, in the same order as the README. Step 4 is
  the days with no sales figure and step 5 is the unusual days.
- Step 4 also shows Harbour's week of 8 June, which counts 6 days because
  10 June has no figure.
- The "Ideas for later" cell at the end is deleted. Its only idea was to have
  unusual days pointed out, which the tool now does.
- The notebook was run again from the top. The results of the six older code
  cells are unchanged.

### The README

- A new section, "The notebook", says what the notebook shows and how to run
  it again. Before, the README mentioned the notebook in one line only.
- The rest of the README already described both features, so it was left
  alone.

### How the tests were checked

Every line of the new code is run by the tests. That only shows that a line
runs, not that a test would notice if it went wrong. So the code was broken on
purpose in a scratch copy, one place at a time, 104 places in all, to see
whether a test failed each time. The 104 places were picked by reading the
code. It was not an automatic sweep.

With the 76 tests, 32 of the 104 breakages went unnoticed. With the 90 tests,
8 do, and they are listed further down. The gaps that mattered:

- A blank row was only dropped when it came after the day's real figure. No
  test had the rows the other way round. The code handled it. Only the test
  was missing.
- Nothing pinned the cut-off at 3. It could have been changed to 4 or 5 with
  every test still passing.
- The sorting test for `find_missing_days` could not fail, because its table
  came from `clean_sales`, which sorts already.
- Nothing checked the lines of column names in the two new report sections,
  or the wording around them.
- Nothing checked that `find_missing_days` and `find_unusual_days` can be
  imported from `shop_sales` itself, which is how the notebook imports them.
- Nothing ran the notebook's code.

14 tests were added, and the sorting test was repaired. No bug was found in
the code, and no file under `src/` was changed.

Two of the new tests are of a new kind, so Mikkel may want a say:

- `tests/test_notebook.py` runs the notebook's code cells as plain Python. It
  does not check that the results saved in the notebook are fresh.
- `test_the_whole_report_reads_as_expected` in `tests/test_report.py` pins the
  full text of a small report. It fails whenever the wording is changed, and
  the expected text then has to be changed too.

### Breakages that are still not noticed, on purpose

- **A row with no shop name or no date.** `clean_sales` pairs two such rows on
  the same day as if they were one shop (this is what `dropna=False` does).
  That is an assumption: they could be two different shops. No test pins it.
  See the open questions.
- **Three that change nothing that can be seen.** Setting blank days aside
  first in `find_unusual_days`, copying the rows there, and the explicit date
  format in the CSV file (for dates without a time of day, which is the only
  kind the tool handles).
- **The line ending in the CSV file.** It only differs on Windows.
- **Three in code that was already on `main`**, so not new: the row numbers of
  the cleaned table, the "Report written to" message, and `weekly_summary`
  leaving its input untouched.

The script used for the check was a throwaway in a temporary folder. It was
not kept.

## Open questions for Mikkel

None of these blocks anything. Each was raised and has not been answered.

1. **Which settings does the colleagues' Excel use?** The CSV file is in the
   Danish form, which is a guess. See feature 3. I asked at the end of the
   day, and Mikkel stopped before answering.
2. **Commit features 2 and 3?** Both are ready.
3. **Should the days with no sales figure be saved for Excel too?** A table
   cannot hold two lists, so it would be a second file, such as
   `report.missing.csv`.
4. **The negative figure.** Harbour on 4 August has a figure of -15,993.
   Cleaning removes it without listing it, so that week shows 6 days and
   nothing says which day is gone. My recommendation was to list it in the
   report as well.
5. **Days with no row at all.** Only days that are in the file with a blank
   figure are found. The sample data has no such gaps.
6. **The Saturday weakness.** See above.
7. **README wording.** The "Unusual days" section mentions the signal failure
   and the rail anniversary as the reason for using the median. I asked
   whether those details should be left out.
8. **Two different figures for one shop and day.** Cleaning keeps both,
   because they are not exact duplicates, so the day is counted twice in its
   week. This was so before the features. A new test pins it, to make sure the
   rule for blank rows never removes a row with a figure. The sample data has
   no such day.
9. **Rows with no shop name.** See "Breakages that are still not noticed"
   above. The rest of the tool does not handle them well either: the weekly
   table leaves them out without saying so. The sample data has none.
10. **Keep the two new kinds of test?** The one that runs the notebook's code
    and the one that pins the whole report. See above.

The old question about the notebook's last cell is settled: Mikkel asked for
the notebook to be updated, and it was.

## Things left alone on purpose

- `summary.py` prints a pandas deprecation warning about `Series.dt.weekday`.
  It was there before this work and it is the only warning in the test run.

## How Mikkel likes to work

The global instructions cover the rules, and they load on their own. Three
points from this conversation are worth adding:

- **Commits need an explicit request each time.** "Commit this" covered one
  commit only. Never push without being asked.
- **`git stash` is too close to the line.** I used it once to compare old and
  new behaviour, then said I should have asked first. To compare against the
  old code, copy files to a scratch folder instead.
- **A plan comes first for anything that changes the method.** For the first
  feature Mikkel asked for the plan before any edit. For the median change
  Mikkel asked what I suggested and approved it before I built it. Features 2
  and 3 were plain requests, so I built them and reported the choices I made.

Mikkel checks results against first-hand knowledge of the shops, so always run
the tool on the sample data and show the output.
