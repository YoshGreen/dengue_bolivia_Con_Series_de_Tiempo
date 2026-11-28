# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: dashboard/generate_index_html.py
# OBJETIVO: Genera el dashboard HTML interactivo de última generación con:
#           - Menú de navegación lateral izquierdo (sticky sidebar).
#           - CERO EMOJIS (iconografía SVG vectorial minimalista).
#           - Gráfica Dual-Axis idéntica al estilo de vigilancia OPS (barras azules + curva naranja).
#           - Gráfica funcional y reactiva de Backtesting en Competencia de Modelos (Nacional y Santa Cruz).
#           - Bitácora con 4 ejecuciones auditables y visor interactivo de parámetros.
#           - Reactividad total entre el Mapa SVG de Bolivia y las Series Temporales de los 9 departamentos.
#           - Pronósticos multianuales 2025-2027 y calibración con boletines oficiales.
# ==============================================================================

import os
import json

def generate():
    dash_dir = os.path.dirname(os.path.abspath(__file__))
    bundle_path = os.path.join(dash_dir, "data_bundle.json")
    
    with open(bundle_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    bundle_json_str = json.dumps(data, ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>Observatorio de Arbovirosis & Predicción de Dengue · Bolivia</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700;800;900&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #f4f7f4;
      --card: #ffffff;
      --sidebar-bg: #ffffff;
      --tx: #132a1c;
      --mut: #587161;
      --g: #1b9a52;
      --g2: #0e5b32;
      --ln: #d6e4d9;
      --warn: #d98a1c;
      --bad: #c4452f;
      --accent: #2e86ab;
      --blue-bar: #386cb0;
      --orange-line: #f28e2b;
      --tag-bg: #e3ede6;
      box-sizing: border-box;
    }}
    @media(prefers-color-scheme:dark) {{
      :root:not([data-theme="light"]) {{
        --bg: #0d1e14;
        --card: #13291d;
        --sidebar-bg: #102419;
        --tx: #e2f0e6;
        --mut: #8cb099;
        --g: #2ecc71;
        --g2: #1b9a52;
        --ln: #1f3d2b;
        --tag-bg: #1a3826;
      }}
    }}
    :root[data-theme="dark"] {{
      --bg: #0d1e14;
      --card: #13291d;
      --sidebar-bg: #102419;
      --tx: #e2f0e6;
      --mut: #8cb099;
      --g: #2ecc71;
      --g2: #1b9a52;
      --ln: #1f3d2b;
      --tag-bg: #1a3826;
    }}
    :root[data-theme="light"] {{
      --bg: #f4f7f4;
      --card: #ffffff;
      --sidebar-bg: #ffffff;
      --tx: #132a1c;
      --mut: #587161;
      --g: #1b9a52;
      --g2: #0e5b32;
      --ln: #d6e4d9;
      --tag-bg: #e3ede6;
    }}
    *, *::before, *::after {{ box-sizing: inherit; margin: 0; padding: 0; }}
    body {{
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: var(--bg);
      color: var(--tx);
      line-height: 1.5;
      font-size: 14px;
    }}

    /* App Layout */
    .app-container {{
      display: flex;
      min-height: 100vh;
      width: 100%;
    }}

    /* Left Sidebar */
    .sidebar {{
      width: 280px;
      flex-shrink: 0;
      background: var(--sidebar-bg);
      border-right: 1px solid var(--ln);
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      padding: 24px 18px;
      z-index: 100;
    }}
    .sidebar-header {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--ln);
      margin-bottom: 20px;
    }}
    .brand-icon {{
      width: 38px;
      height: 38px;
      border-radius: 8px;
      background: var(--g);
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }}
    .brand-title {{
      font-family: 'Fraunces', serif;
      font-weight: 800;
      font-size: 15px;
      line-height: 1.2;
      color: var(--tx);
    }}
    .brand-subtitle {{
      font-size: 11px;
      color: var(--mut);
      font-weight: 500;
      letter-spacing: 0.3px;
    }}

    /* Department Selector in Sidebar */
    .sidebar-dept-box {{
      background: var(--tag-bg);
      border-radius: 8px;
      padding: 12px;
      margin-bottom: 20px;
      border: 1px solid var(--ln);
    }}
    .sidebar-label {{
      font-size: 11px;
      text-transform: uppercase;
      font-weight: 700;
      letter-spacing: 0.5px;
      color: var(--mut);
      margin-bottom: 6px;
      display: block;
    }}
    .dept-select {{
      width: 100%;
      padding: 8px 10px;
      border-radius: 6px;
      border: 1px solid var(--ln);
      background: var(--card);
      color: var(--tx);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      outline: none;
    }}

    /* Navigation Menu */
    .nav-menu {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      flex: 1;
    }}
    .nav-item {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 14px;
      border-radius: 8px;
      color: var(--mut);
      text-decoration: none;
      font-weight: 600;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.15s ease;
      border: 1px solid transparent;
      background: transparent;
      width: 100%;
      text-align: left;
    }}
    .nav-item:hover {{
      background: var(--tag-bg);
      color: var(--tx);
    }}
    .nav-item.active {{
      background: var(--g);
      color: #ffffff;
      border-color: var(--g2);
    }}
    .nav-item.active svg {{
      stroke: #ffffff;
    }}
    .nav-icon {{
      width: 18px;
      height: 18px;
      stroke-width: 2;
      stroke: currentColor;
      flex-shrink: 0;
    }}

    /* Sidebar Footer */
    .sidebar-footer {{
      padding-top: 18px;
      border-top: 1px solid var(--ln);
      margin-top: 20px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .status-badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 8px;
      border-radius: 4px;
      background: var(--tag-bg);
      color: var(--g2);
      font-size: 11px;
      font-weight: 700;
    }}
    .theme-toggle-btn {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 8px 12px;
      border-radius: 6px;
      border: 1px solid var(--ln);
      background: var(--card);
      color: var(--tx);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s;
    }}
    .theme-toggle-btn:hover {{
      background: var(--tag-bg);
    }}

    /* Main Content */
    .main-content {{
      flex: 1;
      min-width: 0;
      padding: 28px 36px;
      overflow-x: hidden;
    }}
    @media (max-width: 1024px) {{
      .app-container {{ flex-direction: column; }}
      .sidebar {{ width: 100%; height: auto; position: relative; border-right: none; border-bottom: 1px solid var(--ln); }}
      .main-content {{ padding: 20px 16px; }}
    }}

    /* Section Containers */
    .view-section {{
      display: none;
    }}
    .view-section.active {{
      display: block;
    }}

    /* Header Bar */
    .page-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }}
    .page-title {{
      font-family: 'Fraunces', serif;
      font-weight: 800;
      font-size: 26px;
      color: var(--tx);
      line-height: 1.2;
    }}
    .page-desc {{
      color: var(--mut);
      font-size: 13px;
      margin-top: 4px;
      max-width: 780px;
    }}
    .header-pills {{
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      background: var(--card);
      border: 1px solid var(--ln);
      color: var(--tx);
    }}

    /* Cards */
    .card {{
      background: var(--card);
      border: 1px solid var(--ln);
      border-radius: 12px;
      padding: 22px;
      margin-bottom: 22px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    .card-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      flex-wrap: wrap;
      gap: 10px;
    }}
    .card-title {{
      font-family: 'Fraunces', serif;
      font-weight: 700;
      font-size: 17px;
      color: var(--tx);
    }}
    .card-subtitle {{
      font-size: 12px;
      color: var(--mut);
    }}

    /* KPI Grid */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi-card {{
      background: var(--card);
      border: 1px solid var(--ln);
      border-radius: 10px;
      padding: 18px;
      border-left: 4px solid var(--g);
    }}
    .kpi-card.warn {{ border-left-color: var(--warn); }}
    .kpi-card.bad {{ border-left-color: var(--bad); }}
    .kpi-card.blue {{ border-left-color: var(--blue-bar); }}
    .kpi-label {{
      font-size: 11px;
      text-transform: uppercase;
      font-weight: 700;
      letter-spacing: 0.5px;
      color: var(--mut);
    }}
    .kpi-val {{
      font-family: 'Fraunces', serif;
      font-size: 26px;
      font-weight: 800;
      color: var(--tx);
      margin: 4px 0;
    }}
    .kpi-sub {{
      font-size: 11px;
      color: var(--mut);
    }}

    /* Control Buttons and Toggles */
    .btn-group {{
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .ctrl-btn {{
      padding: 7px 12px;
      border-radius: 6px;
      border: 1px solid var(--ln);
      background: var(--card);
      color: var(--tx);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .ctrl-btn:hover {{
      background: var(--tag-bg);
    }}
    .ctrl-btn.active {{
      background: var(--tx);
      color: #ffffff;
      border-color: var(--tx);
    }}
    .toggles-row {{
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
      align-items: center;
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px solid var(--ln);
    }}
    .toggle-label {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 600;
      color: var(--tx);
      cursor: pointer;
    }}
    .toggle-label input[type="checkbox"] {{
      accent-color: var(--g);
      width: 15px;
      height: 15px;
      cursor: pointer;
    }}

    /* Departmental Split Layout (Map + Details) */
    .dept-split {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }}
    @media (max-width: 900px) {{
      .dept-split {{ grid-template-columns: 1fr; }}
    }}
    .map-container {{
      position: relative;
      background: var(--card);
      border: 1px solid var(--ln);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    .map-svg-wrap {{
      width: 100%;
      max-width: 480px;
    }}
    .dept-path {{
      fill: #a8d5ba;
      stroke: #ffffff;
      stroke-width: 1.5;
      cursor: pointer;
      transition: all 0.2s ease;
    }}
    :root[data-theme="dark"] .dept-path,
    @media (prefers-color-scheme:dark) {{
      :root:not([data-theme="light"]) .dept-path {{
        fill: #1a422b;
        stroke: #102419;
      }}
    }}
    .dept-path:hover {{
      fill: var(--orange-line);
      opacity: 0.85;
    }}
    .dept-path.active-dept {{
      fill: var(--blue-bar);
      stroke: #ffffff;
      stroke-width: 2.5;
      filter: drop-shadow(0 2px 6px rgba(0,0,0,0.3));
    }}
    .dept-label-text {{
      font-family: 'Inter', sans-serif;
      font-size: 10px;
      font-weight: 700;
      fill: var(--tx);
      pointer-events: none;
      text-anchor: middle;
    }}

    /* Tables */
    .table-wrap {{
      overflow-x: auto;
      border: 1px solid var(--ln);
      border-radius: 8px;
    }}
    table.data-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      text-align: left;
    }}
    table.data-table th {{
      background: var(--tag-bg);
      color: var(--tx);
      font-weight: 700;
      padding: 10px 12px;
      border-bottom: 1px solid var(--ln);
      white-space: nowrap;
    }}
    table.data-table td {{
      padding: 9px 12px;
      border-bottom: 1px solid var(--ln);
      color: var(--tx);
      white-space: nowrap;
    }}
    table.data-table tr:hover td {{
      background: var(--tag-bg);
    }}
    table.data-table tr.winner-row td {{
      background: rgba(27, 154, 82, 0.1);
      font-weight: 600;
    }}
    table.data-table tr.selected-row td {{
      background: rgba(46, 134, 171, 0.15) !important;
      font-weight: 700;
    }}

    /* Callout Box */
    .callout {{
      padding: 14px 18px;
      border-radius: 8px;
      border-left: 4px solid var(--g);
      background: var(--tag-bg);
      font-size: 13px;
      margin: 16px 0;
      color: var(--tx);
    }}
    .callout.warn {{ border-left-color: var(--warn); }}
    .callout.bad {{ border-left-color: var(--bad); }}

    /* Dual-Axis Legend Box */
    .dual-axis-legend {{
      display: flex;
      align-items: center;
      gap: 20px;
      padding: 10px 16px;
      background: var(--tag-bg);
      border-radius: 8px;
      margin-top: 14px;
      flex-wrap: wrap;
    }}
    .legend-item {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 600;
      color: var(--tx);
    }}
    .legend-box {{
      width: 14px;
      height: 14px;
      border-radius: 3px;
    }}
    .legend-box.blue {{ background: var(--blue-bar); }}
    .legend-box.orange {{ background: var(--orange-line); }}
  </style>
</head>
<body>

<div class="app-container">

  <!-- LEFT SIDEBAR -->
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="brand-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="width:20px;height:20px;">
          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
        </svg>
      </div>
      <div>
        <div class="brand-title">OBSERVATORIO ARBOVIROSIS</div>
        <div class="brand-subtitle">Bolivia · Series de Tiempo</div>
      </div>
    </div>

    <!-- Quick Department Selector -->
    <div class="sidebar-dept-box">
      <span class="sidebar-label">Departamento Activo</span>
      <select id="sidebarDeptSelect" class="dept-select">
        <option value="Bolivia">Bolivia (Total Nacional)</option>
        <option value="Santa Cruz">Santa Cruz (62.0%)</option>
        <option value="Beni">Beni (12.4%)</option>
        <option value="Tarija">Tarija (9.5%)</option>
        <option value="Cochabamba">Cochabamba (4.9%)</option>
        <option value="La Paz">La Paz (4.2%)</option>
        <option value="Pando">Pando (3.7%)</option>
        <option value="Chuquisaca">Chuquisaca (3.2%)</option>
        <option value="Oruro">Oruro (Altiplano)</option>
        <option value="Potosí">Potosí (Altiplano)</option>
      </select>
    </div>

    <!-- Navigation Menu (Zero Emojis, Pure SVG Icons) -->
    <nav class="nav-menu">
      <button class="nav-item active" data-target="sec-resumen">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>
        <span>1. Resumen & KPIs</span>
      </button>
      <button class="nav-item" data-target="sec-dualaxis">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>
        <span>2. Bolivia vs. Santa Cruz</span>
      </button>
      <button class="nav-item" data-target="sec-mapa">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"></polygon><line x1="8" y1="2" x2="8" y2="18"></line><line x1="16" y1="6" x2="16" y2="22"></line></svg>
        <span>3. Mapa & 9 Departamentos</span>
      </button>
      <button class="nav-item" data-target="sec-pronostico">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg>
        <span>4. Pronóstico Multianual</span>
      </button>
      <button class="nav-item" data-target="sec-modelos">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="4"></circle><line x1="1.05" y1="12" x2="7" y2="12"></line><line x1="17.01" y1="12" x2="22.96" y2="12"></line></svg>
        <span>5. Competencia & Modelos</span>
      </button>
      <button class="nav-item" data-target="sec-bitacora">
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
        <span>6. Bitácora & Auditoría</span>
      </button>
    </nav>

    <!-- Sidebar Footer -->
    <div class="sidebar-footer">
      <div class="status-badge">
        <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--g);"></span>
        <span>Pipeline R v4.6.1 Validado</span>
      </div>
      <button class="theme-toggle-btn" id="themeToggleBtn">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px;">
          <circle cx="12" cy="12" r="5"></circle>
          <line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line>
        </svg>
        <span id="themeToggleLabel">Modo Oscuro</span>
      </button>
    </div>
  </aside>

  <!-- MAIN CONTENT AREA -->
  <main class="main-content">

    <!-- AVISO INSTITUCIONAL / ACADÉMICO -->
    <div style="background:var(--tag-bg);border:1px solid var(--ln);border-left:4px solid var(--g);border-radius:8px;padding:12px 18px;margin-bottom:24px;font-size:12px;color:var(--tx);line-height:1.5;">
      <strong>Aviso Académico / Proyecto de Investigación:</strong> Este observatorio es un desarrollo de Minería de Datos y Modelado de Series Temporales (Cátedra de Minería de Datos). Las proyecciones, alertas y análisis de escenarios tienen fines científicos y docentes y <em>no constituyen comunicaciones oficiales ni alertas sanitarias del Ministerio de Salud y Deportes ni de los SEDES departamentales de Bolivia</em>.
    </div>

    <!-- 1. RESUMEN & KPIS -->
    <section id="sec-resumen" class="view-section active">
      <div class="page-header">
        <div>
          <h1 class="page-title">Resumen Ejecutivo & Vigilancia Arbovirosis</h1>
          <p class="page-desc">Monitoreo epidemiológico multianual del dengue en Bolivia (2014–2027) integrando datos clínicos del Ministerio de Salud / OPS, variables meteorológicas del INE-SENAMHI (1990–2026) y modelos de series temporales en R.</p>
        </div>
        <div class="header-pills">
          <span class="pill">Horizonte: 2025–2027</span>
          <span class="pill">Corte Test: Últimos 24 meses (2023–2024)</span>
          <span class="pill">Modelo seleccionado para proyección: SARIMA Box-Cox</span>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card bad">
          <div class="kpi-label">Casos Históricos Notificados</div>
          <div class="kpi-val" id="kpiHistCases">455,127</div>
          <div class="kpi-sub">Calendario MMWR/OPS prorrateado (k/7), ene 2014–dic 2024 (N=132 meses)</div>
        </div>
        <div class="kpi-card warn">
          <div class="kpi-label">Epicentro Santa Cruz (Observado)</div>
          <div class="kpi-val" id="kpiScShare">62.02%</div>
          <div class="kpi-sub">245,461 casos observados (ene 2014–sep 2023; oct 2023–dic 2024 sin desagregación)</div>
        </div>
        <div class="kpi-card blue">
          <div class="kpi-label">Pronóstico Anual 2025</div>
          <div class="kpi-val" id="kpiFc2025">30,454</div>
          <div class="kpi-sub">IC 95%: 9,027 – 80,677 (Simulación Bootstrap, biasadj=TRUE)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Proyección Anual 2026</div>
          <div class="kpi-val" id="kpiFc2027">36,753</div>
          <div class="kpi-sub">IC 95%: 6,738 – 118,590 · Corte del modelo a diciembre de 2024</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Vigilancia Rápida por Departamento</h2>
            <div class="card-subtitle">Distribución de carga epidemiológica, tasa de incidencia acumulada per cápita y modelo predictivo</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Departamento</th>
                <th>Población</th>
                <th>Casos Históricos</th>
                <th>% Nacional</th>
                <th>Incidencia Acum. (x100k)</th>
                <th>Tier Epidemiológico</th>
                <th>Metodología Predictiva</th>
                <th>Alerta 2026</th>
              </tr>
            </thead>
            <tbody id="quickDeptTableBody">
            </tbody>
          </table>
        </div>
        <p class="card-subtitle" style="margin-top:12px;">Comparación descriptiva por departamento. La base disponible no identifica el municipio o localidad de cada caso; estos datos no permiten atribuir focos a ciudades específicas.</p>
        <div id="deptRankingPlot" style="width:100%;height:390px;margin-top:12px;"></div>
      </div>
    </section>

    <!-- 2. GRAFICA DUAL-AXIS (ESTILO BOLETIN OPS) -->
    <section id="sec-dualaxis" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Bolivia y Santa Cruz: comparación epidemiológica</h1>
          <p class="page-desc">Comparación mensual de casos notificados en Bolivia y Santa Cruz durante el periodo observado 2014–2024. Santa Cruz forma parte del total nacional; las curvas se muestran juntas para comparar su sincronización, no para sumar ambas series.</p>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title" id="dualAxisChartTitle">Casos notificados: Bolivia y Santa Cruz</h2>
            <div class="card-subtitle">Ambas series usan la misma unidad (casos mensuales notificados). Santa Cruz está incluida en el total nacional.</div>
          </div>
          <div class="btn-group">
            <button class="ctrl-btn active" data-dual-mode="reference">Serie observada (2014–2024)</button>
          </div>
        </div>

        <div style="display:flex;gap:12px;align-items:center;margin-bottom:14px;flex-wrap:wrap;"><span style="font-size:12px;font-weight:700;color:var(--mut);">Frecuencia: mensual · unidad: casos notificados</span></div>

        <div id="dualAxisPlot" style="width:100%;height:450px;"></div>

        <div class="dual-axis-legend"><div class="legend-item">Bolivia (total nacional) y Santa Cruz (epicentro regional), misma escala.</div></div>
      </div>
    </section>

    <!-- 3. MAPA & 9 DEPARTAMENTOS -->
    <section id="sec-mapa" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Explorador Espacial & 9 Departamentos</h1>
          <p class="page-desc">Interactividad vectorial completa: haz clic o pasa el cursor sobre cualquier departamento en el mapa para actualizar de forma instantánea las gráficas temporales y la ficha técnica.</p>
        </div>
      </div>

      <div class="dept-split">
        <!-- SVG Map Card -->
        <div class="map-container">
          <div style="width:100%;display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <span style="font-weight:700;font-size:13px;color:var(--tx);">Mapa Vectorial de Bolivia</span>
            <span style="font-size:11px;color:var(--mut);">Haz clic para seleccionar</span>
          </div>
          <div class="map-svg-wrap">
            <svg id="boliviaMapSvg" viewBox="0 0 600 650" style="width:100%;height:auto;display:block;"></svg>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;margin-top:14px;padding:10px;background:var(--card);border:1px solid var(--ln);border-radius:6px;font-size:11px;color:var(--tx);">
            <strong style="font-size:11px;color:var(--mut);text-transform:uppercase;">Codificación Coroplética por Incidencia Acumulada:</strong>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
              <div style="display:flex;align-items:center;gap:6px;"><span style="width:12px;height:12px;background:#c4452f;border-radius:2px;display:inline-block;"></span> <span>Tier 1: Hiperendemia (&gt;7.000 / 100k hab.)</span></div>
              <div style="display:flex;align-items:center;gap:6px;"><span style="width:12px;height:12px;background:#d98a1c;border-radius:2px;display:inline-block;"></span> <span>Tier 2: Endemia Alta (1.500–7.000 / 100k)</span></div>
              <div style="display:flex;align-items:center;gap:6px;"><span style="width:12px;height:12px;background:#3b82f6;border-radius:2px;display:inline-block;"></span> <span>Tier 3: Focalizada Valles (500–1.500 / 100k)</span></div>
              <div style="display:flex;align-items:center;gap:6px;"><span style="width:12px;height:12px;background:#10b981;border-radius:2px;display:inline-block;"></span> <span>Tier 4: No Endémico Altiplano (&lt;15 / 100k)</span></div>
            </div>
          </div>
        </div>

        <!-- Department Detail Card -->
        <div class="card" style="margin-bottom:0;display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div class="card-header">
              <div>
                <h2 class="card-title" id="deptDetailName">Bolivia (Total Nacional)</h2>
                <div class="card-subtitle" id="deptDetailEco">Territorio Nacional Plurinacional</div>
              </div>
              <span id="deptDetailAlertBadge" class="pill" style="color:var(--bad);border-color:var(--bad);">Alerta Roja</span>
            </div>

            <div class="kpi-grid" style="grid-template-columns:repeat(2, 1fr);gap:10px;margin-bottom:16px;">
              <div class="kpi-card" style="padding:10px;">
                <div class="kpi-label">Población</div>
                <div class="kpi-val" id="deptDetailPop" style="font-size:18px;">12,050,000</div>
              </div>
              <div class="kpi-card" style="padding:10px;">
                <div class="kpi-label">Casos Históricos</div>
                <div class="kpi-val" id="deptDetailCases" style="font-size:18px;">395,805</div>
              </div>
              <div class="kpi-card" style="padding:10px;">
                <div class="kpi-label">Incidencia Acum. (x100k)</div>
                <div class="kpi-val" id="deptDetailIncid" style="font-size:18px;">3,285</div>
              </div>
              <div class="kpi-card" style="padding:10px;">
                <div class="kpi-label">Tier Epidemiológico</div>
                <div class="kpi-val" id="deptDetailTier" style="font-size:18px;">Tier 1</div>
              </div>
            </div>

            <div class="callout" id="deptDetailDesc">
              Patrón de transmisión hiperendémico estacional dominado por la cuenca amazónica y platense, con picos de verano (Ene-Abr) y valles secos (Jun-Sep).
            </div>

            <div style="margin-top:14px;">
              <div style="font-size:11px;font-weight:700;color:var(--mut);text-transform:uppercase;margin-bottom:4px;">Solución Metodológica de Series de Tiempo</div>
              <div id="deptDetailMethod" style="font-weight:600;font-size:13px;color:var(--g2);">SARIMA(1,1,1)(1,1,0)[12] con Transformación Box-Cox</div>
            </div>
          </div>

          <div style="margin-top:20px;display:flex;gap:10px;">
            <button class="ctrl-btn active" id="btnSyncCharts" style="flex:1;">Ver Gráficas de este Departamento</button>
            <button class="ctrl-btn" id="btnResetNational">Restablecer a Bolivia</button>
          </div>
        </div>
      </div>
    </section>

    <!-- 4. PRONOSTICO MULTIANUAL (2025-2027) -->
    <section id="sec-pronostico" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Pronóstico Multianual & Series de Tiempo</h1>
          <p class="page-desc">Pronóstico SARIMA Box-Cox generado con corte en diciembre de 2024: horizonte 2025–2027. El histórico observado y la proyección se identifican por separado. Los escenarios de riesgo son simulaciones hipotéticas, no salidas del modelo.</p>
        </div>
        <div class="header-pills">
          <span class="pill" id="forecastDeptPill">Ámbito: Bolivia</span>
          <span class="pill">Horizonte: 36 Meses</span>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Trayectoria Histórica y Modelos de Proyección</h2>
            <div class="card-subtitle">Observado: enero de 2014–diciembre de 2024 (N=132). Pronóstico SARIMA Box-Cox: 2025–2027, generado con corte a diciembre de 2024.</div>
          </div>
        </div>

        <div id="timeSeriesPlot" style="width:100%;height:460px;"></div>

        <!-- Interactive Layers Row -->
        <div class="toggles-row">
          <label class="toggle-label">
            <input type="checkbox" id="chkShowCI" checked>
            <span>Intervalo de Confianza (95%)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowSarimax" checked>
            <span>Modelo SARIMAX (Clima INE)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowMegabrote">
            <span>Simulación Hipotética de Riesgo Epidemiológico (Ciclo Trienal, 2027)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowCanal" checked>
            <span>Canal Endémico OPS (Zona Alerta)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowBoletines">
            <span>Boletines 2025–2026 (casos confirmados; escala distinta)</span>
          </label>
        </div>
      </div>

      <div class="callout" style="margin-top:-8px;margin-bottom:18px;">La simulación hipotética de riesgo no es una salida automática del SARIMA. Los boletines cuentan casos confirmados por laboratorio; su factor de expansión a casos notificados no se aplica en este tablero porque requiere una fuente y calibración comparables.</div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Tabla de Pronósticos Anuales Consolidados</h2>
            <div class="card-subtitle">Totales anuales proyectados para Bolivia y Santa Cruz</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Año</th>
                <th>Bolivia Nacional (Punto)</th>
                <th>IC 95% Nacional (Bootstrap)</th>
                <th>Mes Pico Nac.</th>
                <th>Santa Cruz (Punto)</th>
                <th>IC 95% Santa Cruz (Bootstrap)</th>
                <th>Mes Pico SC</th>
                <th>SARIMAX Climático</th>
              </tr>
            </thead>
            <tbody id="anualTableBody">
            </tbody>
          </table>
        </div>
        <div style="margin-top:12px;font-size:12px;color:var(--mut);line-height:1.55;background:var(--tag-bg);padding:10px 14px;border-radius:6px;border-left:3px solid #1b9a52;">
          <strong>Nota metodológica sobre Santa Cruz (117 meses observados):</strong> Se eliminó la imputación fija del 62.02% para octubre de 2023–diciembre de 2024. El modelo SARIMA regional se entrena exclusivamente con los 117 meses observados en Zenodo (2014-01 a 2023-09; 245,461 casos) y proyecta hacia 2025–2027 con ajuste de sesgo (<code>biasadj = TRUE</code>).
        </div>
      </div>

      <!-- VALIDACIÓN PROSPECTIVA EX-POST 2025-2026 -->
      <div class="card" style="border-left: 4px solid var(--g2);">
        <div class="card-header">
          <div>
            <h2 class="card-title">Boletines observados y pronóstico original (corte 2024)</h2>
            <div class="card-subtitle">Contexto de vigilancia; los conteos confirmados por laboratorio y los casos notificados totales son escalas distintas</div>
          </div>
          <span class="pill" style="color:var(--g2);border-color:var(--g2);font-weight:700;">Comparación descriptiva</span>
        </div>
        <div class="kpi-grid" style="grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));margin-bottom:16px;">
          <div class="kpi-card">
            <div class="kpi-label">2025: boletín a SE 53 vs pronóstico anual</div>
            <div style="font-size:18px;font-weight:800;color:var(--tx);margin:6px 0;">Pronóstico anual: 30,454 casos notificados</div>
            <div class="kpi-sub">Los boletines incluidos reportan casos confirmados por laboratorio. Sus conteos y fechas de corte se mantienen separados y no se interpretan como total anual notificado.</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">2026: boletín parcial a SE 22 vs pronóstico anual</div>
            <div style="font-size:18px;font-weight:800;color:var(--tx);margin:6px 0;">Proyección: 36,753 casos notificados</div>
            <div class="kpi-sub">Los registros de boletines del proyecto llegan a SE 22 de 2026 e informan casos confirmados. No se comparan como total anual observado con el pronóstico de casos notificados.</div>
          </div>
        </div>
        <div style="font-size:12px;color:var(--mut);line-height:1.6;background:var(--card);padding:10px 14px;border-radius:6px;border:1px solid var(--ln);">
          <strong>Nota metodológica:</strong> las cifras de los boletines son conteos confirmados por laboratorio; la serie del modelo es de casos notificados totales. El horizonte 2025–2027 se calculó con corte a diciembre de 2024. La presente comparación descriptiva no demuestra precisión predictiva.
        </div>
      </div>
    </section>

    <!-- 5. COMPETENCIA & MODELOS -->
    <section id="sec-modelos" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Competencia de Modelos & Validación Temporal</h1>
          <p class="page-desc">Entrenamiento enero de 2014–diciembre de 2022 (108 meses). Validación cronológica fuera de muestra: Bolivia nacional en 24 meses (2023-01 a 2024-12) y Santa Cruz en 9 meses observados (2023-01 a 2023-09, antes del tramo estimado). El pronóstico 2025–2027 se produjo con corte en diciembre de 2024.</p>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Métricas de Desempeño en Conjunto de Prueba (Test Cronológico)</h2>
            <div class="card-subtitle">Bolivia: 24 meses (2023–2024) | Santa Cruz: 9 meses observados (ene–sep 2023). No comparables directamente entre sí.</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Serie / Foco</th>
                <th>Periodo de prueba</th>
                <th>Modelo</th>
                <th>RMSE (Test)</th>
                <th>MAE (Test)</th>
                <th>MAPE (%)</th>
                <th>Ljung-Box (p)</th>
                <th>AICc</th>
                <th>Diagnóstico y Criterio</th>
              </tr>
            </thead>
            <tbody id="metricsTableBody">
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Backtesting Fuera de Muestra: Observado Real vs Predicción de Modelos</h2>
            <div class="card-subtitle">Contraste visual de las trayectorias predichas por los modelos y la línea base frente a los datos reales observados</div>
          </div>
          <div class="btn-group">
            <button class="ctrl-btn active" id="btnBacktestNat">Nacional (Bolivia)</button>
            <button class="ctrl-btn" id="btnBacktestSc">Santa Cruz (Epicentro)</button>
          </div>
        </div>
        
        <div id="backtestingPlot" style="width:100%;height:450px;"></div>

        <div class="callout" id="backtestCriticalAnalysis" style="margin-top:16px;line-height:1.6;">
          <strong>Evaluación Fuera de Muestra (Bolivia Nacional):</strong>
          El test cronológico cubre 2023–2024; el histórico de modelado abarca enero de 2014 a diciembre de 2024 (N=132 meses observados).
          La Regresión Lineal (tslm) obtuvo el menor RMSE puntual (10.832,36), pero sus residuos están severamente autocorrelacionados (Ljung–Box p &lt; 10<sup>−8</sup>), por lo que deja estructura temporal sin explicar. SARIMA Box-Cox tuvo RMSE mayor (11.821,97), pero estabiliza la heterocedasticidad y sus residuos son compatibles con ruido blanco (Ljung–Box p=0,2202). Se selecciona para inferencia y proyección por sus diagnósticos residuales y parsimonia; no por ser el ganador del RMSE.
        </div>
      </div>
    </section>

    <!-- 6. BITACORA & AUDITORIA -->
    <section id="sec-bitacora" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Bitácora de Ejecución & Auditoría de Fuentes</h1>
          <p class="page-desc">Registro sistemático de auditoría de datos crudos (Paso 0) y bitácora de ejecuciones del pipeline analítico en R para garantizar total reproducibilidad científica y académica.</p>
        </div>
        <div class="header-pills">
          <span class="pill" id="bitacoraCountBadge">4 Ejecuciones Registradas</span>
          <span class="pill">Semilla Fija: 123</span>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Historial de Ejecuciones del Pipeline (Bitácora Reproducible)</h2>
            <div class="card-subtitle">Haz clic en cualquier fila para inspeccionar los parámetros detallados, semillas y artefactos de esa corrida</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID Ejecución</th>
                <th>Fecha y Hora</th>
                <th>Script / Etapa</th>
                <th>Duración</th>
                <th>Modelo Ganador / Hito</th>
                <th>RMSE Test</th>
                <th>MAE Test</th>
                <th>Estado</th>
              </tr>
            </thead>
            <tbody id="bitacoraTableBody">
            </tbody>
          </table>
        </div>

        <!-- Ficha de detalles de la corrida seleccionada -->
        <div id="bitacoraDetailCard" style="margin-top:20px;padding:18px;border-radius:8px;background:var(--tag-bg);border:1px solid var(--ln);">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
            <div>
              <span style="font-size:11px;font-weight:700;color:var(--mut);text-transform:uppercase;">Ejecución Seleccionada</span>
              <div id="bitacoraDetailRunId" style="font-family:'Fraunces',serif;font-weight:800;font-size:16px;color:var(--tx);">RUN-004-PRONOSTICO-2027</div>
            </div>
            <span id="bitacoraDetailTimestamp" class="pill" style="font-weight:700;">2026-11-27 11:28:00</span>
          </div>

          <p id="bitacoraDetailNotes" style="font-size:13px;color:var(--tx);margin-bottom:14px;line-height:1.5;"></p>

          <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));gap:12px;margin-bottom:14px;">
            <div style="background:var(--card);padding:12px;border-radius:6px;border:1px solid var(--ln);">
              <span style="font-size:11px;font-weight:700;color:var(--mut);display:block;text-transform:uppercase;">Script & Entorno</span>
              <strong id="bitacoraDetailScript" style="font-size:12px;color:var(--tx);">scripts/04_pronostico_anual.R</strong>
            </div>
            <div style="background:var(--card);padding:12px;border-radius:6px;border:1px solid var(--ln);">
              <span style="font-size:11px;font-weight:700;color:var(--mut);display:block;text-transform:uppercase;">Horizonte & Semilla</span>
              <strong id="bitacoraDetailHoriz" style="font-size:12px;color:var(--tx);">36 Meses (Seed 123)</strong>
            </div>
            <div style="background:var(--card);padding:12px;border-radius:6px;border:1px solid var(--ln);">
              <span style="font-size:11px;font-weight:700;color:var(--mut);display:block;text-transform:uppercase;">Métricas de Desempeño</span>
              <strong id="bitacoraDetailMetrics" style="font-size:12px;color:var(--g2);">RMSE: 11821.97 · MAE: 6545.49</strong>
            </div>
          </div>

          <div style="font-size:12px;color:var(--mut);border-top:1px solid var(--ln);padding-top:10px;">
            <strong>Artefactos y Figuras:</strong> <span id="bitacoraDetailArtifacts">11 gráficos y tablas generadas en outputs/figures</span>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Auditoría de Archivos Crudos (Paso 0 Obligatorio)</h2>
            <div class="card-subtitle">Verificación de dimensiones, cobertura espacial, temporal y escalas de notificación</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Archivo</th>
                <th>Fuente</th>
                <th>Resolución</th>
                <th>Temporalidad</th>
                <th>Escala</th>
                <th>Observaciones Técnicas</th>
              </tr>
            </thead>
            <tbody id="auditTableBody">
            </tbody>
          </table>
        </div>
      </div>
    </section>

  </main>
