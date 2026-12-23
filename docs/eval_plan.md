# Evaluation plan

This plan was written and committed before any default rate was computed or compared
with any PD. The commit that adds this file is the proof. After results exist, this
file is not edited. A change goes under "Changes to this plan" with a date and a
reason.

One thing was seen before this plan: the feasibility check in `FEASIBILITY.md` copied
the text of the CR9 pages, and while writing this plan I read National Bank's retail
rows as printed. No rate was computed, no band was compared with its PD, and no other
bank's rows were read for this plan.

## In plain words

Each big Canadian bank gives every borrower a PD: its own guess of the chance that the
borrower defaults within a year. Once a year the bank must also publish how many
borrowers in each PD group actually defaulted. This project puts the two side by side.
For each group it asks whether the defaults are in line with the guess, given that a
small count can move by chance. It uses only what the banks publish. It does not rank
the banks, because they count borrowers and draw their groups in different ways.

## Question

For the retail portfolios that five big Canadian banks report in Pillar 3 table CR9,
how does each band's one-year observed default rate compare with the PD the bank
assigned to that band?

## Data

- Source: each bank's fiscal Q4 2025 Pillar 3 or Supplementary Regulatory Capital
  Disclosure (year ended October 31, 2025), table CR9, "IRB: Backtesting of <!-- not-a-claim -->
  probability of default (PD) per portfolio". File names, URLs and pages are in
  `FEASIBILITY.md`. The pipeline records each file's SHA-256 hash.
- Banks: RBC, TD, Scotiabank, CIBC and National Bank. BMO is in scope but its file
  could not be downloaded. If the file is added later, BMO goes through the same
  parser rules and the same tests. Until then, every result says "five banks".
- Portfolios: retail only. Each bank's retail rows are used as printed (residential
  mortgages insured and uninsured, HELOCs, qualifying revolving retail, retail SME,
  other retail, as each bank splits them). Wholesale rows are parsed but not analysed.
- The default band (PD of 100%) is left out. It has no default rate to test. <!-- not-a-claim -->
- National Bank prints Q4 2024 next to Q4 2025. The Q4 2024 rows are parsed and kept
  as a secondary result. The primary result uses Q4 2025 for every bank.
- Earlier years from older reports are out of scope for this plan. Adding them is a
  dated change.

## Measures for each band

The CR9 columns are named by letter as the template prints them.

- Obligors at the start, `n`: column e, the number of obligors at the end of the
  previous year.
- Defaults among them, `k`: column g minus column h. Column g is all obligors that
  defaulted in the year. Column h is the new obligors among them, who were not in the
  portfolio at the start. They are taken out because they are not in `n`.
- Observed default rate: `k / n`.
- Predicted rate: column d, the arithmetic average PD by obligors. It counts each
  obligor once, which matches a count of obligors. Column c, the exposure-weighted
  PD, is reported next to it but is not tested.
- Long-run rate: column i, the bank's average historical annual default rate. It is
  shown as printed. It has no count behind it, so it gets no interval.
- Sensitivity: the same test with `k` equal to column g alone (new defaults kept in).
  It is reported for every band. It never replaces the main result.

## The test

