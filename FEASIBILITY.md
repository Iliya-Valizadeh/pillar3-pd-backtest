# Feasibility check: PD backtesting from Canadian bank Pillar 3 tables (CR9)

Date of check: 2026-11-16. Reports checked: fiscal Q4 2025 (year ended October 31, 2025). No Q4 2026 report exists yet.

## In plain words

Five of the six big banks publish table CR9 in their Q4 2025 report, with retail portfolios, and the text can be read out of the PDF. BMO is the exception for this check only: its file would not download, so I could not open it. The table gives, per PD band, the PD the bank predicted and the default rate the bank actually saw. That is exactly what a PD backtest needs. The catches are real: the banks count "obligors" in different ways (often accounts, not people), they use different PD bands (CIBC uses its own), and the long-run default rate covers a different number of years at each bank. One report gives one year. Earlier Q4 reports give more years.

## Summary table

| Bank | Report (title, date, URL, local file) | CR9 present? | CR9 pages (PDF / printed) | Retail portfolios in CR9 | Years available | CR6 present? | Usable? |
|---|---|---|---|---|---|---|---|
| RBC | Pillar 3 Report Q4 2025, as at Oct 31, 2025. https://www.rbc.com/investor-relations/_assets-custom/pdf/2025q4pillar3.pdf. `data/raw/rbc_2025q4_pillar3.pdf` | Yes | 69-73 / 66-70 | Insured and uninsured residential mortgages, HELOCs, qualifying revolving, retail SME, other retail | 1 per report (Q4 2024 URL exists) | Yes, PDF 59-66 | Yes. Full table, 8 PD bands. |
| TD | Supplemental Regulatory Disclosure Q4 2025. https://www.td.com/content/dam/tdcom/canada/about-td/pdf/quarterly-results/2025/q4/q4-2025-supplemental-regulatory-disclosure-en.pdf. `data/raw/td_2025q4_supp_reg.pdf` | Yes (non-retail and retail tables) | 88-89 / 81-82 | Residential secured (Canada insured, Canada uninsured, U.S. insured, U.S. uninsured), qualifying revolving, other retail. No retail SME | 1 per report (older URL found, see below) | Yes, PDF 43-60 | Partly to yes. Text is printed twice per character and needs cleaning. |
| BMO | Supplementary Regulatory Capital Disclosure Q4 2025. `https://www.bmo.com/ir/qtrinfo/1/2025-q4/SuppRegCapitalDisclosure_Q425.pdf`. Not downloaded | Not verified for Q4 2025. A search snippet of the Q4 2024 report lists CR9 as annual, pages 94-95 (not opened) | Not verified | Not verified | Not verified | Not verified | No (not verified). Download failed. |
| Scotiabank | Supplementary Regulatory Capital Disclosures, period ended Oct 31, 2025. https://www.scotiabank.com/content/dam/scotiabank/corporate/quarterly-reports/2025/q4/Q425_Supplementary_Regulatory_Capital_Disclosures-EN.pdf. `data/raw/bns_2025q4_suppreg.pdf` | Yes (retail and non-retail) | 65-68 / 64-67 | Insured and uninsured residential real estate, qualifying revolving (QRRE), other retail. No SME, no HELOC row | 1 per report (Q4 2024 URL exists) | Yes, retail PDF 45-50 | Yes. 7-year default rate stated. |
| CIBC | Pillar 3 Report and Supplementary Regulatory Capital Disclosure, Oct 31, 2025. https://www.cibc.com/content/dam/cibc-public-assets/about-cibc/investor-relations/pdfs/quarterly-results/2025/q425disclosure-en.pdf. `data/raw/cibc_2025q4_disclosure.pdf` | Yes | 58-59 / 55-56 | Real estate secured personal lending (one block, insured and uninsured not split), qualifying revolving, other retail, SME retail | 1 per report (Q4 2024 and Q4 2023 URLs exist) | Yes, starts PDF 43 | Yes, with caveats. Own PD bands. |
| National Bank | Supplementary Regulatory Capital and Pillar 3 Disclosure, Q4 2025. https://www.nbc.ca/content/dam/bnc/a-propos-de-nous/relations-investisseurs/resultats-trimestriels/2025/suppack-regulatory-capital-q4-2025.pdf. `data/raw/nbc_2025q4_regcap.pdf` | Yes | 41-46 / 41-46 | Insured residential mortgages, uninsured mortgages and HELOCs, qualifying revolving, other retail. No SME in the pages I read | 2 in one report (Q4 2025 and Q4 2024 shown) | Yes, PDF 34-39 | Yes. Best structure of the five. |

