# pillar3-pd-backtest

Backtesting the PD estimates of five big Canadian banks against the defaults they later report, from public Pillar 3 table CR9.

Over five years, all 20 retail loan portfolios had fewer defaults than the banks predicted. The
gap is closing: retail defaults were 41% of the predicted number in 2021 and 86% in 2025.

![Defaults as a share of predicted defaults, 2021 to 2025](docs/img/defaults_by_year.png)

Fiscal 2021 to 2025, five banks:

| Reading | Retail | Companies, banks and governments |
|---|---|---|
| Portfolios followed for five years | 20 | 17 |
| Of those, with fewer defaults than the PDs predicted | 20 | 17 |
| PD bands tested on all their years together | 131 | 102 |
| Amber or red bands | 12 | 0 |
| Amber or red bands by chance, if defaults were independent | 6.6 | 5.8 |

BMO has a test [of its own](#bmo-2021-to-2025). Its business loans had about half the defaults
its models predicted.

I committed the rules for this test [before reading the older
tables](docs/decisions/0003-use-five-years-of-tables.md). Five years is still short, and all
the portfolios lived through the same five years.

## In plain words

Each year, big banks publish the default rate they predicted for each group of retail
borrowers, next to the share that really defaulted. This repo reads five years of
those tables from five Canadian banks' public reports and tests each group for more
defaults than predicted. It is a check anyone can rerun from public files, and it does
not rank the banks.

## Try it

There is no live link. These commands need no downloads and no keys:

```bash
make setup
make demo
```

`make demo` parses short page samples from `tests/fixtures/` and prints a table.
`make data` and `make history` build the band tables. They need the bank PDFs in
`data/raw/` or the saved page text in `data/interim/`. Neither is in git. `make multiyear`
reruns the five-year test from the committed tables.

## Result

### Five years, 2021 to 2025

The [pooled test](docs/glossary.md#pooling-years) adds up each band's defaults and obligors over
its years, then runs the same [Jeffreys interval](docs/glossary.md#jeffreys-interval) test as
before. Of 131 retail bands, 119 are green, one is amber and 11 are red. About 6.6 would show
up by chance. All 102 business bands are green.

At the portfolio level no PD looks too low. Of 100 single retail years, 11 had more defaults
than predicted. A second test treats each year as one observation, and it flags none of the
20 retail and 17 business portfolios.

The amber and red count grew every year: 2, 11, 14, 27 and then 28 in 2025. The average retail
PD went from 1.78% to 1.91% in that time, while the default rate went from 0.74% to 1.64%.
Defaults were very low in 2021, when pandemic support was still in place.

Two checks leave this picture the same. Some banks print the PD as of the year end, after the
defaults happened. With the PD from the report one year earlier, 13 of 130 bands are amber or
red, against 16 with the printed PDs for the same years. Leaving out years when a bank moved
many accounts between bands gives 10 of 128. For business loans, these checks turn at most two
bands amber.

### BMO, 2021 to 2025

BMO's site does not let a script save its reports. I saved them by hand and ran the same
test on BMO alone. The [rules](docs/decisions/0004-add-bmo-as-its-own-test.md) were
committed before I read its older tables.

| Portfolio | Defaults predicted | Defaults that happened | Years above the prediction |
|---|---|---|---|
| Companies | 2,595 | 1,277 | 0 of 5 |
| Mortgages and home equity lines | 22,869 | 13,052 | 0 of 5 |
| Small business | 22,344 | 19,732 | 3 of 5 |
| Other retail | 482,578 | 453,065 | 1 of 5 |
| Credit cards and lines | 333,977 | 379,665 | 5 of 5 |

![BMO defaults as a share of predicted defaults](docs/img/bmo_defaults_by_year.png)

I also built a Power BI page from these bands. Picking a portfolio changes the years and the risk
levels. This is the page for companies.

![Power BI page for BMO's loans to companies: 2,595 defaults predicted and 1,277 that happened, by year and by risk level.](docs/img/power_bi_bmo.png)

For companies, the predictions stayed on the careful side in every year. The closest year was
2024. All 36 business bands are green. Of 20 retail bands, 6 are red.

Credit cards and lines had more defaults than predicted in each of the five years. Five linked
years cannot show that a PD is wrong. They do show where a reviewer would look first.

I also added up the bands and compared them with the totals BMO prints. All but two
of the 74 match, and those two are off by one borrower.

Over all six banks, 23 of 24 retail portfolios and all 20 business portfolios had fewer
defaults than predicted.

### How much defaults move together

Five years also allow an estimate of the
[asset correlation](docs/glossary.md#asset-correlation), which one year could not give:

| Loans | Estimate | Range | Basel's value |
|---|---|---|---|
| Mortgages and home equity lines | 0.013 | 0.005 to 0.096 | 0.15 |
| Credit cards and lines | 0.025 | 0.009 to 0.172 | 0.04 |
| Other retail | 0.049 | 0.018 to 0.299 | 0.09 |
| Companies | 0.028 | 0.010 to 0.194 | 0.17 |

The ranges are at the 95% level. All four estimates are below Basel's value, but only the <!-- not-a-claim -->
mortgage range stays below it. Basel sets its values for a severe stress, and these five years
were calmer than that. Taking out the changes that the PDs already show gives almost the same
estimates: 0.012, 0.021, 0.042 and 0.029.

Even with these smaller values, the count of red bands says little. If every PD were right,
one shared shock a year would give 49 amber or red pooled retail bands on average, with a
5% to 95% range from 0 to 128. The bands are so large that a small shock moves all of them. <!-- not-a-claim -->
So the portfolio totals carry the result, not the colours.

### Fiscal 2025 alone

Five banks, 146 retail PD bands tested one at a time: 118 green, 4 amber and 24
red. If every PD were right and defaults were independent, about 7.3 bands would come
up amber or red by chance, so 28 looks high.

![TD retail PD bands, fiscal 2025](docs/img/cr9_td.png)

Each marker is one PD band: the published PD across, the observed default rate up. On
the dashed line, defaults equal the PD. A red triangle sits above it by more than chance
allows. In TD's credit card portfolio (Qualifying Revolving Retail), six of seven bands
are red, all just above the line.

Defaults are not independent, though: one bad year raises them across many accounts at
once. `make eval` also runs that case, with the one-shock model behind the Basel capital
formula and Basel's retail asset correlation values. The chance count rises to 46.3, above the 28 seen. A far smaller shared shock, an asset correlation of 0.0004,
already lifts it to 28. So the count of amber and red bands cannot tell a wrong PD from
a year when defaults moved together. Basel sets its correlations for a severe stress, so
they probably overstate an ordinary year, but the 0.0004 figure does not depend on them.
The exact binomial test also gives every band the same colour as the Jeffreys test
(0 of 146 differ).

At the portfolio level the picture turns around. In 20 of 23 retail portfolios, there
were fewer defaults than the PDs predicted in total. The red bands sit inside portfolios
that are conservative overall. A PD set to a long-run average can do this in a calm
year: too high in some bands and too low in others.

### Loans to companies, banks and governments in 2025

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
  (commit `192ff8c`). Every later change is dated and listed at its end.
- Five-year plan, committed before the older tables were read:
  [decision 0003](docs/decisions/0003-use-five-years-of-tables.md) (commit `394012f`). The
  test code was committed next, checked on made-up data only (commit `f7ac7f4`).
- BMO's rules, committed before its older tables were read:
  [decision 0004](docs/decisions/0004-add-bmo-as-its-own-test.md) (commit `c60c6b9`).
- Decision records: [docs/decisions/](docs/decisions/).
- Band by band results, each with its source file and page:
  [reports/backtest_bands.csv](reports/backtest_bands.csv) for 2025 and
  [reports/multiyear_bands.csv](reports/multiyear_bands.csv) for the five years.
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
bank. `make multiyear` follows each portfolio over the five years, and `make bmo` does it for BMO. The page in `site/` is built from those files and is not published.

## What's weak

1. Five years is short, and the years are linked. They start with pandemic support and end
   after a sharp rise in interest rates. The correlation ranges are wide and still too narrow.
2. The amber and red counts say little on their own. With a shared shock, the chance count
   can be almost anything.
3. The report gives totals per band, not single loans. When a bank moves accounts between
   bands during a year, a band can turn red for no real reason.
4. BMO is not in the five-bank totals. Its files were saved by hand, because its site does not
   answer a script.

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
