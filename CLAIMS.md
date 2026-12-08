# Claims

Every number in this repo's Markdown files has a row here. Each row says where the
number comes from and which command makes that file. `make check-docs` fails if a
number in the docs has no row, or if a row does not match its source.

Small whole numbers (0 to 10), years, dates and version numbers are skipped. To skip
one line by hand, add the comment `<!-- not-a-claim -->` to it.

| Claim | Value | Source | Command |
|---|---|---|---|
| Retail PD bands tested, fiscal 2025 | 146 | `reports/backtest_summary.json#overall.1.bands_tested` | `make eval` |
| Green bands, fiscal 2025 | 118 | `reports/backtest_summary.json#overall.1.green` | `make eval` |
| Amber bands, fiscal 2025 | 4 | `reports/backtest_summary.json#overall.1.amber` | `make eval` |
| Red bands, fiscal 2025 | 24 | `reports/backtest_summary.json#overall.1.red` | `make eval` |
| Amber or red bands expected by chance if every PD were right, fiscal 2025 | 7.3 | `reports/backtest_summary.json#overall.1.expected_amber_or_red_if_pd_right` | `make eval` |
| Retail portfolios with at least one tested band, fiscal 2025 | 23 | `reports/backtest_summary.json#overall.1.portfolios` | `make eval` |
| Portfolios with fewer defaults than the PDs predicted, fiscal 2025 | 20 | `reports/backtest_summary.json#overall.1.portfolios_fewer_defaults_than_pd` | `make eval` |
| Red bands in the first run, before the 0.00% PD rule | 27 | `reports/first_run_2025.json#red` | `make eval` |
| Bands with PD printed as 0.00% (left untested) | 3 | `reports/backtest_summary.json#overall.1.bands_pd_printed_as_zero` | `make eval` |
| TD credit card bands that are red | 6 | `reports/backtest_summary.json#by_portfolio.9.red` | `make eval` |
| Amber or red bands with new defaults kept in, fiscal 2025 | 34 | `reports/backtest_summary.json#overall.1.sensitivity_amber_or_red` | `make eval` |
| Amber plus red bands, fiscal 2025 | 28 | `reports/backtest_summary.json#overall.1.amber_or_red` | `make eval` |
| TD credit card bands | 7 | `reports/backtest_summary.json#by_portfolio.9.bands` | `make eval` |
| Amber or red bands expected by chance if defaults share one shock of Basel's retail size, fiscal 2025 | 46.3 | `reports/backtest_summary.json#overall.1.expected_amber_or_red_basel_rho` | `make eval` |
| Flat [asset correlation](docs/glossary.md#asset-correlation) at which the chance count of amber or red bands equals the 28 seen, fiscal 2025 | 0.0004 | `reports/backtest_summary.json#overall.1.flat_rho_matching_observed_amber_or_red` | `make eval` |
| Bands whose colour changes under the exact binomial test, fiscal 2025 | 0 | `reports/backtest_summary.json#overall.1.colour_differs_under_exact_binomial` | `make eval` |
| Amber or red bands under the exact binomial test, fiscal 2025 | 28 | `reports/backtest_summary.json#overall.1.amber_or_red_exact_binomial` | `make eval` |
