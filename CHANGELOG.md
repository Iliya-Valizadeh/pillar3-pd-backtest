# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each release matches a
git tag.

## [Unreleased]

### Added

- A Power BI page of BMO's predicted and real defaults by year and risk level (2026-12-23).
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

- `make history` reads table CR9 from 20 more reports, fiscal 2021 to 2024, with hand counts
  and page samples for each new layout.
- `make multiyear` pools five years, tests each portfolio's yearly ratio and estimates the
  shared shock from the yearly default rates (decision 0003).
- A chart of defaults over predicted defaults by year.
- `make bmo` runs the five-year test on BMO, from reports saved by hand (decision 0004). The
  results for the other five banks are not changed.

### Changed

- The README leads with the five-year result. The fiscal 2025 numbers are unchanged.
- A PD printed as a dash, with obligors at the start and none at the end, is now left
  untested like a PD printed as 0.00%. No fiscal 2025 row is affected. <!-- not-a-claim -->
- The list of known odd rows now includes the year.
- `make demo` parses the committed page samples. `make eval` prints a placeholder.
- The template's toy modules and tests moved to `docs/archive/template/`.

### Fixed

- The note that National Bank changed its counting unit between 2024 and 2025. Its counts are
  the same in both reports, and only the footnote differs.
