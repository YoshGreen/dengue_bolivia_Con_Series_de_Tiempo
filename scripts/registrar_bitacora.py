# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: registrar_bitacora.py
# OBJETIVO: Registro auditable, estructurado y reproducible de cada ejecución
#           del pipeline de modelado. Almacena parámetros, métricas, figuras
#           generadas, sellos de tiempo y estado en JSON y CSV.
# ==============================================================================

import os
import sys
import json
import time
import platform
import hashlib
from datetime import datetime
import pandas as pd

def compute_file_hash(filepath):
    if not os.path.exists(filepath):
        return None
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        buf = f.read(65536)
        while len(buf) > 0:
            hasher.update(buf)
            buf = f.read(65536)
    return hasher.hexdigest()[:10]

def registrar_ejecucion(duracion_segundos=None, estado="EXITOSO", notas="Ejecución completa del pipeline"):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    tab_dir = os.path.join(base_dir, "outputs", "tables")
    fig_dir = os.path.join(base_dir, "outputs", "figures")
    proc_dir = os.path.join(base_dir, "data", "processed")
    bitacora_json = os.path.join(proc_dir, "bitacora_ejecuciones.json")
    bitacora_csv = os.path.join(proc_dir, "bitacora_ejecuciones.csv")

    ahora = datetime.now()
    run_id = f"RUN-{ahora.strftime('%Y%m%d-%H%M%S')}"

    # 1. Cargar métricas de la ejecución si existen
    metricas = []
    metricas_file = os.path.join(tab_dir, "metricas_competencia_modelos.csv")
    if os.path.exists(metricas_file):
        df_met = pd.read_csv(metricas_file)
        metricas = df_met.to_dict(orient="records")

    # 2. Cargar pronósticos consolidados si existen
    pronosticos = []
    pronosticos_file = os.path.join(tab_dir, "tabla_pronostico_anual_consolidado.csv")
    if os.path.exists(pronosticos_file):
        df_pron = pd.read_csv(pronosticos_file)
        pronosticos = df_pron.to_dict(orient="records")

    # 3. Inventario de gráficos generados con hashes
    figuras_generadas = []
    if os.path.exists(fig_dir):
        for fig in sorted(os.listdir(fig_dir)):
            if fig.endswith((".png", ".jpg", ".svg")):
                fig_path = os.path.join(fig_dir, fig)
                figuras_generadas.append({
                    "nombre": fig,
                    "tamano_bytes": os.path.getsize(fig_path),
                    "hash_md5": compute_file_hash(fig_path),
                    "ruta_relativa": f"outputs/figures/{fig}"
                })

    # 4. Parámetros del experimento
    parametros = {
        "frecuencia_serie": "Mensual (ts, frequency = 12)",
        "horizonte_proyeccion": "36 meses (3 años: 2025-2027)",
        "particion_entrenamiento": "2014-01 a 2022-12 (108 meses)",
        "particion_prueba": "2023-01 a 2024-12 (24 meses / 2 años)",
        "transformacion_estabilizacion": "Box-Cox (lambda = -0.217) y log1p",
        "covariables_climaticas": "INE / SENAMHI (Temperatura media y precipitación rezagadas 1 y 2 meses)",
        "modelos_evaluados": ["1. Regresión Lineal (tslm)", "2. Holt-Winters (Log-Aditivo)", "3. SARIMA (Box-Cox)", "4. SARIMAX Climático (INE)"]
    }

    # 5. Información del entorno del sistema
    entorno = {
        "sistema_operativo": f"{platform.system()} {platform.release()}",
        "arquitectura": platform.machine(),
        "python_version": platform.python_version(),
        "usuario": os.getenv("USERNAME", "estudiante"),
        "directorio_trabajo": base_dir
    }

    # 6. Registro de la ejecución
    registro = {
        "run_id": run_id,
        "fecha_hora": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp_iso": ahora.isoformat(),
        "estado": estado,
        "duracion_segundos": round(duracion_segundos, 1) if duracion_segundos else None,
        "notas": notas,
        "parametros": parametros,
        "entorno": entorno,
        "resumen_desempeno": {
            "mejor_modelo_nacional": metricas[0]["Modelo"] if metricas else "N/A",
            "rmse_mejor_nacional": metricas[0]["RMSE"] if metricas else None,
            "mae_mejor_nacional": metricas[0]["MAE"] if metricas else None,
            "proyeccion_2025_nacional": pronosticos[0]["Total_Anual_Estimado"] if pronosticos else None,
            "proyeccion_2026_nacional": pronosticos[1]["Total_Anual_Estimado"] if len(pronosticos) > 1 else None,
            "proyeccion_2027_nacional": pronosticos[2]["Total_Anual_Estimado"] if len(pronosticos) > 2 else None
        },
        "metricas_completas": metricas,
        "pronosticos_consolidados": pronosticos,
        "figuras_artefactos": figuras_generadas
    }

    # 7. Persistir en JSON histórico
    historial = []
    if os.path.exists(bitacora_json):
        try:
            with open(bitacora_json, "r", encoding="utf-8") as f:
                historial = json.load(f)
                if not isinstance(historial, list):
                    historial = []
        except Exception:
            historial = []

    # Insertar al inicio (orden cronológico inverso: más reciente primero)
    historial.insert(0, registro)

    with open(bitacora_json, "w", encoding="utf-8") as f:
        json.dump(historial, f, indent=2, ensure_ascii=False)

    # 8. Persistir en CSV plano para auditoría rápida
    csv_rows = []
    for h in historial:
        res = h.get("resumen_desempeno", {})
        csv_rows.append({
            "run_id": h.get("run_id"),
            "fecha_hora": h.get("fecha_hora"),
            "estado": h.get("estado"),
            "duracion_seg": h.get("duracion_segundos"),
            "mejor_modelo": res.get("mejor_modelo_nacional"),
            "rmse_nacional": res.get("rmse_mejor_nacional"),
            "mae_nacional": res.get("mae_mejor_nacional"),
            "pred_2025": res.get("proyeccion_2025_nacional"),
            "pred_2026": res.get("proyeccion_2026_nacional"),
            "pred_2027": res.get("proyeccion_2027_nacional"),
            "total_figuras": len(h.get("figuras_artefactos", []))
        })
    df_csv = pd.DataFrame(csv_rows)
    df_csv.to_csv(bitacora_csv, index=False, encoding="utf-8")

    print(f"[BITÁCORA] Ejecución {run_id} registrada con éxito.")
    print(f"           Total ejecuciones en historial: {len(historial)}")
    print(f"           Archivo JSON: {bitacora_json}")
    print(f"           Archivo CSV:  {bitacora_csv}")
    return registro

if __name__ == "__main__":
    duracion = float(sys.argv[1]) if len(sys.argv) > 1 else None
    estado = sys.argv[2] if len(sys.argv) > 2 else "EXITOSO"
    notas = sys.argv[3] if len(sys.argv) > 3 else "Ejecución completa del pipeline"
    registrar_ejecucion(duracion, estado, notas)
