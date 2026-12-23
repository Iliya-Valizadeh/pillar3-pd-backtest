# Datasheet: pillar3-pd-backtest

Short form of the datasheet from Gebru et al., "Datasheets for Datasets"
(https://arxiv.org/abs/1803.09010). Every number here needs a row in
[CLAIMS.md](CLAIMS.md).

## Motivation

The table is the input for a backtest of bank PD estimates. It was made by Iliya
Valizadeh to put each bank's predicted PD next to the defaults the same bank reports,
using only public files. The question and the test are fixed in
[docs/eval_plan.md](docs/eval_plan.md). This step only reads the tables.

## Composition

One row is one PD band of one portfolio of one bank in one fiscal year. The columns
follow the CR9 template letters:

- Labels: bank, source file, PDF page, table title, year, portfolio as printed,
  segment (retail or wholesale), PD range as printed, and the range as two fractions.
- c: PD weighted by exposure. d: PD averaged by obligor. Both are fractions.
- e: obligors at the start of the year. f: obligors at the end.
- g: defaulted obligors in the year. h: of those, new obligors.
- i: the bank's long-run average default rate, as a fraction. It is empty when the
  bank prints a dash.
- `is_aggregate`: true for RBC's "Retail residential mortgages", which is the sum of
  three portfolios printed below it. Do not add it to them.
- `note`: filled when a printed row breaks a check (see "Preprocessing").
- `obligor_unit` and `pd_band_scheme`: what the bank counts and which PD bands it uses.

Five banks are covered: RBC, TD, Scotiabank, CIBC and National Bank. BMO has a
file of its own, `reports/bmo_bands.csv`, with fiscal 2021 to 2025. National Bank prints two years in one file,
so its rows carry year 2025 or year 2024. Every other bank has year 2025 only. The
default band (PD of 100%) is left out. <!-- not-a-claim -->

The unit of an obligor is not the same everywhere. Scotiabank, CIBC and National Bank
state accounts for retail. RBC counts borrowers per band, and a borrower can sit in
several bands. TD does not say for retail. See `reports/sources.json` for the words.

## Collection

The source is each bank's fiscal Q4 2025 regulatory disclosure, a public document the
bank must publish under the Basel Pillar 3 rules. The URL of each file is in
`reports/sources.json` and in [FEASIBILITY.md](FEASIBILITY.md).

No licence file comes with these PDFs, and the banks' site terms apply to them. The
PDFs are not stored in git (`data/raw/` is ignored). The repo keeps the URL, the PDF
pages used and the SHA-256 hash of each file, so anyone can download the same file and
check it is the same. The band table holds numbers read from those pages, with the
page of each row.

## Preprocessing

`python -m pillar3_pd_backtest.build` does these steps:

1. Extract the text of the CR9 pages with pdfplumber, one page at a time. TD prints
   every character twice, so a line is halved only when every word in it is doubled.
2. Parse each bank's text with its own parser, drop the default band, read a lone dash
   as zero for counts, and read column i as empty when it is a dash.
3. Check every row: `0 <= h <= g`, `g - h <= e`, c and d between 0 and 1, and bands in
   increasing order without overlap in each portfolio. The run stops on a break.
4. Compare the number of retail bands with a count made by hand and written next to
   each parser.

One printed row fails the check on `g - h <= e`: CIBC's SME retail band 0.14 to <0.35. <!-- not-a-claim -->
It shows a dash for the start count but two defaults and one new default. It is kept,
and its `note` column says why. The parser lists it by name, so no other row can pass
this way.

### Fiscal 2021 to 2024

`reports/history_bands.csv` has the same columns for 20 older reports, without the last two.
Each year comes from that year's own report, and `make history` builds it. It holds 1,141
rows: seven per portfolio, checked against a hand count for each report. Four more rows fail
the check on `g - h <= e` and are kept with a note. The file addresses and hashes are in
`reports/history_sources.json`.

## Uses

Fits: the backtest in the evaluation plan, and reading one bank's published CR9 rows
as numbers. Does not fit: ranking banks, or treating account counts as people. The
banks count obligors and draw their bands in different ways, and CIBC uses its own PD
bands. The rows are as printed, so a bank's restated or corrected number would not be
in here.

## Distribution and maintenance

`reports/bands.csv` and `reports/sources.json` are written by the build and committed
with the repo. Iliya Valizadeh keeps them up to date. A new fiscal year means a new
file per bank, a new entry in `sources.py`, and a new hand count in each parser.
