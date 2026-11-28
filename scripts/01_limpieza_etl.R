# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: 01_limpieza_etl.R
# OBJETIVO: Pipeline ETL completo, reproducible y con trazabilidad estricta:
#           1. Limpieza de dataset Zenodo (Cabrera et al.) e imputación de anomalías.
#           2. Extensión temporal con OpenDengue (cierre 2023 y año 2024 completo).
#           3. Parseo dinámico, limpieza e imputación de Excels INE (1990-2026).
#           4. Construcción del dataset maestro mensual con covariables climáticas.
# ==============================================================================

.libPaths(c("r_libs", .libPaths()))
suppressPackageStartupMessages({
  library(readxl)
  library(dplyr)
  library(tidyr)
  library(lubridate)
  library(zoo)
})

cat("====================================================================\n")
cat("                INICIANDO PIPELINE DE LIMPIEZA Y ETL                 \n")
cat("====================================================================\n\n")

# Directorios
raw_dir <- file.path("data", "raw")
proc_dir <- file.path("data", "processed")
tables_dir <- file.path("outputs", "tables")
dir.create(proc_dir, showWarnings = FALSE, recursive = TRUE)
dir.create(tables_dir, showWarnings = FALSE, recursive = TRUE)

# Función auxiliar: Domingo inicial de la semana epidemiológica oficial MMWR/OPS (domingo-sábado)
# SE 1 es la primera semana con al menos 4 días en el año nuevo (contiene el 4 de enero).
mmwr_week_start <- function(year, se) {
  jan4 <- as.Date(paste0(year, "-01-04"))
  wday_jan4 <- as.integer(format(jan4, "%w")) # 0=Domingo, 1=Lunes, ..., 6=Sábado
  sun1 <- jan4 - wday_jan4
  sun1 + (se - 1) * 7
}

# ------------------------------------------------------------------------------
# PARTE 1: LIMPIEZA DE BASE ZENODO (CABRERA ET AL.)
# ------------------------------------------------------------------------------
cat("[1/4] Procesando dataset de Zenodo (Base_Datos_Bolivia_final.csv)...\n")
zenodo_path <- file.path(raw_dir, "Base_Datos_Bolivia_final (2).csv")
df_z_raw <- read.csv(zenodo_path, check.names = FALSE, fileEncoding = "UTF-8", stringsAsFactors = FALSE)
colnames(df_z_raw) <- gsub("^\\X\\.U\\+FEFF\\.?|^[?]+", "", colnames(df_z_raw))

# Filtrar filas vacías (52 filas)
df_z <- df_z_raw %>%
  filter(!is.na(year) & !is.na(se) & nzchar(trimws(as.character(department)))) %>%
  mutate(
    year = as.integer(year),
    se = as.integer(se),
    cases = as.numeric(cases),
    Precipitación = as.numeric(Precipitación),
    Temperatura_Máxima = as.numeric(Temperatura_Máxima),
    Temperatura_Mínima = as.numeric(Temperatura_Mínima),
    NDVI = as.numeric(NDVI),
    NINO_3_4 = as.numeric(NINO_3_4)
  ) %>%
  select(-any_of("estacion_met")) # Descartar columna con 91.2% nulos

cat(sprintf("   - Filas válidas procesadas: %d (52 vacías descartadas)\n", nrow(df_z)))

# Corrección de anomalías climáticas conocidas:
# 1. Pando 2022 SE 47: Temperatura_Mínima = 51.8 (> Temperatura_Máxima)
pando_ano <- which(df_z$department == "Pando" & df_z$year == 2022 & df_z$se == 47)
if (length(pando_ano) > 0) df_z$Temperatura_Mínima[pando_ano] <- NA

# 2. Cochabamba 2021 SE 41: Temp Max=0 y Min=0
cbba_ano <- which(df_z$department == "Cochabamba" & df_z$year == 2021 & df_z$se == 41)
if (length(cbba_ano) > 0) {
  df_z$Temperatura_Máxima[cbba_ano] <- NA
  df_z$Temperatura_Mínima[cbba_ano] <- NA
}

# 3. Santa Cruz 2022 SE 40, 45, 46, 49: Temp Min == Temp Max (31-33 °C)
sc_ano <- which(df_z$department == "Santa Cruz" & df_z$year == 2022 & df_z$se %in% c(40, 45, 46, 49))
if (length(sc_ano) > 0) df_z$Temperatura_Mínima[sc_ano] <- NA

