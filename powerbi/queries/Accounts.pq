let
    Items = Table.Distinct(Table.SelectColumns(Ledger, {"Account", "Type"}))
in
    Items
