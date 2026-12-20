# Business requirements

## Decision

At the simulated March 2026 close, finance needs to explain why higher sales did not translate into higher EBITDA. The decision is where to concentrate operational reviews, which costs warrant action and what sales growth would support a 15% margin next year. The 15% hurdle is a proposed planning example.

## Stakeholders and use

| Role | Question | Output | Cadence |
| --- | --- | --- | --- |
| Finance head | How much of the EBITDA gap comes from revenue and how much from expenses? | Account bridge and management brief | Month end |
| Department managers | How did my team compare with other teams? | Department comparison and trend | Monthly |
| Procurement and logistics | Which cost lines warrant follow-up? | Signed account impact by team | Monthly |
| Planning analyst | What changes when growth slows or costs rise? | FY2027 scenario model | Planning cycle |

## Dataset decision

A consolidated annual statement lacks monthly departmental budget targets. The exercise therefore uses a reproducible simulation. Each period contains four revenue-generating departments and six accounts per department. Every cost is attributed once. There are no shared corporate balances, eliminations, subsidiaries or intercompany transfers. The scenario follows the Indian April–March fiscal calendar.

The generator uses a fixed seed of 260331. Department-specific monthly sales scales are multiplied by fiscal-year and seasonality factors. Costs combine fixed and sales-linked components. The simulation adds limited noise and deliberately stresses Transformers materials, Panels freight and selected electricity costs. This design creates competing explanations to investigate. The simulation's programmed deviations cannot establish causal relationships in a real business.

## Functional acceptance

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| FIN-01 | Compare budget with actual revenue, operating costs, EBITDA and margin | Dashboard right-hand table agrees with Performance and the annual control file |
| FIN-02 | Show monthly and yearly variance amounts and rates | Monthly includes all 36 periods. Performance shows three yearly comparisons and sales growth |
| FIN-03 | Identify overruns and below-plan teams | Two departments are below plan in FY2026. Panels has a freight overrun despite lower total spending |
| FIN-04 | Explain the EBITDA gap without double counting | Sum of signed account contributions equals actual EBITDA minus plan for each selection |
| FIN-05 | Forecast FY2027 month by month | All 12 estimates tie to FY2026 inputs. Changing the case leaves the history unchanged |
| FIN-06 | Let reviewers change year and department | Dashboard selectors update the linked views. The all-team comparison remains visible |
| FIN-07 | Provide reusable sources and checks | CSVs, query source, DAX, PivotTables and independent checks are included |

## Suggested action register

| Action | Accountable role | First review | Evidence needed | Success measure |
| --- | --- | --- | --- | --- |
| Reconcile the ten largest lost or deferred Transformers orders | Commercial lead | Within two weeks | Quote ID, quantity, order date, price and outcome | Value explained and recovery date by order |
| Audit Transformers material use | Procurement lead | Next close | Invoice rates, bill of materials, output, scrap and mix | Material cost per unit and material share of sales |
| Audit expedited Panels shipments | Logistics lead | Next close | Lane, weight, carrier, service level and fee | Freight per dispatch and percentage of revenue |
| Review FY2027 sales coverage | Finance lead | Monthly | Order book and latest expense outlook | Compare sales growth with the 8.2% requirement at Base costs |

## Boundaries

The project uses net sales and five cash operating expense categories on an accrual basis. EBITDA is the profitability measure. The source excludes depreciation, amortisation, tax, interest, working capital, capital expenditure, inventory movements and cash receipts. A full income statement, cash-flow forecast or price-volume-mix decomposition would require more data. All recommendations are proposals. There are no claimed realised savings.

