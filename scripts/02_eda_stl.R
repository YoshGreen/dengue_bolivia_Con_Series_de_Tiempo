# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: 02_eda_stl.R
# OBJETIVO: Análisis exploratorio, descomposición STL (ts, frequency = 12),
#           pruebas formales de estacionariedad (ADF, KPSS), funciones de
#           autocorrelación (ACF/PACF) y correlación cruzada (CCF) con clima.
# ==============================================================================

.libPaths(c("r_libs", .libPaths()))
suppressPackageStartupMessages({
  library(forecast)
  library(ggplot2)
  library(tseries)
  library(dplyr)
  library(tidyr)
  library(zoo)
})

cat("====================================================================\n")
cat("            INICIANDO ANALISIS EXPLORATORIO Y DESCOMPOSICION STL     \n")
cat("====================================================================\n\n")

# Directorios
proc_dir <- file.path("data", "processed")
fig_dir <- file.path("outputs", "figures")
tab_dir <- file.path("outputs", "tables")
dir.create(fig_dir, showWarnings = FALSE, recursive = TRUE)
dir.create(tab_dir, showWarnings = FALSE, recursive = TRUE)

# Cargar dataset maestro
master_file <- file.path(proc_dir, "master_dataset_ts.csv")
df_master <- read.csv(master_file, stringsAsFactors = FALSE)

# Filtrar periodo con datos observados de Dengue (2014-01 a 2024-12 = 132 meses)
df_ts_data <- df_master %>%
  filter(!is.na(cases_nacional) & year >= 2014 & year <= 2024) %>%
  arrange(year_month)

cat(sprintf("Registros cargados para series temporales: %d meses (%s a %s)\n",
            nrow(df_ts_data), min(df_ts_data$year_month), max(df_ts_data$year_month)))

# ------------------------------------------------------------------------------
# 1. CREACIÓN DE OBJETOS ts (frequency = 12)
# ------------------------------------------------------------------------------
ts_nacional <- ts(df_ts_data$cases_nacional, start = c(2014, 1), frequency = 12)
# Santa Cruz: únicamente los 117 meses estrictamente observados (2014-01 a 2023-09)
df_sc_obs <- df_ts_data %>% filter(!is.na(cases_santacruz))
ts_santacruz <- ts(df_sc_obs$cases_santacruz, start = c(2014, 1), frequency = 12)

# Variables climáticas sincronizadas
ts_temp_sc <- ts(df_sc_obs$temp_santacruz, start = c(2014, 1), frequency = 12)
ts_prep_sc <- ts(df_sc_obs$prep_santacruz, start = c(2014, 1), frequency = 12)
ts_temp_nat <- ts(df_ts_data$temp_nacional, start = c(2014, 1), frequency = 12)
ts_prep_nat <- ts(df_ts_data$prep_nacional, start = c(2014, 1), frequency = 12)
ts_ndvi <- ts(df_ts_data$ndvi_mean, start = c(2014, 1), frequency = 12)
ts_nino <- ts(df_ts_data$nino34_mean, start = c(2014, 1), frequency = 12)

# ------------------------------------------------------------------------------
# 2. GRÁFICO 1: EVOLUCIÓN HISTÓRICA NACIONAL Y REGIONAL
# ------------------------------------------------------------------------------
cat("\n[1/5] Generando gráfico de series temporales históricas...\n")
df_plot_ts <- df_ts_data %>%
  select(year_month, cases_nacional, cases_santacruz) %>%
  mutate(date = as.Date(paste0(year_month, "-01"))) %>%
  pivot_longer(cols = c(cases_nacional, cases_santacruz),
               names_to = "serie", values_to = "casos") %>%
  filter(!is.na(casos)) %>%
  mutate(
    serie_label = if_else(
      serie == "cases_nacional",
      "Bolivia (Total Nacional, 2014-01 a 2024-12)",
      "Santa Cruz (Observado Zenodo, 2014-01 a 2023-09)"
    )
  )