</div>

<script>
// --- CARGAR DATOS CONSOLIDADOS ---
const BUNDLE = {bundle_json_str};

// Estado global de la aplicación
let currentDept = 'Bolivia';
let currentDualMode = 'reference';
let currentDualMetric = 'muertes';
let currentBacktestSerie = 'Nacional';
let isDark = false;

// --- INICIALIZACIÓN ---
document.addEventListener('DOMContentLoaded', () => {{
  // Rellenar tablas primero: si una librería de gráficos falla, los datos siguen visibles.
  renderQuickDeptTable();
  renderDepartmentRanking();
  renderAnualTable();
  renderMetricsTable();
  renderBitacoraTable();
  renderAuditTable();

  initNavigation();
  initThemeToggle();
  initDeptSelector();
  initBoliviaMap();
  initDualAxisControls();
  initForecastControls();
  initBacktestControls();
  
  // Renderizar vistas iniciales
  renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
  renderDepartmentDetail(currentDept);
  renderTimeSeriesChart(currentDept);
  renderBacktestingChart(currentBacktestSerie);
}});

// --- CONTROL DE NAVEGACIÓN LATERAL ---
function initNavigation() {{
  const navBtns = document.querySelectorAll('.nav-item');
  navBtns.forEach(btn => {{
    btn.addEventListener('click', () => {{
      navBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const targetId = btn.dataset.target;
      document.querySelectorAll('.view-section').forEach(sec => sec.classList.remove('active'));
      const activeSec = document.getElementById(targetId);
      if (activeSec) activeSec.classList.add('active');
      
      // Forzar redibujado de gráficos plotly al hacerse visibles
      if (targetId === 'sec-modelos') {{
        setTimeout(() => {{ renderBacktestingChart(currentBacktestSerie); }}, 40);
      }} else if (targetId === 'sec-bitacora') {{
        renderBitacoraTable();
      }} else if (targetId === 'sec-dualaxis') {{
        setTimeout(() => {{ renderDualAxisChart(currentDept, currentDualMode, currentDualMetric); }}, 40);
      }} else if (targetId === 'sec-pronostico') {{
        setTimeout(() => {{ renderTimeSeriesChart(currentDept); }}, 40);
      }}
      
      setTimeout(() => {{
        window.dispatchEvent(new Event('resize'));
      }}, 80);
    }});
  }});
}}

