# ==============================================================================
# PIPELINE COMPLETO DE EJECUCIÓN (POWERSHELL) CON BITÁCORA AUTOMÁTICA
# ==============================================================================

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   PROYECTO: MINERÍA DE DATOS - SERIES DE TIEMPO DENGUE BOLIVIA       " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$sw = [System.Diagnostics.Stopwatch]::StartNew()
$status = "EXITOSO"
$notes = "Ejecución automatizada completa vía run_all.ps1"

$pythonExe = "python"
if (Test-Path "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe") {
    $pythonExe = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
}

$scripts = @(
    @{ Name = "00_auditoria_raw.R"; Desc = "[1/5] Auditoría de Datos Crudos" },
    @{ Name = "01_limpieza_etl.R"; Desc = "[2/5] Limpieza ETL y Fusión de Datasets" },
    @{ Name = "02_eda_stl.R"; Desc = "[3/5] Análisis Exploratorio, STL y CCF Clima" },
    @{ Name = "03_modelos_ts.R"; Desc = "[4/5] Competencia de Modelos TS (Test 24 meses)" },
    @{ Name = "04_pronostico_anual.R"; Desc = "[5/5] Pronósticos Multianuales y Tablas Anuales" }
)

foreach ($s in $scripts) {
    Write-Host "$($s.Desc)..." -ForegroundColor Yellow
    & Rscript "scripts/$($s.Name)"
    if ($LASTEXITCODE -ne 0) {
        $status = "FALLO"
        $notes = "Error en etapa $($s.Name)"
        Write-Host "Error al ejecutar $($s.Name)" -ForegroundColor Red
        $sw.Stop()
        & $pythonExe scripts/registrar_bitacora.py $sw.Elapsed.TotalSeconds $status $notes
        & $pythonExe dashboard/build_dashboard.py
        exit $LASTEXITCODE
    }
    Write-Host ""
}

$sw.Stop()
$totalSec = [math]::Round($sw.Elapsed.TotalSeconds, 1)

Write-Host "[6/6] Registrando ejecución en la bitácora y actualizando dashboard..." -ForegroundColor Yellow
& $pythonExe scripts/registrar_bitacora.py $totalSec $status $notes
& $pythonExe dashboard/build_dashboard.py
Write-Host ""

Write-Host "======================================================================" -ForegroundColor Green
Write-Host "   ¡PIPELINE COMPLETO EJECUTADO CON ÉXITO EN $totalSec SEGUNDOS!      " -ForegroundColor Green
Write-Host "   Abriendo el dashboard interactivo en tu navegador...               " -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green

Start-Process "dashboard/index.html"
