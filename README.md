# Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia (2014–2027)

> **Pipeline reproducible de series temporales en R, análisis STL, comparación de modelos, pronósticos SARIMA Box-Cox 2025–2027, dashboard interactivo e informe académico.**

---

### Aviso Institucional / Académico
> Este repositorio constituye un proyecto de investigación científica y docencia desarrollado para la cátedra de **Minería de Datos**. Las proyecciones, alertas y escenarios simulados tienen propósito estrictamente académico y metodológico, y **no representan comunicaciones oficiales ni alertas sanitarias emitidas por el Ministerio de Salud y Deportes ni los SEDES departamentales del Estado Plurinacional de Bolivia**.

---

## 1. Resumen Ejecutivo del Proyecto

Este repositorio contiene la solución completa de minería de datos aplicada al análisis y modelado temporal de la transmisión del **dengue en Bolivia** (*Aedes aegypti*). El proyecto sigue principios rigurosos de reproducibilidad, validación cronológica fuera de muestra sin fuga de información (out-of-sample testing) y contraste honesto frente a líneas base estacionales.

### Hallazgos Principales:
1. **Serie nacional y cobertura regional:** 132 meses nacionales consolidados (enero de 2014 a diciembre de 2024), con **455,129 casos**. El CSV procesado suma **282,255 casos para Santa Cruz (62.02%)**; incluye **36,792 casos estimados** entre octubre de 2023 y diciembre de 2024, calculados con la proporción histórica 0.6202 porque OpenDengue no aporta observaciones departamentales compatibles para ese tramo. No se debe interpretar ese tramo como observado ni usarlo como validación regional observada.
2. **Ciclicidad y Estacionalidad ($s=12$):** La descomposición STL confirma una fuerte fuerza estacional ($F_s = 0.887$) con picos estivales concentrados entre **Enero y Abril** y valles secos de invierno entre Junio y Septiembre.
3. **Estratificación por Incidencia Per Cápita:** Beni (9,510 / 100k hab.) y Pando (9,003 / 100k hab.) superan a Santa Cruz (7,166 / 100k hab.) en incidencia acumulada relativa. La cifra agregada de Santa Cruz incluye el tramo estimado descrito arriba.
4. **Pronóstico y datos observados:** el periodo observado de modelado es enero de 2014–diciembre de 2024 (132 meses); el horizonte 2025–2027 es un pronóstico generado con corte a diciembre de 2024. Los boletines semanales de 2025/2026 informan casos confirmados por laboratorio y tienen fechas de corte parciales; no son directamente comparables con los casos notificados totales del modelo. No se presentan como validación cuantitativa sin armonizar definición, cobertura temporal y un factor de expansión sustentado y fechado.

---

## 2. Estructura del Repositorio

```text
dengue_bolivia_Con_Series_de_Tiempo/
├── data/
│   ├── raw/                 # Datos crudos inmutables (Zenodo, OPS-PLISA, INE-SENAMHI)
│   └── processed/           # Datasets maestros y bitácora auditable:
│       ├── dengue_mensual_bolivia.csv     # Serie mensual 2014-2024 unificada
│       ├── clima_ine_mensual.csv          # Temperatura y lluvia 10 ciudades (1990-2026)
│       ├── master_dataset_ts.csv          # Dataset maestro con rezagos temporales (lags 1-3)
│       ├── bitacora_ejecuciones.json      # Registro persistente de corridas del pipeline
│       └── bitacora_ejecuciones.csv       # Tabla de bitácora con firmas SHA-256
├── scripts/
│   ├── 00_auditoria_raw.R       # Auditoría exhaustiva e inventario de calidad (Paso 0)
│   ├── 01_limpieza_etl.R        # ETL, corrección de anomalías e imputación estacional
│   ├── 02_eda_stl.R             # Análisis exploratorio, STL, ADF/KPSS y correlación CCF
│   ├── 03_modelos_ts.R          # Train/Test cronológico (24 meses), snaive, tslm, HW, SARIMA, SARIMAX
│   ├── 04_pronostico_anual.R    # Reentrenamiento 100%, simulación bootstrap (2,000 réplicas)
│   └── populate_bitacora.py     # Generador automatizado de bitácora con hashes SHA-256
├── outputs/
│   ├── figures/                 # 11 gráficos en alta resolución (300 dpi)
│   └── tables/                  # Tablas exportadas de métricas, auditoría y pronóstico:
│       ├── auditoria_raw_summary.csv
│       ├── metricas_competencia_modelos.csv
│       ├── predicciones_test_comparativa.csv
│       ├── tabla_pronostico_anual_consolidado.csv
│       └── pronostico_mensual_detallado.csv
├── dashboard/
│   ├── index.html               # Dashboard interactivo completo (cero emojis, menú lateral)
│   ├── data_bundle.json         # Bundle consolidado de series y metadatos
│   ├── build_rich_dashboard.py  # Ensamblador del bundle de datos enriquecido
│   ├── generate_index_html.py   # Renderizador del HTML autónomo
│   └── build_dashboard.py       # Orquestador de compilación del dashboard
├── report/
│   ├── informe_series_tiempo_dengue_bolivia.tex # Manuscrito formal en LaTeX
│   └── informe_series_tiempo_dengue_bolivia.pdf # PDF compilado de entrega académica
├── app.py                       # Servidor de producción FastAPI para despliegue en Render
└── requirements.txt             # Dependencias de Python para servidor y compilación
```

