# 0004: Add BMO as its own test

Date: 2026-12-23. Status: accepted.

## Context

The plan covers BMO, but its site does not let a script save the files. The five reports for
fiscal 2021 to 2025 have now been saved by hand in a browser. So BMO can go through the test.

This page was committed before any BMO row for 2021 to 2024 was read. I had seen:

- the rows of the fiscal 2025 report, as printed. No default rate was worked out from them,
- the older pages with every digit hidden, to learn the layout,
- all results for the other five banks.

## Decision

### Which rows

- Fiscal 2021 to 2025, each from that year's own report.
- The reports for 2021, 2022 and 2023 print the year before as well. Those copies are compared
  with the first printing, and the rows that differ are counted. They are not tested.
- All rules of [decision 0003](0003-use-five-years-of-tables.md) stay. Total rows are left out.
  A band with no obligors at the start, or with a PD printed as 0.00%, is not tested. <!-- not-a-claim -->
- BMO prints a sub-total under each portfolio. The bands are added and compared with it. A
  portfolio that does not add up is listed by name.

### Portfolios

BMO prints the same names in all five years, so no rows are joined:

- Retail: mortgages with HELOCs, other retail, qualifying revolving, small business.
- Business: corporate, sovereign, bank.
- Purchased receivables appear in 2024 and 2025 only. They are in the yearly test. They have
  too few years for the pooled test. They count as companies.

### The tests

Tests 1 to 4 of decision 0003 run with the same cuts. The shared shock is not estimated from
BMO. The chance counts use the values found from the other five banks, so BMO is a fresh check
on them.

### Where the result goes

BMO gets files of its own. The published results for five banks are not run again, and they
keep saying "five banks". Counts of portfolios may be added over the six banks.

The wording rules stay. BMO is not compared with any other bank.
