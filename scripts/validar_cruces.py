"""CLI: valida los cruces Mayor vs BC vs Conciliación Bancaria contra el Excel real.

Uso:
    uv run python scripts/validar_cruces.py
"""

from __future__ import annotations

from sistema_contable.application.validar_cruces import validar_cruce_efectivo, validar_marcadores_bc
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        efectivo = validar_cruce_efectivo(db, settings.excel_path)
        marcadores = validar_marcadores_bc(db, settings.excel_path)

    print(f"Hoja '10' (Efectivo): {efectivo.cuentas_efectivo_comparadas} cuentas comparadas")
    for linea in efectivo.diferencias_efectivo:
        print(f"  - {linea}")

    print(f"\nHojas numeradas (marcadores BC): {marcadores.marcadores_bc_comparados} comparados")
    for linea in marcadores.diferencias_marcadores_bc:
        print(f"  - {linea}")


if __name__ == "__main__":
    main()