# Imputación por interpolación lineal por departamento para NDVI, NINO y temperaturas corregidas
df_z <- df_z %>%
  arrange(department, year, se) %>%
  group_by(department) %>%
  mutate(
    NDVI = na.approx(NDVI, na.rm = FALSE, rule = 2),
    NINO_3_4 = na.approx(NINO_3_4, na.rm = FALSE, rule = 2),
    Temperatura_Máxima = na.approx(Temperatura_Máxima, na.rm = FALSE, rule = 2),
    Temperatura_Mínima = na.approx(Temperatura_Mínima, na.rm = FALSE, rule = 2),
    Precipitación = na.approx(Precipitación, na.rm = FALSE, rule = 2)
  ) %>%
  ungroup()

# Prorratear cada semana MMWR según los días (k/7) que caen en cada mes calendario
# Acotado al rango observado de Zenodo [2014-01-01, 2023-09-30] para conservar la masa total
df_z_daily <- df_z %>%
  mutate(week_start = mmwr_week_start(year, se)) %>%
  tidyr::uncount(7, .id = "day_offset") %>%
  mutate(
    raw_day = week_start + (day_offset - 1),
    cal_day = pmax(pmin(raw_day, as.Date("2023-09-30")), as.Date("2014-01-01")),
    year_month = format(cal_day, "%Y-%m"),
    year_cal = as.integer(format(cal_day, "%Y")),
    month_cal = as.integer(format(cal_day, "%m")),
    cases_day = cases / 7.0,
    precip_day = Precipitación / 7.0
  )

# Agregación mensual prorrateada de Zenodo (conservación exacta de masa)
zenodo_monthly_dept <- df_z_daily %>%
  group_by(year_month, year_cal, month_cal, department) %>%
  summarise(
    cases = round(sum(cases_day, na.rm = TRUE)),
    cases_raw_frac = sum(cases_day, na.rm = TRUE),
    temp_max = mean(Temperatura_Máxima, na.rm = TRUE),
    temp_min = mean(Temperatura_Mínima, na.rm = TRUE),
    precip = sum(precip_day, na.rm = TRUE),
    ndvi = mean(NDVI, na.rm = TRUE),
    nino34 = mean(NINO_3_4, na.rm = TRUE),
    .groups = "drop"
  )

# Total Nacional mensual de Zenodo (2014-01 a 2023-09)
zenodo_monthly_nat <- df_z_daily %>%
  group_by(year_month, year_cal, month_cal) %>%
  summarise(
    cases_nacional = round(sum(cases_day, na.rm = TRUE)),
    ndvi_mean = mean(NDVI, na.rm = TRUE),
    nino34_mean = mean(NINO_3_4, na.rm = TRUE),
    .groups = "drop"
  )

# Santa Cruz mensual de Zenodo
zenodo_monthly_sc <- zenodo_monthly_dept %>%
  filter(department == "Santa Cruz") %>%
  select(year_month, cases_santacruz = cases)

zenodo_monthly_merged <- left_join(zenodo_monthly_nat, zenodo_monthly_sc, by = "year_month")
cat(sprintf("   - Zenodo agregado a nivel mensual: %d meses (%s a %s)\n",
            nrow(zenodo_monthly_merged), min(zenodo_monthly_merged$year_month), max(zenodo_monthly_merged$year_month)))


# ------------------------------------------------------------------------------
# PARTE 2: EXTENSIÓN TEMPORAL CON OPENDENGUE (CIERRE 2023 Y AÑO 2024 COMPLETO)
# ------------------------------------------------------------------------------
cat("\n[2/4] Extrayendo y fusionando extensión temporal desde OpenDengue...\n")
paho_path <- file.path(raw_dir, "filtered_data_PAHO_1795723145762.csv")
df_paho <- read.csv(paho_path, stringsAsFactors = FALSE)

# Filtrar nacional semanal de OpenDengue y prorratear por días (k/7)
paho_nat_week <- df_paho %>%
  filter(T_res == "Week", S_res == "Admin0") %>%
  mutate(
    start_date = as.Date(calendar_start_date),
    end_date = as.Date(calendar_end_date),
    dengue_total = as.numeric(dengue_total)
  ) %>%
  filter(end_date >= as.Date("2023-10-01") & start_date <= as.Date("2024-12-31"))

paho_extension <- paho_nat_week %>%
  tidyr::uncount(7, .id = "day_offset") %>%
  mutate(
    cal_day = start_date + (day_offset - 1)
  ) %>%
  filter(cal_day >= as.Date("2023-10-01") & cal_day <= as.Date("2024-12-31")) %>%
  mutate(
    year_month = format(cal_day, "%Y-%m"),
    year_cal = as.integer(format(cal_day, "%Y")),
    month_cal = as.integer(format(cal_day, "%m")),
    cases_day = dengue_total / 7.0
  ) %>%
  group_by(year_month, year_cal, month_cal) %>%
  summarise(
    cases_nacional = round(sum(cases_day, na.rm = TRUE)),
    .groups = "drop"
  ) %>%
  arrange(year_month) %>%
  mutate(
    # Sin desagregación departamental pública (corte Zenodo SE 38/2023): no imputar 62.02%
    cases_santacruz = NA_real_
  )

