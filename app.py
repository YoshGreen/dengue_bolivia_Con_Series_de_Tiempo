# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# ARCHIVO: app.py
# DESCRIPCIÓN: Servidor web de producción FastAPI para despliegue en Render (o local).
#              Sirve el Dashboard interactivo, endpoints API de la Bitácora y métricas,
#              y acceso a figuras y reporte académico PDF.
# ==============================================================================

import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd

app = FastAPI(
    title="Dengue Bolivia Time Series API & Dashboard",
    description="Sistema de Minería de Datos, Modelado de Series Temporales y Bitácora de Ejecución",
    version="1.0.0"
)

# Permitir CORS para consultas abiertas
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
REPORT_DIR = os.path.join(BASE_DIR, "report")
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
DATA_ROOT_DIR = os.path.join(BASE_DIR, "data")

# Montar carpetas estáticas para figuras, reportes, datos y assets
if os.path.exists(OUTPUTS_DIR):
    app.mount("/outputs", StaticFiles(directory=OUTPUTS_DIR), name="outputs")

if os.path.exists(REPORT_DIR):
    app.mount("/report", StaticFiles(directory=REPORT_DIR), name="report")

if os.path.exists(DATA_ROOT_DIR):
    app.mount("/data", StaticFiles(directory=DATA_ROOT_DIR), name="data")

if os.path.exists(DASHBOARD_DIR):
    app.mount("/dashboard", StaticFiles(directory=DASHBOARD_DIR, html=True), name="dashboard")


@app.get("/", include_in_schema=False)
def root():
    """Redirige automáticamente la raíz al Dashboard interactivo."""
    index_file = os.path.join(DASHBOARD_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Dengue Bolivia TS API is running. Dashboard not found."}


@app.get("/health", tags=["Salud"])
def health():
    """Verifica el estado del servicio."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "project": "Minería de Datos - Dengue Bolivia",
        "version": "1.0.0"
    }


@app.get("/api/bitacora", tags=["Bitácora"])
def get_bitacora():
    """Retorna el historial completo de ejecuciones registradas en la bitácora."""
    bitacora_path = os.path.join(DATA_DIR, "bitacora_ejecuciones.json")
    if not os.path.exists(bitacora_path):
        return {"total_ejecuciones": 0, "runs": []}
    
    try:
        with open(bitacora_path, "r", encoding="utf-8") as f:
            runs = json.load(f)
        return {
            "total_ejecuciones": len(runs),
            "ultima_actualizacion": runs[-1].get("timestamp_inicio") if runs else None,
            "runs": runs
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al leer la bitácora: {str(e)}")


@app.get("/api/metricas", tags=["Modelos"])
def get_metricas():
    """Retorna las métricas de evaluación de la competencia de modelos sobre el conjunto de test."""
    metricas_path = os.path.join(OUTPUTS_DIR, "tables", "metricas_competencia_modelos.csv")
    if not os.path.exists(metricas_path):
        raise HTTPException(status_code=404, detail="Archivo de métricas no encontrado.")
    
    df = pd.read_csv(metricas_path).fillna('')
    return df.to_dict(orient="records")


@app.get("/api/pronostico", tags=["Pronósticos"])
def get_pronostico_anual():
    """Retorna la tabla de pronóstico anual consolidado (2025-2027)."""
    pron_path = os.path.join(OUTPUTS_DIR, "tables", "tabla_pronostico_anual_consolidado.csv")
    if not os.path.exists(pron_path):
        raise HTTPException(status_code=404, detail="Archivo de pronóstico anual no encontrado.")
    
    df = pd.read_csv(pron_path).fillna('')
    return df.to_dict(orient="records")


@app.get("/api/auditoria", tags=["Auditoría"])
def get_auditoria():
    """Retorna el resumen de auditoría de los datos crudos."""
    aud_path = os.path.join(OUTPUTS_DIR, "tables", "auditoria_raw_summary.csv")
    if not os.path.exists(aud_path):
        raise HTTPException(status_code=404, detail="Archivo de auditoría no encontrado.")
    
    df = pd.read_csv(aud_path).fillna('')
    return df.to_dict(orient="records")


@app.get("/descargar/reporte", tags=["Descargas"])
def descargar_reporte_pdf():
    """Permite descargar el informe académico completo en formato PDF."""
    pdf_path = os.path.join(REPORT_DIR, "informe_series_tiempo_dengue_bolivia.pdf")
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="El PDF del informe aún no ha sido compilado.")
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename="Informe_Series_Tiempo_Dengue_Bolivia_Catedra.pdf"
    )


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    print(f"Iniciando servidor local en http://localhost:{port}")
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