// --- TEMA CLARO / OSCURO ---
function initThemeToggle() {{
  const btn = document.getElementById('themeToggleBtn');
  const label = document.getElementById('themeToggleLabel');
  isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
  label.textContent = isDark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
  btn.addEventListener('click', () => {{
    isDark = !isDark;
    document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
    label.textContent = isDark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
    renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
    renderTimeSeriesChart(currentDept);
    renderBacktestingChart(currentBacktestSerie);
  }});
}}

// --- SELECTOR DE DEPARTAMENTO ---
function initDeptSelector() {{
  const select = document.getElementById('sidebarDeptSelect');
  select.addEventListener('change', (e) => {{
    selectDepartment(e.target.value);
  }});

  document.getElementById('btnResetNational').addEventListener('click', () => {{
    selectDepartment('Bolivia');
  }});

  document.getElementById('btnSyncCharts').addEventListener('click', () => {{
    document.querySelector('[data-target="sec-pronostico"]').click();
  }});
}}

function selectDepartment(deptName) {{
  if (!BUNDLE.departmental_series[deptName]) return;
  currentDept = deptName;
  
  document.getElementById('sidebarDeptSelect').value = deptName;
  const dualAxisDeptLabel = document.getElementById('dualAxisDeptLabel');
  if (dualAxisDeptLabel) dualAxisDeptLabel.textContent = deptName;
  document.getElementById('forecastDeptPill').textContent = 'Ámbito: ' + deptName;
  
  document.querySelectorAll('.dept-path').forEach(p => {{
    if (p.dataset.dept === deptName) {{
      p.classList.add('active-dept');
    }} else {{
      p.classList.remove('active-dept');
    }}
  }});

  renderDepartmentDetail(deptName);
  renderDualAxisChart(deptName, currentDualMode, currentDualMetric);
  renderTimeSeriesChart(deptName);
}}