# Imputar NDVI y Niño 3.4 para la extensión usando el promedio estacional histórico (2014-2023)
seasonal_env <- zenodo_monthly_merged %>%
  group_by(month_cal) %>%
  summarise(
    ndvi_mean = mean(ndvi_mean, na.rm = TRUE),
    nino34_mean = mean(nino34_mean, na.rm = TRUE),
    .groups = "drop"
  )

paho_extension <- paho_extension %>%
  left_join(seasonal_env, by = "month_cal")

# Fusionar Zenodo (2014-01 a 2023-09) con OpenDengue (2023-10 a 2024-12)
dengue_completo <- bind_rows(zenodo_monthly_merged, paho_extension) %>%
  arrange(year_month) %>%
  distinct(year_month, .keep_all = TRUE)

cat(sprintf("   - Serie nacional consolidada completa: %d meses continuos (%s a %s)\n",
            nrow(dengue_completo), min(dengue_completo$year_month), max(dengue_completo$year_month)))
cat(sprintf("   - Total casos nacionales acumulados (2014-2024): %s casos\n",
            format(sum(dengue_completo$cases_nacional), big.mark = ",")))


# ------------------------------------------------------------------------------
# PARTE 3: PARSEO Y LIMPIEZA DE EXCELS INE (1990 - 2026)
# ------------------------------------------------------------------------------
cat("\n[3/4] Parseando y procesando registros climáticos del INE (1990-2026)...\n")

