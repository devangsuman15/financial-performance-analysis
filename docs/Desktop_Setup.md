# Desktop setup and refresh

## Start with the extracted folder

Extract the ZIP to a short local path such as `C:\Projects`. The Excel file and HTML dashboard work independently. The PBIP entry file needs its neighbouring .Report and .SemanticModel folders. Keep those names and their relative paths intact.

## Excel

Open `excel/Financial_Performance.xlsx` in an Excel edition with XLOOKUP. The workbook needs no external links, macros or Power Pivot to display its existing analysis. If C18 returns a name error in older Excel, use an edition that supports XLOOKUP or replace that cell in a copy with the following equivalent.

```excel
=INDEX(B10:B15,MATCH(MIN(E10:E15),E10:E15,0))
```

| Worksheet | How to use it |
| --- | --- |
| Dashboard | C5 selects the historical fiscal year. F5 selects the department. I5 selects the forecast case |
| Performance | Rows 8–10 compare years for the selected team. Rows 16–19 compare all teams for the selected year. Rows 26–32 explain the EBITDA gap |
| Monthly | Rows 8–43 show sales, spending and EBITDA against plan. Read Cost gap as actual less budget |
| Assumptions | Edit C9:H11. Row 8 selects the active driver values. Rows 12 and 14 flag missing or invalid rates |
| Forecast | Rows 11–23 show the FY2027 forecast. Rows 27–39 hold FY2026 actuals |
| Pivots | Department impact by FY and account impact by FY use the full ledger independently of Dashboard selections |
| Ledger | B7:L871 contains the source table. I and J are the editable amount fields. K and L contain formulas |
| Checks | Review twelve tests. C21 should equal zero |
| START.HERE | Short operating guide inside Excel |

Use **Data > Refresh All** after changing ledger values to update both PivotTables. The historical filters control formula-backed views independently of the PivotTables. The source design has a fixed 36-month window. For a new period or cost line, expand the model, inputs, calendar, formulas, validation counts and BI queries together.

## Optional Excel Power Query and Power Pivot model

The supplied .xlsx does not contain an embedded Power Pivot data model. The optional setup uses a Windows edition of Excel with Power Query and Power Pivot. The source query reads the workbook's own LedgerData table, so the attached CSV does not need a local path. The Excel model covers history. Forecast scenarios stay on the formula sheets.

### Automated setup on Windows

Close the workbook. Review `excel/Build-PowerPivot.ps1` and its companion files before use. Run the following from PowerShell in the extracted project root if local policy permits.

```powershell
.\excel\Build-PowerPivot.ps1
```

The script opens the original read-only in a separate Excel instance, adds the FinanceData query and a data model connection, checks for 864 records, creates 13 measures, then saves a new **Finance_With_Model.xlsx**. It refuses to overwrite an existing output. No administrator privileges or network access are needed. Excel version, language, organisational rules and settings can affect COM automation. The Windows automation is untested. The manual route below is available if scripts are disabled or the connection cannot be created.

### Manual setup

1. Save a copy of the workbook. In the copy, choose **Data > Get Data > From Other Sources > Blank Query**.
2. Open **Advanced Editor**, paste the complete contents of `excel/FinanceData.pq` and name the query **FinanceData**.
3. Select **Close & Load To**, choose **Only Create Connection** and check **Add this data to the Data Model**. Verify 864 loaded rows.
4. Under **Power Pivot > Measures > New Measure**, select FinanceData. Use each line of `excel/PowerPivot.dax` in order. The name is before `:=`. Put the expression after the separator into the Formula field beginning with `=`. Use percentage format for the two % measures. Use whole INR for amounts.
5. Insert a PivotTable from the workbook Data Model. Put Department in Rows, FY in Columns and Profit Impact in Values. Confirm FY2026 totals −₹12,733,696 and the Bridge Residual measure equals zero.
6. Refresh the model after editing I or J in Ledger and recheck totals. Retain the original file as a baseline.

## Power BI Desktop

1. Open `powerbi/Financial_Performance.pbit` by double-clicking it or using **File > Import > Power BI template**. Alternatively, open `powerbi/Finance.pbip` in a current Desktop version that supports Power BI projects and enhanced PBIR. If your build exposes those features under Preview features, enable them and restart.
2. Use **Home > Refresh** to populate the project. A PBIP project can open before data is loaded. The embedded Power Query sources require no absolute file path or cloud account. The project and template are separate starting points.
3. On **Performance**, select FY2026 and leave Department clear. The expected EBITDA is ₹86,668,104. If all years remain selected the cards aggregate three years. Use the year slicer separately on **Budget variance**.
4. On **FY2027 forecast**, use the scenario selector. Base is the fallback without one specific case. Clear Scenario to compare all three bars. Clearing a selected department restores the company total.
5. Run `powerbi/CheckTotals.dax` in DAX Query View. Compare with `validation/annual.csv` and the Total rows in `validation/forecast.csv`. Use the model's currency formatting or the supplied theme if desired.
6. After checking the figures and visuals, choose **File > Save As** and select **Power BI Desktop file (.pbix)** for a local packaged copy. Renaming a project or template will not perform this conversion.

### Alternative import and changes

If the template fails to import, open Finance.pbip in the extracted project folder. If manual reconstruction is needed, create blank Power Query queries named Ledger, Periods, Teams, Accounts and Outlook, in that order. Paste matching .pq files from `powerbi/queries`, apply changes and set relationships from the [dictionary](Data_Dictionary.md). Sort Month by Period on both Periods and Outlook. Create each measure from `powerbi/Measures.dax` on its indicated table. That file is a catalogue, while CheckTotals.dax is an executable query.

The exported Excel file, browser view and Power BI model start from the same snapshot. Edits in one do not automatically change the other files. To customise a copy while preserving the same layout, update the two CSVs, run `python tools/build_powerbi.py` and `python tools/build_dashboard.py`, then reopen the project. Update the Excel Ledger amounts using the matching keys and the rates in Assumptions. Rebuild scripts overwrite supplied definitions. Copy any edits to a new location first. Replace the validation controls and management report when changing the baseline.

### Report page map

| Page | Slicers | Visuals |
| --- | --- | --- |
| Performance | Periods FY, Teams Department | Revenue, Expenses, EBITDA and Margin cards, YearMonth EBITDA lines, FY sales comparison and annual results |
| Budget variance | Periods FY, Teams Department | Sales gap, Overrun, EBITDA gap and gap % cards, department and account bars, account detail |
| FY2027 forecast | Outlook Scenario, Teams Department | Case, sales, EBITDA and margin cards, monthly trend, scenario comparison and department estimates |

## References

- [Microsoft Learn on Power BI report templates](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-templates)
- [Power BI Desktop project overview](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [PBIR report folder and definition files](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)
- [Semantic model and project cache](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset)
- [Excel data model object](https://learn.microsoft.com/en-us/office/vba/api/excel.model)
- [Excel model measures](https://learn.microsoft.com/en-us/office/vba/api/excel.modelmeasures.add)

These sources cover software behaviour. The figures and company are simulated.

