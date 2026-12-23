# Data

The bank reports are not stored in git. Each one is a public PDF on the bank's own
site. `src/pillar3_pd_backtest/sources.py` lists the file name, the address and the
CR9 pages for each bank, and `reports/sources.json` records the SHA-256 hash of the
copy the results came from.

To rebuild the results:

1. Download each PDF into `data/raw/` under the file name in `sources.py`.
2. Run `make data`. It pulls the CR9 page text into `data/interim/` and writes
   `reports/bands.csv`.

If a bank later posts a new copy of a report, its hash will differ from the one in
`reports/sources.json`. Check the CR9 pages before you trust the new numbers.

The 20 reports for fiscal 2021 to 2024 work the same way. Their names and addresses are in
`src/pillar3_pd_backtest/history.py`, and `make history` reads them.

BMO's five reports have to be saved in a browser, because its site does not answer a script.
Their names, addresses and hashes are in `reports/bmo_summary.json`. `make bmo` reads them.
