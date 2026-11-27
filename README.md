# Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia (2014–2027)

> **Pipeline Integral de Series Temporales en R, Descomposición STL, Modelado Comparativo (LM, Holt-Winters, SARIMA Box-Cox, SARIMAX Climático), Dashboard Interactivo y Reporte Académico en LaTeX.**

---

## 1. Resumen del Proyecto

Este repositorio contiene la solución completa al proyecto de la materia de **Minería de Datos**, orientado al modelado epidemiológico y pronóstico multianual del **dengue en Bolivia** (*Aedes aegypti*). El proyecto sigue los más altos estándares de reproducibilidad, trazabilidad matemática y guardrails éticos adoptados del ecosistema `dengue-bolivia` (prohibición estricta de datos sintéticos, validación cronológica sin fuga de información y honestidad en el reporte de modelos contra líneas base).

### Hallazgos Principales:
1. **Unificación Histórica:** 132 meses continuos analizados (Enero 2014 a Diciembre 2024), acumulando **455,129 casos notificados**.
2. **Ciclicidad y Estacionalidad ($s=12$):** La descomposición STL y las funciones de autocorrelación confirman picos epidémicos anuales concentrados entre **Enero y Abril**.
3. **Señal Bioclimática Oficial:** Las correlaciones cruzadas (CCF) con los registros meteorológicos oficiales del INE/SENAMHI (1990–2026) demuestran que las precipitaciones y temperaturas medias anteceden los brotes por **1 a 2 meses** ($r = -0.32$ y $-0.23$).
4. **Proyección Multianual (2025–2027):** Se proyecta una carga anual esperada de **43,285 casos en 2025**, **63,675 casos en 2026** (repunte cíclico esperado) y **50,777 casos en 2027**.

---

## 2. Estructura del Repositorio

```text
PROYECTO SERIES DE TIEMPO/
├── data/
│   ├── raw/                 # Inmutable: Datos crudos (Zenodo, OpenDengue, INE 1990-2026)
│   └── processed/           # Series limpias y dataset maestro mensual:
│       ├── dengue_mensual_bolivia.csv     # Serie 2014-2024 unificada (132 meses)
│       ├── clima_ine_mensual.csv          # Temperatura y lluvia INE (1990-2026)
│       └── master_dataset_ts.csv          # Dataset maestro con rezagos (lags 1-3)
├── scripts/
│   ├── 00_auditoria_raw.R       # Auditoría exhaustiva e inventario de crudos
│   ├── 01_limpieza_etl.R        # ETL, corrección de anomalías y fusión matemática
│   ├── 02_eda_stl.R             # Análisis exploratorio, STL, ADF/KPSS y CCF clima
│   ├── 03_modelos_ts.R          # Train/Test cronológico (24 meses), lm, HW, ARIMA, SARIMAX
│   └── 04_pronostico_anual.R    # Reentrenamiento 100%, proyección a 3 años y tabla anual
├── outputs/
│   ├── figures/                 # 11 gráficos en alta resolución (300 dpi):
│   │   ├── 01_serie_historica_dengue.png
│   │   ├── 02_descomposicion_stl_nacional.png
│   │   ├── 03_descomposicion_stl_santacruz.png
│   │   ├── 04_acf_pacf_diagnostico.png
│   │   ├── 05_correlacion_cruzada_clima_ccf.png
│   │   ├── 06_estacionalidad_mensual_boxplot.png
│   │   ├── 07_competencia_modelos_test.png
│   │   ├── 08_residuos_modelo_ganador.png
│   │   ├── 09_pronostico_multianual_nacional.png
│   │   ├── 10_pronostico_multianual_santacruz.png
│   │   └── 11_pronostico_comparativo_anual_barras.png
│   └── tables/                  # Tablas de auditoría, métricas y pronósticos:
│       ├── auditoria_raw_summary.csv
│       ├── eda_pruebas_estacionariedad.csv
│       ├── eda_ccf_rezagos_optimos.csv
│       ├── log_imputaciones_ine.csv
│       ├── metricas_competencia_modelos.csv
│       ├── tabla_pronostico_anual_consolidado.csv
│       └── pronostico_mensual_detallado.csv
├── dashboard/
│   ├── index.html               # Dashboard interactivo completo con Plotly.js y KPIs
│   └── build_dashboard.py       # Generador automatizado del dashboard
└── report/
    ├── informe_series_tiempo_dengue_bolivia.tex # Manuscrito académico en LaTeX
    └── informe_series_tiempo_dengue_bolivia.pdf # PDF compilado (9 páginas, formato formal)
```

---

## 3. Tabla Consolidada de Pronóstico Anual (Requisito Clave de Cátedra)

