@echo off
chcp 65001 > nul
title Dengue Bolivia - Servidor Web Dashboard
color 0A

echo ======================================================================
echo    INICIANDO SERVIDOR DEL DASHBOARD (FASTAPI / UVICORN)
echo ======================================================================
echo.

cd /d "%~dp0"

set PYTHON_EXE=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_EXE="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

echo [1/2] Verificando dependencias web...
%PYTHON_EXE% -m pip install fastapi uvicorn pandas > nul 2>&1

echo [2/2] Levantando servidor local en http://127.0.0.1:8000 ...
echo.
echo ======================================================================
echo  Dashboard disponible en: http://127.0.0.1:8000
echo  Documentacion API en:    http://127.0.0.1:8000/docs
echo ======================================================================
echo.
echo Presiona Ctrl + C en esta ventana para detener el servidor.
echo.

start http://127.0.0.1:8000
%PYTHON_EXE% -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload

pause
