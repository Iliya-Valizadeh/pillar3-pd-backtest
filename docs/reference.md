# Reference

Facts to look up: commands, files and settings.

## Make targets

| Target | What it does |
|---|---|
| `make setup` | Installs the pinned packages with `uv` |
| `make data` | Extracts the CR9 pages if their text is missing, parses five banks, checks every row, and writes `reports/bands.csv` and `reports/sources.json` |
| `make history` | Does the same for the 20 reports of fiscal 2021 to 2024, and writes `reports/history_bands.csv` and `reports/history_sources.json` |
| `make multiyear` | Runs the five-year test from the two band tables. It takes about half a minute |
| `make bmo` | Runs the same test on BMO, from the five reports saved by hand |
| `make lint` | Runs ruff and mypy |
| `make test` | Runs pytest with a coverage report for `src/` |
| `make eval` | Runs the retail test from `reports/bands.csv`, writes the summary and draws the charts and the page |
| `make wholesale` | Runs the same test on the company, bank and government bands |
| `make demo` | Parses the short page samples in `tests/fixtures/` and prints a table. It runs offline |
| `make check-docs` | Runs the claims, readability, writing style, link and README checks |
| `make all` | Runs every step above in order, except `make data`, `make history`, `make wholesale`, `make multiyear` and `make bmo` |

`python -m pillar3_pd_backtest.build --refresh` reads the PDFs in `data/raw/` again
instead of reusing the text in `data/interim/`.

## Output files

| File | What it holds |
|---|---|
| `reports/bands.csv` | One row per PD band: labels, columns c to i, source file, PDF page and table title |
| `reports/sources.json` | Per bank: file name, URL, PDF pages, table title, obligor unit, PD band scheme and the SHA-256 hash of the PDF |
| `reports/history_bands.csv` | The same rows for fiscal 2021 to 2024, each from its own year's report |
| `reports/history_sources.json` | File, address, pages and SHA-256 hash of the 20 older reports, and the count of rows National Bank printed twice | <!-- not-a-claim -->
| `reports/multiyear_bands.csv` | One row per PD band of a series, added up over its years, with its test result |
| `reports/multiyear_series.csv` | One row per series and year: obligors, defaults, predicted defaults and their ratio |
| `reports/multiyear_summary.json` | Colour counts per year and pooled, the yearly ratio test, the estimated correlations and the checks |
| `reports/bmo_bands.csv` | One row per printed band of BMO, fiscal 2021 to 2025 |
| `reports/bmo_pooled.csv` | One row per band of BMO, added up over its years, with its test result |
| `reports/bmo_summary.json` | The same counts and tests for BMO, the checks on its printed totals and the file hashes |
| `docs/img/defaults_by_year.png` | The five-year chart |
| `reports/wholesale_bands.csv` | One row per company, bank or government band, with its test result |
| `reports/wholesale_summary.json` | Colour counts, defaults against predicted defaults and the highest rate not ruled out, per year and group |

Local only, not in git: `data/raw/` holds the PDFs and `data/interim/` holds the
extracted page text.

## Package

| Module | What it does |
|---|---|
| `sources.py` | The `SOURCES` table for each bank, and the function that hashes the raw PDFs |
| `extract.py` | Pulls the CR9 pages out of one PDF with pdfplumber, one page at a time. `dedouble` undoes TD's doubled characters |
| `parsers/base.py` | The `Band` row, number reading, the row checks and the list of known printed anomalies |
| `parsers/rbc.py`, `td.py`, `bns.py`, `cibc.py`, `nbc.py` | One parser per bank, each with its hand-counted `EXPECTED_*` constants |
| `build.py` | The command that runs extraction, parsing, checks and writing |
| `history.py` | The 20 older reports, their pages and hand counts, and the command that writes their band table |
| `multiyear.py` | Joins portfolios over the years, runs the pooled test and the yearly ratio test, and estimates the shared shock |
| `bmo.py` | Reads BMO's five reports, checks the printed totals and runs the tests of `multiyear.py` on them |
| `demo.py` | The offline demo |
| `wholesale.py` | The backtest on company, bank and government bands |

## Reading a parser

Each parser has `parse(text)`. It takes the interim text with its page headers and
returns validated `Band` rows. The constants `EXPECTED_RETAIL_BANDS`,
`EXPECTED_RETAIL_BY_PORTFOLIO` and `EXPECTED_WHOLESALE_BANDS` are counts typed by hand
from the page. `tests/test_full_files.py` compares them with the parser output and is
skipped where `data/interim/` is missing. The older years have their hand counts in
`history.py`, tested in `tests/test_history_full_files.py`.

A series is one portfolio of one bank followed over the years. When a bank split a
portfolio, `SERIES` in `multiyear.py` maps the new names to the wider one.

The design reasons are in
[decisions/0001-one-parser-per-bank.md](decisions/0001-one-parser-per-bank.md).
