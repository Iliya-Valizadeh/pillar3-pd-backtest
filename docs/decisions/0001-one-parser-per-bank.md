# 0001: One parser per bank

Date: 2026-11-16. Status: accepted.

## Context

The evaluation plan needs one row per PD band from five CR9 tables. The banks print
the same template in different layouts. The text of each page is already extractable
(see [FEASIBILITY.md](../../FEASIBILITY.md)), but it comes out as lines, not as a
table. A wrong number here would flow into every later result, so the parsing has to
be easy to check by eye against the page.

## Options

- A generic table extractor that finds the columns itself. One code path, but it needs
  a table structure, and the text has none. Its mistakes would be hard to see.
- One parser per bank, reading lines with patterns written for that bank's layout.
  More code, but each parser is short and each can be tested on a page sample.

Not tried in this step: pdfplumber's `extract_tables`, Camelot and tabula. The
feasibility check left `extract_tables` untested, and this step did not test it. The
line-based reading was enough for all five banks, so no other tool was needed.

## Decision

One parser per bank, with a shared `base.py` for the row type, number reading and the
checks. Banks that share a layout share a row reader: RBC, Scotiabank and National
Bank print a percent sign on both PD columns, so they use `read_pct_row`. TD and CIBC
have their own rules. The plan's checks run on every row, and each parser has a
hand-counted band total that a test compares with the output.

## Quirks per bank

- RBC: the column headers are garbled, so rows are read by structure. A stray dash is
  glued to some start counts ("763-"). A row of three dashes stands for four zero <!-- not-a-claim -->
  counts. Portfolio headings are matched against a fixed list, because a total row and
  its label can be split over lines. "Retail residential mortgages" is the sum of three
  portfolios below it, so rows carry `is_aggregate`.
- TD: every character is printed twice in the PDF, so a line is halved only when every
  word in it is doubled. The gaps between words are not doubled. Rows start with a line number. The label is on the first
  row of a block and has a footnote digit glued to it. Percent signs are on some
  numbers only. In the non-retail table, the top band is split over two lines. The
  retail page has no "U.S. Insured" block.
- Scotiabank: portfolio names run over two or three lines, and the last part can sit on
  a row line ("Lending 0.15 to <0.25 ..."). The names are built from the lines between <!-- not-a-claim -->
  rows and the text before each PD range. The year line is missing on the second retail
  page, so the year carries over from the first.
- CIBC: its own PD bands, ending in "Over 11%". Total rows have no label. Some totals <!-- not-a-claim -->
  print split numbers such as "7 .73". A dash in column c, d or i means not given. One
  SME band shows a dash for the start count next to two defaults, so it fails
  `g - h <= e` and is listed as a known anomaly.
- National Bank: the minus sign is U+2212. The name sits on the first two rows of a <!-- not-a-claim -->
  block. The file has two years, told apart by the "Q4 <year>" line. The retail page
  for the earlier year has a footnote that says "individual borrowers", while the later
  year says "retail accounts", so the segment is read from the portfolio name.

## Consequences

Adding a bank means writing a parser and a test, and a new layout from a bank would
break its parser loudly: the band count and the order check would fail. A bank's
restated table is not detected. The hand counts must be redone for each new year.
