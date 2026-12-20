let
    Source = Excel.CurrentWorkbook(){[Name="LedgerData"]}[Content],
    Fields = Table.SelectColumns(Source, {"Date","FY","Period","Month","Department","Account","Type","Budget","Actual"}),
    Typed = Table.TransformColumnTypes(Fields, {{"Date", type date}, {"FY", type text}, {"Period", Int64.Type}, {"Month", type text}, {"Department", type text}, {"Account", type text}, {"Type", type text}, {"Budget", Int64.Type}, {"Actual", Int64.Type}}, "en-US"),
    Normalized = Table.TransformColumns(Typed, {{"Department",Text.Trim,type text},{"Account",Text.Trim,type text},{"Type", Text.Trim, type text}}),
    Bad = Table.SelectRows(Normalized, each List.Contains(Record.FieldValues(_), null) or [Budget] < 0 or [Actual] < 0 or not List.Contains({"Revenue","Expense"}, [Type])),
    Keys = Table.Distinct(Normalized, {"Date","Department","Account"}),
    Checked = if Table.RowCount(Normalized) <> 864 or Table.RowCount(Keys) <> 864 or not Table.IsEmpty(Bad) then error "Review blank cells, negative amounts, record count and duplicate keys in LedgerData." else Normalized,
    Signed = Table.AddColumn(Checked,"Impact", each if [Type] = "Revenue" then [Actual] - [Budget] else [Budget] - [Actual], Int64.Type)
in
    Signed

