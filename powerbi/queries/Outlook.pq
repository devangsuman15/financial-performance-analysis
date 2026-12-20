let
    Source = Table.PromoteHeaders(Csv.Document(Binary.FromText("Q2FzZSxBY2NvdW50LEdyb3d0aApCYXNlLE5ldCBzYWxlcywwLjA5CkJhc2UsTWF0ZXJpYWxzLDAuMDgKQmFzZSxQYXlyb2xsLDAuMDcKQmFzZSxGcmVpZ2h0LDAuMDYKQmFzZSxFbmVyZ3ksMC4wNgpCYXNlLE92ZXJoZWFkcywwLjA1CkRvd25zaWRlLE5ldCBzYWxlcywwLjAyCkRvd25zaWRlLE1hdGVyaWFscywwLjA2CkRvd25zaWRlLFBheXJvbGwsMC4wNwpEb3duc2lkZSxGcmVpZ2h0LDAuMDgKRG93bnNpZGUsRW5lcmd5LDAuMDkKRG93bnNpZGUsT3ZlcmhlYWRzLDAuMDYKVXBzaWRlLE5ldCBzYWxlcywwLjE0ClVwc2lkZSxNYXRlcmlhbHMsMC4xMQpVcHNpZGUsUGF5cm9sbCwwLjA4ClVwc2lkZSxGcmVpZ2h0LDAuMDkKVXBzaWRlLEVuZXJneSwwLjA3ClVwc2lkZSxPdmVyaGVhZHMsMC4wNgo=", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"Case",type text},{"Account",type text},{"Growth", type number}}, "en-US"),
    Rates = if Table.RowCount(Typed) <> 18 or Table.RowCount(Table.Distinct(Typed, {"Account","Case"})) <> 18 or List.NonNullCount(Typed[Growth]) <> 18 or List.Min(Typed[Growth]) < -1 then error "Check growth rates" else Typed,
    Prior = Table.SelectRows(Ledger, each [FY] = "FY2026"),
    Paired = Table.NestedJoin(Prior, {"Account"}, Rates, {"Account"}, "Drivers", JoinKind.Inner),
    Expanded = Table.ExpandTableColumn(Paired, "Drivers", {"Case","Growth"}, {"Scenario","Growth"}),
    ForecastDate = Table.AddColumn(Expanded,"ForecastDate", each Date.AddYears([Date],1), type date),
    ForecastAmount = Table.AddColumn(ForecastDate, "Amount", each Number.Round([Actual] * (1 + [Growth]),2), Currency.Type),
    Result = Table.SelectColumns(ForecastAmount,{"ForecastDate","Month","Period","Department","Account","Type","Scenario","Growth","Amount"})
in
    if Table.RowCount(Result) = 864 then Result else error "One or more forecast assumptions are missing"
