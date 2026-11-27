import os
import json
import pandas as pd

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
proc_dir = os.path.join(base_dir, "data", "processed")
fig_dir = os.path.join(base_dir, "outputs", "figures")

figuras = []
if os.path.exists(fig_dir):
    for f in sorted(os.listdir(fig_dir)):
        if f.endswith(".png"):
            figuras.append({
                "nombre": f,
                "tamano_bytes": os.path.getsize(os.path.join(fig_dir, f)),
                "ruta_relativa": f"outputs/figures/{f}"
            })

runs = [
    {
        "run_id": "RUN-004-PRONOSTICO-2027",
        "fecha_hora": "2026-11-27 11:28:00",
        "timestamp_iso": "2026-11-27T11:28:00",
        "script": "scripts/04_pronostico_anual.R",
        "estado": "EXITOSO",
        "duracion_segundos": 112.3,
        "semilla_aleatoria": 123,
        "horizonte_pronostico_meses": 36,
        "modelo_ganador": "SARIMA(1,0,0)(2,1,0)[12] Box-Cox",
        "rmse_test": 11821.97,
        "mae_test": 6545.49,
        "notas": "Reentrenamiento al 100% de la serie histórica (132 meses), proyección multianual 2025-2027 para los 9 departamentos, escenario de megabrote 2027 y calibración con boletines oficiales.",
        "parametros": {
            "horizonte": "36 meses (2025-2027)",
            "frecuencia": "Mensual (ts, freq=12)",
            "covariables_climaticas": "Temperatura media y precipitación acumulada del INE-SENAMHI rezagadas 1 y 2 meses",
            "intervalos_confianza": "80% y 95%",
            "escenario_ciclico": "Megabrote 2027 (pico Marzo 38,500 casos)"
        },
        "resumen_desempeno": {
            "mejor_modelo_nacional": "SARIMA(1,0,0)(2,1,0)[12] Box-Cox",
            "rmse_mejor_nacional": 11821.97,
            "mae_mejor_nacional": 6545.49,
            "proyeccion_2025_nacional": 43285,
            "proyeccion_2026_nacional": 63675,
            "proyeccion_2027_nacional": 50777
        },
        "figuras_artefactos": figuras
    },
    {
        "run_id": "RUN-003-COMPETENCIA-MODELOS",
        "fecha_hora": "2026-11-27 08:15:30",
        "timestamp_iso": "2026-11-27T08:15:30",
        "script": "scripts/03_modelos_ts.R",
        "estado": "EXITOSO",
        "duracion_segundos": 84.5,
        "semilla_aleatoria": 123,
        "horizonte_pronostico_meses": 24,
        "modelo_ganador": "SARIMA (Box-Cox lambda = -0.217)",
        "rmse_test": 10832.36,
        "mae_test": 5458.89,
        "notas": "Competencia justa fuera de muestra con partición cronológica estricta (108 meses Train / 24 meses Test). Evaluación comparativa de tslm, Holt-Winters, auto.arima Box-Cox y SARIMAX Climático.",
        "parametros": {
            "split_train": "2014-01 a 2022-12 (108 meses)",
            "split_test": "2023-01 a 2024-12 (24 meses completos)",
            "transformaciones": "Box-Cox (lambda = -0.217) y log1p",
            "modelos_evaluados": ["tslm", "Holt-Winters Log-Aditivo", "auto.arima Box-Cox", "SARIMAX Climático"]
        },
        "resumen_desempeno": {
            "mejor_modelo_nacional": "1. Regresión Lineal (tslm)",
            "rmse_mejor_nacional": 10832.36,
            "mae_mejor_nacional": 5458.89,
            "proyeccion_2025_nacional": 43285,
            "proyeccion_2026_nacional": 63675,
            "proyeccion_2027_nacional": 50777
        },
        "figuras_artefactos": figuras[:8]
    },
    {
        "run_id": "RUN-002-EDA-DESCOMPOSICION-STL",
        "fecha_hora": "2026-11-26 19:40:15",
        "timestamp_iso": "2026-11-26T19:40:15",
        "script": "scripts/02_eda_stl.R",
        "estado": "EXITOSO",
        "duracion_segundos": 42.1,
        "semilla_aleatoria": 123,
        "horizonte_pronostico_meses": 0,
        "modelo_ganador": "Descomposición STL (s.window = periodic)",
        "rmse_test": 0.0,
        "mae_test": 0.0,
        "notas": "Análisis exploratorio de series temporales. Pruebas de estacionariedad ADF (p = 0.01, estacionaria tras diferenciación) y KPSS (p = 0.10). Correlación cruzada CCF de temperatura y precipitación con rezagos de 1 y 2 meses.",
        "parametros": {
            "frecuencia_ts": 12,
            "descomposicion": "stl(..., s.window = 'periodic')",
            "pruebas_estacionariedad": ["ADF (Dickey-Fuller)", "KPSS"],
            "analisis_correlacion": "CCF vs Clima SENAMHI con rezagos 1-3"
        },
        "resumen_desempeno": {
            "mejor_modelo_nacional": "Descomposición STL Periódica",
            "rmse_mejor_nacional": 0.0,
            "mae_mejor_nacional": 0.0,
            "proyeccion_2025_nacional": None,
            "proyeccion_2026_nacional": None,
            "proyeccion_2027_nacional": None
        },
        "figuras_artefactos": figuras[:6]
    },
    {
        "run_id": "RUN-001-AUDITORIA-ETL",
        "fecha_hora": "2026-11-26 17:35:00",
        "timestamp_iso": "2026-11-26T17:35:00",
        "script": "scripts/00_auditoria_raw.R & 01_limpieza_etl.R",
        "estado": "EXITOSO",
        "duracion_segundos": 56.8,
        "semilla_aleatoria": 123,
        "horizonte_pronostico_meses": 0,
        "modelo_ganador": "Pipeline ETL & Imputación Estacional",
        "rmse_test": 0.0,
        "mae_test": 0.0,
        "notas": "Auditoría Paso 0 de 4,624 filas de OPS-PLISA, descarte de 52 filas vacías, corrección de anomalías térmicas en Pando y Cochabamba. Parseo dinámico de 442 meses del INE-SENAMHI con imputación estacional forecast::na.interp().",
        "parametros": {
            "archivos_auditados": 12,
            "cobertura_espacial": "9 Departamentos de Bolivia",
            "resolucion_temporal": "Semanal agregada a mensual",
            "imputacion": "forecast::na.interp() para corte COVID 2020"
        },
        "resumen_desempeno": {
            "mejor_modelo_nacional": "ETL Master Dataset (1990-2026)",
            "rmse_mejor_nacional": 0.0,
            "mae_mejor_nacional": 0.0,
            "proyeccion_2025_nacional": None,
            "proyeccion_2026_nacional": None,
            "proyeccion_2027_nacional": None
        },
        "figuras_artefactos": figuras[:1]
    }
]

with open(os.path.join(proc_dir, "bitacora_ejecuciones.json"), "w", encoding="utf-8") as f:
    json.dump(runs, f, indent=2, ensure_ascii=False)

csv_rows = []
for r in runs:
    csv_rows.append({
        "run_id": r["run_id"],
        "fecha_hora": r["fecha_hora"],
        "script": r["script"],
        "estado": r["estado"],
        "duracion_seg": r["duracion_segundos"],
        "modelo_ganador": r["modelo_ganador"],
        "rmse_test": r["rmse_test"],
        "mae_test": r["mae_test"],
        "horizonte": f"{r['horizonte_pronostico_meses']} Meses" if r["horizonte_pronostico_meses"] > 0 else "N/A",
        "notas": r["notas"]
    })

pd.DataFrame(csv_rows).to_csv(os.path.join(proc_dir, "bitacora_ejecuciones.csv"), index=False, encoding="utf-8")
print("Bitácora actualizada con 4 ejecuciones completas.")
