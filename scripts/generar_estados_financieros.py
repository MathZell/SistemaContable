"""CLI: genera ERI General y ESF, y los compara contra las líneas principales del Excel.

Uso:
    uv run python scripts/generar_estados_financieros.py
"""

from __future__ import annotations

from sistema_contable.application.generar_estados_financieros import generar_eri_general, generar_esf
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal
from sistema_contable.infrastructure.excel.estados_financieros_reader import buscar_valor_por_etiqueta


def main() -> None:
    with SessionLocal() as db:
        eri = generar_eri_general(db)
        esf = generar_esf(db)

    print("--- ERI General ---")
    for clave, valor in eri.items():
        print(f"  {clave}: {valor}")
    ingresos_excel = buscar_valor_por_etiqueta(
        settings.excel_path, "ERI General", "Ingresos de Actividades Ordinarias", 7
    )
    utilidad_bruta_excel = buscar_valor_por_etiqueta(settings.excel_path, "ERI General", "Utilidad bruta", 7)
    print("  (Excel) Ingresos de Actividades Ordinarias:", ingresos_excel)
    print("  (Excel) Utilidad bruta:", utilidad_bruta_excel)

    print("\n--- ESF ---")
    for clave, valor in esf.items():
        print(f"  {clave}: {valor}")
    print("  (Excel) Total Activo:", buscar_valor_por_etiqueta(settings.excel_path, "ESF", "Total Activo", 9))
    print(
        "  (Excel) Total Pasivo y Patrimonio:",
        buscar_valor_por_etiqueta(settings.excel_path, "ESF", "Total Pasivo y Patrimonio", 9),
    )


if __name__ == "__main__":
    main()
