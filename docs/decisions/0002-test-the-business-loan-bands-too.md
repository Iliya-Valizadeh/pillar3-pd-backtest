# 0002: Test the business loan bands too

Date: 2026-12-22. Status: accepted.

## Context

The plan tests retail bands only. Table CR9 also prints wholesale bands: companies, banks
and governments. They were parsed and saved in `reports/bands.csv` from the start but never
tested. Many wholesale groups have few defaults or none, and that needs its own reading.

This page was committed before the test was run on any wholesale band. The default counts in
the parsed table had been seen, so this is a dated addition to the plan and not a blind one.

## Decision

- Same test, same cuts and same default count as the retail bands. Nothing is tuned.
- Fiscal 2025 for all five banks. National Bank's 2024 rows are kept as a second result.
- Three groups, from the portfolio names the banks print: companies, banks (which includes
  financial institutions) and governments.
- The chance count is given twice, as for retail. One treats defaults as independent. The
  other shares one shock, with the Basel [asset correlation](../glossary.md#asset-correlation)
  for wholesale loans: 0.12 to 0.24, lower as the default rate rises. The cut for small <!-- not-a-claim -->
  companies is left out, because the table does not show company size.
- For a group with no defaults a colour says little. So each group also reports the highest
  default rate that its count cannot rule out at 95% (exact binomial), next to the average <!-- not-a-claim -->
  predicted rate.

## Consequences

Results go to `reports/wholesale_summary.json` and `reports/wholesale_bands.csv` whichever
way they come out. The retail result and its files do not change. As before, the page does
not rank the banks.