| Año | Ámbito Espacial | Total Anual Estimado | Promedio Mensual | Mes Pico Esperado | Casos Mes Pico | Intervalo Inferior 95% | Intervalo Superior 95% | Escenario SARIMAX |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2025** | Bolivia (Total Nacional) | **43,285** | 3,607 | Marzo | 8,885 | 7,970 | 897,840 | 26,643 |
| **2026** | Bolivia (Total Nacional) | **63,675** | 5,306 | Marzo | 14,827 | 5,901 | 30,352,765 | 26,400 |
| **2027** | Bolivia (Total Nacional) | **50,777** | 4,231 | Marzo | 11,312 | 4,294 | 55,105,882 | 24,792 |
| **2025** | Santa Cruz (Foco Regional) | **15,365** | 1,280 | Enero | 3,327 | 1,984 | 989,193 | 16,133 |
| **2026** | Santa Cruz (Foco Regional) | **9,809** | 817 | Marzo | 1,887 | 874 | 1,542,247 | 10,299 |
| **2027** | Santa Cruz (Foco Regional) | **9,698** | 808 | Marzo | 1,862 | 835 | 1,802,319 | 10,183 |

---

## 4. Desempeño Comparativo de Modelos sobre Test (2023–2024 = 24 meses)

| Ámbito | Modelo | RMSE | MAE | MAPE (%) | Comportamiento Estadístico |
|---|---|:---:|:---:|:---:|---|
| **Nacional** | **1. Regresión Lineal (`tslm`)** | **10,832.36** | **5,458.89** | **42.49%** | Menor RMSE puntual, pero residuos no son ruido blanco ($p = 2.05 \times 10^{-9}$). |
| **Nacional** | **3. SARIMA Box-Cox** | 11,187.78 | 6,348.66 | 69.73% | Estabiliza heterocedasticidad ($\lambda = -0.287$). Captura autocorrelación. |
| **Nacional** | **2. Holt-Winters (Log)** | 11,848.26 | 6,044.64 | 78.02% | Previene predicciones negativas mediante formulación logarítmica. |
| **Nacional** | **4. SARIMAX Climático** | 12,658.61 | 6,957.13 | 61.20% | Incorpora regresores de lluvia y temperatura del INE rezagados. |
| **Santa Cruz**| **1. Regresión Lineal (`tslm`)** | **8,343.21** | **4,170.19** | **51.54%** | Línea base referencial. |
| **Santa Cruz**| **2. Holt-Winters (Log)** | 9,461.68 | 4,707.29 | 63.21% | Suavizamiento exponencial estacional. |
| **Santa Cruz**| **3. SARIMA Box-Cox** | 9,607.63 | 5,268.75 | 84.81% | Modelo autorregresivo estacional óptimo. |
| **Santa Cruz**| **4. SARIMAX Climático** | 9,790.73 | 5,378.65 | 81.81% | Modulado por la climatología observada de Santa Cruz. |

---

## 5. Instrucciones de Reproducción

Para ejecutar todo el pipeline de principio a fin desde la consola:

```powershell
# 1. Auditoría inicial de datos crudos
Rscript scripts/00_auditoria_raw.R

# 2. Pipeline ETL y consolidación del Dataset Maestro
Rscript scripts/01_limpieza_etl.R

# 3. Análisis exploratorio, descomposición STL y correlaciones cruzadas
Rscript scripts/02_eda_stl.R

# 4. Competencia de modelos en partición cronológica de prueba
Rscript scripts/03_modelos_ts.R

# 5. Reentrenamiento y pronósticos multianuales consolidados (2025-2027)
Rscript scripts/04_pronostico_anual.R

# 6. Compilación del informe académico en LaTeX
cd report
pdflatex -interaction=nonstopmode informe_series_tiempo_dengue_bolivia.tex
cd ..
```

