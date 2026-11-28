# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: 04_pronostico_anual.R
# OBJETIVO: Reentrenamiento con el 100% de la serie histórica (2014-2024),
#           proyección multianual (2025-2027 = 36 meses / 3 años) con intervalos
#           al 80% y 95%, y generación de la tabla resumen agregada por año.
# ==============================================================================

.libPaths(c("r_libs", .libPaths()))
suppressPackageStartupMessages({
  library(forecast)
  library(ggplot2)
  library(dplyr)
  library(tidyr)
  library(zoo)
})

cat("====================================================================\n")
cat("      PRONÓSTICO MULTIANUAL Y CONSOLIDACIÓN POR AÑO (2025-2027)     \n")
cat("====================================================================\n\n")

# Directorios
proc_dir <- file.path("data", "processed")
fig_dir <- file.path("outputs", "figures")
tab_dir <- file.path("outputs", "tables")

# Cargar dataset maestro
df_master <- read.csv(file.path(proc_dir, "master_dataset_ts.csv"), stringsAsFactors = FALSE)
df_ts <- df_master %>%
  filter(!is.na(cases_nacional) & year >= 2014 & year <= 2024) %>%
  arrange(year_month)

n_obs <- nrow(df_ts) # 132 meses (2014-01 a 2024-12)
h_forecast <- 36    # Horizonte de 3 años para Nacional (2025, 2026, 2027)
h_sc_total <- 51    # Horizonte para Santa Cruz desde 2023-10 hasta 2027-12 (15 + 36 meses)

# Serie completa observada
df_sc_obs <- df_ts %>% filter(!is.na(cases_santacruz))
ts_nat_full <- ts(df_ts$cases_nacional, start = c(2014, 1), frequency = 12)
ts_sc_full  <- ts(df_sc_obs$cases_santacruz, start = c(2014, 1), frequency = 12)

# Covariables climáticas del INE observadas y proyectadas
# Clima futuro observado en el INE (2025-01 a 2026-10)
df_future_climate <- df_master %>%
  filter(year_month > "2024-12") %>%
  arrange(year_month)

# Para completar hasta Dic 2027 (36 meses), imputamos con el ciclo estacional medio del INE
monthly_seasonal_climate <- df_master %>%
  filter(year >= 2014) %>%
  group_by(month) %>%
  summarise(
    temp_nat_lag1 = mean(temp_nat_lag1, na.rm = TRUE),
    prep_nat_lag1 = mean(prep_nat_lag1, na.rm = TRUE),
    temp_sc_lag1  = mean(temp_sc_lag1, na.rm = TRUE),
    prep_sc_lag1  = mean(prep_sc_lag1, na.rm = TRUE),
    .groups = "drop"
  )

future_dates <- seq(as.Date("2025-01-01"), as.Date("2027-12-01"), by = "month")
df_future_36 <- data.frame(
  date = future_dates,
  year_month = format(future_dates, "%Y-%m"),
  year = as.integer(format(future_dates, "%Y")),
  month = as.integer(format(future_dates, "%m")),
  stringsAsFactors = FALSE
) %>%
  left_join(df_future_climate %>% select(year_month, temp_nat_lag1, prep_nat_lag1, temp_sc_lag1, prep_sc_lag1), by = "year_month") %>%
  left_join(monthly_seasonal_climate, by = "month", suffix = c("", "_clim")) %>%
  mutate(
    temp_nat_lag1 = if_else(!is.na(temp_nat_lag1), temp_nat_lag1, temp_nat_lag1_clim),
    prep_nat_lag1 = if_else(!is.na(prep_nat_lag1), prep_nat_lag1, prep_nat_lag1_clim),
    temp_sc_lag1  = if_else(!is.na(temp_sc_lag1), temp_sc_lag1, temp_sc_lag1_clim),
    prep_sc_lag1  = if_else(!is.na(prep_sc_lag1), prep_sc_lag1, prep_sc_lag1_clim)
  )

# Para Santa Cruz (desde 2023-10 hasta 2027-12 = 51 meses)
df_sc_bridge_clim <- df_ts %>%
  filter(year_month >= "2023-10" & year_month <= "2024-12") %>%
  select(year_month, temp_sc_lag1, prep_sc_lag1)

xreg_future_nat <- as.matrix(df_future_36 %>% select(temp_nat_lag1, prep_nat_lag1))
xreg_future_sc  <- as.matrix(bind_rows(
  df_sc_bridge_clim %>% select(temp_sc_lag1, prep_sc_lag1),
  df_future_36 %>% select(temp_sc_lag1, prep_sc_lag1)
))
xreg_full_nat   <- as.matrix(df_ts %>% select(temp_nat_lag1, prep_nat_lag1))
xreg_full_sc    <- as.matrix(df_sc_obs %>% select(temp_sc_lag1, prep_sc_lag1))

