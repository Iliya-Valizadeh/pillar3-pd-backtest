# What's weak

The full list of limits, ranked by how much each one could change the main result, with
the largest first.

| Rank | Weakness | How much it could change the result | What was done |
|---|---|---|---|
| 1 | The test treats defaults as independent. In a real year, one shock moves many accounts at once, so amber and red come up more often than the chance count says, even when a PD is right. | Large. The chance count of 7.3 is a floor, not an estimate. Part of the gap to 28 amber or red bands may be shared shocks. | The page and README say so next to every chance count. No correlation model was added, because CR9 gives no data to fit one. |
| 2 | One year per bank, apart from National Bank, which prints two. A PD set to a long-run average will miss in any single year. | Large for the reading of the result. A red band in one year is a flag, not a finding that a model is wrong. | The portfolio view is shown next to the band view: 20 of 23 portfolios had fewer defaults than predicted. |
| 3 | BMO is missing. Its report timed out on every download, so the test covers five of the six banks. | Medium. It changes the totals, not any one bank's result. | The link is in FEASIBILITY.md. A copy saved by hand into `data/raw/` would need a sixth parser. |
| 4 | Banks count obligors in different ways. RBC counts borrowers, who can repeat across bands. National Bank counts individual borrowers in 2024 and retail accounts in 2025. TD does not say. | Medium inside a bank, large across banks. It is the reason the page does not compare banks. | Each chart states its bank's unit. The two National Bank years are never added together. |
| 5 | Three rules were set after the parsed tables were seen: aggregate rows left out, empty bands left untested, and a PD printed as 0.00% read as "not given". The last one was set after the first run. | Small. The 0.00% rule moved the red count from 27 to 24, and both counts are in CLAIMS.md. | Each rule is dated in the plan, with the reason. | <!-- not-a-claim -->
| 6 | CIBC's SME retail band 0.14 to < 0.35 prints a dash for the start count but 2 defaults. The row is kept as printed and is the only row allowed past the `g - h <= e` check. | Very small. The band has no start count, so it is not tested. | A named allowlist and a test that no other row can pass the check this way. | <!-- not-a-claim -->
| 7 | Main test drops new defaults (column h), as the plan says. | Small. Keeping them in gives 34 amber or red bands in place of 28. | The sensitivity count is in `reports/backtest_summary.json`. |
| 8 | The parsers read PDF text. A bank that reposts a corrected report would change the numbers without notice. | Small today. | The SHA-256 hash of each PDF is in `reports/sources.json`. |