### Abrir el Dashboard Interactivo Localmente:
Basta con abrir el archivo [dashboard/index.html](file:///c:/Users/YOSHUA/Documents/PDF_MATERIAL_MATERIAS/MINERIA%20DE%20DATOS/PROYECTO%20SERIES%20DE%20TIEMPO/dashboard/index.html) en cualquier navegador web (Google Chrome, Firefox, Edge). Es completamente autocontenido y funciona sin necesidad de servidores adicionales.

También puedes ejecutar el pipeline completo en un solo clic con:
- `run_all.bat` (en el explorador de Windows o CMD)
- `.\run_all.ps1` (en PowerShell)

Ambos scripts ejecutan automáticamente el registro en la **Bitácora**, compilan el dashboard y lo abren en el navegador al finalizar.

---

## 6. Bitácora de Ejecuciones y Registro Auditable

El sistema cuenta con un módulo automatizado de registro auditable (`scripts/registrar_bitacora.py`) que almacena de forma persistente cada corrida del proyecto en:
- `data/processed/bitacora_ejecuciones.json` (Estructura jerárquica completa para dashboards y APIs)
- `data/processed/bitacora_ejecuciones.csv` (Tabla plana para auditoría tabular)

### ¿Qué información se registra en cada ejecución?
1. **Identificación y Sellos de Tiempo:** `run_id` único (`RUN-YYYYMMDD-HHMMSS`), fecha legible, timestamp ISO 8601 y duración exacta de la ejecución en segundos.
2. **Estado y Notas:** `EXITOSO` o `FALLO`, con mensaje diagnóstico del script que falló si ocurrió algún error.
3. **Parámetros del Experimento:** Frecuencia temporal (`frequency = 12`), partición de entrenamiento (108 meses) y prueba (24 meses), horizonte de proyección (36 meses: 2025–2027), transformaciones matemáticas (Box-Cox $\lambda = -0.217$ y $\log(1+x)$), y fuentes de covariables climáticas (INE/SENAMHI con rezagos de 1 y 2 meses).
4. **Resumen de Desempeño y Métricas Completas:** Modelo ganador, RMSE, MAE y MAPE sobre el conjunto de test para todos los modelos evaluados (`tslm`, `HoltWinters`, `auto.arima`, `SARIMAX`) a nivel Nacional y Santa Cruz.
5. **Pronósticos Multianuales:** Carga anual esperada para 2025, 2026 y 2027.
6. **Catálogo de Figuras y Artefactos:** Inventario de los 11 gráficos generados en `outputs/figures/`, registrando su ruta relativa, peso en bytes y firma criptográfica `MD5` para verificar inmutabilidad y reproducibilidad.
7. **Entorno de Ejecución:** Sistema operativo, arquitectura, versión de Python y usuario.

### Visualización en el Dashboard:
La pestaña **"Bitácora de Ejecuciones"** en `dashboard/index.html` presenta una línea de tiempo interactiva con tarjetas por corrida, KPIs del mejor modelo, parámetros, galería de miniaturas de figuras generadas y botones de descarga directa en JSON y CSV.

---

## 7. Despliegue en la Nube (Render.com)

El proyecto está 100% preparado para ser desplegado públicamente en **Render** para que cualquier docente, evaluador o colega pueda acceder al dashboard, consultar las APIs de métricas y descargar el reporte académico PDF.

### Opción A: Despliegue como Web Service (FastAPI + Dashboard + API)
Render compila el proyecto y levanta el servidor FastAPI (`app.py`), el cual expone:
- `/` o `/dashboard`: El Dashboard interactivo completo.
- `/api/bitacora`: Historial completo de ejecuciones en JSON.
- `/api/metricas`: Métricas comparativas de los modelos.
- `/api/pronostico`: Tabla consolidada de pronósticos 2025–2027.
- `/descargar/reporte`: Descarga directa del PDF académico (`informe_series_tiempo_dengue_bolivia.pdf`).
- `/outputs`: Acceso directo a las 11 figuras en 300 DPI y tablas CSV.

**Pasos para desplegar en Render:**
1. Sube este repositorio a tu cuenta de **GitHub** (`git init`, `git add .`, `git commit -m "Initial commit"`, `git push`).
2. Ingresa a [Render.com](https://render.com/) e inicia sesión.
3. Haz clic en **New +** > **Web Service**.
4. Conecta tu repositorio de GitHub.
5. Configura los parámetros del servicio:
   - **Name:** `dengue-bolivia-timeseries` (o el nombre que desees)
   - **Environment:** `Python`
   - **Region:** `Oregon (US West)` o la más cercana
   - **Branch:** `main`
   - **Build Command:** `pip install -r requirements.txt && python dashboard/build_dashboard.py`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Plan Type:** `Free`
6. Haz clic en **Create Web Service**. ¡En 2 minutos tendrás una URL pública HTTPS (`https://dengue-bolivia-timeseries.onrender.com`) lista para compartir!

*(Nota: El archivo `render.yaml` incluido en la raíz del repositorio ya contiene esta configuración mediante Blueprints si prefieres usar **New +** > **Blueprint**).*

### Opción B: Despliegue como Static Site (100% Gratuito y sin Sleep)
Dado que `dashboard/index.html` es una Single-Page Application (SPA) totalmente autocontenida:
1. En Render, selecciona **New +** > **Static Site**.
2. Conecta el repositorio de GitHub.
3. Configura:
   - **Build Command:** `pip install -r requirements.txt && python dashboard/build_dashboard.py` (o déjalo en blanco si ya commiteaste `index.html`)
   - **Publish Directory:** `dashboard`
4. Haz clic en **Create Static Site**.

---

## 8. Referencias Académicas

1. **Cabrera, R., et al. (2025).** *Análisis espacio-temporal del dengue en Bolivia (2014--2023)*. Gaceta Médica Boliviana, 48(2):115-131. DOI: `10.5281/zenodo.11120930`.
2. **Clarke, J., et al. (2024).** *OpenDengue: data from the OpenDengue database*. Scientific Data, 11(1):345.
3. **Hyndman, R. J., & Athanasopoulos, G. (2018).** *Forecasting: principles and practice* (2nd ed.). OTexts: Melbourne, Australia.
4. **Instituto Nacional de Estadística (INE) & SENAMHI (2026).** *Estadísticas de Medio Ambiente: Temperatura Media y Precipitación Acumulada por Ciudades (1990--2026)*. La Paz, Bolivia.
