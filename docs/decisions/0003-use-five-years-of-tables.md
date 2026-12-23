# 0003: Use five years of tables

Date: 2026-12-22. Status: accepted.

## Context

The backtest covers fiscal 2025 only, apart from National Bank. Banks set many PDs to a
long-run average, and one year cannot test an average. Each of the five banks printed table
CR9 in every fourth quarter report from 2021 to 2025, so the test can use five years.

| Bank | Fiscal years with CR9 found on the bank's own site |
|---|---|
| RBC, TD, Scotiabank, CIBC | 2021, 2022, 2023, 2024, 2025 |
| National Bank | the same, and each report repeats the year before it |
| BMO | the same, seen in a browser, but its site does not let a script save the files |

This page was committed before any row of the 2021 to 2024 tables was read. I had seen:

- all results for fiscal 2025, and National Bank's rows for 2024,
- the layout of the older pages with every digit in the band rows masked,
- three RBC total rows that the mask missed: banks and the whole table in 2021, and
  specialised lending in 2023.

BMO's tables were seen as page thumbnails too small to read. BMO follows the same rules if its
files are added later. Fiscal 2026 reports are already
out for some banks. They stay unopened, so they can test this work later.

## Decision

### Which rows

- Fiscal 2021 to 2025 for all five banks. National Bank's 2020 table is left out, so every
  bank has the same years.
- Each year comes from that year's own report. Where National Bank prints a year twice, the
  two copies are compared and the differences are counted.
- The old rules stay: total rows are left out, and a band with no obligors at the start, or
  with a PD printed as 0.00%, is not tested. <!-- not-a-claim -->
- The parsing checks stay. A row that breaks one is listed by name before any test is run.

### Matching portfolios over time

A series is one portfolio of one bank, followed over the five years. When a bank split a
portfolio during the period, the series uses the wider one:

- RBC mortgages without HELOCs (2021 and 2022) join insured plus uninsured mortgages (from
  2023). RBC and CIBC other retail includes the small business rows that appear later.
- Corporate includes specialised lending at RBC and CIBC, and both the advanced and the
  foundation approach at RBC and National Bank. Scotiabank and TD print the same corporate
  split in all years, so theirs stays.

When rows are joined, counts are added and PDs are averaged by obligors at the start.
Bands are joined only if the printed PD range is the same.

### The tests

1. Each year on its own: the same one-sided Jeffreys test on the same printed rows, with the
   same cuts. Green, amber and red are counted for each year next to the chance count.
2. Pooled: for each band of a series, defaults and obligors are added over its tested years,
   and the PD is the average weighted by obligors. The same Jeffreys test and cuts apply. A
   band needs at least three tested years. This is the main multi-year result.
3. The year as the unit: for each series, the ratio of the default rate to the average PD in
   each year. If the PDs are right, the ratio averages one. A one-sided t-test on the five
   ratios uses the same cuts. It needs no assumption about defaults inside a year.
4. The number of series with fewer pooled defaults than predicted, and the number of single
   years above the PD.

### The shared shock

The one-factor model is the one already used here, from Vasicek. In a large portfolio, the
yearly default rate on the normal scale has variance `rho / (1 - rho)`. So for each series:

- `x = Phi^-1((k + 0.5) / (n + 1))` for each year, with all bands added together.
- `V` is the sample variance of the five values (divided by four), minus the average part
  that counting noise explains, `p (1 - p) / (n phi(x)^2)`.
- `rho = V / (1 + V)`, and zero if `V` is negative.

Only series with at least 10 defaults in every year are used. Results are given for four
groups: mortgages, credit cards and lines, other retail, and companies. A group's `V` is the
plain average of its series. Its 95% range uses the chi-square distribution with four <!-- not-a-claim -->
degrees of freedom, as if all series in a group shared each year's shock.

One check is fixed now: the same estimate on `x - Phi^-1(PD)`, which takes out changes in the
mix of borrowers that the PDs already show.

The estimate then replaces Basel's value in the chance count, for each year and for the
pooled test. The pooled count is simulated: 20,000 histories, seed 20261222, with one shock <!-- not-a-claim -->
per year shared by all bands. The mean and the 5% to 95% range are given for the estimated <!-- not-a-claim -->
values, for the top of their ranges and for Basel's values. Loans to banks and governments
have too few defaults, so they use the value for companies.

### The date of the PD

RBC says its PDs are from the end of the year, after the defaults happened. Scotiabank dates
its PD estimates to the start. The others do not say. So the pooled test is run a second time
for 2022 to 2025, with the PD taken from the report one year earlier. Scotiabank keeps its
own printed PD. This is a check next to the main result and does not replace it.

## Consequences

Results go to new files, and the fiscal 2025 files and claims stay as they are. All results
are reported whichever way they come out. Any rule added after the numbers are seen gets a
date and a reason. The banks are not ranked.

Five years is still a short time. It starts with pandemic support and ends after a sharp rise
in interest rates, so the years are not independent draws and the ranges are too narrow.