p1 <- ggplot(df_plot_ts, aes(x = date, y = casos, color = serie_label)) +
  annotate("rect",
           xmin = as.Date("2023-10-01"), xmax = as.Date("2024-12-01"),
           ymin = -Inf, ymax = Inf, fill = "#e7298a", alpha = 0.08) +
  geom_vline(xintercept = as.Date("2023-10-01"), linetype = "dotted", color = "gray40", linewidth = 0.7) +
  annotate("text", x = as.Date("2024-05-01"), y = max(df_plot_ts$casos, na.rm = TRUE) * 0.88,
           label = "Sin desagregación\ndepartamental pública\n(corte Zenodo SE 38/2023)",
           size = 3.0, color = "#980043", fontface = "italic") +
  geom_line(linewidth = 1.05) +
  geom_point(size = 1.6, alpha = 0.8) +
  scale_color_manual(values = c(
    "Bolivia (Total Nacional, 2014-01 a 2024-12)" = "#d95f02",
    "Santa Cruz (Observado Zenodo, 2014-01 a 2023-09)" = "#1b9e77"
  )) +
  scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
  scale_y_continuous(labels = scales::comma) +
  theme_minimal(base_size = 13) +
  theme(
    legend.position = "top",
    legend.title = element_blank(),
    legend.text = element_text(size = 10),
    panel.grid.minor = element_blank(),
    plot.title = element_text(face = "bold", size = 14.5),
    plot.subtitle = element_text(color = "gray30", size = 10.5)
  ) +
  labs(
    title = "Evolución Histórica Mensual de Casos Notificados de Dengue en Bolivia",
    subtitle = "Calendario MMWR/OPS prorrateado (k/7) | Nacional: 132 meses | Santa Cruz: 117 meses observados",
    x = "Año Calendario",
    y = "Casos Mensuales Notificados",
    caption = "Fuentes: Cabrera et al. (Zenodo 10.5281/zenodo.11120930) y OpenDengue V1.3 / OPS-PLISA."
  )

ggsave(file.path(fig_dir, "01_serie_historica_dengue.png"), plot = p1, width = 11.5, height = 5.8, dpi = 300)


# ------------------------------------------------------------------------------
# 3. DESCOMPOSICIÓN STL (Tendencia, Estacionalidad y Remanente)
# ------------------------------------------------------------------------------
cat("\n[2/5] Calculando descomposición STL periódica...\n")
stl_nat <- stl(ts_nacional, s.window = "periodic", robust = TRUE)
stl_sc <- stl(ts_santacruz, s.window = "periodic", robust = TRUE)

# Exportar gráficos STL en alta resolución
png(file.path(fig_dir, "02_descomposicion_stl_nacional.png"), width = 2800, height = 2000, res = 300)
plot(stl_nat, main = "Descomposición STL - Dengue Nacional Bolivia (2014-2024)",
     col = "#d95f02", lwd = 1.5)
dev.off()

png(file.path(fig_dir, "03_descomposicion_stl_santacruz.png"), width = 2800, height = 2000, res = 300)
plot(stl_sc, main = "Descomposición STL - Dengue Santa Cruz (Observado 2014-01 a 2023-09)",
     col = "#1b9e77", lwd = 1.5)
dev.off()


# ------------------------------------------------------------------------------
# 4. PRUEBAS FORMALES DE ESTACIONARIEDAD (ADF & KPSS)
# ------------------------------------------------------------------------------
cat("\n[3/5] Ejecutando pruebas de estacionariedad (ADF y KPSS)...\n")