RBC also has `data/raw/rbc_2025q4_supp.pdf` (Supplementary Financial Information). Its only back-testing item is "Actual losses vs. estimated losses" (PDF 33), which is not CR9.

## RBC

- Title as printed: "CR9: A-IRB - Credit risk exposures by portfolio and PD range" (the printed title is the CR6 title, but the intro text and columns are the backtesting table). A second table, "CR9: F-IRB - Credit risk exposures by portfolio and PD range", is on PDF 73. PDF pages 69-72 (printed 66-69) for A-IRB.
- Columns (headers are garbled in text extraction, reconstructed from the layout): a PD range; External rating equivalent (S&P, Moody's, Fitch, DBRS, Kroll); Weighted average PD; Arithmetic average PD by obligors; Number of obligors at end of previous year; Number of obligors at end of the year; Defaulted obligors in the year; Of which: new defaulted obligors in the year; Average historical annual default rate.
- Portfolios: Sovereigns, Corporates, Corporates specialised lending, Total wholesale, Retail residential mortgages (insured, uninsured), HELOCs, Qualifying revolving retail, Retail SME, Other retail, Total retail.
- PD bands (8, uninsured mortgages): 0.00 to <0.15, 0.15 to <0.25, 0.25 to <0.50, 0.50 to <0.75, 0.75 to <2.50, 2.50 to <10.00, 10.00 to <100.00, 100.00 (default). The default band has no new-default or default-rate values.
- Years in the average default rate: no footnote says. Not verified.
- Footnotes that limit use: obligors are borrowers per PD band, and a retail borrower can appear in several bands if they hold several products. Arithmetic average PD is "over the number of accounts". Defaulted obligors are those 90 days past due that cured or were written off, and unadvised overdrafts are included. Weighted PD is EAD weighted. Nothing says through-the-cycle.
- Sample rows, Retail - Uninsured residential mortgages (PDF page 71, printed 68). Order: weighted PD, arithmetic PD, obligors prior year-end, obligors year-end, defaulted, new defaulted, avg historical default rate.
  - 0.00 to <0.15: 0.14%, 0.14%, 827,988, 852,788, 748, 10, 0.07%
  - 0.75 to <2.50: 0.95%, 0.91%, 63,060, 61,214, 462, 17, 0.53%
  - 2.50 to <10.00: 4.13%, 4.27%, 23,959, 24,371, 824, 19, 2.58%
  - 10.00 to <100.00: 31.29%, 29.57%, 7,338, 8,055, 1,650, 6, 17.81%
- Oddity: in the "Uninsured" 0.00 to <0.15 row, defaulted obligors (748) are far above the share the PD would imply. Check the row before trusting it.
- Earlier reports: https://www.rbc.com/investor-relations/_assets-custom/pdf/2024q4pillar3.pdf answers with HTTP 200 (not opened). Excel: a guessed `.xlsx` URL returned 404. No Excel found.
- CR6: present. Title "CR6: A-IRB - Credit risk exposures by portfolio and PD range" (and F-IRB). PDF 59-66, printed 56-63. Retail on PDF 60 and 61 and again on 63-64 (insured, uninsured, HELOC, QRR, SME, other). Columns include original on-balance exposure, off-balance exposure, EAD post CRM, average PD, number of obligors, average LGD, RWA, EL, provisions. Retail uses the same 8 PD bands as CR9 (seen in the CR9 table; CR6 bands not separately listed).

## TD

- Titles as printed: "IRB - Backtesting of Probability of Default (PD) per Portfolio - Non-Retail (CR9)" (PDF 88, printed 81) and "... - Retail (CR9)" (PDF 89, printed 82).
- Columns: PD range; External rating equivalent (non-retail only); Weighted PD average; Arithmetic average PD by obligors; Number of obligors, end of previous year; end of the year; Defaulted obligors in the year; of which new defaulted obligors in the year; Average historical annual default rate. Each row has a line number.
- Portfolios (retail): Residential secured - Canada Insured, Canada Uninsured, U.S. Insured, U.S. Uninsured; Qualifying Revolving Retail (QRR); Other Retail. HELOC is not a separate row (whether it sits inside residential secured is not verified). No retail SME.
- PD bands (7 plus Total): 0.00 to <0.15, 0.15 to <0.25, 0.25 to <0.50, 0.50 to <0.75, 0.75 to <2.50, 2.50 to <10.00, 10.00 to <100.00. No default band.
- Years in the default rate average: no footnote says. Not verified.
- Footnotes: default is 90 days or more past due for most retail products, borrower risk rating 9 for non-retail. Non-retail obligors are unique borrowers that may sit in more than one band. Retail obligor definition is not stated in the footnotes.
- Sample rows, Qualifying Revolving Retail (PDF 89, printed 82). Same column order as RBC.
  - 0.00 to <0.15: 0.07%, 0.05%, 17,314,084, 15,664,510, 14,178, 51, 0.06%
  - 0.75 to <2.50: 1.48, 1.44, 4,225,999, 3,976,944, 78,936, 6,658, 1.16
  - 2.50 to <10.00: 5.43, 4.83, 3,301,489, 3,564,224, 179,135, 4,251, 3.60
  - 10.00 to <100.00: 30.24, 32.06, 1,496,243, 1,332,207, 377,095, 10,422, 18.51
- Earlier reports: https://www.td.com/document/PDF/investor/2022/2022-Q4_Supplemental_Regulatory_Disclosure_F_EN.pdf answers HTTP 200 (not opened). The 2023 URL from a search result returned 404. 2024 not verified. No Excel found.
- CR6: present as separate tables by portfolio ("IRB - Credit Risk Exposures by Portfolio and PD Range (CR6)" for Corporate, Sovereign, Bank, Residential, QRR, Other Retail). PDF 43-60 (printed 36-53). Quarterly.

## BMO

- Not verified. The investor-relations URL for the Q4 2025 Supplementary Regulatory Capital Disclosure (`https://www.bmo.com/ir/qtrinfo/1/2025-q4/SuppRegCapitalDisclosure_Q425.pdf`) is known from search results, but every request to bmo.com and green.www.bmo.com timed out (HTTP code 000) with curl, including with a browser User-Agent and HTTP/1.1. The page-fetch tool also timed out. The Q4 2024 and Q3 2025 files on the same host also timed out.
- A search result snippet says the Q4 2024 BMO report lists CR9 as annual, pages 94-95, and Q4 2023 lists it at pages 86-89. I did not open these files. Treat as a lead only.
- Earlier-year URLs from search: .../2024-q4/SuppRegCapitalDisclosure_Q424.pdf, .../2023-q4/SuppRegCapitalDisclosure_Q423.pdf, .../2022-q4/SuppRegCapitalDisclosure_Q422.pdf (all on www.bmo.com/ir/qtrinfo/1/).
- Next step if wanted: download by hand in a browser.
- Update, 2026-12-22: the files open in a browser, and I saw CR9 in the reports for fiscal
  2021, 2022, 2023, 2024 and 2025. A script still gets no answer, so no BMO row is used.
- Update, 2026-12-23: the five reports were saved by hand in a browser. `make bmo` reads them,
  and decision 0004 sets the rules.

## Scotiabank

- Titles as printed: "CR9: IRB - Backtesting of probability of default (PD) per portfolio - Retail(1)" (PDF 65-66, printed 64-65) and "... - Non-Retail(1)" (PDF 67-68, printed 66-67).
- Columns: Portfolio; PD Range; External rating equivalent (not available for retail); Weighted average PD; Arithmetic average PD by obligors; Number of obligors at end of previous year; end of the year; Defaulted obligors in the year; of which new defaulted obligors in the year; Average historical annual default rate.
- Retail portfolios: Retail - insured exposures secured by residential real estate; Retail - uninsured exposures secured by residential real estate; Retail - qualifying revolving (QRRE); Other Retail Exposures. No SME, no separate HELOC.
- PD bands (7, no total row): 0.00 to <0.15, 0.15 to <0.25, 0.25 to <0.50, 0.50 to <0.75, 0.75 to <2.50, 2.50 to <10.00, 10.00 to <100.00.
- Years: footnote (9) says "The 7-year average of the defaulted rate."
- Footnotes that limit use: obligors are accounts, not people (footnote 5). Weighted PD is by post-CRM EAD. Footnote 10 says obligor migration comes from a PD parameter update in Q1 2025 and "does not reflect true model migration". Footnote 1 gives RWA coverage of backtesting (98.9% to 99.7%). The data show swings between prior and current counts (for example uninsured 0.75 to <2.50 goes from 24,909 to 77,151), so band counts are noisy.
- Sample rows, Retail - uninsured residential (PDF 65, printed 64). Order: weighted PD, arithmetic PD, obligors previous year, obligors year-end, defaulted, new defaulted, average historical rate.
  - 0.00 to <0.15: 0.06%, 0.07%, 737,236, 938,370, 193, 28, 0.02%
  - 0.50 to <0.75: 0.72%, 0.72%, 152,378, 100,617, 1,181, 11, 0.41%
  - 0.75 to <2.50: 1.96%, 1.50%, 24,909, 77,151, 514, 56, 0.93%
  - 10.00 to <100.00: 17.88%, 15.10%, 9,878, 17,023, 2,540, 13, 23.22%
- Earlier reports: https://www.scotiabank.com/content/dam/scotiabank/corporate/quarterly-reports/2024/q4/Q424_Supplementary_Regulatory_Capital_Disclosures-EN.pdf answers HTTP 200 (not opened). No Excel found.
- CR6: present, split in three tables: "CR6: AIRB - Credit risk exposures by portfolio and PD range - Retail" (PDF 45-50, printed 44-49), "- Non-Retail" (PDF 51-56), "CR6: FIRB - ... - Non-Retail" (PDF 57 onward). Retail portfolios: insured, uninsured, qualifying revolving, and others on the pages (SME not checked). Columns include original on-balance exposure, off-balance exposure, average CCF, EAD post CRM and CCF, average PD, number of obligors, average LGD, average maturity, RWA, RWA density, EL, provisions. Quarterly.

## CIBC

- Title as printed: "CR9: IRB - BACK-TESTING OF PD PER PORTFOLIO (1)" and a continued page. PDF 58-59 (printed 55-56). Retail is on PDF 59.
- Columns: PD Range; External rating equivalent; Weighted average PD %; Arithmetic average PD by obligors %; Number of obligors, end of previous year; end of the year; Defaulted obligors in the year; Of which new defaulted obligors in the year; Average historical annual default rate %.
- Retail portfolios: Real estate secured personal lending (insured and uninsured together), Qualifying revolving retail, Other retail, SME retail.
- PD bands (6, CIBC's own, not the Basel set): 0.01 to <0.04, 0.04 to <0.07, 0.07 to <0.14, 0.14 to <0.35, 0.35 to <1.45, 1.45 to <11.00, Over 11%. That is 7 rows including "Over 11%". The retail rows carry rating labels AAA to C even though these are retail.
- Years: footnote says "Reflects a five-year average of the annual default rate."
- Footnotes: amounts are before CRM. "The number of obligors for retail products reflects account level information rather than individual borrowers."
- Sample rows, Real estate secured personal lending (PDF 59, printed 56). Same column order.
  - 0.04 to <0.07: 0.07, 0.07, 805,824, 808,197, 80, 3, 0.05
  - 0.14 to <0.35: 0.29, 0.31, 320,917, 316,365, 730, 25, 0.13
  - 1.45 to <11.00: 3.48, 3.68, 77,378, 77,001, 907, 43, 3.22
  - Over 11%: 35.24, 34.14, 5,193, 5,384, 2,429, -, 28.25
- Data quality: the "Other retail" total row extracts as "4.50 7 .73 886 ,608 914 ,160", a spacing glitch to repair when parsing. Total rows have no label.
- Earlier reports: .../2024/q424disclosure-en.pdf and .../2023/q423disclosure-en.pdf (under `https://www.cibc.com/content/dam/cibc-public-assets/about-cibc/investor-relations/pdfs/quarterly-results/`, a folder, not a page) both answer HTTP 200 (not opened). No Excel found.
- CR6: present. Title "CR6: IRB - CREDIT RISK EXPOSURES BY PORTFOLIO AND PD RANGE (1)", starts PDF 43 (printed 40). Retail blocks (insured, uninsured, qualifying revolving, other retail, SME retail) appear on PDF 45, 48, 51, 54 (several quarters laid out in sequence; end page not verified). Columns: original on-balance exposure, off-balance sheet exposures pre CCF, average CCF, EAD post CRM and post CCF, average PD, number of obligors, average LGD, average maturity, RWA, RWA density, expected losses, provisions. PD bands as in CR9.

## National Bank of Canada

- Title as printed: "CR9 - IRB - Backtesting of Probability of Default (PD) per Portfolio" with continued pages. PDF 41-46 (printed 41-46). PDF 41-43 are Q4 2025 and PDF 44-46 are Q4 2024 (same layout), so one file gives two years. PDF 41 holds the AIRB retail blocks.
- Columns: AIRB approach; PD Range; External rating equivalent (S&P, Moody's); Weighted average PD; Arithmetic average PD by obligors; Number of obligors, end of previous year; end of the year; Defaulted obligors in the year; Of which new defaulted obligors in the year; Average historical annual default rate.
- Retail portfolios: Residential Mortgages - insured; Residential Mortgages and HELOCs - uninsured; Qualifying revolving retail; Other retail.
- PD bands (7): 0.00 to <0.15, 0.15 to <0.25, 0.25 to <0.50, 0.50 to <0.75, 0.75 to <2.50, 2.50 to <10.00, 10.00 to <100.00 (Basel prescribed bands, footnote 1).
- Years: the intro says "A minimum five-year average annual default rate is required ... although a bank may use a longer historical period". The exact period NBC used is not stated. Not verified.
- Footnotes: on the retail page, "Represents the number of retail accounts." On the non-retail pages, "Represents the number of individual borrowers."
- Sample rows, Residential Mortgages and HELOCs - uninsured (PDF 41). Same column order.
  - 0.00 to <0.15: 0.07%, 0.06%, 252,458, 261,795, 112, 7, 0.04%
  - 0.15 to <0.25: 0.19%, 0.19%, 29,006, 31,066, 44, 10, 0.13%
  - 0.75 to <2.50: 1.29%, 1.30%, 13,485, 14,132, 160, 10, 1.23%
  - 10.00 to <100.00: 16.44%, 16.42%, 1,192, 1,177, 227, 4, 20.95%
- Minus signs print as the character "−" (not "-"). Parse both.
- Earlier reports: https://nbc.ca/content/dam/bnc/a-propos-de-nous/relations-investisseurs/resultats-trimestriels/2024/suppack-regulatory-capital-q4-2024.pdf answers HTTP 200 (not opened). No Excel found.
- CR6: present. Title "CR6 - IRB - Credit Risk Exposures by Portfolio and PD Range", PDF 34-39 (index says pages 34 to 39). Retail blocks: Residential (insured), Residential and HELOCs (uninsured), Qualifying revolving, Other retail. Columns include original on-balance exposure, off-balance exposure, average CCF, EAD post CRM, average PD, number of obligors, average LGD, average maturity, RWA, RWA density, allowances. PD bands as CR9. PDF 37-39 look like a comparison period (not verified which).

## Existing public work

Searches run: "Pillar 3 CR9 backtesting probability of default parser github"; "Canadian banks Pillar 3 CR9 PD backtesting realized default rate vs estimated PD analysis"; "Pillar 3 disclosures scraper extract tables CR6 EBA transparency exercise python tool"; "academic paper Pillar 3 disclosures IRB probability of default versus realized default rates banks comparison CR9 template". I did not search GitHub directly (only web search). No project that parses CR9 or CR6 from Canadian bank reports turned up.

- Brazil central bank open data, CR9 dataset (found by search at `https://dadosabertos.bcb.gov.br/en_AU/dataset/pilar3-v2/resource/7902eab9-0e95-448c-9986-1aee0b884e12`; the link returned 404 when checked on 2026-11-16). Official machine-readable CR9 for Brazilian banks. It is a data feed, not Canadian, and not an analysis.
- EBA staff paper, "Systematic backtesting of probability of default models with regulatory data" (https://eba.europa.eu/sites/default/files/2026-04/9917133d-9e43-4ceb-89ff-e3578f731c13/Staff%20paper%20-%20Systematic%20backtesting%20of%20probability%20of%20default%20models%20with%20regulatory%20data.pdf). Regulator study on EU supervisory data, not public Pillar 3 PDFs. I only saw the title and a snippet.
- EBA credit risk benchmarking reports (for example https://www.eba.europa.eu/sites/default/files/2025-04/2c624ffe-e2bd-4711-b748-50a48914d7b2/EBA%20Report%20results%20from%20the%202024%20Credit%20Risk%20Benchmarking%20Exercise.pdf). Compare PDs with default rates across EU banks using supervisory data. Not Canadian, not reproducible from public files.
- EBA Pillar 3 Data Hub (https://www.eba.europa.eu/node/18415). Official EU data portal for Pillar 3. Not Canada.
- Basel Framework DIS40 (https://www.bis.org/committees/bcbs/basel-framework/81489/chapter.pdf). Defines CR9 and its FAQs. A reference, not a tool.

I did not find an academic paper on Canadian CR9 backtests. Absence from these searches is not proof that none exists.

## Verdict

Banks with usable CR9 retail data, verified by opening the file: 5 of 6 (RBC, TD, Scotiabank, CIBC, National Bank). BMO is not verified because the download failed, so it is not counted. The owner's rule is "fewer than 3 banks, then stop". 5 is not fewer than 3, so the CR9 project goes ahead. The CR6 fallback is not needed. If BMO turns out usable the count is 6.

Limits to keep in view:
- Four of the five banks count accounts, not people. RBC counts borrowers once per band but allows repeats across bands. TD does not say for retail. Do not call the unit "borrowers".
- PD bands differ. CIBC uses its own bands, so CIBC cannot be compared band by band with the other four.
- The long-run default rate covers 5 years (CIBC), 7 years (Scotiabank), "minimum five" (National Bank), and is not stated for RBC and TD.
- One Q4 report gives one year of obligor counts. Chaining Q4 reports gives more years (National Bank gives two in one file). Banks may restate prior years, so check overlaps.
- Total rows and default-band rows are inconsistent across banks.
- No bank gave an Excel version that I could find. This was a URL guess plus the report index pages, not a full site search.

## Parsing notes

| Bank | Text extractable? | Notes |
|---|---|---|
| RBC | Yes (pdfplumber text) | Column headers come out garbled. Rows are clean except a few joined numbers such as "35- 36". Retail block on PDF 71-72. Table extraction (extract_tables) not tested. |
| TD | Yes, but every character is printed twice in the PDF | Plain extraction gives "IIRRBB". Pairs of identical characters must be collapsed, and short tokens such as "88" then need care. Page-number headers and numbers like "11" are at risk. extract_tables not tested. |
| BMO | Not verified | No file. |
| Scotiabank | Yes | Clean rows. Headers split over several lines. extract_tables not tested. |
| CIBC | Yes | Some total rows have split numbers ("7 .73"). 15.8 MB file, slow to open. extract_tables not tested. |
| National Bank | Yes | Clean rows, minus printed as "−". Q4 2025 and Q4 2024 on different pages. extract_tables not tested. |

Excel: none found for any bank. Memory note: opening the 94-page TD PDF with pdfplumber took several minutes on this PC. Process one file at a time and reuse the saved text in `data/interim/`.

Saved text: `data/interim/<bank>_cr9_pages.txt` and `<bank>_cr6_pages.txt` for rbc, td, bns, cibc, nbc. TD files were cleaned of doubled characters (page header numbers were renumbered by hand from the page lists). No BMO files.
