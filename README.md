# pillar3-pd-backtest

Backtesting the PD estimates of five big Canadian banks against the defaults they later report, from public Pillar 3 table CR9.

## In plain words

Each year, big banks publish the default rate they predicted for each group of retail
borrowers, next to the share that really defaulted. This repo reads those tables from
five Canadian banks' public reports and tests each group for more defaults than
predicted. It is a check anyone can rerun from public files, and it does not rank the
banks.

## Try it

There is no live link. These commands need no downloads and no keys:

```bash
make setup
make demo
```

`make demo` parses short page samples from `tests/fixtures/` and prints a table.
`make data` builds the full band table. It needs the bank PDFs in `data/raw/` or the
saved page text in `data/interim/`. Neither is in git.

## Result

Fiscal 2025, five banks, 146 retail PD bands tested with a one-sided
[Jeffreys interval](docs/glossary.md#jeffreys-interval) test: 118 green, 4 amber and 24
red. If every PD were right and defaults were independent, about 7.3 bands would come
up amber or red by chance. So the count is well above chance. Defaults are not
independent, though, so the true chance count is higher than 7.3, and the gap is
smaller than it looks.

At the portfolio level the picture turns around. In 20 of 23 retail portfolios, there
were fewer defaults than the PDs predicted in total. The red bands sit inside portfolios
that are conservative overall. A PD set to a long-run average can do this in a calm
year: too high in some bands and too low in others.

The first full run counted 27 red bands. Three of those came from bands whose PD was
printed as 0.00%. That zero means the band had no obligors left at the year end. A dated <!-- not-a-claim -->
change to the plan now leaves those bands untested. Both counts are in
[CLAIMS.md](CLAIMS.md).

![TD retail PD bands, fiscal 2025](docs/img/cr9_td.png)

What to notice: in TD's credit card portfolio (Qualifying Revolving Retail), six of seven
bands sit just above the diagonal and are red. With millions of accounts per band, even
a small gap between the PD and the default rate is far outside what chance allows.

## How I worked

- Evaluation plan, written before any results: [docs/eval_plan.md](docs/eval_plan.md)
  (commit `192ff8c`). The three dated changes, all made before or right after the first
  run, are listed at its end.
- Decision records: [docs/decisions/](docs/decisions/).
- Band by band results, each with its source file and page:
  [reports/backtest_bands.csv](reports/backtest_bands.csv).
- How ready it is for production, scored against Breck et al.'s checklist:
  [docs/ml_test_score.md](docs/ml_test_score.md).

## How it works

```mermaid
flowchart LR
    A[Bank PDFs] --> B[CR9 page text] --> C[One parser per bank] --> D[bands.csv]
    D --> E[Jeffreys test per band] --> F[Summary, charts, page]
```

Each bank's report is a PDF. `make data` pulls the text of the CR9 pages and runs that
bank's own parser, which checks each row for impossible values (such as more old defaults
than obligors at the start). The result is one
table of PD bands with the file and page each row came from. `make eval` tests each
retail band, counts the colours against what chance would give, and draws one chart per
bank. The page in `site/` is built from those files and is not published.

## What's weak

1. Defaults are treated as independent, so the chance count of 7.3 is too low and the
   red count looks more surprising than it is.
2. One year of data per bank, apart from National Bank. A single year cannot tell a
   wrong PD from a long-run PD meeting an unusual year.
3. BMO is missing: its report would not download, so the test covers five banks.

The full list is in [docs/whats_weak.md](docs/whats_weak.md).

## Docs

- Tutorial: [docs/tutorial.md](docs/tutorial.md)
- How-to guides: [docs/how-to/](docs/how-to/)
- Reference: [docs/reference.md](docs/reference.md)
- Explanation: [docs/explanation.md](docs/explanation.md)
- Glossary: [docs/glossary.md](docs/glossary.md)
- Datasheet: [DATASHEET.md](DATASHEET.md)
- Changes: [CHANGELOG.md](CHANGELOG.md)

## Repo map

<!-- repo-map:start -->
| Path | What it holds |
|---|---|
| `.github/` | CI workflows and GitHub settings |
| `CLAIMS.md` | Every number in the docs, with its source file and command |
| `data/` | Small data files, or scripts that download the data |
| `docs/` | Evaluation plan, decisions, glossary and the four kinds of docs |
| `Makefile` | One command for each step: setup, lint, test, eval, demo |
| `reports/` | Generated results, including metrics.json |
| `site/` | The static page with one chart per bank, built by `make eval` and not published |
| `src/` | The package code |
| `tests/` | Unit and data tests |
| `tools/` | Checks for claims, readability, writing style and links |
<!-- repo-map:end -->

## License

MIT. See [LICENSE](LICENSE).
