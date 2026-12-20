let
    Teams = Table.Distinct(Table.SelectColumns(Ledger, {"Department"}))
in
    Teams
