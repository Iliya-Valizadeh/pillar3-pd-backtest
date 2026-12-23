# Reference

Facts to look up: commands, files and settings.

## Make targets

| Target | What it does |
|---|---|
| `make setup` | Installs the pinned packages with `uv` |
| `make data` | Extracts the CR9 pages if their text is missing, parses five banks, checks every row, and writes `reports/bands.csv` and `reports/sources.json` |
| `make lint` | Runs ruff and mypy |
| `make test` | Runs pytest with a coverage report for `src/` |
| `make eval` | Runs the retail test from `reports/bands.csv`, writes the summary and draws the charts and the page |
| `make wholesale` | Runs the same test on the company, bank and government bands |
| `make demo` | Parses the short page samples in `tests/fixtures/` and prints a table. It runs offline |
| `make check-docs` | Runs the claims, readability, writing style, link and README checks |
| `make all` | Runs every step above in order, except `make data` |

`python -m pillar3_pd_backtest.build --refresh` reads the PDFs in `data/raw/` again
instead of reusing the text in `data/interim/`.

## Output files

| File | What it holds |
|---|---|
| `reports/bands.csv` | One row per PD band: labels, columns c to i, source file, PDF page and table title |
| `reports/sources.json` | Per bank: file name, URL, PDF pages, table title, obligor unit, PD band scheme and the SHA-256 hash of the PDF |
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
| `demo.py` | The offline demo |
| `wholesale.py` | The backtest on company, bank and government bands |

## Reading a parser

Each parser has `parse(text)`. It takes the interim text with its page headers and
returns validated `Band` rows. The constants `EXPECTED_RETAIL_BANDS`,
`EXPECTED_RETAIL_BY_PORTFOLIO` and `EXPECTED_WHOLESALE_BANDS` are counts typed by hand
from the page. `tests/test_full_files.py` compares them with the parser output and is
skipped where `data/interim/` is missing.

The design reasons are in
[decisions/0001-one-parser-per-bank.md](decisions/0001-one-parser-per-bank.md).
