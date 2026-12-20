# Optional Windows Excel step. Creates a NEW copy only after the query and DAX checks pass.
# No internet, administrator privileges or additional PowerShell modules are needed.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$original = Join-Path $PSScriptRoot 'Financial_Performance.xlsx'
$destination = Join-Path $PSScriptRoot 'Finance_With_Model.xlsx'
if (Test-Path -LiteralPath $destination) { throw 'Finance_With_Model.xlsx already exists. Move it before running again.' }
$query = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'FinanceData.pq') -Raw -Encoding UTF8
$measures = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'PowerPivot.dax') -Encoding UTF8
$excel = $null
$book = $null
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $true
    $book = $excel.Workbooks.Open($original, 0, $true)
    $excel.CalculateFull()
    if ($book.Worksheets.Item('Checks').Range('C21').Value2 -ne 0) { throw 'Fix workbook checks first.' }
    [void]$book.Queries.Add('FinanceData', $query)
    $model = $book.Model
    $model.Initialize()
    $con = 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=FinanceData;Extended Properties=""'
    $conn = $book.Connections.Add2('Query - FinanceData','Validated finance ledger', $con, 'SELECT * FROM [FinanceData]', 2, $true, $false)
    $conn.Refresh()
    $excel.CalculateUntilAsyncQueriesDone()
    $table = $model.ModelTables.Item('FinanceData')
    if ($table.RecordCount -ne 864) { throw "Expected 864 ledger records, received $($table.RecordCount)." }
    $count = 0
    foreach ($line in $measures) {
        if ([String]::IsNullOrWhiteSpace($line)) { continue }
        $pair = $line -split ' := ', 2
        $format = $model.ModelFormatWholeNumber
        if ($pair[0].EndsWith('%')) { $format = $model.ModelFormatPercentageNumber }
        [void]$model.ModelMeasures.Add($pair[0], $table, ('=' + $pair[1]), $format, 'Financial planning and analysis')
        $count += 1
    }
    if ($count -ne 13 -or $model.ModelMeasures.Count -lt 13) { throw 'The measure list is incomplete.' }
    $book.SaveAs($destination, 51)
    Write-Host "Created $destination with 864 records and 13 measures."
} finally {
    if ($null -ne $book) { $book.Close($false); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($book) }
    if ($null -ne $excel) { $excel.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel) }
}