# ==============================================================================
# 1. REENTRENAMIENTO AL 100% HISTÓRICO
# ==============================================================================
cat("[1/4] Reentrenando modelos al 100% de la serie observada (132 meses Nac / 117 meses SC)...\n")

# Estabilización de Box-Cox con cota inferior en 0 para evitar explosión de colas
lambda_nat <- BoxCox.lambda(ts_nat_full, lower = 0, upper = 1)
lambda_sc  <- BoxCox.lambda(ts_sc_full, lower = 0, upper = 1)

# Modelo SARIMA Nacional al 100% con corrección de sesgo
fit_sarima_nat_full <- auto.arima(ts_nat_full, seasonal = TRUE, lambda = lambda_nat, biasadj = TRUE, stepwise = FALSE, approximation = FALSE)
fc_sarima_nat_36    <- forecast(fit_sarima_nat_full, h = h_forecast, level = c(80, 95), biasadj = TRUE)

# Modelo SARIMAX Nacional al 100%
fit_sarimax_nat_full <- auto.arima(ts_nat_full, xreg = xreg_full_nat, seasonal = TRUE, lambda = lambda_nat, biasadj = TRUE, stepwise = FALSE, approximation = FALSE)
fc_sarimax_nat_36    <- forecast(fit_sarimax_nat_full, xreg = xreg_future_nat, level = c(80, 95), biasadj = TRUE)

# Modelo SARIMA Santa Cruz al 100% observado (117 meses: 2014-01 a 2023-09)
fit_sarima_sc_full <- auto.arima(ts_sc_full, seasonal = TRUE, lambda = lambda_sc, biasadj = TRUE, stepwise = FALSE, approximation = FALSE)
fc_sarima_sc_51    <- forecast(fit_sarima_sc_full, h = h_sc_total, level = c(80, 95), biasadj = TRUE)

# Modelo SARIMAX Santa Cruz al 100% observado (117 meses)
fit_sarimax_sc_full <- auto.arima(ts_sc_full, xreg = xreg_full_sc, seasonal = TRUE, lambda = lambda_sc, biasadj = TRUE, stepwise = FALSE, approximation = FALSE)
fc_sarimax_sc_51    <- forecast(fit_sarimax_sc_full, xreg = xreg_future_sc, level = c(80, 95), biasadj = TRUE)

cat(sprintf("   - SARIMA Nacional 100%%: %s (lambda = %.3f)\n",
            paste(arimaorder(fit_sarima_nat_full), collapse = ","), fit_sarima_nat_full$lambda))
cat(sprintf("   - SARIMA Santa Cruz 100%% obs: %s (lambda = %.3f)\n",
            paste(arimaorder(fit_sarima_sc_full), collapse = ","), fit_sarima_sc_full$lambda))


# ==============================================================================
# 2. GENERACIÓN DE TABLA MENSUAL DETALLADA DE PRONÓSTICO
# ==============================================================================
cat("\n[2/4] Consolidando proyecciones mensuales detalladas (2025-2027)...\n")

idx_sc_25_27 <- 16:51

df_fc_detail <- data.frame(
  Fecha = df_future_36$date,
  Año = df_future_36$year,
  Mes = df_future_36$month,
  Mes_Nombre = factor(c("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")[df_future_36$month],
                      levels = c("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")),
  # Nacional SARIMA
  Nacional_Punto = round(pmax(as.numeric(fc_sarima_nat_36$mean), 0)),
  Nacional_Low80 = round(pmax(as.numeric(fc_sarima_nat_36$lower[, 1]), 0)),
  Nacional_High80 = round(pmax(as.numeric(fc_sarima_nat_36$upper[, 1]), 0)),
  Nacional_Low95 = round(pmax(as.numeric(fc_sarima_nat_36$lower[, 2]), 0)),
  Nacional_High95 = round(pmax(as.numeric(fc_sarima_nat_36$upper[, 2]), 0)),
  # Nacional SARIMAX
  Nacional_SARIMAX = round(pmax(as.numeric(fc_sarimax_nat_36$mean), 0)),
  # Santa Cruz SARIMA (meses 16..51 corresponden a 2025-01..2027-12)
  SantaCruz_Punto = round(pmax(as.numeric(fc_sarima_sc_51$mean)[idx_sc_25_27], 0)),
  SantaCruz_Low80 = round(pmax(as.numeric(fc_sarima_sc_51$lower[idx_sc_25_27, 1]), 0)),
  SantaCruz_High80 = round(pmax(as.numeric(fc_sarima_sc_51$upper[idx_sc_25_27, 1]), 0)),
  SantaCruz_Low95 = round(pmax(as.numeric(fc_sarima_sc_51$lower[idx_sc_25_27, 2]), 0)),
  SantaCruz_High95 = round(pmax(as.numeric(fc_sarima_sc_51$upper[idx_sc_25_27, 2]), 0)),
  # Santa Cruz SARIMAX
  SantaCruz_SARIMAX = round(pmax(as.numeric(fc_sarimax_sc_51$mean)[idx_sc_25_27], 0)),
  stringsAsFactors = FALSE
)

