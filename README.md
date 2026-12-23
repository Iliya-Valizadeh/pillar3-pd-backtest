# pillar3-pd-backtest

Backtesting the PD estimates of five big Canadian banks against the defaults they later report, from public Pillar 3 table CR9.

Fiscal 2025, one retail PD band at a time:

| Reading | Count |
|---|---|
| Retail PD bands tested | 146 |
| Green, amber and red bands | 118, 4 and 24 |
| Amber or red bands by chance, if every PD were right and defaults were independent | 7.3 |
| The same, if defaults share one shock of the size Basel's retail rules assume | 46.3 |
| Retail portfolios with fewer defaults than the PDs predicted | 20 of 23 |

The same test on loans to companies, banks and governments:

| Reading | Count |
|---|---|
| Business PD bands tested | 125 |
| Green, amber and red bands | 124, 0 and 1 |
| Defaults that happened, against 4,838 predicted | 1,685 |
| Business portfolios with fewer defaults than the PDs predicted | 19 of 19 |

The 28 amber or red retail bands do not show a wrong PD. A shared bad year of Basel's size
would produce 46.3 of them on average even if every PD were right, and defaults came in
below the PDs in 20 of 23 portfolios.

![TD retail PD bands, fiscal 2025](docs/img/cr9_td.png)

Each marker is one PD band: the published PD across, the observed default rate up. On
the dashed line, defaults equal the PD. A red triangle sits above it by more than chance
allows. In TD's credit card portfolio (Qualifying Revolving Retail), six of seven bands
are red, all just above the line.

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
up amber or red by chance, so 28 looks high.

Defaults are not independent, though: one bad year raises them across many accounts at
once. `make eval` also runs that case, with the one-shock model behind the Basel capital
formula and Basel's retail
[asset correlation](docs/glossary.md#asset-correlation) values. The chance count rises
to 46.3, above the 28 seen. A far smaller shared shock, an asset correlation of 0.0004,
already lifts it to 28. So the count of amber and red bands cannot tell a wrong PD from
a year when defaults moved together. Basel sets its correlations for a severe stress, so
they probably overstate an ordinary year, but the 0.0004 figure does not depend on them.
This is a sensitivity check, not a fit: CR9 gives no data to estimate a correlation
from. The exact binomial test also gives every band the same colour as the Jeffreys test
(0 of 146 differ).

At the portfolio level the picture turns around. In 20 of 23 retail portfolios, there
were fewer defaults than the PDs predicted in total. The red bands sit inside portfolios
that are conservative overall. A PD set to a long-run average can do this in a calm
year: too high in some bands and too low in others.

### Loans to companies, banks and governments

The test plan for these bands was
[committed first](docs/decisions/0002-test-the-business-loan-bands-too.md). Of 125 bands,
124 are green and one is red, with 7.0 amber or red expected by chance. The banks predicted
4,838 defaults and 1,685 happened, a ratio of 0.35. One bank holds a large share of the
predicted defaults, so I left out each bank in turn: the ratio stays between 0.23 and 0.51.

A green band says little here, because 82 of the 125 bands had no default at all. That is
the usual problem with a [low default portfolio](docs/glossary.md#low-default-portfolio).
For loans to banks the PDs average 0.35% and none of the 2,616 obligors defaulted. If
defaults were independent, a true rate up to 0.11% would still fit that count. The PDs look
cautious for this year, which is what a long-run PD should do in a calm one.

### An earlier count

The first full run counted 27 red bands. Three of those came from bands whose PD was
printed as 0.00%. That zero means the band had no obligors left at the year end. A dated <!-- not-a-claim -->
change to the plan now leaves those bands untested. Both counts are in
[CLAIMS.md](CLAIMS.md).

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
table of PD bands with the file and page each row came from. `make wholesale` runs the
test on the company, bank and government bands. `make eval` tests each
retail band, counts the colours against what chance would give, and draws one chart per
bank. The page in `site/` is built from those files and is not published.

## What's weak

1. The main test treats defaults as independent. The shared-shock check shows how much
   that matters: the chance count goes from 7.3 to 46.3, so the amber and red counts say
   little on their own. The correlation is set from Basel's rules, not fitted.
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
