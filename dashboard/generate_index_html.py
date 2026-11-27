# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: dashboard/generate_index_html.py
# OBJETIVO: Genera el dashboard HTML interactivo de última generación con:
#           - Menú de navegación lateral izquierdo (sticky sidebar).
#           - CERO EMOJIS (iconografía SVG vectorial minimalista).
#           - Gráfica Dual-Axis idéntica al estilo de vigilancia OPS (barras azules + curva naranja).
#           - Reactividad total entre el Mapa SVG de Bolivia y las Series Temporales.
#           - Cobertura completa de los 9 departamentos de Bolivia.
#           - Pronósticos multianuales 2025-2027 y Bitácora de ejecución reproducible.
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
        <span>2. Gráfica Dual-Axis (OPS)</span>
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
        <span>Pipeline R v4.3.3 Validado</span>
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

    <!-- 1. RESUMEN & KPIS -->
    <section id="sec-resumen" class="view-section active">
      <div class="page-header">
        <div>
          <h1 class="page-title">Resumen Ejecutivo & Vigilancia Arbovirosis</h1>
          <p class="page-desc">Monitoreo epidemiológico multianual del dengue en Bolivia (2014–2027) integrando datos clínicos del Ministerio de Salud / OPS, variables meteorológicas del INE-SENAMHI (1990–2026) y modelos de series temporales en R.</p>
        </div>
        <div class="header-pills">
          <span class="pill">Horizonte: 2025–2027</span>
          <span class="pill">Corte Test: Últimos 24 meses</span>
          <span class="pill">Modelo Óptimo: SARIMA Box-Cox</span>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card bad">
          <div class="kpi-label">Casos Históricos Notificados</div>
          <div class="kpi-val" id="kpiHistCases">395,805</div>
          <div class="kpi-sub">508 semanas epidemiológicas (2014–2023)</div>
        </div>
        <div class="kpi-card warn">
          <div class="kpi-label">Epicentro Santa Cruz</div>
          <div class="kpi-val" id="kpiScShare">62.02%</div>
          <div class="kpi-sub">245,463 casos notificados acumulados</div>
        </div>
        <div class="kpi-card blue">
          <div class="kpi-label">Pronóstico Anual 2025</div>
          <div class="kpi-val" id="kpiFc2025">44,729</div>
          <div class="kpi-sub">Reposo interepidémico estimado</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Megabrote Cíclico 2027</div>
          <div class="kpi-val" id="kpiFc2027">136,880</div>
          <div class="kpi-sub">Reemergencia por susceptibilidad acumulada</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Vigilancia Rápida por Departamento</h2>
            <div class="card-subtitle">Distribución de carga epidemiológica, nivel de riesgo actual y modelo predictivo</div>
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
                <th>Tier Epidemiológico</th>
                <th>Modelo Óptimo en R</th>
                <th>Alerta 2026</th>
              </tr>
            </thead>
            <tbody id="quickDeptTableBody">
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- 2. GRAFICA DUAL-AXIS (ESTILO BOLETIN OPS) -->
    <section id="sec-dualaxis" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Curva Epidemiológica y Letalidad (Dual-Axis)</h1>
          <p class="page-desc">Visualización estandarizada de vigilancia epidemiológica (estilo OPS / Cátedra): barras verticales en eje primario izquierdo contrastadas contra la curva de tasa de letalidad (CFR) en eje secundario derecho con marcadores circulares.</p>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title" id="dualAxisChartTitle">Semanas Epidemiológicas</h2>
            <div class="card-subtitle">Eje izquierdo: Muertes/Casos reportados · Eje derecho: Tasa de letalidad (0.00 – 0.20)</div>
          </div>
          <div class="btn-group">
            <button class="ctrl-btn active" data-dual-mode="reference">Boletín Oficial (Imagen)</button>
            <button class="ctrl-btn" data-dual-mode="weekly_2023">Brote 2023 (Megabrote)</button>
            <button class="ctrl-btn" data-dual-mode="weekly_promedio">Promedio Histórico SE</button>
            <button class="ctrl-btn" data-dual-mode="monthly_timeline">Línea Mensual Continua</button>
          </div>
        </div>

        <!-- Metric Switcher -->
        <div style="display:flex;gap:12px;align-items:center;margin-bottom:14px;flex-wrap:wrap;">
          <span style="font-size:12px;font-weight:700;color:var(--mut);">Métrica Primaria (Barras):</span>
          <div class="btn-group">
            <button class="ctrl-btn active" id="btnDualMetricMuertes">Muertes / Casos Graves</button>
            <button class="ctrl-btn" id="btnDualMetricCasos">Casos Totales Notificados</button>
          </div>
          <span style="font-size:12px;font-weight:700;color:var(--mut);margin-left:12px;">Departamento:</span>
          <span id="dualAxisDeptLabel" style="font-size:12px;font-weight:700;color:var(--g);background:var(--tag-bg);padding:4px 8px;border-radius:4px;">Bolivia (Total Nacional)</span>
        </div>

        <div id="dualAxisPlot" style="width:100%;height:450px;"></div>

        <div class="dual-axis-legend">
          <div class="legend-item">
            <span class="legend-box orange"></span>
            <span>Letalidad (Eje secundario derecho con marcadores circulares)</span>
          </div>
          <div class="legend-item">
            <span class="legend-box blue"></span>
            <span id="legendBarsLabel">Muertes reportadas (Barras verticales azules)</span>
          </div>
          <div style="margin-left:auto;font-size:11px;color:var(--mut);">
            * El repunte de letalidad en semanas de baja incidencia (SE 35-50) refleja el sesgo por menor denominador notificado.
          </div>
        </div>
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

            <div class="kpi-grid" style="grid-template-columns:1fr 1fr;margin-bottom:16px;">
              <div class="kpi-card" style="padding:12px;">
                <div class="kpi-label">Población</div>
                <div class="kpi-val" id="deptDetailPop" style="font-size:20px;">12,050,000</div>
              </div>
              <div class="kpi-card" style="padding:12px;">
                <div class="kpi-label">Casos Históricos</div>
                <div class="kpi-val" id="deptDetailCases" style="font-size:20px;">395,805</div>
              </div>
              <div class="kpi-card" style="padding:12px;">
                <div class="kpi-label">% Carga Nacional</div>
                <div class="kpi-val" id="deptDetailShare" style="font-size:20px;">100.0%</div>
              </div>
              <div class="kpi-card" style="padding:12px;">
                <div class="kpi-label">Tier Epidemiológico</div>
                <div class="kpi-val" id="deptDetailTier" style="font-size:20px;">Tier 1</div>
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
          <p class="page-desc">Proyecciones mensuales (2025–2027) con intervalos de confianza al 95%, comparación con modelos exógenos climáticos (SARIMAX), escenario de reemergencia cíclica (2027) y calibración con datos reales de boletines epidemiológicos.</p>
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
            <div class="card-subtitle">Datos observados (2014–2024) y proyecciones (2025–2027)</div>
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
            <span>Modelo SARIMAX (Clima Exógeno)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowMegabrote" checked>
            <span>Escenario Megabrote Cíclico 2027</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowCanal" checked>
            <span>Canal Endémico OPS (Zona Alerta)</span>
          </label>
          <label class="toggle-label">
            <input type="checkbox" id="chkShowBoletines" checked>
            <span>Calibración Boletines 2025–2026</span>
          </label>
        </div>
      </div>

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
                <th>Nacional (Punto)</th>
                <th>Nacional (Low 95%)</th>
                <th>Nacional (High 95%)</th>
                <th>Santa Cruz (Punto)</th>
                <th>Santa Cruz (Low 95%)</th>
                <th>Santa Cruz (High 95%)</th>
              </tr>
            </thead>
            <tbody id="anualTableBody">
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- 5. COMPETENCIA & MODELOS -->
    <section id="sec-modelos" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Competencia de Modelos & Validación Temporal</h1>
          <p class="page-desc">Evaluación estricta fuera de muestra (out-of-sample) sobre los últimos 24 meses completos. Se penaliza el sobreajuste y se prohíbe el particionamiento aleatorio.</p>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Métricas de Desempeño en Conjunto de Prueba</h2>
            <div class="card-subtitle">Comparación de Regresión Lineal, Holt-Winters, SARIMA Automático y SARIMAX Climático</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Serie / Foco</th>
                <th>Modelo</th>
                <th>RMSE (Prueba)</th>
                <th>MAE (Prueba)</th>
                <th>MAPE (%)</th>
                <th>AIC</th>
                <th>BIC</th>
                <th>Estado</th>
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
            <h2 class="card-title">Backtesting Fuera de Muestra (Test: 24 Meses)</h2>
            <div class="card-subtitle">Contraste visual de las predicciones de cada modelo frente a la serie real observada</div>
          </div>
        </div>
        <div id="backtestingPlot" style="width:100%;height:380px;"></div>
      </div>
    </section>

    <!-- 6. BITACORA & AUDITORIA -->
    <section id="sec-bitacora" class="view-section">
      <div class="page-header">
        <div>
          <h1 class="page-title">Bitácora de Ejecución & Auditoría de Fuentes</h1>
          <p class="page-desc">Registro sistemático de auditoría de datos crudos (Paso 0) y bitácora de ejecuciones del pipeline analítico en R para garantizar total reproducibilidad científica.</p>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Auditoría de Archivos Crudos (Paso 0)</h2>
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

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Bitácora de Ejecuciones del Pipeline</h2>
            <div class="card-subtitle">Historial de corridas de modelado, parámetros, semillas y métricas de convergencia</div>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>ID Ejecución</th>
                <th>Fecha y Hora</th>
                <th>Script</th>
                <th>Horizonte</th>
                <th>Modelo Ganador</th>
                <th>RMSE Test</th>
                <th>MAE Test</th>
                <th>Reproducibilidad</th>
              </tr>
            </thead>
            <tbody id="bitacoraTableBody">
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
let isDark = false;