write.csv(df_fc_detail, file.path(tab_dir, "pronostico_mensual_detallado.csv"), row.names = FALSE)


# ==============================================================================
# 3. TABLA CONSOLIDADA ANUAL CON SIMULACIÓN DE TRAYECTORIAS
# ==============================================================================
cat("\n[3/4] Generando Tabla Consolidada Anual mediante simulación de trayectorias (2,000 réplicas)...\n")

set.seed(123)
sims_nat <- replicate(2000, simulate(fit_sarima_nat_full, nsim = h_forecast, bootstrap = TRUE))
sims_sc  <- replicate(2000, simulate(fit_sarima_sc_full, nsim = h_sc_total, bootstrap = TRUE))

ann_sim_nat <- list(
  "2025" = colSums(pmax(sims_nat[1:12, ], 0)),
  "2026" = colSums(pmax(sims_nat[13:24, ], 0)),
  "2027" = colSums(pmax(sims_nat[25:36, ], 0))
)

ann_sim_sc <- list(
  "2025" = colSums(pmax(sims_sc[16:27, ], 0)),
  "2026" = colSums(pmax(sims_sc[28:39, ], 0)),
  "2027" = colSums(pmax(sims_sc[40:51, ], 0))
)

meses_lab <- c("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")

tabla_anual_nat <- df_fc_detail %>%
  group_by(Año) %>%
  summarise(
    Serie = "Bolivia (Total Nacional)",
    Total_Anual_Estimado = sum(Nacional_Punto),
    Promedio_Mensual = round(mean(Nacional_Punto)),
    Mes_Pico = meses_lab[Mes[which.max(Nacional_Punto)]],
    Casos_Mes_Pico = max(Nacional_Punto),
    Intervalo_Low95_Total = round(unname(quantile(ann_sim_nat[[as.character(first(Año))]], 0.025))),
    Intervalo_High95_Total = round(unname(quantile(ann_sim_nat[[as.character(first(Año))]], 0.975))),
    Total_Anual_SARIMAX = sum(Nacional_SARIMAX),
    .groups = "drop"
  )

tabla_anual_sc <- df_fc_detail %>%
  group_by(Año) %>%
  summarise(
    Serie = "Santa Cruz (Foco Regional)",
    Total_Anual_Estimado = sum(SantaCruz_Punto),
    Promedio_Mensual = round(mean(SantaCruz_Punto)),
    Mes_Pico = meses_lab[Mes[which.max(SantaCruz_Punto)]],
    Casos_Mes_Pico = max(SantaCruz_Punto),
    Intervalo_Low95_Total = round(unname(quantile(ann_sim_sc[[as.character(first(Año))]], 0.025))),
    Intervalo_High95_Total = round(unname(quantile(ann_sim_sc[[as.character(first(Año))]], 0.975))),
    Total_Anual_SARIMAX = sum(SantaCruz_SARIMAX),
    .groups = "drop"
  )

tabla_anual_consolidada <- bind_rows(tabla_anual_nat, tabla_anual_sc)
write.csv(tabla_anual_consolidada, file.path(tab_dir, "tabla_pronostico_anual_consolidado.csv"), row.names = FALSE)

cat("\n====================================================================\n")
cat("          TABLA RESUMEN CONSOLIDADA POR AÑOS PROYECTADOS             \n")
cat("====================================================================\n")
print(as.data.frame(tabla_anual_consolidada))


# ==============================================================================
# 4. GRÁFICOS DE ALTA RESOLUCIÓN: PRONÓSTICO MULTIANUAL Y BARRAS
# ==============================================================================
cat("\n[4/4] Creando visualizaciones de pronóstico multianual (300 dpi)...\n")

# Gráfico Nacional 2014-2027
png(file.path(fig_dir, "09_pronostico_multianual_nacional.png"), width = 3400, height = 2200, res = 300)
plot(fc_sarima_nat_36,
     main = "Pronóstico Multianual de Dengue en Bolivia (2025-2027) con SARIMA Box-Cox",
     xlab = "Año Calendario", ylab = "Casos Mensuales Notificados",
     col = "#d95f02", lwd = 1.6, fcol = "#7570b3", flwd = 2.2,
     shaded = TRUE, shadecols = c("#ccebc5", "#e6f5c9"))
