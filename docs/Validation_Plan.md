# Validation and acceptance tests

## Evidence included

Run `python tools/validate.py` from the project root on the unmodified files. A failure raises an assertion identifying the discrepancy. The control files report amounts in rupees, with raw ratios for margin.

- [Results log](../validation/results.txt) records 28 test groups.
- [Annual](../validation/annual.csv), [monthly](../validation/monthly.csv) and [department totals](../validation/departments.csv) independently group the ledger using Python decimal arithmetic.
- [Forecast](../validation/forecast.csv) contains 12 months plus a total per scenario.
- [DAX control queries](../powerbi/CheckTotals.dax) provide two summary tables for comparison after refresh.

## Coverage

All 864 keys, amounts, classifications and dates were checked. Every historical month, annual total, FY2026 department total and Base forecast month was reconciled against saved Excel values. The saved workbook contains no cached Excel errors. The two PivotTable layouts, 864 cached records, rendered totals and underlying row fields were inspected.

On a working copy, the fiscal year and department controls were changed and Base, Downside and Upside were selected. A zero rate remained valid. A blank selected rate or a value below −100% triggered a warning. A blank unselected rate left the active case unchanged. Removing a ledger amount raised a check while entering an explicit zero remained valid.

For Power BI the validator compares the embedded source bytes, relationship endpoints, field references and model definitions. It checks the positions of 30 page objects across three canvases. The HTML calculations were exercised independently using a JavaScript test harness. It checked 45 combinations of year, department and trend measure plus three forecast scenarios.

## Desktop acceptance checklist

The following tests require the corresponding desktop application. Use a disposable copy and restore the supplied settings before comparing published figures.

| Test | Action | Expected |
| --- | --- | --- |
| Excel open | Recalculate the original workbook | No repair message, all 12 checks OK, Dashboard J12 = ₹86,668,104 |
| Profit logic | Select FY2026 and Panels | EBITDA ₹10,783,548, gap −₹5,880,527 and freight impact −₹1,097,423 |
| Historical filter | Change to FY2025 with Panels selected | EBITDA ₹13,663,450. FY2027 forecast remains based on FY2026 |
| Cash sign | Increase an FY2026 expense actual by ₹1,000 | Company EBITDA and its gap both fall by ₹1,000 |
| Pivot refresh | Refresh All after that change | Both FY2026 PivotTable totals decrease by ₹1,000 |
| Missing rate | Clear Assumptions C9 in Base | Missing input flag. The forecasting schedule can still produce a provisional value, so correct the warning before using the result |
| Zero rate | Enter 0% in C9 for Base and All | Sales ₹605,934,718 and EBITDA ₹48,688,080.52 |
| Duplicate | In a copy, duplicate a complete ledger key | Corresponding key counts exceed one. Checks flags the discrepancy |
| Excel model | Build the optional model in a separate copy | FinanceData has 864 rows and 13 measures. Bridge Residual returns zero |
| Power BI | Open either source, refresh, execute CheckTotals.dax | Three historical years and three scenarios match the control files |
| Power BI interactions | Switch Department and Scenario, then clear filters | Team totals and trend change. Base appears when no scenario is selected |
| Browser | Open Dashboard.html locally | No network dependency. Try the three trend buttons, select a department and Reset |

## Limitations

Saved results and structural checks cannot confirm native Excel recalculation, the Power Pivot installation, Desktop report import, Power Query execution or DAX evaluation. These tasks were not run in Microsoft desktop software. HTML behaviour was checked with a JavaScript harness. Browser rendering was not independently confirmed.

