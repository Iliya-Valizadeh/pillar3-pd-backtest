# ML Test Score self-assessment

This page scores this repo against the ML Test Score, a checklist from
[Breck et al. (Google, 2017)][breck]. The checklist was written for systems that train
a model and serve it. This repo trains no model. It parses CR9 tables from bank PDFs and
runs a statistical test on each row. So most model items do not apply, and this page
says so instead of giving points. It scores only what the code earns.

## In plain words

Google wrote a list of 28 tests for a machine learning system. <!-- not-a-claim -->
A system should pass them before people rely on it.
This repo has no trained model and no live service. The data checks and the rebuild
checks fit it. The model and serving checks do not. Where a test applies, the page
names the code that does it, or says the test is missing.

## How the scoring works

The paper gives each test a score:

- none: the test is not done
- half a point: the test is done by hand, or only in part
- one point: the test is automated and runs again on every change

A section's score is the sum of its tests that apply. The overall score is the lowest of
the four section scores. A test marked "not applicable (no trained model)" earns no
points and takes none away.

## What is scored

The pipeline has three steps. `make data` parses the CR9 pages in
`src/pillar3_pd_backtest/parsers/` and checks each row. `make eval` tests each retail
band and writes the reports. CI runs lint, tests, the docs checks and the demo. It does
not run `make data` or `make eval`, because the PDFs are not in git.

## Summary

| Section | Score |
|---|---|
| Features and data | one and a half points |
| Model development | none |
| Infrastructure | one point |
| Monitoring | half a point |
| Overall (the lowest section) | 0 |

The overall score is zero because model development earns nothing. The paper reads zero
as closer to a research project than a production system. That is a fair reading here.

## Tests for features and data

| # | Test | Score | Evidence or gap |
|---|---|---|---|
| 1 | Feature expectations are captured in a schema | half | `validate_bands` in `parsers/base.py` checks every row: new defaults not above defaults, rates between 0 and 1, a non-empty PD range, PD bands that rise without overlap. It does not check column types, and no page totals are compared |
| 2 | All features are beneficial | not applicable (no trained model) | There are no features. Each column is read from the table as printed |
| 3 | No feature's cost is too much | not applicable (no trained model) | There are no features |
| 4 | Features adhere to meta-level requirements | none | The plan in `docs/eval_plan.md` sets the rules for which bands are tested. Nothing checks that the parsed rows follow them beyond the row rules above |
| 5 | The data pipeline has appropriate privacy controls | not applicable (public aggregate data) | The input is public bank tables of counts and rates. It holds no personal data |
| 6 | New features can be added quickly | not applicable (no trained model) | There are no features. Adding a bank means a new parser, which is not timed |
| 7 | All input feature code is tested | one | Each parser has a test file that runs on the page samples in `tests/fixtures/`, and CI runs them. Where the PDFs are present, `tests/test_full_files.py` compares band counts with the hand counts written in each parser. Those tests skip in CI |

## Tests for model development

| # | Test | Score | Evidence or gap |
|---|---|---|---|
| 1 | Model specs (the code that defines a model) are reviewed and checked in | none | The test is in `backtest.py` and the plan is in git, but no second person has reviewed either |
| 2 | Offline and online metrics correlate | not applicable (no trained model) | There is no online use |
| 3 | All hyperparameters have been tuned | not applicable (no trained model) | The test has no fitted parameters. The significance levels come from the plan |
| 4 | The impact of model staleness is known | not applicable (no trained model) | Nothing is trained |
| 5 | A simpler model is not better | not applicable (no trained model) | The bank's PD is the thing under test, not a model that this repo fits |
| 6 | Model quality is sufficient on important data slices | not applicable (no trained model) | Results are reported by bank and portfolio, but there is no model whose quality is judged |
| 7 | The model is tested for considerations of inclusion | not applicable (no trained model) | The data holds group counts, not people |

## Tests for infrastructure

| # | Test | Score | Evidence or gap |
|---|---|---|---|
| 1 | Training is reproducible | half | Nothing is trained. The analogue is the rebuild: `make eval` rewrites `reports/backtest_bands.csv`, `reports/backtest_summary.json`, the charts and the page, and `git status` shows no change, so the outputs match byte for byte. Files are written with Unix line endings. No test or CI step does this comparison, so it is done by hand |
| 2 | Model specs are unit tested | not applicable (no trained model) | Tests cover the interval and the colour rules in `tests/test_backtest.py`, which is the nearest analogue |
| 3 | The ML pipeline is integration tested | half | `tests/test_build.py` builds `bands.csv` from page text, and `tests/test_report.py` runs `make eval` on synthetic rows through to the charts and the page. No test runs the whole chain from page text to the page |
| 4 | Model quality is validated before serving | not applicable (no trained model) | There is no serving step |
| 5 | The model is debuggable | not applicable (no trained model) | Each band row carries its source file and PDF page, so a result can be traced to the page it came from |
| 6 | Models are canaried before serving | not applicable (no trained model) | There is no serving step |
| 7 | Serving models can be rolled back | not applicable (no trained model) | There is no serving step |

## Monitoring tests

| # | Test | Score | Evidence or gap |
|---|---|---|---|
| 1 | Dependency changes result in notification | none | `uv.lock` pins versions and CI installs from it, but nothing reports new releases |
| 2 | Data invariants hold for inputs | half | `reports/sources.json` stores the SHA-256 hash of each PDF. If a bank posts a new copy, the hash differs, and `data/README.md` tells the reader to compare. No code compares them. The row checks in `validate_bands` run on every `make data` and stop the build on the first break |
| 3 | Training and serving are not skewed | not applicable (no trained model) | There is no serving step |
| 4 | Models are not too stale | not applicable (no trained model) | Nothing is trained. A new year's report is a new run, and it is not scheduled |
| 5 | Models are numerically stable | not applicable (no trained model) | The row checks reject rates outside 0 to 1. There are no model outputs |
| 6 | Computing performance has not regressed | none | Speed and memory use are not measured |
| 7 | Prediction quality has not regressed | not applicable (no trained model) | There are no predictions. The bank's PDs are inputs |

[breck]: https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/