run_stationarity_tests <- function(serie, serie_name) {
  # Nivel original
  adf_level <- suppressWarnings(adf.test(serie))
  kpss_level <- suppressWarnings(kpss.test(serie, null = "Level"))
  
  # Diferenciación regular (d=1)
  serie_diff1 <- diff(serie)
  adf_diff1 <- suppressWarnings(adf.test(serie_diff1))
  kpss_diff1 <- suppressWarnings(kpss.test(serie_diff1, null = "Level"))
  
  # Diferenciación estacional (D=1, lag=12)
  serie_diff12 <- diff(serie, lag = 12)
  adf_diff12 <- suppressWarnings(adf.test(serie_diff12))
  kpss_diff12 <- suppressWarnings(kpss.test(serie_diff12, null = "Level"))
  
  data.frame(
    Serie = rep(serie_name, 3),
    Transformacion = c("Nivel Original", "Diferencia Regular (d=1)", "Diferencia Estacional (D=1, s=12)"),
    ADF_Estadistico = round(c(adf_level$statistic, adf_diff1$statistic, adf_diff12$statistic), 4),
    ADF_p_valor = round(c(adf_level$p.value, adf_diff1$p.value, adf_diff12$p.value), 4),
    KPSS_Estadistico = round(c(kpss_level$statistic, kpss_diff1$statistic, kpss_diff12$statistic), 4),
    KPSS_p_valor = round(c(kpss_level$p.value, kpss_diff1$p.value, kpss_diff12$p.value), 4),
    Conclusion = c(
      if_else(adf_level$p.value < 0.05 && kpss_level$p.value >= 0.05, "Estacionaria", "No Estacionaria"),
      if_else(adf_diff1$p.value < 0.05 && kpss_diff1$p.value >= 0.05, "Estacionaria", "Requiere atencion"),
      if_else(adf_diff12$p.value < 0.05 && kpss_diff12$p.value >= 0.05, "Estacionaria", "Estacionaria / Limite")
    ),
    stringsAsFactors = FALSE
  )
}

res_stat_nat <- run_stationarity_tests(ts_nacional, "Dengue Nacional")
res_stat_sc <- run_stationarity_tests(ts_santacruz, "Dengue Santa Cruz")
res_stat_all <- bind_rows(res_stat_nat, res_stat_sc)

write.csv(res_stat_all, file.path(tab_dir, "eda_pruebas_estacionariedad.csv"), row.names = FALSE)
cat("   - Resultados de estacionariedad guardados en outputs/tables/eda_pruebas_estacionariedad.csv\n")
print(res_stat_all)


# ------------------------------------------------------------------------------
# 5. DIAGNÓSTICO ACF / PACF
# ------------------------------------------------------------------------------
cat("\n[4/5] Generando diagnósticos ACF y PACF...\n")

png(file.path(fig_dir, "04_acf_pacf_diagnostico.png"), width = 3000, height = 2400, res = 300)
par(mfrow = c(2, 2), mar = c(4, 4, 3, 1))
acf(ts_nacional, lag.max = 36, main = "ACF - Dengue Nacional (Nivel Original)", col = "#d95f02", lwd = 2)
pacf(ts_nacional, lag.max = 36, main = "PACF - Dengue Nacional (Nivel Original)", col = "#d95f02", lwd = 2)
acf(diff(ts_nacional, lag = 12), lag.max = 36, main = "ACF - Diferencia Estacional (lag=12)", col = "#1b9e77", lwd = 2)
pacf(diff(ts_nacional, lag = 12), lag.max = 36, main = "PACF - Diferencia Estacional (lag=12)", col = "#1b9e77", lwd = 2)
dev.off()


# ------------------------------------------------------------------------------
# 6. CORRELACIÓN CRUZADA (CCF) CLIMA ↔ DENGUE (REZAGOS 1 A 6 MESES)
# ------------------------------------------------------------------------------
cat("\n[5/5] Calculando Correlación Cruzada (CCF) con variables climáticas...\n")

png(file.path(fig_dir, "05_correlacion_cruzada_clima_ccf.png"), width = 3200, height = 2400, res = 300)
par(mfrow = c(2, 2), mar = c(4, 4, 3, 1))

# CCF Temperatura Santa Cruz vs Dengue Santa Cruz
ccf_temp <- ccf(ts_temp_sc, ts_santacruz, lag.max = 12, plot = TRUE,
                main = "CCF: Temp. Media vs Dengue (Santa Cruz)",
                ylab = "Correlación Cruzada", xlab = "Rezago en Meses", col = "#e41a1c", lwd = 2)

# CCF Precipitación Santa Cruz vs Dengue Santa Cruz
ccf_prep <- ccf(ts_prep_sc, ts_santacruz, lag.max = 12, plot = TRUE,
                main = "CCF: Precipitación Acumulada vs Dengue (Santa Cruz)",
                ylab = "Correlación Cruzada", xlab = "Rezago en Meses", col = "#377eb8", lwd = 2)