For each band, the [Jeffreys interval](glossary.md#jeffreys-interval) for the default
rate, and the one-sided Jeffreys test that European supervisors use to check a PD.

- Posterior: `Beta(k + 0.5, n - k + 0.5)`.
- Interval: its 2.5% and 97.5% quantiles, a 95% interval for the default rate. <!-- not-a-claim -->
- Test for a PD that is too low: `p_low = Beta.cdf(PD)`, the chance under that
  posterior that the true default rate is at or below the PD. A small `p_low` means
  more defaults than the PD allows for.
- Test for a PD that is too high: `p_high = 1 - Beta.cdf(PD)`. It is reported. It does
  not set the colour, because a PD that is too high is conservative, not a capital
  shortfall.

### Traffic lights

Fixed now, for the test for a PD that is too low:

| Colour | Rule | What it says |
|---|---|---|
| Green | `p_low >= 0.05` | The defaults are within what chance allows for at this PD |
| Amber | `0.01 <= p_low < 0.05` | More defaults than the PD allows for, at the 5% level | <!-- not-a-claim -->
| Red | `p_low < 0.01` | More defaults than the PD allows for, at the 1% level | <!-- not-a-claim -->

A band with `n = 0` gets no colour and is listed as empty.

### Reading the colours

- The test treats defaults as independent. They are not: a downturn raises defaults
  in many accounts at once. So the intervals are too narrow, and amber and red come up
  more often than 5% and 1% in a bad year even when the PD is right. The memo says <!-- not-a-claim -->
  this next to every count of colours.
- Banks may set PDs to the long-run average over a cycle. One year can be above or
  below that average for reasons that are not a model error. Column i is shown next
  to each band for this reason.
- With about 140 retail bands, about 7 amber or red bands are expected by chance <!-- not-a-claim -->
  alone if every PD were right and defaults were independent. The summary gives this
  expected count next to the real count. No correction for many tests is applied,
  because no single band is reported as a finding.

## Portfolio summary

For each bank and portfolio: the count of green, amber and red bands, the sum of `k`,
and the expected defaults, the sum of `n x PD` over the bands. The ratio of the two is
reported as a description. It gets no test, for the reason under "Reading the
colours".

## What the write-up may say

- Neutral wording only. Allowed: "in this band, 1,234 defaults against about 1,000 <!-- not-a-claim -->
  expected at the published PD; the Jeffreys test gives p = 0.003 (red)". Not <!-- not-a-claim -->
  allowed: "Bank X's model is wrong", "Bank X is riskier", or any ordering of banks.
- No ranking or league table of banks, in words or in charts. Charts show one bank at
  a time, with the same axes for that bank's portfolios.
- Units differ: some banks count accounts, some count borrowers, and CIBC uses its own
  PD bands. Every chart and table names the unit the bank states.
- A red band is "more defaults than the published PD allows for in fiscal 2025", never
  "a failed model".

## Parsing rules

- One parser per bank, because each bank lays out the table in its own way. Each
  parser reads the text of the pages listed in `FEASIBILITY.md` from the PDF in
  `data/raw/` and returns one row per band with: bank, file, PDF page, table title,
  portfolio as printed, PD range as printed, columns c to i, and the year.
- Checks on every parsed row, and the run stops if one fails:
  - `0 <= h <= g`, and `g - h <= e`.
  - `0 <= d <= 1` and `0 <= c <= 1` once percent signs are removed.
  - The bands of each portfolio are in increasing PD order and do not overlap.
  - Each bank's parsed retail band count equals the count written into the parser's
    test by hand from the PDF.
- Each parser has a test on a short text sample copied from its PDF page, with the
  expected values typed by hand from the page.

## Traceability

Every number in the README and the docs traces to `CLAIMS.md`. Each CLAIMS row names
the report file in `reports/`, and each row of `reports/bands.csv` names the source
PDF, PDF page and table title it came from.

## Changes to this plan

2026-11-16, after parsing and before any default rate was computed. Three facts about
the printed tables needed a rule the plan did not have.

- RBC prints "Retail residential mortgages" as the sum of its insured, uninsured and
  HELOC rows. Rows marked as a sum of other rows are left out of the test and the
  summaries, so no default is counted twice.
- At CIBC, six retail bands print a dash for the start count, and some of them print
  no PD. They have no obligors at the start, so they get no colour, as the plan
  already says for `n = 0`. One of them, SME retail 0.14 to < 0.35, prints 2 defaults <!-- not-a-claim -->
  and 1 new default against that dash. That breaks the parsing check `g - h <= e`. The <!-- not-a-claim -->
  row is kept as printed with a note, and it is the only row allowed past that check.
  The run still stops for any other row that breaks it.
- National Bank's Q4 2024 footnote counts retail "individual borrowers", while its Q4
  2025 footnote counts "retail accounts". Each year keeps its own unit in the reports,
  and the two years are not added together.

2026-11-16, after the first full run. The first run coloured three bands red only <!-- not-a-claim -->
because their PD was printed as 0.00%: RBC qualifying revolving retail and RBC other <!-- not-a-claim -->
retail in the 0.50 to < 0.75 band, and Scotiabank insured residential in the 2.50 to <!-- not-a-claim -->
< 10.00 band. The PD columns describe the band at the end of the year. These bands had <!-- not-a-claim -->
obligors at the start but none at the end, so the bank printed a zero, not a forecast.
A PD printed as 0.00% is now read as "no PD given". Such a band gets no colour, and the <!-- not-a-claim -->
summary counts it on its own line. This rule was added after results were seen. It
changes only those three bands, and the first run's count is kept in the README next
to the new one.

2026-12-08, after the full run and the first reading of it. Two checks were added. The
test, the traffic lights and the counts above are unchanged.

- A shared-shock sensitivity. The README said the chance count of 7.3 was too low
  because defaults are not independent, without saying by how much. The summary now
  gives the expected count of amber or red bands under the one-factor model behind the
  Basel capital formula, with Basel's retail asset correlations and with a flat grid.
  These are set from the rules, not fitted, because CR9 has no data to fit them from.
- The exact binomial test beside the Jeffreys test, for every band. It sets no colour.
  It shows whether the choice of test changes any band.

Both were added after results were seen. Both are reported next to the main count and
never replace it.

2026-12-22. The company, bank and government bands are now tested too, with the same test
and the same cuts. The reasons and the plan are in
[decision 0002](decisions/0002-test-the-business-loan-bands-too.md), committed before the
test was run on them. The retail result does not change.

2026-12-22, second change that day. The test now also covers fiscal 2021 to 2024. How the years
are pooled and how the shared shock is estimated are fixed in
[decision 0003](decisions/0003-use-five-years-of-tables.md), committed before any row of those
years was read. The fiscal 2025 results do not change.

2026-12-22, after the rows of 2021 to 2024 were read and before any test was run on them. The
pages needed five more rules.

- Three RBC bands in 2021 print a dash for the PD. They had obligors at the start and none at
  the end, so they are read like a PD printed as 0.00% and are not tested. <!-- not-a-claim -->
- Four bands print defaults but no obligors at the start: two at RBC in 2023 and two at CIBC
  in 2024. They are kept with a note. They cannot be tested alone, but their defaults count
  in the yearly default rate of the series.
- Scotiabank's retail PDs turn out to be from the end of the year. In 2023 one card band had
  1,997,322 accounts at the start, none at the end and a PD of 0.00%. So the check on the <!-- not-a-claim -->
  date of the PD uses the report one year earlier for its retail bands too. Only its business
  table, which prints the date, keeps its own PD.
- When a bank updates its PD models, some reports count the year's defaults in the new bands
  and the opening obligors in the old ones. That can turn a band red or green for no real
  reason. So the pooled test is also run without the band and year pairs where the number of
  obligors more than doubled or more than halved. It is a check and replaces nothing.
- The yearly ratio in the third test is defaults over predicted defaults. A band without a PD
  predicts none, which counts against the banks.
- Only bands that can be tested on their own are joined and pooled. In the check on the date
  of the PD, a joined PD is averaged by the obligors at the end of the earlier year, and a
  band whose own PD is 0.00% can be tested, because the earlier report gives one. <!-- not-a-claim -->
- The t-test needs predicted defaults in at least three years.
- The check on the date of the PD has four years, so the main pooled test is also shown for the
  same four years with the printed PDs.

One old note was wrong. National Bank's footnote says "retail accounts" for the current year
and "individual borrowers" when the same year is printed again a year later, with the same
counts. So its unit did not change between 2024 and 2025. The footnote did.

2026-12-22, after the first five-year run. Four additions, none of which replaces a planned
result: defaults over predicted defaults for each year with all banks together, the same with
each bank left out in turn, the median of that ratio over the series, and a chart of the first.
The run also showed that National Bank's 2023 table lists no financial institutions at the
start of the year, so that series has no rate for that year.

2026-12-23. BMO's five reports were saved by hand, so BMO goes through the five-year test on
its own. [Decision 0004](decisions/0004-add-bmo-as-its-own-test.md) has the rules. It was
committed before BMO's 2021 to 2024 rows were read. The five-bank results stay as they are.