parse_ine_excel <- function(file_path, var_prefix) {
  df_raw <- as.data.frame(read_excel(file_path, sheet = "BOLIVIA", col_names = FALSE))
  
  cities <- c("SUCRE", "LA PAZ", "COCHABAMBA", "ORURO", "POTOSI", "TARIJA", "SANTA_CRUZ", "TRINIDAD", "COBIJA", "EL_ALTO")
  months_pattern <- c("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                      "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")
  
  parsed_list <- list()
  imputation_log <- list()
  current_year <- NA_integer_
  
  for (r in 4:nrow(df_raw)) {
    val_raw <- df_raw[r, 1] # Columna 1 contiene el Periodo (Año o Mes)
    if (is.na(val_raw)) next
    val_p <- trimws(as.character(val_raw))
    if (!nzchar(val_p)) next
    
    # Detectar encabezado de año e.g. "1990", "2026(p)"
    is_month <- any(sapply(months_pattern, function(m) grepl(paste0("^", m), val_p, ignore.case = TRUE)))
    m_yr <- regexec("^([0-9]{4})", val_p)
    match_yr <- regmatches(val_p, m_yr)[[1]]
    
    if (length(match_yr) > 1 && !is_month) {
      current_year <- as.integer(match_yr[2])
      next
    }
    
    # Detectar mes
    if (!is.na(current_year) && is_month) {
      m_idx <- which(sapply(months_pattern, function(m) grepl(paste0("^", m), val_p, ignore.case = TRUE)))[1]
      row_vals <- as.character(df_raw[r, 2:11]) # Columnas 2 a 11 contienen las 10 ciudades
      
      # Convertir a numérico ("n.d." -> NA)
      row_num <- suppressWarnings(as.numeric(gsub(",", ".", row_vals)))
      nd_count <- sum(is.na(row_num) | grepl("n\\.d\\.", row_vals, ignore.case = TRUE))
      
      if (nd_count > 0) {
        imputation_log[[length(imputation_log) + 1]] <- data.frame(
          variable = var_prefix,
          year_val = current_year,
          month_val = m_idx,
          nd_count = nd_count,
          stringsAsFactors = FALSE
        )
      }
      
      df_row <- as.data.frame(t(row_num))
      colnames(df_row) <- cities
      df_row$year_val <- current_year
      df_row$month_val <- m_idx
      df_row$year_month <- sprintf("%d-%02d", current_year, m_idx)
      parsed_list[[length(parsed_list) + 1]] <- df_row
    }
  }
  
  df_parsed <- bind_rows(parsed_list) %>%
    arrange(year_val, month_val)
  
  # Imputación lineal temporal para valores faltantes (incluyendo corte COVID-19 2020)
  df_imputed <- df_parsed
  for (city in cities) {
    if (any(is.na(df_imputed[[city]]))) {
      df_imputed[[city]] <- na.approx(df_imputed[[city]], na.rm = FALSE, rule = 2)
    }
  }
  
  # Renombrar columnas con prefijo
  for (city in cities) {
    colnames(df_imputed)[colnames(df_imputed) == city] <- paste(var_prefix, city, sep = "_")
  }
  
  df_log <- bind_rows(imputation_log)
  return(list(data = df_imputed, log = df_log))
}

temp_res <- parse_ine_excel(file.path(raw_dir, "BOLIVIA - TEMPERATURA MEDIA POR CIUDADES, SEGÚN AÑO Y MES, 1990 - 2026.xlsx"), "temp")
prep_res <- parse_ine_excel(file.path(raw_dir, "BOLIVIA - PRECIPITACIÓN ACUMULADA POR CIUDADES, SEGÚN AÑO Y MES, 1990 - 2026.xlsx"), "prep")

# Guardar log de imputaciones
log_imputaciones <- bind_rows(temp_res$log, prep_res$log)
write.csv(log_imputaciones, file.path(tables_dir, "log_imputaciones_ine.csv"), row.names = FALSE)
cat(sprintf("   - Registros mensuales procesados INE: %d meses (Ene 1990 a Oct 2026)\n", nrow(temp_res$data)))
cat(sprintf("   - Total meses con valores 'n.d.' imputados: %d registros guardados en log\n", nrow(log_imputaciones)))

# Unir temperatura y precipitación del INE
clima_ine <- full_join(temp_res$data, prep_res$data, by = c("year_month", "year_val", "month_val"))

# Calcular variables agregadas clave para modelado
clima_ine <- clima_ine %>%
  mutate(
    # Variables foco Santa Cruz
    temp_santacruz = temp_SANTA_CRUZ,
    prep_santacruz = prep_SANTA_CRUZ,
    # Variables agregadas nacionales
    temp_nacional = rowMeans(select(., starts_with("temp_") & !matches("temp_santacruz|temp_year")), na.rm = TRUE),
    prep_nacional = rowMeans(select(., starts_with("prep_") & !matches("prep_santacruz|prep_year")), na.rm = TRUE)
  )

write.csv(clima_ine, file.path(proc_dir, "clima_ine_mensual.csv"), row.names = FALSE)


# ------------------------------------------------------------------------------
# PARTE 4: CONSTRUCCIÓN DEL DATASET MAESTRO (DENGUE + CLIMA INE)
# ------------------------------------------------------------------------------
cat("\n[4/4] Construyendo Dataset Maestro con rezagos climáticos (lags 1, 2, 3)...\n")

# Guardar dengue mensual solo
write.csv(dengue_completo, file.path(proc_dir, "dengue_mensual_bolivia.csv"), row.names = FALSE)

# Acoplar dengue con clima INE
master_df <- full_join(
  dengue_completo %>% select(year_month, cases_nacional, cases_santacruz, ndvi_mean, nino34_mean),
  clima_ine %>% select(year_month, temp_santacruz, prep_santacruz, temp_nacional, prep_nacional),
  by = "year_month"
) %>%
  arrange(year_month) %>%
  mutate(
    year = as.integer(substr(year_month, 1, 4)),
    month = as.integer(substr(year_month, 6, 7))
  )

# Crear rezagos climáticos (Lags 1, 2, 3 meses)
master_df <- master_df %>%
  mutate(
    # Rezagos Santa Cruz
    temp_sc_lag1 = lag(temp_santacruz, 1),
    temp_sc_lag2 = lag(temp_santacruz, 2),
    temp_sc_lag3 = lag(temp_santacruz, 3),
    prep_sc_lag1 = lag(prep_santacruz, 1),
    prep_sc_lag2 = lag(prep_santacruz, 2),
    prep_sc_lag3 = lag(prep_santacruz, 3),
    # Rezagos Nacionales
    temp_nat_lag1 = lag(temp_nacional, 1),
    temp_nat_lag2 = lag(temp_nacional, 2),
    prep_nat_lag1 = lag(prep_nacional, 1),
    prep_nat_lag2 = lag(prep_nacional, 2)
  )

# Guardar Dataset Maestro
write.csv(master_df, file.path(proc_dir, "master_dataset_ts.csv"), row.names = FALSE)

cat(sprintf("   - Dataset maestro generado: %d filas totales (1990-01 a 2026-10)\n", nrow(master_df)))
cat(sprintf("   - Cobertura con casos de Dengue observados: %d meses (2014-01 a 2024-12)\n", sum(!is.na(master_df$cases_nacional))))
cat(sprintf("   - Cobertura futura disponible con Clima INE para proyección: 2025-01 a 2026-10\n"))

cat("\n====================================================================\n")
cat("          PIPELINE ETL CONCLUIDO CON EXCELENCIA Y ÉXITO             \n")
cat(" Archivos generados en data/processed/:\n")
cat("   1. dengue_mensual_bolivia.csv\n")
cat("   2. clima_ine_mensual.csv\n")
cat("   3. master_dataset_ts.csv\n")
cat("====================================================================\n")
