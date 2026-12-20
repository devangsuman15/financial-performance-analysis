# Financial Performance & Budget Variance Analysis

**Devang Suman**  
Excel, Power Query, Power BI and DAX

Why did EBITDA fall 5.9% in a year when sales grew 9.2%? This case study follows four departments of a simulated Indian electrical equipment manufacturer from April 2023 to March 2026. The analysis uses 864 monthly account balances and three scenarios for FY2027.

[Read the report](docs/Financial_Analysis_Report.pdf) · [Download the Excel workbook](excel/Financial_Performance.xlsx) · [Explore the Power BI project](powerbi/)

![FY2026 Excel dashboard showing account variances, monthly EBITDA and department performance](images/Excel_Dashboard.png)

## Where the budget slipped

FY2026 sales grew by ₹5.10 crore year over year, but expenses grew by ₹5.65 crore. EBITDA finished **₹1.27 crore below budget**. Lower sales accounted for 52% of the miss and higher expenses for the other 48%.

| FY2026 department | Sales impact | Cost impact | EBITDA vs budget |
| --- | ---: | ---: | ---: |
| Transformers | −134.09 | −25.81 | **−159.90** |
| Panels | −90.08 | +31.27 | **−58.81** |
| Switchgear | +100.62 | −49.27 | **+51.35** |
| Services | +57.50 | −17.48 | **+40.02** |
| **Company** | **−66.05** | **−61.28** | **−127.34** |

Figures are in ₹ lakh. Positive values increase EBITDA. The calculation uses unrounded rupees, so displayed totals may differ slightly.

**Transformers** is the first department to investigate. Its shortfall exceeded the company total because Switchgear and Services offset part of the loss. Materials consumed 60.9% of sales against a planned 56.5%. Order quantities, quoted prices and purchase invoices would help separate lower sales volume from higher input costs.

**Panels** illustrates why total spending can be misleading. It spent ₹31.27 lakh less than budget overall, yet freight alone ran ₹10.97 lakh over plan. Comparing freight per dispatch across routes would help explain the difference.

## Reproduce the Panels finding

1. Open the workbook and select **FY2026** in Dashboard C5 and **Panels** in F5.
2. Find Freight in the account table. The negative impact reflects the extra cost.
3. In Ledger, filter FY, Department and Account to FY2026, Panels and Freight. The 12 entries total ₹5,477,004 budgeted and ₹6,574,427 actual.
4. Subtract actual from budget to get **−₹1,097,423**. Clear the filters and return F5 to **All**.

## FY2027 forecast

Each case applies a separate growth rate to the prior year's sales and five expense accounts. The use of corresponding months preserves the seasonal pattern.

| Case | Revenue | EBITDA | Margin |
| --- | ---: | ---: | ---: |
| Downside | ₹61.81 cr | ₹6.52 cr | 10.5% |
| Base | ₹66.05 cr | ₹10.32 cr | 15.6% |
| Upside | ₹69.08 cr | ₹12.15 cr | 17.6% |

Change Dashboard I5 to switch cases. With Base expenses held constant, a 15% margin requires roughly ₹65.56 crore of sales, or 8.2% growth. The [assumptions](data/drivers.csv) are illustrative.

## Run the project

- **Browser** — Download the repository, extract it and open [Dashboard.html](Dashboard.html) locally. The dashboard works offline.
- **Excel** — Start with the [workbook](excel/Financial_Performance.xlsx). The two standard PivotTables work independently of the optional Power Pivot setup.
- **Power BI** — Keep both folders beside [Finance.pbip](powerbi/Finance.pbip), open the project in Desktop and refresh. Select FY2026 on each historical page to match Excel. A [template](powerbi/Financial_Performance.pbit) is also included.
- **Documentation** — [Business requirements](docs/Business_Requirements.md), [data dictionary](docs/Data_Dictionary.md), [desktop setup](docs/Desktop_Setup.md) and [validation plan](docs/Validation_Plan.md).

The [ledger](data/ledger.csv) is synthetic and reproducible with a fixed seed. Excel, Power BI and the browser dashboard use the same initial data. Editing one copy does not update the others.

## Validation

Run these checks from the repository root with Python 3.10+ and Node.js.

```sh
python tools/validate.py
node tools/check_dashboard.mjs
```

The [validation results](validation/results.txt) cover the CSVs, saved workbook values, report structure and embedded data. The JavaScript tests exercise the dashboard filters and forecasts. Native Excel and Power BI Desktop refresh, Power Pivot automation and DAX execution still need desktop verification.

The scripts in [tools](tools/) rebuild the CSVs, Power BI definitions and offline dashboard. Run them in a separate copy to preserve local changes. The workbook and PDF are fixed snapshots.

