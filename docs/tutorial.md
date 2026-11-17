# Tutorial

This page walks you through one run of pillar3-pd-backtest, from a fresh clone to the
backtest results. You need `uv`, `make`, and the Python version named in
`pyproject.toml`. `uv` can install that Python for you.

## Step 1: get the code and install

```bash
git clone https://github.com/Iliya-Valizadeh/pillar3-pd-backtest.git
cd pillar3-pd-backtest
make setup
```

## Step 2: run the demo

```bash
make demo
```

This needs no downloads. It parses the short page samples in `tests/fixtures/` for five
banks and prints one line per PD band: bank, PDF page, portfolio, PD range, obligors at
the start of the year, defaults and new defaults. The last line counts the rows. The
demo only shows what the parsers return. It does not test any PD.

## Step 3: rebuild the full results

The bank PDFs are not in git. Download each one into `data/raw/` under the file name
in `src/pillar3_pd_backtest/sources.py`. [data/README.md](../data/README.md) has the
details. Then run:

```bash
make data
make eval
```

`make data` reads the CR9 pages, checks every row, and writes:

- `reports/bands.csv`: one row per PD band, with its source file and PDF page
- `reports/sources.json`: the address, pages and SHA-256 hash of each PDF

`make eval` needs only those two files. It tests every retail band with a one-sided
[Jeffreys interval](glossary.md#jeffreys-interval) test and writes:

- `reports/backtest_bands.csv`: each band with its colour (green, amber or red)
- `reports/backtest_summary.json`: colour counts against the count expected by chance
- `docs/img/cr9_*.png`: one chart per bank
- `site/index.html`: a static page that shows the charts (built here, not published)

Without the PDFs, `make eval` still runs. It reads the committed `reports/` files and
rebuilds the same outputs. Check with `git status`: nothing should change.

## Step 4: check your copy

```bash
make test
make check-docs
```

The tests that compare band counts with hand counts skip when `data/interim/` is
missing. Run `make data` first to include them. To see what the results mean and what
they cannot show, read the [README](../README.md) and [whats_weak.md](whats_weak.md).
