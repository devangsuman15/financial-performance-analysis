# Data dictionary and calculation rules

## Ledger

The primary key is **Date × Department × Account**. The file contains 864 rows, 36 months, four departments and six accounts. Values represent monthly activity. There is no cumulative year-to-date amount in the source.

| Field | Type | Definition and constraint |
| --- | --- | --- |
| Date | Date | ISO first day of the reporting month, 2023-04-01 through 2026-03-01 |
| FY | Text | Closing year. April 2025 through March 2026 belongs to FY2026 |
| Period | Integer | April = 1, May = 2, through March = 12 |
| Month | Text | Three-letter English abbreviation, sorted by Period |
| Department | Text | Transformers, Switchgear, Panels or Services |
| Account | Text | Net sales, Materials, Payroll, Freight, Energy or Overheads |
| Type | Text | Revenue only for Net sales. All other accounts are Expense |
| Budget | Whole INR | Monthly budget, zero or above |
| Actual | Whole INR | Monthly simulated result, zero or above |
| Impact | Calculated INR | Sales use actual less budget. Expenses use budget less actual |
| Key count | Excel integer | Number of matching date, department and account combinations. Expected value is 1 |

The CSV ends at Actual. Excel adds Impact and Key count. The Power Query steps trim text, assign types, test coverage and generate Impact.

## Drivers and forecast

The drivers key is **Case × Account**. Every scenario uses all six accounts. Growth is decimal, so 0.09 means 9%. A zero is valid. A blank or a rate below −100% needs correction.

| Account | Base | Downside | Upside | Intended assumption |
| --- | ---: | ---: | ---: | --- |
| Net sales | 9% | 2% | 14% | Baseline near FY2026 growth, with slow or strong order conversion alternatives |
| Materials | 8% | 6% | 11% | Cost growth may outpace sales in the downside |
| Payroll | 7% | 7% | 8% | Limited flexibility over the next year |
| Freight | 6% | 8% | 9% | Higher route costs or higher activity in alternative cases |
| Energy | 6% | 9% | 7% | Cost risk under weaker demand |
| Overheads | 5% | 6% | 6% | General administrative expansion |

For every matching prior month and account, forecast amount = prior actual × (1 + growth). Rates are applied once for a year-over-year comparison. No monthly compounding occurs. The same rates apply across departments. Because the growth rate is constant within each account, aggregating the source before multiplying gives the same annual result. Calculations retain paise where applicable.

## KPI reference

| Metric | Calculation | Meaning |
| --- | --- | --- |
| Revenue | Sum of Net sales | Accrued sales in the selected period |
| Operating expenses | Sum of the five expense accounts | Positive spending |
| EBITDA | Revenue − operating expenses | Earnings before interest, taxes, depreciation and amortisation |
| EBITDA margin | Total EBITDA ÷ total revenue | Annual periods use totals, never the mean of monthly margins |
| Sales gap | Actual sales − planned sales | Positive is favourable |
| Overrun | Actual expense − planned expense | Positive is adverse |
| Profit impact of expense | Planned expense − actual expense | Positive is favourable |
| EBITDA gap | Actual EBITDA − budget EBITDA | Equals sales gap less the overrun |
| EBITDA gap % | EBITDA gap ÷ budget EBITDA | Relative to planned EBITDA |
| Account impact % | Signed impact ÷ account budget | Consistent favourable sign |
| Margin gap in points | 100 × (actual margin − planned margin) | Percentage points |
| Sales growth | Current sales ÷ prior-year sales − 1 | First year has no comparator |
| Sales required | Expected operating expenses ÷ (1 − target margin) | Holds expenses fixed for this sensitivity only |

An undefined percentage is shown as n.a. in Excel and blank by DAX DIVIDE. Negative display amounts use parentheses in Excel. One lakh equals ₹100,000 and one crore equals ₹10,000,000.

## Model relationships

| Filter table | Key | Detail table | Direction |
| --- | --- | --- | --- |
| Periods | Date | Ledger | One to many |
| Teams | Department | Ledger | One to many |
| Accounts | Account | Ledger | One to many |
| Teams | Department | Outlook | One to many |
| Accounts | Account | Outlook | One to many |

Periods contains 36 distinct months, Teams contains four departments and Accounts contains six categories. Outlook joins each of 288 FY2026 balances to the three rates for its account, producing 864 rows. ForecastDate moves each month forward one year. Scenario and Month come from Outlook, so filtering historical periods cannot erase the forecast. FY27 measures use the single selected case and default to Base when no unique case is in scope.

Do not interpret a sum of every ledger amount as revenue. Net sales and expenses both carry positive amounts. Recorded amount and Planned amount are meaningful on individual account lines. The signed Impact measure is additive across the full ledger.