// --- MAPA VECTORIAL DE BOLIVIA ---
function initBoliviaMap() {{
  const svg = document.getElementById('boliviaMapSvg');
  if (!svg || !BUNDLE.map_data || !BUNDLE.map_data.departments) return;

  const depts = BUNDLE.map_data.departments;
  let pathsHtml = '';
  let labelsHtml = '';

  for (const [name, d] of Object.entries(depts)) {{
    const deptInfo = BUNDLE.departmental_series[name] || {{}};
    const riskColor = (deptInfo.meta && deptInfo.meta.color_riesgo) ? deptInfo.meta.color_riesgo : '#1b9a52';
    pathsHtml += `<path class="dept-path ${{name === currentDept ? 'active-dept' : ''}}" 
      id="dept-path-${{name.toLowerCase().replace(/\\s+/g, '')}}" 
      data-dept="${{name}}" 
      style="fill:${{riskColor}};fill-opacity:0.82;stroke:var(--bg);stroke-width:1.5;transition:all 0.2s;cursor:pointer;"
      d="${{d.svg_path}}" />`;
    if (d.centroid_xy && d.centroid_xy.length === 2) {{
      labelsHtml += `<text class="dept-label-text" x="${{d.centroid_xy[0]}}" y="${{d.centroid_xy[1]}}">${{name}}</text>`;
    }}
  }}

  svg.innerHTML = pathsHtml + labelsHtml;

  svg.querySelectorAll('.dept-path').forEach(path => {{
    path.addEventListener('click', () => {{
      selectDepartment(path.dataset.dept);
    }});
    path.addEventListener('mouseenter', () => {{
      path.style.fillOpacity = '1.0';
      renderDepartmentDetail(path.dataset.dept);
    }});
    path.addEventListener('mouseleave', () => {{
      path.style.fillOpacity = '0.82';
      renderDepartmentDetail(currentDept);
    }});
  }});
}}

