# Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia (2014–2027)

> **Pipeline Integral de Series Temporales en R, Descomposición STL, Modelado Comparativo (Línea Base Estacional, Regresión Lineal, Holt-Winters, SARIMA Log-Estabilizado, SARIMAX Climático), Validación Ex-Post (2025–2026), Dashboard Interactivo y Reporte Académico en LaTeX.**

---

### Aviso Institucional / Académico
> Este repositorio constituye un proyecto de investigación científica y docencia desarrollado para la cátedra de **Minería de Datos**. Las proyecciones, alertas y escenarios simulados tienen propósito estrictamente académico y metodológico, y **no representan comunicaciones oficiales ni alertas sanitarias emitidas por el Ministerio de Salud y Deportes ni los SEDES departamentales del Estado Plurinacional de Bolivia**.

---

## 1. Resumen Ejecutivo del Proyecto

Este repositorio contiene la solución completa de minería de datos aplicada al análisis y modelado temporal de la transmisión del **dengue en Bolivia** (*Aedes aegypti*). El proyecto sigue principios rigurosos de reproducibilidad, validación cronológica fuera de muestra sin fuga de información (out-of-sample testing) y contraste honesto frente a líneas base estacionales.

### Hallazgos Principales:
1. **Unificación Histórica Consolidada:** 132 meses continuos analizados (Enero 2014 a Diciembre 2024), acumulando **455,129 casos notificados** a nivel nacional (395,805 en el periodo 2014–2023 previo a la consolidación de 2024).
2. **Ciclicidad y Estacionalidad ($s=12$):** La descomposición STL confirma una fuerte fuerza estacional ($F_s = 0.887$) con picos estivales concentrados entre **Enero y Abril** y valles secos de invierno entre Junio y Septiembre.
3. **Estratificación por Incidencia Per Cápita:** Al evaluar la tasa de incidencia acumulada por 100,000 habitantes, los departamentos amazónicos de **Beni (9,510 / 100k hab.)** y **Pando (9,003 / 100k hab.)** superan a **Santa Cruz (7,166 / 100k hab.)** en vulnerabilidad relativa per cápita, aunque Santa Cruz concentra el mayor volumen absoluto (62.02% del total nacional).
4. **Validación Prospectiva Ex-Post (2025–2026 vs. OPS):**
   - **Año 2025:** Pronóstico puntual del modelo: **35,790 casos** (IC 95%: 11,088 – 88,084). El reporte oficial de la OPS/PLISA registró 29,375 casos notificados a la SE 33 (cierre anual estimado en ~33,000), situándose dentro del intervalo proyectado.
   - **Año 2026:** Pronóstico puntual del modelo: **46,648 casos** (IC 95%: 7,653 – 164,464). A la semana epidemiológica 16 de 2026, la OPS registró 45,311 casos en Bolivia, confirmando la reactivación temprana proyectada por el modelo.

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
| **2025** | Bolivia (Total Nacional) | **35,790** | 2,982 | Marzo | 7,304 | 11,088 | 88,084 | 47,180 |
| **2026** | Bolivia (Total Nacional) | **46,648** | 3,887 | Marzo | 9,986 | 7,653 | 164,464 | 60,932 |
| **2027** | Bolivia (Total Nacional) | **48,432** | 4,036 | Marzo | 10,539 | 8,113 | 183,633 | 69,031 |
| **2025** | Santa Cruz (Foco Regional) | **29,821** | 2,485 | Marzo | 6,785 | 5,566 | 140,285 | 31,312 |
| **2026** | Santa Cruz (Foco Regional) | **22,418** | 1,868 | Marzo | 4,796 | 2,232 | 170,534 | 23,539 |
| **2027** | Santa Cruz (Foco Regional) | **22,235** | 1,853 | Marzo | 4,747 | 2,011 | 136,352 | 23,347 |

---

## 4. Desempeño Comparativo de Modelos sobre Test (2023–2024 = 24 meses)

La evaluación fuera de muestra se ejecutó sobre la ventana de prueba de 24 meses que contiene el histórico megabrote de 2023 (41,128 casos en febrero a nivel nacional).

| Ámbito | Modelo | RMSE | MAE | MAPE (%) | Ljung-Box ($p$) | AICc | Diagnóstico y Selección |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **Nacional** | **1. Regresión Lineal (`tslm`)** | **10,832.36** | **5,458.89** | **42.49%** | $0.0000$ | 2,172.0 | Menor RMSE empírico por sobreajuste de tendencia lineal, pero **viola independencia serial** ($p = 2.05 \times 10^{-9}$). |
| **Nacional** | **3. SARIMA Box-Cox** | **11,821.97** | 6,545.49 | 63.95% | **0.2202** | **-221.3** | **Modelo Ganador Estocástico:** Residuos compatibles con ruido blanco ($p > 0.05$) y menor AICc. |
| **Nacional** | **2. Holt-Winters (Log)** | 11,848.26 | 6,044.64 | 78.02% | N/A | N/A | Suavizamiento exponencial con transformación logarítmica. |
| **Nacional** | **4. SARIMAX Climático** | 12,672.28 | 6,944.92 | 60.36% | 0.4111 | -255.5 | Incorpora temperatura media y precipitación rezagadas del INE. |
| **Nacional** | **0. Seasonal Naïve (Baseline)** | 12,959.58 | 6,929.50 | 57.46% | $0.0000$ | N/A | Línea base estacional de referencia ingenua. |
| **Santa Cruz**| **1. Regresión Lineal (`tslm`)** | **8,343.21** | **4,170.19** | **51.54%** | $0.0000$ | 2,119.3 | Menor error empírico pero con fuerte autocorrelación residual ($p < 0.001$). |
| **Santa Cruz**| **2. Holt-Winters (Log)** | 9,461.68 | 4,707.29 | 63.21% | N/A | N/A | Captura ciclo estacional regional aditivo sobre escala log. |
| **Santa Cruz**| **3. SARIMA Box-Cox** | **9,607.63** | 5,268.75 | 84.81% | **0.9599** | **-87.5** | **Modelo Ganador Regional:** Residuos no correlacionados ($p = 0.9599 > 0.05$). |
| **Santa Cruz**| **4. SARIMAX Climático** | 9,790.73 | 5,378.65 | 81.81% | 0.9184 | -108.9 | Covariables climáticas locales de la estación Santa Cruz-Trompillo. |
| **Santa Cruz**| **0. Seasonal Naïve (Baseline)** | 9,892.77 | 5,215.38 | 70.41% | $0.0000$ | N/A | Línea base estacional regional. |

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
