let
    Months = Table.Distinct(Table.SelectColumns(Ledger, {"Date", "FY", "Period", "Month"})),
    Label = Table.AddColumn(Months, "YearMonth", each Date.ToText([Date], "yyyy-MM", "en-US"), type text)
in
    Label
