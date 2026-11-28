# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: 03_modelos_ts.R
# OBJETIVO: Competencia formal de modelos de series temporales en R:
#           - Partición cronológica estricta: Train (2014-2022) / Test (2023-2024 = 24 meses)
#           - Modelo 1: Regresión Lineal de Cátedra (tslm: trend + season)
#           - Modelo 2: Holt-Winters (Aditivo y Log-Amortiguado)
#           - Modelo 3: SARIMA con transformación Box-Cox (auto.arima, lambda='auto')
#           - Modelo 4: SARIMAX Climático con covariables INE rezagadas (lags 1-2)
#           - Evaluación exacta: RMSE, MAE, MAPE y Diagnóstico de Residuos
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
cat("          COMPETENCIA DE MODELOS DE SERIES DE TIEMPO EN R           \n")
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

n_total <- nrow(df_ts) # 132 meses
n_test <- 24           # 24 meses (2023-01 a 2024-12)
n_train <- n_total - n_test # 108 meses (2014-01 a 2022-12)
n_test_sc <- 9          # Santa Cruz solo hasta Sep-2023: el resto es estimado

cat(sprintf("Partición cronológica temporal estricta:\n"))
cat(sprintf("   - Conjunto de Entrenamiento (Train): %d meses (2014-01 a 2022-12)\n", n_train))
cat(sprintf("   - Conjunto de Prueba (Test):        %d meses (2023-01 a 2024-12) [2 Años Completos]\n\n", n_test))

# Crear series ts completas, train y test
df_sc_obs <- df_ts %>% filter(!is.na(cases_santacruz))
ts_nacional_all <- ts(df_ts$cases_nacional, start = c(2014, 1), frequency = 12)
ts_sc_all       <- ts(df_sc_obs$cases_santacruz, start = c(2014, 1), frequency = 12)

train_ts_nat <- window(ts_nacional_all, start = c(2014, 1), end = c(2022, 12))
test_ts_nat  <- window(ts_nacional_all, start = c(2023, 1), end = c(2024, 12))

train_ts_sc  <- window(ts_sc_all, start = c(2014, 1), end = c(2022, 12))
test_ts_sc   <- window(ts_sc_all, start = c(2023, 1), end = c(2023, 9))

# Covariables climáticas del INE (Temp y Prep rezagadas 1 mes)
xreg_nat_all <- as.matrix(df_ts %>% select(temp_nat_lag1, prep_nat_lag1))
xreg_sc_all  <- as.matrix(df_sc_obs %>% select(temp_sc_lag1, prep_sc_lag1))

xreg_train_nat <- xreg_nat_all[1:n_train, ]
xreg_test_nat  <- xreg_nat_all[(n_train + 1):n_total, ]

xreg_train_sc  <- xreg_sc_all[1:n_train, ]
xreg_test_sc   <- xreg_sc_all[(n_train + 1):(n_train + n_test_sc), ]

# Función de cálculo de métricas de precisión y diagnóstico
calc_metrics <- function(actual, predicted, model_name, serie_name, model_obj = NULL) {
  actual <- as.numeric(actual)
  predicted <- pmax(as.numeric(predicted), 0) # Casos no pueden ser negativos
  
  rmse <- sqrt(mean((actual - predicted)^2))
  mae  <- mean(abs(actual - predicted))
  mape <- mean(abs(actual - predicted) / pmax(actual, 1)) * 100 # Protegido contra ceros
  
  lb_p <- NA
  aicc_val <- NA
  if (!is.null(model_obj)) {
    res <- tryCatch(residuals(model_obj), error = function(e) NULL)
    if (!is.null(res) && length(na.omit(res)) > 12) {
      bt <- tryCatch(Box.test(na.omit(res), lag = 12, type = "Ljung-Box"), error = function(e) NULL)
      # Preserve full precision so very small p-values are not serialized as 0.0000.
      if (!is.null(bt)) lb_p <- bt$p.value
    }
    if ("aicc" %in% names(model_obj)) {
      aicc_val <- round(model_obj$aicc, 1)
    } else if (inherits(model_obj, "lm")) {
      aicc_val <- round(AIC(model_obj), 1)
    }
  }
  
  data.frame(
    Serie = serie_name,
    Periodo_Test = if (serie_name == "Santa Cruz") "2023-01 a 2023-09 (observado)" else "2023-01 a 2024-12",
    Modelo = model_name,
    RMSE = round(rmse, 2),
    MAE = round(mae, 2),
    MAPE_pct = round(mape, 2),
    LjungBox_p = ifelse(is.na(lb_p), "N/A", as.character(lb_p)),
    AICc = ifelse(is.na(aicc_val), "N/A", as.character(aicc_val)),
    stringsAsFactors = FALSE
  )
}

