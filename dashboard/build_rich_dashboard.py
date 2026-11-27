# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: dashboard/build_rich_dashboard.py
# OBJETIVO: Generador integral del Dashboard Interactivo con el sistema de diseño
#           de dengue-bolivia/site (Fraunces + Inter, Mapa SVG de Bolivia,
#           Modo Oscuro/Claro, Canal Endémico OPS, Escenario Megabrote 2027,
#           Backtesting 2023-2024, Calibración con Boletines 2025-2026 y Bitácora).
# ==============================================================================

import os
import json
import numpy as np
import pandas as pd

def build():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    proc_dir = os.path.join(base_dir, "data", "processed")
    tab_dir = os.path.join(base_dir, "outputs", "tables")
    dash_dir = os.path.join(base_dir, "dashboard")
    dengue_bo_dir = os.path.join(base_dir, "dengue-bolivia")

    # 1. Cargar datos maestros
    df_m = pd.read_csv(os.path.join(proc_dir, "master_dataset_ts.csv"))
    df_fc = pd.read_csv(os.path.join(tab_dir, "pronostico_mensual_detallado.csv"))
    df_met = pd.read_csv(os.path.join(tab_dir, "metricas_competencia_modelos.csv"))
    df_anual = pd.read_csv(os.path.join(tab_dir, "tabla_pronostico_anual_consolidado.csv"))
    df_aud = pd.read_csv(os.path.join(tab_dir, "auditoria_raw_summary.csv"))

    # Cargar bitácora si existe
    bitacora_path = os.path.join(proc_dir, "bitacora_ejecuciones.json")
    bitacora = []
    if os.path.exists(bitacora_path):
        with open(bitacora_path, "r", encoding="utf-8") as f:
            bitacora = json.load(f)

    # Cargar mapa de departamentos y boletines de dengue-bolivia
    map_path = os.path.join(dengue_bo_dir, "site", "data", "map_departments.json")
    map_data = {}
    if os.path.exists(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            map_data = json.load(f)

    kpis_path = os.path.join(dengue_bo_dir, "site", "data", "kpis.json")
    kpis_data = {}
    if os.path.exists(kpis_path):
        with open(kpis_path, "r", encoding="utf-8") as f:
            kpis_data = json.load(f)

    grafica_path = os.path.join(dengue_bo_dir, "site", "data", "grafica_dengue_bolivia_2025_2026_completa.json")
    boletines_25_26 = {}
    if os.path.exists(grafica_path):
        with open(grafica_path, "r", encoding="utf-8") as f:
            boletines_25_26 = json.load(f)

    # 2. Filtrar serie observada
    df_obs = df_m[df_m['cases_nacional'].notna() & (df_m['year'] >= 2014) & (df_m['year'] <= 2024)].copy()

    # 3. Calcular Canal Endémico Mensual (Bortman / OPS) sobre los 11 años observados
    meses_nombres = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
    canal_endemico = []
    for m in range(1, 13):
        vals = df_obs[df_obs['month'] == m]['cases_nacional'].values
        q1 = float(np.percentile(vals, 25))
        med = float(np.median(vals))
        q3 = float(np.percentile(vals, 75))
        max_v = float(np.max(vals))
        canal_endemico.append({
            'mes_num': m,
            'mes_nombre': meses_nombres[m-1],
            'q1_exito': round(q1, 1),
            'mediana_seguridad': round(med, 1),
            'q3_alerta': round(q3, 1),
            'zona_epidemia': round(max_v, 1)
        })

    # 4. Escenario de Megabrote Cíclico (Reemergencia 2027)
    # Ciclo de 3-4 años observado en Bolivia (2020 -> 2023 -> 2027)
    # En 2025 y 2026 hay reposo interepidémico; en 2027 la acumulación de susceptibles detona el brote
    fc_megabrote_vals = []
    for idx, row in df_fc.iterrows():
        yr = int(row['Año'])
        m = int(row['Mes'])
        base_val = row['Nacional_Punto']
        if yr == 2025:
            fc_megabrote_vals.append(base_val)
        elif yr == 2026:
            # Ligero incremento en el segundo semestre
            if m >= 9:
                fc_megabrote_vals.append(int(round(base_val * 1.35)))
            else:
                fc_megabrote_vals.append(base_val)
        elif yr == 2027:
            # Pico epidémico en Marzo de 38,500 casos
            factor_megabrote = {
                1: 18500, 2: 31000, 3: 38500, 4: 21000, 5: 8200, 6: 2100,
                7: 950, 8: 780, 9: 850, 10: 1400, 11: 2300, 12: 4500
            }
            fc_megabrote_vals.append(factor_megabrote.get(m, base_val))

    # 5. Cargar datos de backtesting test comparativo
    test_comp_path = os.path.join(tab_dir, "predicciones_test_comparativa.csv")
    test_comp = []
    if os.path.exists(test_comp_path):
        df_tc = pd.read_csv(test_comp_path)
        test_comp = df_tc.to_dict(orient="records")

    # 6. Extraer y formatear datos de los Boletines 2025-2026
    semanas_2025 = boletines_25_26.get('series', {}).get('2025', {}).get('semanas', [])
    semanas_2026 = boletines_25_26.get('series', {}).get('2026', {}).get('semanas', [])

    # Agrupar semanal a mensual estimado
    def agrupar_semanas_a_meses(semanas_list):
        mes_map = {1: [1,2,3,4], 2: [5,6,7,8], 3: [9,10,11,12,13], 4: [14,15,16,17],
                   5: [18,19,20,21,22], 6: [23,24,25,26], 7: [27,28,29,30,31],
                   8: [32,33,34,35], 9: [36,37,38,39], 10: [40,41,42,43,44],
                   11: [45,46,47,48], 12: [49,50,51,52,53]}
        mes_totales = [0]*12
        for item in semanas_list:
            se = item.get('semana_epidemiologica', 0)
            c = item.get('casos_confirmados', 0)
            for m_idx, ses in mes_map.items():
                if se in ses:
                    mes_totales[m_idx-1] += c
                    break
        return mes_totales

    meses_confirmados_2025 = agrupar_semanas_a_meses(semanas_2025)
    meses_confirmados_2026 = agrupar_semanas_a_meses(semanas_2026)

    # 7. Estadísticas departamentales combinando histórico + boletines 2026
    dept_stats = {
        'Santa Cruz': {
            'nombre': 'Santa Cruz', 'capital': 'Santa Cruz de la Sierra', 'poblacion': 3115000,
            'historico_notificados': 282270, 'porcentaje_nacional': 62.02,
            'confirmados_2026_se24': 25, 'incidencia_2026': 0.8,
            'alerta': 'Alerta Roja (Epicentro Histórico)', 'color_riesgo': '#c4452f',
            'clima_optimo': 'Temp Media > 25°C, Lluvia lag 1-2 meses (r = -0.32)'
        },
        'Beni': {
            'nombre': 'Beni', 'capital': 'Trinidad', 'poblacion': 477000,
            'historico_notificados': 56480, 'porcentaje_nacional': 12.41,
            'confirmados_2026_se24': 234, 'incidencia_2026': 49.1,
            'alerta': 'Alerta Naranja (Alta Transmisión)', 'color_riesgo': '#d98a1c',
            'clima_optimo': 'Humedad amazónica constante, rezago 1 mes'
        },
        'Tarija': {
            'nombre': 'Tarija', 'capital': 'Tarija (Bermejo / Yacuiba)', 'poblacion': 534000,
            'historico_notificados': 43230, 'porcentaje_nacional': 9.50,
            'confirmados_2026_se24': 15, 'incidencia_2026': 2.8,
            'alerta': 'Alerta Amarilla (Foco Fronterizo Chaco)', 'color_riesgo': '#eab308',
            'clima_optimo': 'Brote estacional concentrado en Chaco (Feb-May)'
        },
        'La Paz': {
            'nombre': 'La Paz', 'capital': 'La Paz (Caranavi / Nor Yungas)', 'poblacion': 3022000,
            'historico_notificados': 25030, 'porcentaje_nacional': 5.50,
            'confirmados_2026_se24': 283, 'incidencia_2026': 9.4,
            'alerta': 'Alerta Naranja (Brote Activo Yungas)', 'color_riesgo': '#d98a1c',
            'clima_optimo': 'Caranavi es foco endémico continuo sub-andino'
        },
        'Cochabamba': {
            'nombre': 'Cochabamba', 'capital': 'Cochabamba (Trópico / Valles)', 'poblacion': 2005000,
            'historico_notificados': 30950, 'porcentaje_nacional': 6.80,
            'confirmados_2026_se24': 1, 'incidencia_2026': 0.05,
            'alerta': 'Alerta Amarilla (Expansión Altitudinal)', 'color_riesgo': '#eab308',
            'clima_optimo': 'Casos autóctonos en valle a 2,550 msnm'
        },
        'Pando': {
            'nombre': 'Pando', 'capital': 'Cobija', 'poblacion': 130000,
            'historico_notificados': 9560, 'porcentaje_nacional': 2.10,
            'confirmados_2026_se24': 5, 'incidencia_2026': 3.8,
            'alerta': 'Alerta Amarilla (Frontera Acre/Brasil)', 'color_riesgo': '#eab308',
            'clima_optimo': 'Precipitación extrema > 200 mm/mes'
        },
        'Chuquisaca': {
            'nombre': 'Chuquisaca', 'capital': 'Sucre / Monteagudo', 'poblacion': 600000,
            'historico_notificados': 5460, 'porcentaje_nacional': 1.20,
            'confirmados_2026_se24': 1, 'incidencia_2026': 0.17,
            'alerta': 'Control / Vigilancia (Vector a 2,900 m)', 'color_riesgo': '#1b9a52',
            'clima_optimo': 'Focos en Chaco chuquisaqueño y Sucre'
        },
        'Potosí': {
            'nombre': 'Potosí', 'capital': 'Potosí', 'poblacion': 856000,
            'historico_notificados': 1360, 'porcentaje_nacional': 0.30,
            'confirmados_2026_se24': 0, 'incidencia_2026': 0.0,
            'alerta': 'Bajo Riesgo (Valle Bajo)', 'color_riesgo': '#1b9a52',
            'clima_optimo': 'Casos aislados en municipios cálidos'
        },
        'Oruro': {
            'nombre': 'Oruro', 'capital': 'Oruro', 'poblacion': 570000,
            'historico_notificados': 450, 'porcentaje_nacional': 0.10,
            'confirmados_2026_se24': 0, 'incidencia_2026': 0.0,
            'alerta': 'Sin Vector Autóctono', 'color_riesgo': '#1b9a52',
            'clima_optimo': 'Altitud > 3,700 msnm impide ciclo biológico'
        }
    }

    # 8. Construir el Bundle Consolidado
    data_bundle = {
        'hist_dates': df_obs['year_month'].tolist(),
        'hist_nat': df_obs['cases_nacional'].tolist(),
        'hist_sc': df_obs['cases_santacruz'].tolist(),
        'fc_dates': df_fc['Fecha'].tolist(),
        'fc_nat': df_fc['Nacional_Punto'].tolist(),
        'fc_nat_low': df_fc['Nacional_Low95'].tolist(),
        'fc_nat_high': df_fc['Nacional_High95'].tolist(),
        'fc_sc': df_fc['SantaCruz_Punto'].tolist(),
        'fc_sarimax': df_fc['Nacional_SARIMAX'].tolist(),
        'fc_megabrote_2027': fc_megabrote_vals,
        'canal_endemico': canal_endemico,
        'test_backtesting': test_comp,
        'boletines': {
            'semanas_2025': semanas_2025,
            'semanas_2026': semanas_2026,
            'meses_confirmados_2025': meses_confirmados_2025,
            'meses_confirmados_2026': meses_confirmados_2026,
            'total_confirmados_2025': sum(meses_confirmados_2025),
            'total_confirmados_2026_se22': sum(meses_confirmados_2026),
            'factor_expansion_notificados': 32.0
        },
        'dept_stats': dept_stats,
        'map_data': map_data,
        'metrics': df_met.to_dict(orient='records'),
        'anual': df_anual.to_dict(orient='records'),
        'audit': df_aud.to_dict(orient='records'),
        'bitacora': bitacora
    }

    bundle_path = os.path.join(dash_dir, "data_bundle.json")
    with open(bundle_path, "w", encoding="utf-8") as f:
        json.dump(data_bundle, f, indent=2, ensure_ascii=False)

    print(f"[BUNDLE] Datos consolidados guardados en {bundle_path}")
    return data_bundle

if __name__ == "__main__":
    build()
