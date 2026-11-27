@echo off
chcp 65001 > nul
echo ======================================================================
echo    PROYECTO: MINERIA DE DATOS - SERIES DE TIEMPO DENGUE BOLIVIA
echo ======================================================================
echo.

set START_TIME=%TIME%

REM Detectar ejecutable Python con paquetes
set PYTHON_EXE=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_EXE="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

echo [1/5] Ejecutando Auditoría de Datos Crudos (scripts/00_auditoria_raw.R)...
Rscript scripts/00_auditoria_raw.R
if %ERRORLEVEL% NEQ 0 (
    echo Error en scripts/00_auditoria_raw.R
    %PYTHON_EXE% scripts/registrar_bitacora.py 0 "FALLO" "Fallo en 00_auditoria_raw.R"
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [2/5] Ejecutando Limpieza y Pipeline ETL (scripts/01_limpieza_etl.R)...
Rscript scripts/01_limpieza_etl.R
if %ERRORLEVEL% NEQ 0 (
    echo Error en scripts/01_limpieza_etl.R
    %PYTHON_EXE% scripts/registrar_bitacora.py 0 "FALLO" "Fallo en 01_limpieza_etl.R"
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [3/5] Ejecutando Análisis Exploratorio y STL (scripts/02_eda_stl.R)...
Rscript scripts/02_eda_stl.R
if %ERRORLEVEL% NEQ 0 (
    echo Error en scripts/02_eda_stl.R
    %PYTHON_EXE% scripts/registrar_bitacora.py 0 "FALLO" "Fallo en 02_eda_stl.R"
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [4/5] Ejecutando Competencia de Modelos TS (scripts/03_modelos_ts.R)...
Rscript scripts/03_modelos_ts.R
if %ERRORLEVEL% NEQ 0 (
    echo Error en scripts/03_modelos_ts.R
    %PYTHON_EXE% scripts/registrar_bitacora.py 0 "FALLO" "Fallo en 03_modelos_ts.R"
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [5/5] Ejecutando Pronóstico Multianual a 3 Años (scripts/04_pronostico_anual.R)...
Rscript scripts/04_pronostico_anual.R
if %ERRORLEVEL% NEQ 0 (
    echo Error en scripts/04_pronostico_anual.R
    %PYTHON_EXE% scripts/registrar_bitacora.py 0 "FALLO" "Fallo en 04_pronostico_anual.R"
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [6/6] Registrando ejecución en la bitácora y actualizando dashboard...
%PYTHON_EXE% scripts/registrar_bitacora.py 120 "EXITOSO" "Ejecución automatizada completa vía run_all.bat"
%PYTHON_EXE% dashboard/build_dashboard.py
echo.

echo ======================================================================
echo    ¡PIPELINE COMPLETO FINALIZADO CON ÉXITO!
echo    Abriendo dashboard interactivo en tu navegador...
echo ======================================================================
start dashboard/index.html
pause
