# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: 00_auditoria_raw.R
# OBJETIVO: Inventario técnico, validación de dimensiones, escalas y resoluciones
#           de los archivos crudos en data/raw/
# ==============================================================================

.libPaths(c("r_libs", .libPaths()))
suppressPackageStartupMessages({
  library(readxl)
  library(dplyr)
  library(tidyr)
})

cat("====================================================================\n")
cat("         AUDITORIA EXHAUSTIVA DE ARCHIVOS CRUDOS EN data/raw/        \n")
cat("====================================================================\n\n")

raw_dir <- file.path("data", "raw")
files <- list.files(raw_dir, full.names = FALSE)

audit_records <- list()

# 1. Base de Datos Zenodo (Cabrera et al.)
zenodo_file <- file.path(raw_dir, "Base_Datos_Bolivia_final (2).csv")
if (file.exists(zenodo_file)) {
  cat("[1] Auditando Base de Datos Zenodo (Cabrera et al.)...\n")
  lines <- readLines(zenodo_file, encoding = "UTF-8", warn = FALSE)
  total_lines <- length(lines)
  non_empty_lines <- sum(nzchar(trimws(lines)))
  
  df_zenodo <- read.csv(zenodo_file, check.names = FALSE, fileEncoding = "UTF-8", stringsAsFactors = FALSE)
  colnames(df_zenodo) <- gsub("^\\X\\.U\\+FEFF\\.?|^[?]+", "", colnames(df_zenodo))
  
  valid_rows <- nrow(df_zenodo[!is.na(df_zenodo$year) & !is.na(df_zenodo$cases), ])
  depts <- unique(df_zenodo$department[!is.na(df_zenodo$department)])
  years <- range(df_zenodo$year, na.rm = TRUE)
  total_cases <- sum(df_zenodo$cases, na.rm = TRUE)
  
  cat(sprintf("   - Total filas: %d (Válidas: %d, Vacías al final: %d)\n", total_lines - 1, valid_rows, total_lines - 1 - valid_rows))
  cat(sprintf("   - Departamentos: %d (%s)\n", length(depts), paste(head(depts, 4), collapse = ", ")))
  cat(sprintf("   - Rango temporal: %d - %d (semanal)\n", years[1], years[2]))
  cat(sprintf("   - Casos totales notificados: %s\n", format(total_cases, big.mark = ",")))
  
  audit_records[[length(audit_records) + 1]] <- data.frame(
    archivo = "Base_Datos_Bolivia_final (2).csv",
    fuente = "Zenodo (Cabrera et al.)",
    tipo = "Epidemiológico + Clima",
    filas = valid_rows,
    t_res = "Semanal",
    s_res = "Departamental (9 deptos)",
    rango = sprintf("%d - %d", years[1], years[2]),
    escala = "Casos Notificados (Totales)",
    utilidad = "CRITICA (Serie Base 2014-2023 SE 38)",
    stringsAsFactors = FALSE
  )
}

# 2. OpenDengue Filtrado PAHO
paho_file <- file.path(raw_dir, "filtered_data_PAHO_1795723145762.csv")
if (file.exists(paho_file)) {
  cat("\n[2] Auditando OpenDengue PAHO Bolivia...\n")
  df_paho <- read.csv(paho_file, stringsAsFactors = FALSE)
  
  tres_counts <- table(df_paho$T_res)
  sres_counts <- table(df_paho$S_res)
  year_range <- range(df_paho$Year, na.rm = TRUE)
  
  paho_nat_week <- df_paho %>% filter(T_res == "Week", S_res == "Admin0")
  cases_2023_nat <- sum(paho_nat_week$dengue_total[paho_nat_week$Year == 2023], na.rm = TRUE)
  cases_2024_nat <- sum(paho_nat_week$dengue_total[paho_nat_week$Year == 2024], na.rm = TRUE)
  
  cat(sprintf("   - Total filas: %d\n", nrow(df_paho)))
  cat(sprintf("   - Resolución Temporal: %s\n", paste(names(tres_counts), tres_counts, sep = ": ", collapse = ", ")))
  cat(sprintf("   - Resolución Espacial: %s\n", paste(names(sres_counts), sres_counts, sep = ": ", collapse = ", ")))
  cat(sprintf("   - Rango años: %d - %d\n", year_range[1], year_range[2]))
  cat(sprintf("   - Casos Nacionales 2023 (Admin0 Semanal): %s\n", format(cases_2023_nat, big.mark = ",")))
  cat(sprintf("   - Casos Nacionales 2024 (Admin0 Semanal): %s\n", format(cases_2024_nat, big.mark = ",")))
  
  audit_records[[length(audit_records) + 1]] <- data.frame(
    archivo = "filtered_data_PAHO_1795723145762.csv",
    fuente = "OpenDengue / OPS-PLISA",
    tipo = "Epidemiológico",
    filas = nrow(df_paho),
    t_res = "Semanal / Anual",
    s_res = "Admin0 y Admin1",
    rango = sprintf("%d - %d", year_range[1], year_range[2]),
    escala = "Casos Notificados (Totales)",
    utilidad = "CRITICA (Extiende a 2023 cierre y 2024)",
    stringsAsFactors = FALSE
  )
}