---

## 3. Tabla Consolidada de Pronóstico Anual (2025–2027)

> **Nota Metodológica:** Los intervalos de predicción al 95% para los totales anuales no se obtienen sumando directamente los cuantiles mensuales (lo cual asumiría erróneamente correlación perfecta intermensual), sino mediante **simulación de Monte Carlo de 2,000 trayectorias bootstrap completas** agregadas anualmente. La transformación log-Box-Cox ($\lambda = 0.000$) con corrección de sesgo (`biasadj = TRUE`) garantiza cotas no negativas y límites biológicamente plausibles.

| Año | Ámbito Espacial | Total Estimado | Promedio Mensual | Mes Pico | Casos Mes Pico | IC Inferior 95% | IC Superior 95% | Proyección SARIMAX |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2025** | Bolivia (Total Nacional) | **30,454** | 2,538 | Marzo | 6,315 | 9,027 | 80,677 | 46,680 |
| **2026** | Bolivia (Total Nacional) | **36,753** | 3,063 | Marzo | 7,971 | 6,738 | 118,590 | 66,102 |
| **2027** | Bolivia (Total Nacional) | **41,000** | 3,417 | Marzo | 8,762 | 7,765 | 152,535 | 80,126 |
| **2025** | Santa Cruz (Foco Regional) | **8,998** | 750 | Diciembre | 1,356 | 1,445 | 43,699 | 10,686 |
| **2026** | Santa Cruz (Foco Regional) | **25,772** | 2,148 | Marzo | 5,065 | 3,368 | 139,812 | 10,819 |
| **2027** | Santa Cruz (Foco Regional) | **22,348** | 1,862 | Febrero | 4,488 | 2,453 | 147,387 | 10,839 |

---

## 4. Desempeño Comparativo de Modelos sobre Test

La serie nacional cubre enero de 2014–diciembre de 2024 (N=132 meses). El entrenamiento comprende 2014–2022. Bolivia se evalúa en enero de 2023–diciembre de 2024 (24 meses); Santa Cruz solo en enero–septiembre de 2023 (9 meses observados), antes del tramo regional estimado. Por usar ventanas distintas, las métricas de ambas series no son directamente comparables. Las predicciones 2025–2027 se generaron reentrenando con los 132 meses nacionales; la serie regional de pronóstico incluye el tramo estimado y debe interpretarse con cautela.

