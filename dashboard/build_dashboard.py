# ==============================================================================
# PROYECTO: Minería de Datos y Predicción Multianual de Brotes de Dengue en Bolivia
# SCRIPT: dashboard/build_dashboard.py
# OBJETIVO: Punto de entrada unificado para compilar el bundle y generar el index.html
# ==============================================================================

import os
import sys

dash_dir = os.path.dirname(os.path.abspath(__file__))
if dash_dir not in sys.path:
    sys.path.insert(0, dash_dir)

from build_rich_dashboard import build as build_bundle
from generate_index_html import generate as generate_html

def main():
    print("[1/2] Compilando data bundle consolidado...")
    build_bundle()
    print("[2/2] Renderizando index.html interactivo...")
    generate_html()
    print("[DASHBOARD] Actualizado exitosamente con diseño enriquecido e interactivo.")

if __name__ == "__main__":
    main()
