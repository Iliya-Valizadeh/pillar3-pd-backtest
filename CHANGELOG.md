# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each release matches a
git tag.

## [Unreleased]

### Added

- Project skeleton generated from `ds-project-standard`.
- Source table, PDF hashing and page extraction for five banks' CR9 tables.
- One parser per bank, row checks, hand-counted band totals and page-sample tests.
- `make data` writes `reports/bands.csv` and `reports/sources.json`.
- Datasheet, reference and decision record 0001.

- Shared-shock sensitivity for the chance count of amber or red bands, in
  `correlation.py`, with tests against a simulation.
- The exact binomial test beside the Jeffreys test, for every band.
- A test that `reports/backtest_summary.json` and `reports/backtest_bands.csv` regenerate
  from the committed inputs, so CI catches stale reports.

- `make wholesale` runs the backtest on the company, bank and government bands, with a check
  that leaves out each bank in turn (decision 0002).

### Changed

- `make demo` parses the committed page samples. `make eval` prints a placeholder.
- The template's toy modules and tests moved to `docs/archive/template/`.