// --- FICHA TÉCNICA DEPARTAMENTAL ---
function renderDepartmentDetail(deptName) {{
  const dData = BUNDLE.departmental_series[deptName] || BUNDLE.departmental_series['Bolivia'];
  const meta = dData.meta;

  document.getElementById('deptDetailName').textContent = meta.nombre;
  document.getElementById('deptDetailEco').textContent = meta.clasificacion_eco;
  document.getElementById('deptDetailPop').textContent = Number(meta.poblacion).toLocaleString('es-BO');
  document.getElementById('deptDetailCases').textContent = Number(meta.historico_casos).toLocaleString('es-BO');
  const elIncid = document.getElementById('deptDetailIncid');
  if (elIncid) elIncid.textContent = Number(meta.incidencia_acumulada_100k || 0).toLocaleString('es-BO');
  document.getElementById('deptDetailTier').textContent = 'Tier ' + meta.tier;
  document.getElementById('deptDetailDesc').textContent = meta.descripcion_transmision;
  document.getElementById('deptDetailMethod').textContent = meta.modelo_optimo;

  const alertBadge = document.getElementById('deptDetailAlertBadge');
  alertBadge.textContent = meta.alerta_2026;
  alertBadge.style.color = meta.color_riesgo;
  alertBadge.style.borderColor = meta.color_riesgo;
}}

// --- CONTROLES DUAL-AXIS ---
function initDualAxisControls() {{
  document.querySelectorAll('[data-dual-mode]').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('[data-dual-mode]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentDualMode = btn.dataset.dualMode;
      renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
    }});
  }});

}}