| Ámbito | Modelo | RMSE | MAE | MAPE (%) | Ljung-Box ($p$) | AICc | Diagnóstico y Selección |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **Nacional** | **3. SARIMA Box-Cox** | **9,211.04** | **4,885.62** | 53.48% | **0.7121** | **-235.8** | **Modelo Ganador Estocástico:** Menor RMSE y MAE nacional, varianza estabilizada y residuos ruido blanco. |
| **Nacional** | **1. Regresión Lineal (`tslm`)** | 11,062.66 | 5,408.40 | **38.99%** | $<10^{-14}$ | 2,170.3 | Ajusta tendencia pero viola supuestos de independencia serial (Ljung-Box $p \approx 0$). |
| **Nacional** | **4. SARIMAX Climático** | 12,119.10 | 6,183.70 | 45.92% | 0.9423 | -262.3 | Residuos blancos; penalizado por pronóstico exógeno invariable de clima. |
| **Nacional** | **0. Seasonal Naïve (Baseline)** | 13,116.15 | 6,941.08 | 58.48% | $0.0000$ | N/A | Línea base estacional de referencia ingenua. |
| **Nacional** | **2. Holt-Winters (Log)** | 39,185.57 | 26,835.49 | 1068.71% | N/A | N/A | Sensible a explosión en picos no lineales post-inversión. |
| **Santa Cruz**| **1. Regresión Lineal (`tslm`)** | **13,659.14** | **9,156.61** | 59.98% | $<10^{-10}$ | 2,118.9 | Menor RMSE empírico en 9 meses observados, pero con fuerte autocorrelación residual. |
| **Santa Cruz**| **3. SARIMA Box-Cox** | 14,803.89 | 9,948.57 | 78.59% | **0.9837** | **-87.1** | **Modelo Seleccionado:** Residuos compatibles con ruido blanco ($p = 0.9837$) y capacidad de extrapolación válida. |
| **Santa Cruz**| **2. Holt-Winters (Log)** | 14,897.02 | 10,712.02 | 272.99% | N/A | N/A | Evaluación enero–septiembre de 2023. |
| **Santa Cruz**| **4. SARIMAX Climático** | 15,610.94 | 10,505.20 | 71.01% | 0.1800 | -94.6 | Covariables climáticas locales (Trompillo). |
| **Santa Cruz**| **0. Seasonal Naïve (Baseline)** | 15,909.96 | 10,758.33 | 80.14% | $0.0000$ | N/A | Línea base regional en los mismos 9 meses observados. |

---

## 5. Instrucciones de Reproducción y Despliegue

### Ejecución Local en R:
```powershell
# 1. Auditoría inicial de datos crudos
Rscript scripts/00_auditoria_raw.R

# 2. Pipeline ETL y consolidación del Dataset Maestro
Rscript scripts/01_limpieza_etl.R

# 3. Análisis exploratorio, descomposición STL y correlaciones cruzadas
Rscript scripts/02_eda_stl.R

# 4. Competencia de modelos en partición cronológica de prueba
Rscript scripts/03_modelos_ts.R

# 5. Reentrenamiento al 100% e intervalos simulados bootstrap
Rscript scripts/04_pronostico_anual.R

# 6. Actualización de bitácora reproducible
python scripts/populate_bitacora.py

# 7. Compilación del Dashboard web interactivo
python dashboard/build_dashboard.py
```

### Ejecutar el Servidor Web Local (FastAPI):
```powershell
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```
Abre en tu navegador:
- Dashboard: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger API Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Endpoint Bitácora: [http://127.0.0.1:8000/api/bitacora](http://127.0.0.1:8000/api/bitacora)

### Despliegue en la Nube (Render.com):
El proyecto está configurado para desplegarse de manera directa en **Render**:
1. Entra a [render.com](https://render.com) e inicia sesión con tu cuenta de GitHub.
2. Selecciona **New +** > **Web Service**.
3. Elige tu repositorio: `YoshGreen/dengue_bolivia_Con_Series_de_Tiempo`.
4. Configura:
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt && python dashboard/build_dashboard.py`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Plan:** `Free`
5. Haz clic en **Create Web Service**.

---

## 6. Referencias y Fuentes de Datos

1. **Dataset Zenodo:** Cabrera, R., et al. (2024). *Dataset epidemiológico mensual y semanal del dengue en Bolivia (2014–2023)*. Zenodo. DOI: [10.5281/zenodo.11120930](https://doi.org/10.5281/zenodo.11120930).
2. **Artículo Científico:** Cabrera, R., et al. (2025). *Análisis espacio-temporal de la transmisión del dengue en Bolivia*. Gaceta Médica Boliviana, 48(2):115–131.
3. **Plataforma OpenDengue:** Clarke, J., et al. (2024). *OpenDengue: data from the OpenDengue database*. Scientific Data, 11(1):345.
4. **Metodología de Pronóstico:** Hyndman, R. J., & Athanasopoulos, G. (2018). *Forecasting: principles and practice* (2nd ed.). OTexts: Melbourne, Australia.
5. **Estadísticas Meteorológicas:** Instituto Nacional de Estadística (INE) & SENAMHI (2026). *Temperatura Media y Precipitación Acumulada por Ciudades Capitales (1990–2026)*. La Paz, Bolivia.
6. **Boletines Epidemiológicos Oficiales:** Organización Panamericana de la Salud (OPS/OMS) & Ministerio de Salud y Deportes del Estado Plurinacional de Bolivia. Plataforma PLISA (2024–2026).