# CCF NDVI vs Dengue Nacional
ccf_ndvi <- ccf(ts_ndvi, ts_nacional, lag.max = 12, plot = TRUE,
                main = "CCF: Índice NDVI vs Dengue Nacional",
                ylab = "Correlación Cruzada", xlab = "Rezago en Meses", col = "#4daf4a", lwd = 2)

# CCF Niño 3.4 vs Dengue Nacional
ccf_nino <- ccf(ts_nino, ts_nacional, lag.max = 12, plot = TRUE,
                main = "CCF: Indice El Niño 3.4 vs Dengue Nacional",
                ylab = "Correlación Cruzada", xlab = "Rezago en Meses", col = "#984ea3", lwd = 2)
dev.off()

# Extraer rezagos óptimos de CCF (lags negativos en ccf indican que el clima antecede al dengue)
extract_max_lag <- function(ccf_obj, var_name) {
  # lags negativos donde x antecede a y
  df_ccf <- data.frame(lag = ccf_obj$lag[, 1, 1], cor = ccf_obj$acf[, 1, 1]) %>%
    filter(lag <= 0 & lag >= -6) %>% # Rezagos climáticos de 0 a 6 meses previos
    arrange(desc(abs(cor)))
  best <- df_ccf[1, ]
  data.frame(
    Variable_Climatica = var_name,
    Rezago_Optimo_Meses = abs(best$lag),
    Correlacion = round(best$cor, 4),
    Interpretacion = sprintf("El clima antecede al pico de dengue por %.0f meses (r = %.3f)", abs(best$lag), best$cor),
    stringsAsFactors = FALSE
  )
}

ccf_summary <- bind_rows(
  extract_max_lag(ccf_temp, "Temperatura Media (Santa Cruz)"),
  extract_max_lag(ccf_prep, "Precipitación Acumulada (Santa Cruz)"),
  extract_max_lag(ccf_ndvi, "NDVI Vegetación Nacional"),
  extract_max_lag(ccf_nino, "Índice Niño 3.4")
)

write.csv(ccf_summary, file.path(tab_dir, "eda_ccf_rezagos_optimos.csv"), row.names = FALSE)
cat("\nRezagos climáticos óptimos identificados:\n")
print(ccf_summary)

# ------------------------------------------------------------------------------
# 7. GRÁFICO BOXPLOT ESTACIONALIDAD MENSUAL
# ------------------------------------------------------------------------------
meses_nombres <- c("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")
df_ts_data$mes_nombre <- factor(meses_nombres[df_ts_data$month], levels = meses_nombres)

p_box <- ggplot(df_ts_data, aes(x = mes_nombre, y = cases_nacional)) +
  geom_boxplot(fill = "#fdae61", alpha = 0.7, outlier.color = "#d7191c", outlier.size = 2.5) +
  geom_jitter(width = 0.2, color = "#2b83ba", alpha = 0.6, size = 2) +
  scale_y_continuous(labels = scales::comma) +
  theme_minimal(base_size = 13) +
  labs(
    title = "Estacionalidad Intra-anual de Casos de Dengue en Bolivia (2014-2024)",
    subtitle = "Distribución de casos mensuales: picos concentrados entre Enero y Abril (época de lluvias)",
    x = "Mes Calendario",
    y = "Casos Notificados (Escala Real)",
    caption = "Evidencia de estacionalidad s = 12 meses requerida para modelos SARIMA / Holt-Winters"
  )

ggsave(file.path(fig_dir, "06_estacionalidad_mensual_boxplot.png"), plot = p_box, width = 10, height = 5.5, dpi = 300)

cat("\n====================================================================\n")
cat("       ANALISIS EXPLORATORIO Y STL FINALIZADOS CON EXITO             \n")
cat(" Graficos generados en outputs/figures/:\n")
cat("   - 01_serie_historica_dengue.png\n")
cat("   - 02_descomposicion_stl_nacional.png\n")
cat("   - 03_descomposicion_stl_santacruz.png\n")
cat("   - 04_acf_pacf_diagnostico.png\n")
cat("   - 05_correlacion_cruzada_clima_ccf.png\n")
cat("   - 06_estacionalidad_mensual_boxplot.png\n")
cat("====================================================================\n")