# 3. Excel INE Temperatura Media
temp_file <- file.path(raw_dir, "BOLIVIA - TEMPERATURA MEDIA POR CIUDADES, SEGÚN AÑO Y MES, 1990 - 2026.xlsx")
if (file.exists(temp_file)) {
  cat("\n[3] Auditando INE: Temperatura Media...\n")
  sheets <- excel_sheets(temp_file)
  df_t <- read_excel(temp_file, sheet = "BOLIVIA", col_names = FALSE)
  cat(sprintf("   - Hoja: %s, Dimensiones: %d filas x %d columnas\n", sheets[1], nrow(df_t), ncol(df_t)))
  cat("   - Cobertura: 1990 a 2026 (Octubre)\n")
  
  audit_records[[length(audit_records) + 1]] <- data.frame(
    archivo = basename(temp_file),
    fuente = "INE / SENAMHI",
    tipo = "Meteorológico",
    filas = nrow(df_t),
    t_res = "Mensual",
    s_res = "10 Ciudades Capitales",
    rango = "1990 - 2026 (Oct)",
    escala = "Grados Celsius (°C)",
    utilidad = "CRITICA (Covariable SARIMAX hasta 2026)",
    stringsAsFactors = FALSE
  )
}

# 4. Excel INE Precipitación Acumulada
prep_file <- file.path(raw_dir, "BOLIVIA - PRECIPITACIÓN ACUMULADA POR CIUDADES, SEGÚN AÑO Y MES, 1990 - 2026.xlsx")
if (file.exists(prep_file)) {
  cat("\n[4] Auditando INE: Precipitación Acumulada...\n")
  sheets_p <- excel_sheets(prep_file)
  df_p <- read_excel(prep_file, sheet = "BOLIVIA", col_names = FALSE)
  cat(sprintf("   - Hoja: %s, Dimensiones: %d filas x %d columnas\n", sheets_p[1], nrow(df_p), ncol(df_p)))
  cat("   - Cobertura: 1990 a 2026 (Octubre)\n")
  
  audit_records[[length(audit_records) + 1]] <- data.frame(
    archivo = basename(prep_file),
    fuente = "INE / SENAMHI",
    tipo = "Meteorológico",
    filas = nrow(df_p),
    t_res = "Mensual",
    s_res = "10 Ciudades Capitales",
    rango = "1990 - 2026 (Oct)",
    escala = "Milímetros (mm)",
    utilidad = "CRITICA (Covariable SARIMAX hasta 2026)",
    stringsAsFactors = FALSE
  )
}

# 5. Open-Meteo Descartado
om_file <- file.path(raw_dir, "open-meteo-52.55N13.41E38m.csv")
if (file.exists(om_file)) {
  cat("\n[5] Auditando Archivo Open-Meteo...\n")
  om_lines <- readLines(om_file, n = 5)
  cat(sprintf("   - Coordenadas detectadas: Lat 52.55 N, Lon 13.41 E (BERLIN, ALEMANIA)\n"))
  cat("   - DICTAMEN: Inútil / Descartado para el modelado de Bolivia.\n")
  
  audit_records[[length(audit_records) + 1]] <- data.frame(
    archivo = basename(om_file),
    fuente = "Open-Meteo (Demo coords)",
    tipo = "Meteorológico Foráneo",
    filas = length(readLines(om_file)),
    t_res = "Horario",
    s_res = "Berlín, Alemania (52.55N, 13.41E)",
    rango = "N/A",
    escala = "°C",
    utilidad = "DESCARTADO (Ubicación no corresponde a Bolivia)",
    stringsAsFactors = FALSE
  )
}

# Consolidar y guardar tabla resumen
df_audit <- do.call(rbind, audit_records)
dir.create(file.path("outputs", "tables"), showWarnings = FALSE, recursive = TRUE)
write.csv(df_audit, file.path("outputs", "tables", "auditoria_raw_summary.csv"), row.names = FALSE)

cat("\n====================================================================\n")
cat("Auditoría completada exitosamente.\nResumen guardado en: outputs/tables/auditoria_raw_summary.csv\n")
cat("====================================================================\n")