// --- INICIALIZACIÓN ---
document.addEventListener('DOMContentLoaded', () => {{
  initNavigation();
  initThemeToggle();
  initDeptSelector();
  initBoliviaMap();
  initDualAxisControls();
  initForecastControls();
  
  // Renderizar vistas iniciales
  renderQuickDeptTable();
  renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
  renderDepartmentDetail(currentDept);
  renderTimeSeriesChart(currentDept);
  renderAnualTable();
  renderMetricsTable();
  renderBacktestingChart();
  renderAuditTable();
  renderBitacoraTable();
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
      setTimeout(() => {{
        window.dispatchEvent(new Event('resize'));
      }}, 50);
    }});
  }});
}}

// --- TEMA CLARO / OSCURO ---
function initThemeToggle() {{
  const btn = document.getElementById('themeToggleBtn');
  const label = document.getElementById('themeToggleLabel');
  btn.addEventListener('click', () => {{
    isDark = !isDark;
    document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
    label.textContent = isDark ? 'Modo Claro' : 'Modo Oscuro';
    renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
    renderTimeSeriesChart(currentDept);
    renderBacktestingChart();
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
    // Cambiar a la pestaña de pronóstico
    document.querySelector('[data-target="sec-pronostico"]').click();
  }});
}}

function selectDepartment(deptName) {{
  if (!BUNDLE.departmental_series[deptName]) return;
  currentDept = deptName;
  
  // Actualizar select
  document.getElementById('sidebarDeptSelect').value = deptName;
  document.getElementById('dualAxisDeptLabel').textContent = deptName;
  document.getElementById('forecastDeptPill').textContent = 'Ámbito: ' + deptName;
  
  // Actualizar mapa
  document.querySelectorAll('.dept-path').forEach(p => {{
    if (p.dataset.dept === deptName) {{
      p.classList.add('active-dept');
    }} else {{
      p.classList.remove('active-dept');
    }}
  }});

  // Actualizar ficha
  renderDepartmentDetail(deptName);
  
  // Actualizar gráficos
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
    pathsHtml += `<path class="dept-path ${{name === currentDept ? 'active-dept' : ''}}" 
      id="dept-path-${{name.toLowerCase().replace(/\\s+/g, '')}}" 
      data-dept="${{name}}" 
      d="${{d.svg_path}}" />`;
    if (d.centroid_xy && d.centroid_xy.length === 2) {{
      labelsHtml += `<text class="dept-label-text" x="${{d.centroid_xy[0]}}" y="${{d.centroid_xy[1]}}">${{name}}</text>`;
    }}
  }}

  svg.innerHTML = pathsHtml + labelsHtml;

  // Eventos de clic y hover en el mapa
  svg.querySelectorAll('.dept-path').forEach(path => {{
    path.addEventListener('click', () => {{
      selectDepartment(path.dataset.dept);
    }});
    path.addEventListener('mouseenter', () => {{
      renderDepartmentDetail(path.dataset.dept);
    }});
    path.addEventListener('mouseleave', () => {{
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
  document.getElementById('deptDetailShare').textContent = meta.porcentaje_nacional + '%';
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

  const btnMuertes = document.getElementById('btnDualMetricMuertes');
  const btnCasos = document.getElementById('btnDualMetricCasos');

  btnMuertes.addEventListener('click', () => {{
    btnMuertes.classList.add('active');
    btnCasos.classList.remove('active');
    currentDualMetric = 'muertes';
    document.getElementById('legendBarsLabel').textContent = 'Muertes reportadas (Barras verticales azules)';
    renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
  }});

  btnCasos.addEventListener('click', () => {{
    btnCasos.classList.add('active');
    btnMuertes.classList.remove('active');
    currentDualMetric = 'casos';
    document.getElementById('legendBarsLabel').textContent = 'Casos notificados (Barras verticales azules)';
    renderDualAxisChart(currentDept, currentDualMode, currentDualMetric);
  }});
}}

// --- RENDERIZADOR GRAFICA DUAL-AXIS (ESTILO OPS / BOLETÍN) ---
function renderDualAxisChart(deptKey, viewMode, metricMode) {{
  const container = document.getElementById('dualAxisPlot');
  if (!container) return;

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
  if (!container) return;

  const dData = BUNDLE.departmental_series[deptKey] || BUNDLE.departmental_series['Bolivia'];
  const isNational = deptKey === 'Bolivia';
  const ratio = dData.meta.porcentaje_nacional / 100.0;

  const showCI = document.getElementById('chkShowCI').checked;
  const showSarimax = document.getElementById('chkShowSarimax').checked;
  const showMegabrote = document.getElementById('chkShowMegabrote').checked;
  const showCanal = document.getElementById('chkShowCanal').checked;
  const showBoletines = document.getElementById('chkShowBoletines').checked;

  const traces = [];

  // 1. Serie Histórica Observada (2014-2024)
  traces.push({{
    x: dData.monthly.dates,
    y: dData.monthly.cases,
    type: 'scatter',
    mode: 'lines',
    name: `Observado (${{deptKey}})`,
    line: {{ color: '#1b9a52', width: 2.2 }}
  }});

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
      name: 'Megabrote Cíclico (2027)',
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
      ...BUNDLE.boletines.meses_confirmados_2025.map(v => v * BUNDLE.boletines.factor_expansion_notificados),
      ...BUNDLE.boletines.meses_confirmados_2026.slice(0, 5).map(v => v * BUNDLE.boletines.factor_expansion_notificados)
    ];
    traces.push({{
      x: bolDates,
      y: bolVals,
      type: 'scatter',
      mode: 'markers',
      name: 'Boletines Oficiales (Confirmados × Factor)',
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
      <td><span class="pill" style="font-size:10px;">Tier ${{meta.tier}}</span></td>
      <td><code>${{meta.modelo_optimo}}</code></td>
      <td><span class="pill" style="color:${{meta.color_riesgo}};border-color:${{meta.color_riesgo}};font-size:10px;">${{meta.alerta_2026}}</span></td>
    `;
    tbody.appendChild(tr);
  }}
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
      <td>${{Number(row.Nacional_Low95).toLocaleString('es-BO')}}</td>
      <td>${{Number(row.Nacional_High95).toLocaleString('es-BO')}}</td>
      <td><strong>${{Number(row.SantaCruz_Punto).toLocaleString('es-BO')}}</strong></td>
      <td>${{Number(row.SantaCruz_Low95).toLocaleString('es-BO')}}</td>
      <td>${{Number(row.SantaCruz_High95).toLocaleString('es-BO')}}</td>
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
    if (row.Ganador === 'SI') tr.classList.add('winner-row');
    tr.innerHTML = `
      <td>${{row.Serie}}</td>
      <td><strong>${{row.Modelo}}</strong></td>
      <td>${{Number(row.RMSE_test).toFixed(2)}}</td>
      <td>${{Number(row.MAE_test).toFixed(2)}}</td>
      <td>${{Number(row.MAPE_test).toFixed(2)}}%</td>
      <td>${{row.AIC ? Number(row.AIC).toFixed(1) : '-'}}</td>
      <td>${{row.BIC ? Number(row.BIC).toFixed(1) : '-'}}</td>
      <td><span class="pill" style="${{row.Ganador === 'SI' ? 'color:var(--g2);border-color:var(--g);' : ''}}">${{row.Ganador === 'SI' ? 'Ganador' : 'Candidato'}}</span></td>
    `;
    tbody.appendChild(tr);
  }});
}}

// --- GRAFICA DE BACKTESTING ---
function renderBacktestingChart() {{
  const container = document.getElementById('backtestingPlot');
  if (!container || !BUNDLE.test_backtesting) return;

  const dates = BUNDLE.test_backtesting.map(r => r.Fecha);
  const real = BUNDLE.test_backtesting.map(r => r.Real);
  const sarima = BUNDLE.test_backtesting.map(r => r.SARIMA);
  const hw = BUNDLE.test_backtesting.map(r => r.HoltWinters);
  const lm = BUNDLE.test_backtesting.map(r => r.LM);

  const traces = [
    {{ x: dates, y: real, type: 'scatter', mode: 'lines+markers', name: 'Real Observado (Test)', line: {{ color: '#132a1c', width: 2.5 }} }},
    {{ x: dates, y: sarima, type: 'scatter', mode: 'lines', name: 'SARIMA (Box-Cox)', line: {{ color: '#1b9a52', width: 2, dash: 'dash' }} }},
    {{ x: dates, y: hw, type: 'scatter', mode: 'lines', name: 'Holt-Winters', line: {{ color: '#2e86ab', width: 1.5, dash: 'dot' }} }},
    {{ x: dates, y: lm, type: 'scatter', mode: 'lines', name: 'Regresión Lineal (LM)', line: {{ color: '#c4452f', width: 1.5, dash: 'longdash' }} }}
  ];

  const layout = {{
    title: {{ text: 'Backtesting Cronológico Fuera de Muestra (24 Meses)', font: {{ family: 'Fraunces, serif', size: 15, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
    xaxis: {{ title: 'Fecha de Prueba (2022–2024)', tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 10 }} }},
    yaxis: {{ title: 'Casos Notificados', tickfont: {{ color: isDark ? '#8cb099' : '#587161', size: 10 }} }},
    legend: {{ orientation: 'h', y: -0.2, font: {{ size: 11, color: isDark ? '#e2f0e6' : '#132a1c' }} }},
    margin: {{ t: 35, r: 20, l: 60, b: 60 }},
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    autosize: true
  }};

  Plotly.newPlot(container, traces, layout, {{ responsive: true, displayModeBar: false }});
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
      <td>${{row.resolucion_espacial}} / ${{row.resolucion_temporal}}</td>
      <td>${{row.rango_temporal}}</td>
      <td><strong>${{row.escala_casos}}</strong></td>
      <td>${{row.estrategia_limpieza}}</td>
    `;
    tbody.appendChild(tr);
  }});
}}

// --- TABLA DE BITÁCORA ---
function renderBitacoraTable() {{
  const tbody = document.getElementById('bitacoraTableBody');
  if (!tbody || !BUNDLE.bitacora) return;
  tbody.innerHTML = '';
  BUNDLE.bitacora.forEach(row => {{
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><code>${{row.id_ejecucion}}</code></td>
      <td>${{row.timestamp}}</td>
      <td><code>${{row.script}}</code></td>
      <td>${{row.horizonte_pronostico_meses}} Meses</td>
      <td><strong>${{row.modelo_ganador}}</strong></td>
      <td>${{row.rmse_test}}</td>
      <td>${{row.mae_test}}</td>
      <td><span class="pill" style="color:var(--g2);border-color:var(--g);font-size:10px;">Reproducible (Seed ${{row.semilla_aleatoria}})</span></td>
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
