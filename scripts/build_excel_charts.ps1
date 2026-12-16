$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$docsDir = Join-Path $root "docs"
New-Item -ItemType Directory -Force -Path $docsDir | Out-Null

$xlsxPath = Join-Path $docsDir "PyOntoTutor_Charts.xlsx"
if (Test-Path $xlsxPath) { Remove-Item $xlsxPath -Force }

function Set-Cell($ws, [int]$row, [int]$col, $val) {
    $cell = $ws.Cells.Item($row, $col)
    if ($val -is [string]) {
        $cell.Formula = $val
    } else {
        $cell.Formula = [string]$val
    }
}

$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false

try {
    $wb = $excel.Workbooks.Add()

    # ---------------------------------------------------------
    # Sheet 1: Gantt_Chart
    # ---------------------------------------------------------
    $ws1 = $wb.Worksheets.Item(1)
    $ws1.Name = "Gantt_Chart"

    $ganttData = @(
        ,@("Stage", "Start", "Duration")
        ,@("1. Scoping & Literature Review (9 ITSs)", 0.0, 1.0)
        ,@("2. OWL 2, FastAPI, UI & 7 Pytest Checks", 1.0, 1.5)
        ,@("3. Protege 5.6.9 & HermiT Verification", 2.5, 1.0)
        ,@("4. Docker Build & Browser Console Check", 3.5, 1.0)
        ,@("5. Nielsen Heuristic Usability Review", 4.5, 1.0)
        ,@("6. Final Report & Portfolio Zip QA", 5.5, 1.0)
    )

    for ($r = 0; $r -lt $ganttData.Count; $r++) {
        for ($c = 0; $c -lt 3; $c++) {
            Set-Cell $ws1 ($r + 1) ($c + 1) $ganttData[$r][$c]
        }
    }
    $ws1.Range("A1:C1").Font.Bold = $true
    $ws1.Columns.Item("A").ColumnWidth = 38
    $ws1.Columns.Item("B:C").ColumnWidth = 11

    # Add xlBarStacked (58)
    $chartObj1 = $ws1.ChartObjects().Add(360, 15, 640, 320)
    $chart1 = $chartObj1.Chart
    $chart1.ChartType = 58
    $chart1.SetSourceData($ws1.Range("A1:C7"))
    $chart1.HasLegend = $false
    $chart1.HasTitle = $true
    $chart1.ChartTitle.Text = "COM7032M Individual Execution Sequence (Completed 1 Dec 2026)"
    $chart1.ChartTitle.Font.Size = 11.5
    $chart1.ChartTitle.Font.Bold = $true

    # Hide 'Start' series (Series 1)
    $sStart = $chart1.SeriesCollection(1)
    $sStart.Format.Fill.Visible = 0
    $sStart.Format.Line.Visible = 0

    # Style 'Duration' series (Series 2)
    $sDur = $chart1.SeriesCollection(2)
    $sDur.Format.Fill.ForeColor.RGB = 0xE5464F
    $sDur.HasDataLabels = $true
    for ($i = 1; $i -le 6; $i++) {
        $pt = $sDur.Points($i)
        $pt.DataLabel.Text = "Completed"
        $pt.DataLabel.Font.Size = 9
        $pt.DataLabel.Font.Bold = $true
    }

    # Reverse categories so Stage 1 is at top
    $catAxis = $chart1.Axes(1)
    $catAxis.ReversePlotOrder = $true
    $catAxis.TickLabels.Font.Size = 9.5

    $valAxis = $chart1.Axes(2)
    $valAxis.MinimumScale = 0
    $valAxis.MaximumScale = 7.5
    $valAxis.MajorUnit = 1
    $valAxis.HasTitle = $true
    $valAxis.AxisTitle.Text = "Execution Stage Units (Completed 1 December 2026)"
    $valAxis.AxisTitle.Font.Size = 9.5

    $chart1.Export((Join-Path $docsDir "excel_gantt_chart.png"), "PNG") | Out-Null

    # ---------------------------------------------------------
    # Sheet 2: Evaluation_Charts
    # ---------------------------------------------------------
    $ws2 = $wb.Worksheets.Add([System.Reflection.Missing]::Value, $ws1)
    $ws2.Name = "Evaluation_Charts"

    $latData = @(
        ,@("Endpoint", "Avg Latency (ms)")
        ,@("GET /api/health", 1.55)
        ,@("GET /api/topics", 0.93)
        ,@("GET /api/topics/{id}/items", 0.94)
        ,@("POST /api/submit (Misconception)", 2.10)
        ,@("POST /api/hint (Progressive)", 1.78)
        ,@("GET /api/ontology/summary (SPARQL)", 1.49)
    )
    for ($r = 0; $r -lt $latData.Count; $r++) {
        Set-Cell $ws2 ($r + 1) 1 $latData[$r][0]
        Set-Cell $ws2 ($r + 1) 2 $latData[$r][1]
    }

    $ontoData = @(
        ,@("Ontology Element", "Count")
        ,@("Classes", 32)
        ,@("Object Props", 9)
        ,@("Data Props", 16)
        ,@("Topics", 6)
        ,@("Misconceptions", 12)
        ,@("Items", 18)
    )
    for ($r = 0; $r -lt $ontoData.Count; $r++) {
        Set-Cell $ws2 ($r + 1) 4 $ontoData[$r][0]
        Set-Cell $ws2 ($r + 1) 5 $ontoData[$r][1]
    }

    $ws2.Range("A1:B1,D1:E1").Font.Bold = $true
    $ws2.Columns.Item("A").ColumnWidth = 34
    $ws2.Columns.Item("B").ColumnWidth = 16
    $ws2.Columns.Item("D").ColumnWidth = 20
    $ws2.Columns.Item("E").ColumnWidth = 12

    # Chart 2A: Latency (xlBarClustered = 57)
    $chartObj2 = $ws2.ChartObjects().Add(20, 150, 490, 300)
    $chart2 = $chartObj2.Chart
    $chart2.ChartType = 57
    $chart2.SetSourceData($ws2.Range("A1:B7"))
    $chart2.HasLegend = $false
    $chart2.HasTitle = $true
    $chart2.ChartTitle.Text = "Measured API & Ontology Query Latency (ms)"
    $chart2.ChartTitle.Font.Size = 11.5
    $chart2.ChartTitle.Font.Bold = $true
    $chart2.SeriesCollection(1).Format.Fill.ForeColor.RGB = 0xF16663
    $chart2.SeriesCollection(1).HasDataLabels = $true
    $chart2.Axes(2).HasTitle = $true
    $chart2.Axes(2).AxisTitle.Text = "Average Response Latency (ms)"
    $chart2.Export((Join-Path $docsDir "excel_latency_chart.png"), "PNG") | Out-Null

    # Chart 2B: Ontology Coverage (xlColumnClustered = 51)
    $chartObj3 = $ws2.ChartObjects().Add(530, 150, 470, 300)
    $chart3 = $chartObj3.Chart
    $chart3.ChartType = 51
    $chart3.SetSourceData($ws2.Range("D1:E7"))
    $chart3.HasLegend = $false
    $chart3.HasTitle = $true
    $chart3.ChartTitle.Text = "OWL 2 Ontology Structural Coverage"
    $chart3.ChartTitle.Font.Size = 11.5
    $chart3.ChartTitle.Font.Bold = $true
    $chart3.SeriesCollection(1).Format.Fill.ForeColor.RGB = 0xE9A50E
    $chart3.SeriesCollection(1).HasDataLabels = $true
    $chart3.Axes(2).HasTitle = $true
    $chart3.Axes(2).AxisTitle.Text = "Count in OWL Knowledge Base"
    $chart3.Export((Join-Path $docsDir "excel_ontology_chart.png"), "PNG") | Out-Null

    $wb.SaveAs($xlsxPath, 51)
    $wb.Close($false)
    Write-Output "Saved Excel workbook and exported PNGs to $docsDir"
}
finally {
    $excel.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
}