# ==============================================================================
# MODELADO SERIE NACIONAL
# ==============================================================================
cat("[1/4] Entrenando Modelos para Serie Nacional (Bolivia)...\n")

# Modelo 0: Línea Base Estacional (Seasonal Naïve)
mod0_snaive_nat <- snaive(train_ts_nat, h = n_test)

# Modelo 1: Regresión Lineal de Cátedra (tslm: trend + season)
mod1_lm_nat <- tslm(train_ts_nat ~ trend + season)
fc1_lm_nat  <- forecast(mod1_lm_nat, h = n_test)

# Modelo 2: Suavizamiento Exponencial Holt-Winters con ajuste de sesgo de Jensen
train_log_nat <- log1p(train_ts_nat)
mod2_hw_nat   <- HoltWinters(train_log_nat, seasonal = "additive")
fc2_hw_log    <- forecast(mod2_hw_nat, h = n_test, level = 95)
sigma_hw_nat  <- (as.numeric(fc2_hw_log$upper[, 1]) - as.numeric(fc2_hw_log$mean)) / qnorm(0.975)
fc2_hw_nat    <- pmax(0, exp(as.numeric(fc2_hw_log$mean) + 0.5 * sigma_hw_nat^2) - 1)

# Modelo 3: SARIMA Automático con Box-Cox y biasadj = TRUE
mod3_arima_nat <- auto.arima(train_ts_nat, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
fc3_arima_nat  <- forecast(mod3_arima_nat, h = n_test, biasadj = TRUE)

# Modelo 4: SARIMAX Climático con Covariables INE Rezagadas y biasadj = TRUE
mod4_sarimax_nat <- auto.arima(train_ts_nat, xreg = xreg_train_nat, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
fc4_sarimax_nat  <- forecast(mod4_sarimax_nat, xreg = xreg_test_nat, biasadj = TRUE)

cat(sprintf("   - Modelo SARIMA Nacional seleccionado: %s (lambda = %.3f)\n",
            arimaorder(mod3_arima_nat) %>% paste(collapse = ","), mod3_arima_nat$lambda))
cat(sprintf("   - Modelo SARIMAX Nacional seleccionado: %s\n",
            arimaorder(mod4_sarimax_nat) %>% paste(collapse = ",")))

# Métricas Nacional
metrics_nat <- bind_rows(
  calc_metrics(test_ts_nat, mod0_snaive_nat$mean, "0. Línea Base (Seasonal Naive)", "Nacional", mod0_snaive_nat),
  calc_metrics(test_ts_nat, fc1_lm_nat$mean, "1. Regresión Lineal (tslm)", "Nacional", mod1_lm_nat),
  calc_metrics(test_ts_nat, fc2_hw_nat, "2. Holt-Winters (Log-Aditivo)", "Nacional", NULL),
  calc_metrics(test_ts_nat, fc3_arima_nat$mean, "3. SARIMA (Box-Cox)", "Nacional", mod3_arima_nat),
  calc_metrics(test_ts_nat, fc4_sarimax_nat$mean, "4. SARIMAX Climático (INE)", "Nacional", mod4_sarimax_nat)
) %>% arrange(RMSE)

# ==============================================================================
# MODELADO SERIE REGIONAL FOCO (SANTA CRUZ)
# ==============================================================================
cat("\n[2/4] Entrenando Modelos para Serie Regional Foco (Santa Cruz)...\n")

# Modelo 0: Línea Base Estacional
mod0_snaive_sc <- snaive(train_ts_sc, h = n_test_sc)

# Modelo 1: Regresión Lineal
mod1_lm_sc <- tslm(train_ts_sc ~ trend + season)
fc1_lm_sc  <- forecast(mod1_lm_sc, h = n_test_sc)

# Modelo 2: Holt-Winters con ajuste de sesgo de Jensen
mod2_hw_sc   <- HoltWinters(log1p(train_ts_sc), seasonal = "additive")
fc2_hw_sc_lg <- forecast(mod2_hw_sc, h = n_test_sc, level = 95)
sigma_hw_sc  <- (as.numeric(fc2_hw_sc_lg$upper[, 1]) - as.numeric(fc2_hw_sc_lg$mean)) / qnorm(0.975)
fc2_hw_sc    <- pmax(0, exp(as.numeric(fc2_hw_sc_lg$mean) + 0.5 * sigma_hw_sc^2) - 1)

# Modelo 3: SARIMA Box-Cox con biasadj = TRUE
mod3_arima_sc <- auto.arima(train_ts_sc, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
fc3_arima_sc  <- forecast(mod3_arima_sc, h = n_test_sc, biasadj = TRUE)

# Modelo 4: SARIMAX Climático INE con biasadj = TRUE
mod4_sarimax_sc <- auto.arima(train_ts_sc, xreg = xreg_train_sc, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
fc4_sarimax_sc  <- forecast(mod4_sarimax_sc, xreg = xreg_test_sc, biasadj = TRUE)

metrics_sc <- bind_rows(
  calc_metrics(test_ts_sc, mod0_snaive_sc$mean, "0. Línea Base (Seasonal Naive)", "Santa Cruz", mod0_snaive_sc),
  calc_metrics(test_ts_sc, fc1_lm_sc$mean, "1. Regresión Lineal (tslm)", "Santa Cruz", mod1_lm_sc),
  calc_metrics(test_ts_sc, fc2_hw_sc, "2. Holt-Winters (Log-Aditivo)", "Santa Cruz", NULL),
  calc_metrics(test_ts_sc, fc3_arima_sc$mean, "3. SARIMA (Box-Cox)", "Santa Cruz", mod3_arima_sc),
  calc_metrics(test_ts_sc, fc4_sarimax_sc$mean, "4. SARIMAX Climático (INE)", "Santa Cruz", mod4_sarimax_sc)
) %>% arrange(RMSE)

# Consolidar tabla de métricas
all_metrics <- bind_rows(metrics_nat, metrics_sc)
write.csv(all_metrics, file.path(tab_dir, "metricas_competencia_modelos.csv"), row.names = FALSE)

cat("\n====================================================================\n")
cat("            TABLA COMPARATIVA DE DESEMPEÑO (SOBRE TEST)\n")
cat("====================================================================\n")
print(all_metrics)


# ==============================================================================
# GRÁFICO DE COMPETENCIA REAL VS MODELOS EN TEST (2023-2024)
# ==============================================================================
cat("\n[3/4] Generando visualizaciones de competencia Real vs Modelos...\n")

test_dates <- seq(as.Date("2023-01-01"), as.Date("2024-12-01"), by = "month")
test_dates_sc <- seq(as.Date("2023-01-01"), as.Date("2023-09-01"), by = "month")
df_comp_nat <- data.frame(
  Fecha = rep(test_dates, 6),
  Casos = c(
    as.numeric(test_ts_nat),
    pmax(as.numeric(mod0_snaive_nat$mean), 0),
    pmax(as.numeric(fc1_lm_nat$mean), 0),
    pmax(as.numeric(fc2_hw_nat), 0),
    pmax(as.numeric(fc3_arima_nat$mean), 0),
    pmax(as.numeric(fc4_sarimax_nat$mean), 0)
  ),
  Modelo = rep(c("Observado Real", "0. Línea Base (Seasonal Naive)", "1. Regresión Lineal", "2. Holt-Winters", "3. SARIMA (Box-Cox)", "4. SARIMAX Climático"), each = n_test),
  Serie = "Nacional",
  stringsAsFactors = FALSE
)

df_comp_sc <- data.frame(
  Fecha = rep(test_dates_sc, 6),
  Casos = c(
    as.numeric(test_ts_sc),
    pmax(as.numeric(mod0_snaive_sc$mean), 0),
    pmax(as.numeric(fc1_lm_sc$mean), 0),
    pmax(as.numeric(fc2_hw_sc), 0),
    pmax(as.numeric(fc3_arima_sc$mean), 0),
    pmax(as.numeric(fc4_sarimax_sc$mean), 0)
  ),
  Modelo = rep(c("Observado Real", "0. Línea Base (Seasonal Naive)", "1. Regresión Lineal", "2. Holt-Winters", "3. SARIMA (Box-Cox)", "4. SARIMAX Climático"), each = n_test_sc),
  Serie = "Santa Cruz",
  stringsAsFactors = FALSE
)

df_comp_all <- bind_rows(df_comp_nat, df_comp_sc)
write.csv(df_comp_all, file.path(tab_dir, "predicciones_test_comparativa.csv"), row.names = FALSE)

p_comp <- ggplot(df_comp_nat, aes(x = Fecha, y = Casos, color = Modelo, linetype = Modelo)) +
  geom_line(aes(linewidth = Modelo == "Observado Real")) +
  geom_point(data = filter(df_comp_nat, Modelo == "Observado Real"), size = 2.5, color = "black") +
  scale_linewidth_manual(values = c("TRUE" = 1.4, "FALSE" = 1.0), guide = "none") +
  scale_color_manual(values = c(
    "Observado Real" = "black",
    "0. Línea Base (Seasonal Naive)" = "#66a61e",
    "1. Regresión Lineal" = "#7570b3",
    "2. Holt-Winters" = "#1b9e77",
    "3. SARIMA (Box-Cox)" = "#d95f02",
    "4. SARIMAX Climático" = "#e7298a"
  )) +
  scale_linetype_manual(values = c(
    "Observado Real" = "solid",
    "0. Línea Base (Seasonal Naive)" = "twodash",
    "1. Regresión Lineal" = "dotdash",
    "2. Holt-Winters" = "dashed",
    "3. SARIMA (Box-Cox)" = "solid",
    "4. SARIMAX Climático" = "solid"
  )) +
  scale_y_continuous(labels = scales::comma) +
  scale_x_date(date_breaks = "2 months", date_labels = "%b %Y") +
  theme_minimal(base_size = 13) +
  theme(
    legend.position = "top",
    legend.title = element_blank(),
    plot.title = element_text(face = "bold", size = 15),
    panel.grid.minor = element_blank()
  ) +
  labs(
    title = "Comparación temporal: pronósticos frente a datos observados",
    subtitle = "Bolivia: ene-2023–dic-2024 | Santa Cruz: ene-sep 2023 observado | Entrenamiento: 2014-2022",
    x = "Mes",
    y = "Casos Mensuales Notificados",
    caption = "La prueba regional termina antes del tramo estimado de Santa Cruz; la línea estacional ingenua se muestra en verde."
  )

ggsave(file.path(fig_dir, "07_competencia_modelos_test.png"), plot = p_comp, width = 11, height = 6, dpi = 300)


# ==============================================================================
# DIAGNÓSTICO DE RESIDUOS DEL MODELO GANADOR (CHECKRESIDUALS)
# ==============================================================================
cat("\n[4/4] Ejecutando diagnóstico de residuos del modelo ganador...\n")
best_model_name <- metrics_nat$Modelo[1]
cat(sprintf("   - Modelo ganador Nacional: %s (Menor RMSE = %.2f)\n", best_model_name, metrics_nat$RMSE[1]))

png(file.path(fig_dir, "08_residuos_modelo_ganador.png"), width = 3000, height = 2400, res = 300)
if (grepl("SARIMAX", best_model_name)) {
  checkresiduals(mod4_sarimax_nat)
} else if (grepl("SARIMA", best_model_name)) {
  checkresiduals(mod3_arima_nat)
} else {
  checkresiduals(mod1_lm_nat)
}
dev.off()

# ==============================================================================
# VALIDACIÓN EXPANSIVA DE ORIGEN MÓVIL (ROLLING-ORIGIN OCT-SEP, h = 12 MESES)
# ==============================================================================
cat("\n[5/5] Ejecutando validación expansiva de origen móvil (Oct-Sep, h=12)...\n")

run_rolling_origin <- function(ts_full, xreg_full, serie_label, train_end_years) {
  fold_results <- list()
  for (i in seq_along(train_end_years)) {
    end_yr <- train_end_years[i]
    tr_ts <- window(ts_full, end = c(end_yr, 9))
    te_ts <- window(ts_full, start = c(end_yr, 10), end = c(end_yr + 1, 9))
    n_tr <- length(tr_ts)
    h_f  <- length(te_ts)
    xr_tr <- xreg_full[1:n_tr, , drop = FALSE]
    xr_te <- xreg_full[(n_tr + 1):(n_tr + h_f), , drop = FALSE]
    
    # 0. Seasonal Naive
    p_snaive <- pmax(as.numeric(snaive(tr_ts, h = h_f)$mean), 0)
    # 1. tslm
    p_lm     <- pmax(as.numeric(forecast(tslm(tr_ts ~ trend + season), h = h_f)$mean), 0)
    # 2. Holt-Winters Log con ajuste de Jensen
    hw_lg    <- forecast(HoltWinters(log1p(tr_ts), seasonal = "additive"), h = h_f, level = 95)
    sig_hw   <- (as.numeric(hw_lg$upper[, 1]) - as.numeric(hw_lg$mean)) / qnorm(0.975)
    p_hw     <- pmax(0, exp(as.numeric(hw_lg$mean) + 0.5 * sig_hw^2) - 1)
    # 3. SARIMA Box-Cox biasadj = TRUE
    m_ari    <- auto.arima(tr_ts, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
    p_ari    <- pmax(as.numeric(forecast(m_ari, h = h_f, biasadj = TRUE)$mean), 0)
    # 4. SARIMAX Climático biasadj = TRUE
    m_sx     <- auto.arima(tr_ts, xreg = xr_tr, seasonal = TRUE, lambda = "auto", biasadj = TRUE, stepwise = TRUE)
    p_sx     <- pmax(as.numeric(forecast(m_sx, xreg = xr_te, biasadj = TRUE)$mean), 0)
    
    act <- as.numeric(te_ts)
    calc_err <- function(pred, mname) {
      data.frame(
        Serie = serie_label,
        Pliegue = paste0(end_yr, "-10 a ", end_yr + 1, "-09"),
        Modelo = mname,
        RMSE = round(sqrt(mean((act - pred)^2)), 2),
        MAE  = round(mean(abs(act - pred)), 2),
        MAPE_pct = round(mean(abs(act - pred) / pmax(act, 1)) * 100, 2),
        stringsAsFactors = FALSE
      )
    }
    fold_results[[length(fold_results) + 1]] <- bind_rows(
      calc_err(p_snaive, "0. Línea Base (Seasonal Naive)"),
      calc_err(p_lm,     "1. Regresión Lineal (tslm)"),
      calc_err(p_hw,     "2. Holt-Winters (Log-Aditivo)"),
      calc_err(p_ari,    "3. SARIMA (Box-Cox)"),
      calc_err(p_sx,     "4. SARIMAX Climático (INE)")
    )
  }
  bind_rows(fold_results)
}

ro_nat <- run_rolling_origin(ts_nacional_all, xreg_nat_all, "Nacional", c(2019, 2020, 2021, 2022, 2023))
ro_sc  <- run_rolling_origin(ts_sc_all, xreg_sc_all, "Santa Cruz", c(2019, 2020, 2021, 2022))

ro_summary <- bind_rows(ro_nat, ro_sc) %>%
  group_by(Serie, Modelo) %>%
  summarise(
    Pliegues = n(),
    RMSE_Promedio = round(mean(RMSE), 2),
    MAE_Promedio  = round(mean(MAE), 2),
    MAPE_Promedio_pct = round(mean(MAPE_pct), 2),
    .groups = "drop"
  ) %>%
  arrange(Serie, RMSE_Promedio)

write.csv(ro_summary, file.path(tab_dir, "metricas_rolling_origin.csv"), row.names = FALSE)
print(ro_summary)

# Guardar modelos entrenados en un archivo RData para el script de pronóstico multianual
save(
  mod1_lm_nat, mod2_hw_nat, mod3_arima_nat, mod4_sarimax_nat,
  mod1_lm_sc, mod2_hw_sc, mod3_arima_sc, mod4_sarimax_sc,
  ts_nacional_all, ts_sc_all, xreg_nat_all, xreg_sc_all,
  all_metrics, ro_summary,
  file = file.path(proc_dir, "modelos_entrenados.RData")
)

cat("\n====================================================================\n")
cat("      COMPETENCIA Y EVALUACIÓN DE MODELOS CONCLUIDA CON ÉXITO        \n")
cat(" Salidas generadas:\n")
cat("   - outputs/tables/metricas_competencia_modelos.csv\n")
cat("   - outputs/figures/07_competencia_modelos_test.png\n")
cat("   - outputs/figures/08_residuos_modelo_ganador.png\n")
cat("   - data/processed/modelos_entrenados.RData\n")
cat("====================================================================\n")