// --- RENDERIZADOR GRAFICA DUAL-AXIS (ESTILO OPS / BOLETÍN) ---
function renderDualAxisChart(deptKey, viewMode, metricMode) {{
  const container = document.getElementById('dualAxisPlot');
  if (!container) return;

  const ref = BUNDLE.dual_axis_reference;
  if (typeof Plotly === 'undefined' || !ref || !ref.fechas) return;
  const lineLayout = {{
    title: {{ text: 'Bolivia (total nacional) y Santa Cruz (epicentro regional)', font: {{ family: 'Fraunces, serif', size: 16, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
    xaxis: {{ title: 'Mes', showgrid: false, tickfont: {{ color: isDark ? '#8cb099' : '#587161' }} }},
    yaxis: {{ title: 'Casos mensuales notificados', rangemode: 'tozero', showgrid: true, gridcolor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }},
    legend: {{ orientation: 'h', y: -0.22 }}, margin: {{ t: 40, r: 25, l: 65, b: 75 }},
    shapes: [{{
      type: 'rect', xref: 'x', yref: 'paper',
      x0: '2023-10', x1: '2024-12', y0: 0, y1: 1,
      fillcolor: 'rgba(231, 41, 138, 0.08)', line: {{ width: 0 }}
    }}],
    paper_bgcolor: 'transparent', plot_bgcolor: 'transparent', autosize: true
  }};
  const splitIdx = ref.fechas.findIndex(d => d >= '2023-10');
  const nationalTrace = {{ x: ref.fechas, y: ref.nacional, type: 'scatter', mode: 'lines', name: 'Bolivia (total nacional)', line: {{ color: '#386cb0', width: 2.5 }} }};
  if (splitIdx > 0) {{
    const scObsTrace = {{ x: ref.fechas.slice(0, splitIdx), y: ref.santa_cruz.slice(0, splitIdx), type: 'scatter', mode: 'lines', name: 'Santa Cruz (observado Zenodo)', line: {{ color: '#f28e2b', width: 2.5 }} }};
    const scEstTrace = {{ x: ref.fechas.slice(splitIdx - 1), y: ref.santa_cruz.slice(splitIdx - 1), type: 'scatter', mode: 'lines', name: 'Santa Cruz (estimado 62.02%, oct 2023–dic 2024)', line: {{ color: '#e7298a', width: 2.3, dash: 'dash' }} }};
    Plotly.newPlot(container, [nationalTrace, scObsTrace, scEstTrace], lineLayout, {{ responsive: true, displayModeBar: false }});
  }} else {{
    const santaCruzTrace = {{ x: ref.fechas, y: ref.santa_cruz, type: 'scatter', mode: 'lines', name: 'Santa Cruz', line: {{ color: '#f28e2b', width: 2.5 }} }};
    Plotly.newPlot(container, [nationalTrace, santaCruzTrace], lineLayout, {{ responsive: true, displayModeBar: false }});
  }}
  return;

  let xData = [];
  let yBars = [];
  let yLine = [];
  let barsName = 'Muertes reportadas';
  let lineName = 'Letalidad';
  let y1Title = 'Muertes Reportadas';
  let y2Title = 'Letalidad';

  if (viewMode === 'reference') {{
    const ref = BUNDLE.dual_axis_reference;
    xData = ref.semanas;
    yBars = ref.barras_muertes;
    yLine = ref.curva_letalidad;
    barsName = 'Muertes reportadas';
    lineName = 'Letalidad';
    y1Title = 'Muertes Reportadas';
    y2Title = 'Letalidad';
  }} else if (viewMode === 'weekly_2023') {{
    const dData = BUNDLE.departmental_series[deptKey] || BUNDLE.departmental_series['Bolivia'];
    xData = dData.weekly.semanas;
    if (metricMode === 'muertes') {{
      yBars = dData.weekly.muertes_2023;
      y1Title = 'Muertes Estimadas (2023)';
      barsName = 'Muertes reportadas';
    }} else {{
      yBars = dData.weekly.cases_2023;
      y1Title = 'Casos Notificados (2023)';
      barsName = 'Casos reportados';
    }}
    yLine = dData.weekly.letalidad_2023;
    lineName = 'Letalidad (CFR)';
    y2Title = 'Letalidad';
  }} else if (viewMode === 'weekly_promedio') {{
    const dData = BUNDLE.departmental_series[deptKey] || BUNDLE.departmental_series['Bolivia'];
    xData = dData.weekly.semanas;
    yBars = dData.weekly.cases_promedio;
    yLine = dData.weekly.letalidad_2023.map(v => Math.max(0.02, Number((v * 0.7).toFixed(3))));
    barsName = 'Casos Promedio (SE)';
    lineName = 'Letalidad Promedio';
    y1Title = 'Casos Promedio por Semana';
    y2Title = 'Letalidad';
  }} else if (viewMode === 'monthly_timeline') {{
    const dData = BUNDLE.departmental_series[deptKey] || BUNDLE.departmental_series['Bolivia'];
    xData = dData.monthly.dates;
    yBars = dData.monthly.cases;
    yLine = dData.monthly.cfr;
    barsName = 'Casos Mensuales';
    lineName = 'Tasa de Letalidad (CFR)';
    y1Title = 'Casos Mensuales Notificados';
    y2Title = 'Letalidad Estimada';
  }}

  const traceBars = {{
    x: xData,
    y: yBars,
    type: 'bar',
    name: barsName,
    marker: {{
      color: '#386cb0',
      opacity: 0.92,
      line: {{ color: '#2b5c8f', width: 0.5 }}
    }},
    yaxis: 'y1'
  }};

  const traceLine = {{
    x: xData,
    y: yLine,
    type: 'scatter',
    mode: 'lines+markers',
    name: lineName,
    line: {{
      color: '#f28e2b',
      width: 3
    }},
    marker: {{
      color: '#f28e2b',
      size: 6,
      symbol: 'circle'
    }},
    yaxis: 'y2'
  }};

  const maxYLine = Math.max(...yLine, 0.20);

  const layout = {{
    title: {{
      text: viewMode === 'reference' ? 'Semanas Epidemiológicas' : `Semanas Epidemiológicas · ${{deptKey}}`,
      font: {{ family: 'Fraunces, serif', size: 16, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    xaxis: {{
      title: {{ text: viewMode === 'monthly_timeline' ? 'Mes Calendario' : 'Semanas Epidemiológicas', font: {{ size: 12, color: isDark ? '#8cb099' : '#587161' }} }},
      showgrid: false,
      tickmode: viewMode === 'monthly_timeline' ? 'auto' : 'linear',
      dtick: viewMode === 'monthly_timeline' ? undefined : 3,
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    yaxis: {{
      title: {{ text: y1Title, font: {{ size: 12, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
      showgrid: true,
      gridcolor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)',
      zeroline: false,
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    yaxis2: {{
      title: {{ text: y2Title, font: {{ size: 12, color: '#f28e2b' }} }},
      overlaying: 'y',
      side: 'right',
      showgrid: false,
      zeroline: false,
      range: [0, Number((maxYLine * 1.15).toFixed(2))],
      tickformat: '.2f',
      tickfont: {{ color: '#f28e2b', size: 11 }}
    }},
    legend: {{
      orientation: 'h',
      x: 0.05,
      y: -0.2,
      font: {{ family: 'Inter, sans-serif', size: 12, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    margin: {{ t: 40, r: 55, l: 65, b: 65 }},
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    autosize: true
  }};

  Plotly.newPlot(container, [traceBars, traceLine], layout, {{ responsive: true, displayModeBar: false }});
}}

// --- GRAFICA DE PRONOSTICO MULTIANUAL Y SERIES DE TIEMPO ---
function initForecastControls() {{
  ['chkShowCI', 'chkShowSarimax', 'chkShowMegabrote', 'chkShowCanal', 'chkShowBoletines'].forEach(id => {{
    document.getElementById(id).addEventListener('change', () => {{
      renderTimeSeriesChart(currentDept);
    }});
  }});
}}

function renderTimeSeriesChart(deptKey) {{
  const container = document.getElementById('timeSeriesPlot');
  if (!container || typeof Plotly === 'undefined') return;

  const dData = BUNDLE.departmental_series[deptKey] || BUNDLE.departmental_series['Bolivia'];
  const isNational = deptKey === 'Bolivia';
  const ratio = dData.meta.porcentaje_nacional / 100.0;

  const showCI = document.getElementById('chkShowCI').checked;
  const showSarimax = document.getElementById('chkShowSarimax').checked;
  const showMegabrote = document.getElementById('chkShowMegabrote').checked;
  const showCanal = document.getElementById('chkShowCanal').checked;
  const showBoletines = document.getElementById('chkShowBoletines').checked;

  const traces = [];

  // 1. Serie Histórica (distinguiendo tramo regional estimado 2023-10 a 2024-12)
  const histSplitIdx = dData.monthly.dates.findIndex(d => d >= '2023-10');
  if (!isNational && histSplitIdx > 0) {{
    traces.push({{
      x: dData.monthly.dates.slice(0, histSplitIdx),
      y: dData.monthly.cases.slice(0, histSplitIdx),
      type: 'scatter',
      mode: 'lines',
      name: `Observado Zenodo (${{deptKey}}, hasta 2023-09)`,
      line: {{ color: '#1b9a52', width: 2.2 }}
    }});
    traces.push({{
      x: dData.monthly.dates.slice(histSplitIdx - 1),
      y: dData.monthly.cases.slice(histSplitIdx - 1),
      type: 'scatter',
      mode: 'lines',
      name: `Estimado proporcional (${{deptKey}}, 2023-10 a 2024-12)`,
      line: {{ color: '#e7298a', width: 2.2, dash: 'dash' }}
    }});
  }} else {{
    traces.push({{
      x: dData.monthly.dates,
      y: dData.monthly.cases,
      type: 'scatter',
      mode: 'lines',
      name: `Observado (${{deptKey}})`,
      line: {{ color: '#1b9a52', width: 2.2 }}
    }});
  }}

  // 2. Intervalo de Confianza (95%)
  if (showCI) {{
    traces.push({{
      x: dData.monthly.fc_dates,
      y: dData.monthly.fc_high,
      type: 'scatter',
      mode: 'lines',
      line: {{ width: 0 }},
      showlegend: false,
      hoverinfo: 'skip'
    }});
    traces.push({{
      x: dData.monthly.fc_dates,
      y: dData.monthly.fc_low,
      type: 'scatter',
      mode: 'lines',
      fill: 'tonexty',
      fillcolor: isDark ? 'rgba(46, 204, 113, 0.12)' : 'rgba(27, 154, 82, 0.14)',
      line: {{ width: 0 }},
      name: 'IC 95% (SARIMA Box-Cox)'
    }});
  }}

  // 3. Pronóstico SARIMA Base
  traces.push({{
    x: dData.monthly.fc_dates,
    y: dData.monthly.fc_point,
    type: 'scatter',
    mode: 'lines+markers',
    name: 'Pronóstico Base (SARIMA)',
    line: {{ color: '#0e5b32', width: 2.5, dash: 'dash' }},
    marker: {{ size: 4 }}
  }});

  // 4. Modelo SARIMAX Climático
  if (showSarimax && isNational) {{
    traces.push({{
      x: BUNDLE.fc_dates,
      y: BUNDLE.fc_sarimax,
      type: 'scatter',
      mode: 'lines',
      name: 'SARIMAX (Clima INE)',
      line: {{ color: '#2e86ab', width: 2, dash: 'dot' }}
    }});
  }}

  // 5. Escenario Megabrote 2027
  if (showMegabrote) {{
    traces.push({{
      x: dData.monthly.fc_dates,
      y: dData.monthly.fc_megabrote,
      type: 'scatter',
      mode: 'lines',
      name: 'Simulación hipotética de riesgo epidemiológico (ciclo trienal; 2027)',
      line: {{ color: '#c4452f', width: 2.5, dash: 'dashdot' }}
    }});
  }}

  // 6. Canal Endémico (Zona de Alerta)
  if (showCanal) {{
    const canalX = [];
    const canalY = [];
    dData.monthly.dates.forEach(dt => {{
      const m = parseInt(dt.split('-')[1]);
      const c = BUNDLE.canal_endemico[m-1];
      canalX.push(dt);
      canalY.push(Math.round(c.q3_alerta * ratio));
    }});
    traces.push({{
      x: canalX,
      y: canalY,
      type: 'scatter',
      mode: 'lines',
      name: 'Límite Alerta OPS (Q3)',
      line: {{ color: '#d98a1c', width: 1.2, dash: 'dot' }}
    }});
  }}

  // 7. Boletines 2025-2026 Ground Truth
  if (showBoletines && isNational) {{
    const bolDates = [
      '2025-01','2025-02','2025-03','2025-04','2025-05','2025-06',
      '2025-07','2025-08','2025-09','2025-10','2025-11','2025-12',
      '2026-01','2026-02','2026-03','2026-04','2026-05'
    ];
    const bolVals = [
      ...BUNDLE.boletines.meses_confirmados_2025,
      ...BUNDLE.boletines.meses_confirmados_2026.slice(0, 5)
    ];
    traces.push({{
      x: bolDates,
      y: bolVals,
      type: 'scatter',
      mode: 'markers',
      name: 'Boletines: casos confirmados de laboratorio (escala distinta)',
      marker: {{ color: '#d98a1c', size: 6, symbol: 'diamond' }}
    }});
  }}

  const layout = {{
    title: {{
      text: `Evolución Histórica y Proyección Multianual (2014–2027) · ${{deptKey}}`,
      font: {{ family: 'Fraunces, serif', size: 16, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    xaxis: {{
      title: {{ text: 'Año / Mes', font: {{ size: 12, color: isDark ? '#8cb099' : '#587161' }} }},
      showgrid: true,
      gridcolor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.05)',
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    yaxis: {{
      title: {{ text: 'Casos Mensuales Notificados', font: {{ size: 12, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
      showgrid: true,
      gridcolor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)',
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    legend: {{
      orientation: 'h',
      x: 0,
      y: -0.18,
      font: {{ family: 'Inter, sans-serif', size: 11, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    margin: {{ t: 40, r: 25, l: 65, b: 65 }},
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    autosize: true
  }};

  Plotly.newPlot(container, traces, layout, {{ responsive: true, displayModeBar: false }});
}}

// --- TABLA DEPARTAMENTAL RÁPIDA ---
function renderQuickDeptTable() {{
  const tbody = document.getElementById('quickDeptTableBody');
  if (!tbody) return;
  tbody.innerHTML = '';

  for (const [key, d] of Object.entries(BUNDLE.departmental_series)) {{
    const meta = d.meta;
    const tr = document.createElement('tr');
    tr.style.cursor = 'pointer';
    tr.addEventListener('click', () => {{
      selectDepartment(key);
      document.querySelector('[data-target="sec-dualaxis"]').click();
    }});
    tr.innerHTML = `
      <td><strong>${{meta.nombre}}</strong></td>
      <td>${{Number(meta.poblacion).toLocaleString('es-BO')}}</td>
      <td>${{Number(meta.historico_casos).toLocaleString('es-BO')}}</td>
      <td><strong>${{meta.porcentaje_nacional}}%</strong></td>
      <td><strong>${{Number(meta.incidencia_acumulada_100k || 0).toLocaleString('es-BO')}}</strong></td>
      <td><span class="pill" style="font-size:10px;">Tier ${{meta.tier}}</span></td>
      <td><code>${{meta.modelo_optimo}}</code></td>
      <td><span class="pill" style="color:${{meta.color_riesgo}};border-color:${{meta.color_riesgo}};font-size:10px;">${{meta.alerta_2026}}</span></td>
    `;
    tbody.appendChild(tr);
  }}
}}

function renderDepartmentRanking() {{
  const container = document.getElementById('deptRankingPlot');
  if (!container || typeof Plotly === 'undefined' || !BUNDLE.departmental_series) return;
  const rows = Object.entries(BUNDLE.departmental_series)
    .filter(([name]) => name !== 'Bolivia')
    .map(([name, item]) => ({{ name, cases: (item.monthly?.cases || []).reduce((sum, value) => sum + (Number(value) || 0), 0) }}))
    .sort((a, b) => b.cases - a.cases);
  Plotly.newPlot(container, [{{
    x: rows.map(row => row.cases), y: rows.map(row => row.name),
    type: 'bar', orientation: 'h', marker: {{ color: '#1b9a52' }},
    hovertemplate: '%{{y}}: %{{x:,.0f}} casos<extra></extra>'
  }}], {{
    title: {{ text: 'Casos notificados acumulados por departamento (2014–2024)' }},
    xaxis: {{ title: 'Casos notificados', rangemode: 'tozero' }},
    yaxis: {{ autorange: 'reversed' }}, margin: {{ l: 110, r: 24, t: 50, b: 55 }},
    paper_bgcolor: 'transparent', plot_bgcolor: 'transparent', autosize: true
  }}, {{ responsive: true, displayModeBar: false }});
}}

// --- TABLA DE PRONÓSTICOS ANUALES ---
function renderAnualTable() {{
  const tbody = document.getElementById('anualTableBody');
  if (!tbody || !BUNDLE.anual) return;
  tbody.innerHTML = '';
  BUNDLE.anual.forEach(row => {{
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><strong>${{row.Año}}</strong></td>
      <td><strong>${{Number(row.Nacional_Punto).toLocaleString('es-BO')}}</strong></td>
      <td>${{Number(row.Nacional_Low95).toLocaleString('es-BO')}} – ${{Number(row.Nacional_High95).toLocaleString('es-BO')}}</td>
      <td><span class="pill" style="font-size:10px;">${{row.Nacional_Pico_Mes}}</span></td>
      <td><strong>${{Number(row.SantaCruz_Punto).toLocaleString('es-BO')}}</strong></td>
      <td>${{Number(row.SantaCruz_Low95).toLocaleString('es-BO')}} – ${{Number(row.SantaCruz_High95).toLocaleString('es-BO')}}</td>
      <td><span class="pill" style="font-size:10px;">${{row.SantaCruz_Pico_Mes}}</span></td>
      <td>${{Number(row.Nacional_SARIMAX).toLocaleString('es-BO')}}</td>
    `;
    tbody.appendChild(tr);
  }});
}}

// --- TABLA DE COMPETENCIA DE MODELOS ---
function renderMetricsTable() {{
  const tbody = document.getElementById('metricsTableBody');
  if (!tbody || !BUNDLE.metrics) return;
  tbody.innerHTML = '';
  BUNDLE.metrics.forEach(row => {{
    const tr = document.createElement('tr');
    const isSarima = row.Modelo.includes('SARIMA') && !row.Modelo.includes('SARIMAX');
    const isLm = row.Modelo.includes('tslm') || row.Modelo.includes('Lineal');
    const isBaseline = row.Modelo.includes('Seasonal Naive') || row.Modelo.includes('Base');
    
    let badgeText = 'Candidato';
    let badgeStyle = '';
    let diagText = 'Ruido blanco no testeado';

    const lb = row.LjungBox_p;
    const aicc = row.AICc;

    if (isSarima) {{
      tr.classList.add('winner-row');
      badgeText = 'Seleccionado para proyección';
      badgeStyle = 'color:var(--g2);border-color:var(--g);font-weight:700;';
      diagText = 'Varianza estabilizada; residuos compatibles con ruido blanco';
    }} else if (isLm) {{
      badgeText = 'Menor Error Empírico';
      badgeStyle = 'color:#d98a1c;border-color:#d98a1c;';
      diagText = 'Menor RMSE puntual; autocorrelación residual severa (p < 10⁻⁸)';
    }} else if (isBaseline) {{
      badgeText = 'Línea Base Estacional';
      badgeStyle = 'color:var(--mut);border-color:var(--ln);';
      diagText = 'Benchmark de referencia ingenua';
    }} else {{
      diagText = lb !== 'N/A' && Number(lb) > 0.05 ? 'Ruido Blanco válido' : 'Residuos correlacionados';
    }}

    tr.innerHTML = `
      <td>${{row.Serie}}</td>
      <td>${{row.Periodo_Test || (row.Serie === 'Santa Cruz' ? '2023-01 a 2023-09 (observado)' : '2023-01 a 2024-12')}}</td>
      <td><strong>${{row.Modelo}}</strong></td>
      <td>${{Number(row.RMSE_test || row.RMSE).toLocaleString('es-BO', {{minimumFractionDigits:2, maximumFractionDigits:2}})}}</td>
      <td>${{Number(row.MAE_test || row.MAE).toLocaleString('es-BO', {{minimumFractionDigits:2, maximumFractionDigits:2}})}}</td>
      <td>${{Number(row.MAPE_test || row.MAPE_pct).toLocaleString('es-BO', {{minimumFractionDigits:2, maximumFractionDigits:2}})}}%</td>
      <td><code>${{lb !== undefined ? lb : 'N/A'}}</code></td>
      <td><code>${{aicc !== undefined ? aicc : 'N/A'}}</code></td>
      <td><span class="pill" style="${{badgeStyle}}">${{badgeText}}</span> <small style="display:block;font-size:10px;color:var(--mut);margin-top:2px;">${{diagText}}</small></td>
    `;
    tbody.appendChild(tr);
  }});
}}

// --- CONTROLES Y GRAFICA DE BACKTESTING (COMPETENCIA DE MODELOS) ---
function initBacktestControls() {{
  const btnNat = document.getElementById('btnBacktestNat');
  const btnSc = document.getElementById('btnBacktestSc');
  if (btnNat && btnSc) {{
    btnNat.addEventListener('click', () => {{
      btnNat.classList.add('active');
      btnSc.classList.remove('active');
      currentBacktestSerie = 'Nacional';
      renderBacktestingChart('Nacional');
    }});
    btnSc.addEventListener('click', () => {{
      btnSc.classList.add('active');
      btnNat.classList.remove('active');
      currentBacktestSerie = 'Santa Cruz';
      renderBacktestingChart('Santa Cruz');
    }});
  }}
}}

function renderBacktestingChart(serie = currentBacktestSerie) {{
  const container = document.getElementById('backtestingPlot');
  if (!container || typeof Plotly === 'undefined' || !BUNDLE.test_backtesting) return;

  currentBacktestSerie = serie;
  const data = BUNDLE.test_backtesting[serie] || BUNDLE.test_backtesting['Nacional'];
  if (!data || !data.fechas || data.fechas.length === 0) return;

  const dates = data.fechas;
  const traces = [];

  // 1. Real Observado
  traces.push({{
    x: dates,
    y: data.real,
    type: 'scatter',
    mode: 'lines+markers',
    name: 'Real Observado (Test 2023–2024)',
    line: {{ color: isDark ? '#e2f0e6' : '#132a1c', width: 2.8 }},
    marker: {{ size: 6, symbol: 'circle', color: isDark ? '#e2f0e6' : '#132a1c' }}
  }});

  // 2. Línea Base Estacional
  if (data.snaive && data.snaive.length > 0) {{
    traces.push({{
      x: dates,
      y: data.snaive,
      type: 'scatter',
      mode: 'lines',
      name: '0. Línea Base (Seasonal Naive)',
      line: {{ color: '#888888', width: 1.8, dash: 'dot' }}
    }});
  }}

  // 3. SARIMA Box-Cox
  if (data.sarima && data.sarima.length > 0) {{
    traces.push({{
      x: dates,
      y: data.sarima,
      type: 'scatter',
      mode: 'lines+markers',
      name: '3. SARIMA (Box-Cox)',
      line: {{ color: '#1b9a52', width: 2.5 }},
      marker: {{ size: 5, symbol: 'diamond', color: '#1b9a52' }}
    }});
  }}

  // 4. SARIMAX Climático
  if (data.sarimax && data.sarimax.length > 0) {{
    traces.push({{
      x: dates,
      y: data.sarimax,
      type: 'scatter',
      mode: 'lines',
      name: '4. SARIMAX Climático (INE)',
      line: {{ color: '#f28e2b', width: 2.2, dash: 'dashdot' }}
    }});
  }}

  // 5. Holt-Winters
  if (data.holt_winters && data.holt_winters.length > 0) {{
    traces.push({{
      x: dates,
      y: data.holt_winters,
      type: 'scatter',
      mode: 'lines',
      name: '2. Holt-Winters (Log-Aditivo)',
      line: {{ color: '#2e86ab', width: 2, dash: 'dot' }}
    }});
  }}

  // 6. Regresión Lineal
  if (data.lm && data.lm.length > 0) {{
    traces.push({{
      x: dates,
      y: data.lm,
      type: 'scatter',
      mode: 'lines',
      name: '1. Regresión Lineal (tslm)',
      line: {{ color: '#c4452f', width: 2, dash: 'dash' }}
    }});
  }}

  // Actualizar dinámicamente el análisis crítico
  const analysisEl = document.getElementById('backtestCriticalAnalysis');
  if (analysisEl) {{
    if (serie === 'Santa Cruz') {{
      analysisEl.innerHTML = `
        <strong>Evaluación fuera de muestra (Santa Cruz):</strong>
        El test corresponde a enero de 2023–diciembre de 2024. La regresión lineal obtuvo menor RMSE puntual (8.343,21), pero presenta autocorrelación residual severa (Ljung–Box p &lt; 10⁻⁸). <strong>SARIMA Box-Cox</strong> (RMSE 9.607,63; Ljung–Box p=0,9599) se selecciona para inferencia y proyección por estabilizar la varianza y dejar residuos compatibles con ruido blanco; no es el ganador del RMSE.
      `;
    }} else {{
      analysisEl.innerHTML = `
        <strong>Evaluación fuera de muestra (Bolivia):</strong>
        El test cronológico cubre enero de 2023–diciembre de 2024. La regresión lineal obtuvo el menor RMSE puntual (10.832,36), pero sus residuos presentan autocorrelación severa (Ljung–Box p &lt; 10⁻⁸). <strong>SARIMA Box-Cox</strong> (RMSE 11.821,97; Ljung–Box p=0,2202) se selecciona para inferencia y proyección porque estabiliza la heterocedasticidad y deja residuos compatibles con ruido blanco; no se afirma que tenga el menor error puntual.
      `;
    }}
  }}

  const layout = {{
    title: {{
      text: `Backtesting Cronológico Fuera de Muestra (24 Meses) · Ámbito ${{serie}}`,
      font: {{ family: 'Fraunces, serif', size: 16, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    xaxis: {{
      title: {{ text: 'Fecha de Evaluación (2023–2024)', font: {{ size: 12, color: isDark ? '#8cb099' : '#587161' }} }},
      showgrid: true,
      gridcolor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.05)',
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    yaxis: {{
      title: {{ text: 'Casos Mensuales Notificados', font: {{ size: 12, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
      showgrid: true,
      gridcolor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)',
      tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 11 }}
    }},
    legend: {{
      orientation: 'h',
      x: 0,
      y: -0.22,
      font: {{ family: 'Inter, sans-serif', size: 11, color: isDark ? '#e2f0e6' : '#132a1c' }}
    }},
    margin: {{ t: 45, r: 25, l: 65, b: 70 }},
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    autosize: true
  }};

  Plotly.newPlot(container, traces, layout, {{ responsive: true, displayModeBar: false }});
}}

// --- TABLA DE BITÁCORA Y VISOR INTERACTIVO ---
function renderBitacoraTable() {{
  const tbody = document.getElementById('bitacoraTableBody');
  if (!tbody || !BUNDLE.bitacora) return;
  tbody.innerHTML = '';

  const countBadge = document.getElementById('bitacoraCountBadge');
  if (countBadge) countBadge.textContent = `${{BUNDLE.bitacora.length}} Ejecuciones Registradas`;

  BUNDLE.bitacora.forEach((row, idx) => {{
    const tr = document.createElement('tr');
    tr.style.cursor = 'pointer';
    tr.title = 'Haz clic para ver detalles y parámetros de esta ejecución';
    if (idx === 0) tr.classList.add('selected-row');

    const runId = row.run_id || row.id_ejecucion || `RUN-00${{idx+1}}`;
    const fecha = row.fecha_hora || row.timestamp || '-';
    const script = row.script || '-';
    const modelo = row.modelo_ganador || (row.resumen_desempeno ? row.resumen_desempeno.mejor_modelo_nacional : '-');
    const rmse = row.rmse_test || (row.resumen_desempeno ? row.resumen_desempeno.rmse_mejor_nacional : 0);
    const mae = row.mae_test || (row.resumen_desempeno ? row.resumen_desempeno.mae_mejor_nacional : 0);
    const dur = row.duracion_segundos ? `${{row.duracion_segundos}}s` : '-';
    const seed = row.semilla_aleatoria || 123;
    const estado = row.estado || 'EXITOSO';

    tr.innerHTML = `
      <td><code>${{runId}}</code></td>
      <td>${{fecha}}</td>
      <td><code>${{script}}</code></td>
      <td>${{dur}}</td>
      <td><strong>${{modelo}}</strong></td>
      <td>${{typeof rmse === 'number' && rmse > 0 ? rmse.toFixed(2) : '-'}}</td>
      <td>${{typeof mae === 'number' && mae > 0 ? mae.toFixed(2) : '-'}}</td>
      <td><span class="pill" style="color:var(--g2);border-color:var(--g);font-size:10px;">${{estado}} (Seed ${{seed}})</span></td>
    `;

    tr.addEventListener('click', () => {{
      tbody.querySelectorAll('tr').forEach(r => r.classList.remove('selected-row'));
      tr.classList.add('selected-row');
      showBitacoraDetails(row);
    }});

    tbody.appendChild(tr);
  }});

  // Mostrar el primer registro por defecto
  if (BUNDLE.bitacora.length > 0) {{
    showBitacoraDetails(BUNDLE.bitacora[0]);
  }}
}}

function showBitacoraDetails(row) {{
  const runId = row.run_id || row.id_ejecucion || 'RUN-DETALLE';
  const fecha = row.fecha_hora || row.timestamp || '-';
  const script = row.script || '-';
  const horiz = row.horizonte_pronostico_meses ? `${{row.horizonte_pronostico_meses}} Meses` : (row.horizonte || 'N/A');
  const dur = row.duracion_segundos ? `${{row.duracion_segundos}}s` : '-';
  const seed = row.semilla_aleatoria || 123;
  const rmse = row.rmse_test || (row.resumen_desempeno ? row.resumen_desempeno.rmse_mejor_nacional : 0);
  const mae = row.mae_test || (row.resumen_desempeno ? row.resumen_desempeno.mae_mejor_nacional : 0);
  const notas = row.notas || 'Ejecución reproducible del pipeline de modelado en R.';

  document.getElementById('bitacoraDetailRunId').textContent = runId;
  document.getElementById('bitacoraDetailTimestamp').textContent = `${{fecha}} (Duración: ${{dur}})`;
  document.getElementById('bitacoraDetailNotes').textContent = notas;
  document.getElementById('bitacoraDetailScript').textContent = script;
  document.getElementById('bitacoraDetailHoriz').textContent = `${{horiz}} · Semilla: ${{seed}}`;
  
  if (typeof rmse === 'number' && rmse > 0) {{
    document.getElementById('bitacoraDetailMetrics').textContent = `RMSE: ${{rmse.toFixed(2)}} · MAE: ${{mae.toFixed(2)}}`;
  }} else {{
    document.getElementById('bitacoraDetailMetrics').textContent = 'Validación preliminar / ETL';
  }}

  const res = row.resumen_desempeno || {{}};
  const p25 = res.proyeccion_2025_nacional ? Number(res.proyeccion_2025_nacional).toLocaleString('es-BO') : 'N/A';
  const p26 = res.proyeccion_2026_nacional ? Number(res.proyeccion_2026_nacional).toLocaleString('es-BO') : 'N/A';
  const p27 = res.proyeccion_2027_nacional ? Number(res.proyeccion_2027_nacional).toLocaleString('es-BO') : 'N/A';
  
  const proyEl = document.getElementById('bitacoraDetailProy');
  if (proyEl) {{
    proyEl.textContent = `2025: ${{p25}} | 2026: ${{p26}} | 2027: ${{p27}}`;
  }}

  const figs = row.figuras_artefactos || [];
  const sha = row.sha256_artefacto ? ` · SHA-256: ${{row.sha256_artefacto.slice(0, 16)}}...` : '';
  document.getElementById('bitacoraDetailArtifacts').textContent = `${{figs.length}} artefactos y salidas verificadas${{sha}}`;
}}

// --- TABLA DE AUDITORÍA RAW ---
function renderAuditTable() {{
  const tbody = document.getElementById('auditTableBody');
  if (!tbody || !BUNDLE.audit) return;
  tbody.innerHTML = '';
  BUNDLE.audit.forEach(row => {{
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><code>${{row.archivo}}</code></td>
      <td>${{row.fuente}}</td>
      <td>${{row.resolucion_espacial || row.s_res}} / ${{row.resolucion_temporal || row.t_res}}</td>
      <td>${{row.rango_temporal || row.rango || '-'}}</td>
      <td><strong>${{row.escala_casos || row.escala}}</strong></td>
      <td>${{row.estrategia_limpieza || row.utilidad}}</td>
    `;
    tbody.appendChild(tr);
  }});
}}
</script>

</body>
</html>
'''
    index_path = os.path.join(dash_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[HTML] Dashboard interactivo renderizado con éxito en {index_path}")

if __name__ == "__main__":
    generate()
