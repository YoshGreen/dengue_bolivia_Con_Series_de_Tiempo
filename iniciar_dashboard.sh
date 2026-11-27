#!/bin/bash
echo "======================================================================"
echo "   INICIANDO SERVIDOR DEL DASHBOARD (FASTAPI / UVICORN)"
echo "======================================================================"
echo ""

cd "$(dirname "$0")"

PYTHON_BIN="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_BIN="python"
fi

echo "[1/2] Verificando dependencias web..."
$PYTHON_BIN -m pip install fastapi uvicorn pandas > /dev/null 2>&1

echo "[2/2] Levantando servidor local en http://127.0.0.1:8000 ..."
echo ""
echo "======================================================================"
echo " Dashboard disponible en: http://127.0.0.1:8000"
echo " Documentacion API en:    http://127.0.0.1:8000/docs"
echo "======================================================================"
echo ""
echo "Presiona Ctrl + C para detener el servidor."
echo ""

if which xdg-open > /dev/null; then
  xdg-open http://127.0.0.1:8000 &
elif which open > /dev/null; then
  open http://127.0.0.1:8000 &
fi

$PYTHON_BIN -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
