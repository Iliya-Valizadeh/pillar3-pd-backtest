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
| PD bands read from the 2021 to 2024 reports | 1,141 | `reports/history_sources.json#bands` | `make history` |
| National Bank rows printed in two reports | 154 | `reports/history_sources.json#national_bank_repeats.rows_printed_twice` | `make history` |
| National Bank rows that differ between the two reports | 0 | `reports/history_sources.json#national_bank_repeats.rows_that_differ` | `make history` |
| Retail portfolios followed, 2021 to 2025 | 20 | `reports/multiyear_summary.json#retail.series.series` | `make multiyear` |
| Retail portfolios with fewer defaults than predicted, 2021 to 2025 | 20 | `reports/multiyear_summary.json#retail.series.fewer_defaults_than_pd` | `make multiyear` |
| Business portfolios followed, 2021 to 2025 | 17 | `reports/multiyear_summary.json#business.series.series` | `make multiyear` |
| Business portfolios with fewer defaults than predicted, 2021 to 2025 | 17 | `reports/multiyear_summary.json#business.series.fewer_defaults_than_pd` | `make multiyear` |
| Single years of a retail portfolio | 100 | `reports/multiyear_summary.json#retail.series.single_years` | `make multiyear` |
| Single retail years with more defaults than predicted | 11 | `reports/multiyear_summary.json#retail.series.single_years_above_pd` | `make multiyear` |
| Single years of a business portfolio | 84 | `reports/multiyear_summary.json#business.series.single_years` | `make multiyear` |
| Single business years with more defaults than predicted | 1 | `reports/multiyear_summary.json#business.series.single_years_above_pd` | `make multiyear` |
| Retail portfolios flagged by the yearly ratio test (amber, then red) | 0 | `reports/multiyear_summary.json#retail.series.mean_ratio_amber` | `make multiyear` |
| Retail bands in the [pooled test](docs/glossary.md#pooling-years) | 131 | `reports/multiyear_summary.json#retail.pooled.bands_tested` | `make multiyear` |
| Green retail bands, pooled | 119 | `reports/multiyear_summary.json#retail.pooled.green` | `make multiyear` |
| Amber retail bands, pooled | 1 | `reports/multiyear_summary.json#retail.pooled.amber` | `make multiyear` |
| Red retail bands, pooled | 11 | `reports/multiyear_summary.json#retail.pooled.red` | `make multiyear` |
| Amber plus red retail bands, pooled | 12 | `reports/multiyear_summary.json#retail.pooled.amber_or_red` | `make multiyear` |
| Amber or red retail bands expected by chance, pooled | 6.6 | `reports/multiyear_summary.json#retail.pooled.expected_amber_or_red_if_pd_right` | `make multiyear` |
| Business bands in the pooled test | 102 | `reports/multiyear_summary.json#business.pooled.bands_tested` | `make multiyear` |
| Green business bands, pooled | 102 | `reports/multiyear_summary.json#business.pooled.green` | `make multiyear` |
| Amber plus red business bands, pooled | 0 | `reports/multiyear_summary.json#business.pooled.amber_or_red` | `make multiyear` |
| Amber or red business bands expected by chance, pooled | 5.8 | `reports/multiyear_summary.json#business.pooled.expected_amber_or_red_if_pd_right` | `make multiyear` |
| Amber plus red retail bands, fiscal 2021 | 2 | `reports/multiyear_summary.json#retail.by_year.2021.amber_or_red` | `make multiyear` |
| Amber plus red retail bands, fiscal 2022 | 11 | `reports/multiyear_summary.json#retail.by_year.2022.amber_or_red` | `make multiyear` |
| Amber plus red retail bands, fiscal 2023 | 14 | `reports/multiyear_summary.json#retail.by_year.2023.amber_or_red` | `make multiyear` |
| Amber plus red retail bands, fiscal 2024 | 27 | `reports/multiyear_summary.json#retail.by_year.2024.amber_or_red` | `make multiyear` |
| Retail defaults over predicted, all five banks, fiscal 2021 | 41% | `reports/multiyear_summary.json#retail.by_year.2021.robustness.defaults_over_predicted` | `make multiyear` |
| Retail defaults over predicted, all five banks, fiscal 2025 | 86% | `reports/multiyear_summary.json#retail.by_year.2025.robustness.defaults_over_predicted` | `make multiyear` |
| Business defaults over predicted, all five banks, fiscal 2021 | 15% | `reports/multiyear_summary.json#business.by_year.2021.robustness.defaults_over_predicted` | `make multiyear` |
| Business defaults over predicted, all five banks, fiscal 2025 | 35% | `reports/multiyear_summary.json#business.by_year.2025.robustness.defaults_over_predicted` | `make multiyear` |
| Retail defaults over predicted, fiscal 2021, lowest with a bank left out | 31% | `reports/multiyear_summary.json#retail.by_year.2021.robustness.lowest_with_a_bank_left_out` | `make multiyear` |
| Retail defaults over predicted, fiscal 2021, highest with a bank left out | 45% | `reports/multiyear_summary.json#retail.by_year.2021.robustness.highest_with_a_bank_left_out` | `make multiyear` |
| Retail defaults over predicted, fiscal 2025, lowest with a bank left out | 80% | `reports/multiyear_summary.json#retail.by_year.2025.robustness.lowest_with_a_bank_left_out` | `make multiyear` |
| Retail defaults over predicted, fiscal 2025, highest with a bank left out | 94% | `reports/multiyear_summary.json#retail.by_year.2025.robustness.highest_with_a_bank_left_out` | `make multiyear` |
| Middle retail portfolio, defaults over predicted, fiscal 2021 | 44% | `reports/multiyear_summary.json#retail.by_year.2021.median_series_ratio` | `make multiyear` |
| Middle retail portfolio, defaults over predicted, fiscal 2025 | 83% | `reports/multiyear_summary.json#retail.by_year.2025.median_series_ratio` | `make multiyear` |
| Retail bands with last year's PD, 2022 to 2025 | 130 | `reports/multiyear_summary.json#retail.pooled_with_last_years_pd.bands_tested` | `make multiyear` |
| Amber plus red retail bands with last year's PD | 13 | `reports/multiyear_summary.json#retail.pooled_with_last_years_pd.amber_or_red` | `make multiyear` |
| Amber plus red retail bands with the printed PD, 2022 to 2025 | 16 | `reports/multiyear_summary.json#retail.pooled_2022_to_2025.amber_or_red` | `make multiyear` |
| Retail bands without re-graded years | 128 | `reports/multiyear_summary.json#retail.pooled_without_regraded_years.bands_tested` | `make multiyear` |
| Amber plus red retail bands without re-graded years | 10 | `reports/multiyear_summary.json#retail.pooled_without_regraded_years.amber_or_red` | `make multiyear` |
| Retail band years left out as re-graded | 35 | `reports/multiyear_summary.json#retail.pooled_without_regraded_years.band_years_left_out` | `make multiyear` |
| Retail band years in the pooled test | 666 | `reports/multiyear_summary.json#retail.pooled_without_regraded_years.band_years` | `make multiyear` |
| Estimated asset correlation, mortgages and home equity lines | 0.013 | `reports/multiyear_summary.json#shared_shock.mortgages.rho` | `make multiyear` |
| Lower end of its 95% range, mortgages and home equity lines | 0.005 | `reports/multiyear_summary.json#shared_shock.mortgages.rho_low` | `make multiyear` |
| Upper end of its 95% range, mortgages and home equity lines | 0.096 | `reports/multiyear_summary.json#shared_shock.mortgages.rho_high` | `make multiyear` |
| Basel's correlation for the same loans, mortgages and home equity lines | 0.15 | `reports/multiyear_summary.json#shared_shock.mortgages.basel_rho_at_average_pd` | `make multiyear` |
| Estimated asset correlation, credit cards and lines | 0.025 | `reports/multiyear_summary.json#shared_shock.cards_and_lines.rho` | `make multiyear` |
| Lower end of its 95% range, credit cards and lines | 0.009 | `reports/multiyear_summary.json#shared_shock.cards_and_lines.rho_low` | `make multiyear` |
| Upper end of its 95% range, credit cards and lines | 0.172 | `reports/multiyear_summary.json#shared_shock.cards_and_lines.rho_high` | `make multiyear` |
| Basel's correlation for the same loans, credit cards and lines | 0.04 | `reports/multiyear_summary.json#shared_shock.cards_and_lines.basel_rho_at_average_pd` | `make multiyear` |
| Estimated asset correlation, other retail | 0.049 | `reports/multiyear_summary.json#shared_shock.other_retail.rho` | `make multiyear` |
| Lower end of its 95% range, other retail | 0.018 | `reports/multiyear_summary.json#shared_shock.other_retail.rho_low` | `make multiyear` |
| Upper end of its 95% range, other retail | 0.299 | `reports/multiyear_summary.json#shared_shock.other_retail.rho_high` | `make multiyear` |
| Basel's correlation for the same loans, other retail | 0.09 | `reports/multiyear_summary.json#shared_shock.other_retail.basel_rho_at_average_pd` | `make multiyear` |
| Estimated asset correlation, companies | 0.028 | `reports/multiyear_summary.json#shared_shock.companies.rho` | `make multiyear` |
| Lower end of its 95% range, companies | 0.010 | `reports/multiyear_summary.json#shared_shock.companies.rho_low` | `make multiyear` |
| Upper end of its 95% range, companies | 0.194 | `reports/multiyear_summary.json#shared_shock.companies.rho_high` | `make multiyear` |
| Basel's correlation for the same loans, companies | 0.17 | `reports/multiyear_summary.json#shared_shock.companies.basel_rho_at_average_pd` | `make multiyear` |
| Amber or red pooled retail bands by chance with the estimated shared shock, average | 49 | `reports/multiyear_summary.json#retail.pooled.chance_with_shared_shock.estimated.mean` | `make multiyear` |
| The same, low end of the 5% to 95% range | 0 | `reports/multiyear_summary.json#retail.pooled.chance_with_shared_shock.estimated.low` | `make multiyear` |
| The same, high end of the 5% to 95% range | 128 | `reports/multiyear_summary.json#retail.pooled.chance_with_shared_shock.estimated.high` | `make multiyear` |
| Average retail PD, fiscal 2021 | 1.78% | `reports/multiyear_summary.json#retail.by_year.2021.mean_pd` | `make multiyear` |
| Average retail PD, fiscal 2025 | 1.91% | `reports/multiyear_summary.json#retail.by_year.2025.mean_pd` | `make multiyear` |
| Retail default rate, fiscal 2021 | 0.74% | `reports/multiyear_summary.json#retail.by_year.2021.default_rate` | `make multiyear` |
| Retail default rate, fiscal 2025 | 1.64% | `reports/multiyear_summary.json#retail.by_year.2025.default_rate` | `make multiyear` |
| Estimated asset correlation net of changes in the PD, mortgages and home equity lines | 0.012 | `reports/multiyear_summary.json#shared_shock.mortgages.rho_net_of_pd` | `make multiyear` |
| Estimated asset correlation net of changes in the PD, credit cards and lines | 0.021 | `reports/multiyear_summary.json#shared_shock.cards_and_lines.rho_net_of_pd` | `make multiyear` |
| Estimated asset correlation net of changes in the PD, other retail | 0.042 | `reports/multiyear_summary.json#shared_shock.other_retail.rho_net_of_pd` | `make multiyear` |
| Estimated asset correlation net of changes in the PD, companies | 0.029 | `reports/multiyear_summary.json#shared_shock.companies.rho_net_of_pd` | `make multiyear` |
| Amber or red business bands with the printed PD, 2022 to 2025 (the most in any check) | 2 | `reports/multiyear_summary.json#business.pooled_2022_to_2025.amber_or_red` | `make multiyear` |
| BMO, companies, 2021 to 2025: defaults predicted, defaults that happened, years above the PD | 2,595; 1,277; 0 | `reports/bmo_summary.json#business.by_series.1` | `make bmo` |
| BMO, mortgages and home equity lines, 2021 to 2025: defaults predicted, defaults that happened, years above the PD | 22,869; 13,052; 0 | `reports/bmo_summary.json#retail.by_series.2` | `make bmo` |
| BMO, small business, 2021 to 2025: defaults predicted, defaults that happened, years above the PD | 22,344; 19,732; 3 | `reports/bmo_summary.json#retail.by_series.3` | `make bmo` |
| BMO, other retail, 2021 to 2025: defaults predicted, defaults that happened, years above the PD | 482,578; 453,065; 1 | `reports/bmo_summary.json#retail.by_series.0` | `make bmo` |
| BMO, credit cards and lines, 2021 to 2025: defaults predicted, defaults that happened, years above the PD | 333,977; 379,665; 5 | `reports/bmo_summary.json#retail.by_series.1` | `make bmo` |
| BMO business bands tested over five years, and green | 36; 36 | `reports/bmo_summary.json#business.pooled` | `make bmo` |
| BMO retail bands tested over five years, and red | 20; 6 | `reports/bmo_summary.json#retail.pooled` | `make bmo` |
| Totals printed by BMO that were checked | 74 | `reports/bmo_summary.json#sources.printed_totals` | `make bmo` |
| Retail portfolios of six banks, and those with fewer defaults than predicted | 24; 23 | `reports/bmo_summary.json#six_banks.retail` | `make bmo` |
| Business portfolios of six banks, and those with fewer defaults than predicted | 20; 20 | `reports/bmo_summary.json#six_banks.business` | `make bmo` |