legend("topleft", legend = c("Histórico Observado (2014-2024)", "Pronóstico SARIMA (2025-2027)", "Banda Confianza 80%", "Banda Confianza 95%"),
       col = c("#d95f02", "#7570b3", "#ccebc5", "#e6f5c9"), lwd = c(2, 2, 8, 8), bty = "n")
grid()
dev.off()

# Gráfico Santa Cruz 2014-2027 (entrenado solo con 117 meses observados hasta 2023-09)
png(file.path(fig_dir, "10_pronostico_multianual_santacruz.png"), width = 3400, height = 2200, res = 300)
plot(fc_sarima_sc_51,
     main = "Pronóstico Multianual de Dengue en Santa Cruz (2023-10 a 2027-12) con SARIMA Box-Cox",
     sub = "Entrenado estrictamente con 117 meses observados (2014-01 a 2023-09); tramo 2023-10 a 2024-12 sin desagregación pública",
     xlab = "Año Calendario", ylab = "Casos Mensuales Notificados",
     col = "#1b9e77", lwd = 1.6, fcol = "#e7298a", flwd = 2.2,
     shaded = TRUE, shadecols = c("#fed9a6", "#ffffcc"))
usr <- par("usr")
rect(2023 + 9/12, usr[3], 2025, usr[4], col = adjustcolor("#e7298a", alpha.f = 0.08), border = NA)
abline(v = 2023 + 9/12, lty = 3, col = "gray35", lwd = 1.4)
legend("topleft",
       legend = c("Observado Zenodo (2014-01 a 2023-09)",
                  "Sin desagregación pública (2023-10 a 2024-12)",
                  "Pronóstico SARIMA (2023-10 a 2027-12)",
                  "Banda Confianza 80%",
                  "Banda Confianza 95%"),
       col = c("#1b9e77", adjustcolor("#e7298a", alpha.f = 0.25), "#e7298a", "#fed9a6", "#ffffcc"),
       lty = c(1, 1, 1, 1, 1),
       lwd = c(2, 8, 2.2, 8, 8), bty = "n", cex = 0.90)
grid()
dev.off()

# Gráfico Comparativo Anual de Barras (Histórico vs Pronóstico)
df_hist_anual <- df_ts %>%
  group_by(year) %>%
  summarise(
    Casos = sum(cases_nacional),
    Tipo = "Histórico Observado",
    Low95 = NA_real_,
    High95 = NA_real_,
    .groups = "drop"
  )

df_pred_anual <- tabla_anual_nat %>%
  transmute(
    year = Año,
    Casos = Total_Anual_Estimado,
    Tipo = "Proyección SARIMA",
    Low95 = Intervalo_Low95_Total,
    High95 = Intervalo_High95_Total
  )

df_barras <- bind_rows(df_hist_anual, df_pred_anual)

p_bar <- ggplot(df_barras, aes(x = factor(year), y = Casos, fill = Tipo)) +
  geom_col(width = 0.7, alpha = 0.85) +
  geom_errorbar(aes(ymin = Low95, ymax = High95), width = 0.3, color = "#252525", linewidth = 0.8, na.rm = TRUE) +
  geom_text(aes(label = scales::comma(Casos)), vjust = -0.5, size = 3.6, fontface = "bold") +
  scale_fill_manual(values = c("Histórico Observado" = "#1f78b4", "Proyección SARIMA" = "#e31a1c")) +
  scale_y_continuous(labels = scales::comma, expand = expansion(mult = c(0, 0.15))) +
  theme_minimal(base_size = 13) +
  theme(
    legend.position = "top",
    legend.title = element_blank(),
    plot.title = element_text(face = "bold", size = 15),
    panel.grid.minor = element_blank()
  ) +
  labs(
    title = "Comparación Histórica y Proyección Anual de Casos de Dengue en Bolivia (2014-2027)",
    subtitle = "Barras rojas con barras de error representan el total anual esperado con intervalos del 95%",
    x = "Año",
    y = "Total Casos Notificados al Año",
    caption = "Modelo: SARIMA Box-Cox reentrenado con el 100% de la serie histórica"
  )

ggsave(file.path(fig_dir, "11_pronostico_comparativo_anual_barras.png"), plot = p_bar, width = 11, height = 6, dpi = 300)

cat("\n====================================================================\n")
cat("      PRONÓSTICO MULTIANUAL Y TABLAS CONCLUIDOS CON ÉXITO            \n")
cat(" Salidas generadas:\n")
cat("   - outputs/tables/tabla_pronostico_anual_consolidado.csv\n")
cat("   - outputs/tables/pronostico_mensual_detallado.csv\n")
cat("   - outputs/figures/09_pronostico_multianual_nacional.png\n")
cat("   - outputs/figures/10_pronostico_multianual_santacruz.png\n")
cat("   - outputs/figures/11_pronostico_comparativo_anual_barras.png\n")
cat("====================================================================\n")
