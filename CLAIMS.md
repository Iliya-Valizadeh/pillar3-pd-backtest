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
| Business PD bands tested, fiscal 2025 | 125 | `reports/wholesale_summary.json#2025.all.bands_tested` | `make wholesale` |
| Green business bands, fiscal 2025 | 124 | `reports/wholesale_summary.json#2025.all.green` | `make wholesale` |
| Amber business bands, fiscal 2025 | 0 | `reports/wholesale_summary.json#2025.all.amber` | `make wholesale` |
| Red business bands, fiscal 2025 | 1 | `reports/wholesale_summary.json#2025.all.red` | `make wholesale` |
| Amber or red business bands expected by chance, fiscal 2025 | 7.0 | `reports/wholesale_summary.json#2025.all.expected_amber_or_red_if_pd_right` | `make wholesale` |
| Amber or red business bands expected with one shared shock of Basel's wholesale size, fiscal 2025 | 16.5 | `reports/wholesale_summary.json#2025.all.expected_amber_or_red_basel_rho` | `make wholesale` |
| Business defaults that happened, fiscal 2025 | 1,685 | `reports/wholesale_summary.json#2025.all.defaults` | `make wholesale` |
| Business defaults the PDs predicted, fiscal 2025 | 4,838 | `reports/wholesale_summary.json#2025.all.expected_defaults` | `make wholesale` |
| Business defaults over predicted, fiscal 2025 | 0.35 | `reports/wholesale_summary.json#2025.robustness.defaults_over_predicted` | `make wholesale` |
| Business defaults over predicted, new defaults kept in | 0.42 | `reports/wholesale_summary.json#2025.robustness.defaults_over_predicted_with_new_defaults` | `make wholesale` |
| Business defaults over predicted, lowest with a bank left out | 0.23 | `reports/wholesale_summary.json#2025.robustness.lowest_with_a_bank_left_out` | `make wholesale` |
| Business defaults over predicted, highest with a bank left out | 0.51 | `reports/wholesale_summary.json#2025.robustness.highest_with_a_bank_left_out` | `make wholesale` |
| Business portfolios with a PD, fiscal 2025 | 19 | `reports/wholesale_summary.json#2025.portfolios` | `make wholesale` |
| Business portfolios with fewer defaults than predicted, fiscal 2025 | 19 | `reports/wholesale_summary.json#2025.portfolios_fewer_defaults_than_pd` | `make wholesale` |
| Business bands with no default, fiscal 2025 | 82 | `reports/wholesale_summary.json#2025.all.bands_with_no_default` | `make wholesale` |
| Obligors in loans to banks, fiscal 2025 | 2,616 | `reports/wholesale_summary.json#2025.banks.borrowers` | `make wholesale` |
| Average PD of loans to banks, fiscal 2025 | 0.35% | `reports/wholesale_summary.json#2025.banks.mean_pd` | `make wholesale` |
| Highest default rate not ruled out for loans to banks, fiscal 2025 | 0.11% | `reports/wholesale_summary.json#2025.banks.highest_rate_not_ruled_out` | `make wholesale` |
