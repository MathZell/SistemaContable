"""CLI: genera el Balance de Comprobación y lo compara contra la hoja `BC` del Excel.

Uso:
    uv run python scripts/generar_balance_comprobacion.py
"""

from __future__ import annotations

from decimal import Decimal

from sistema_contable.application.generar_balance_comprobacion import generar_balance_comprobacion
from sistema_contable.application.validar_balance_comprobacion import validar_balance_comprobacion
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        bc = generar_balance_comprobacion(db)

    suma_deudor = sum((f.saldo_deudor for f in bc), Decimal("0.00"))
    suma_acreedor = sum((f.saldo_acreedor for f in bc), Decimal("0.00"))
    print(f"Filas generadas:   {len(bc)}")
    print(f"Σ Deudor:          {suma_deudor}")
    print(f"Σ Acreedor:        {suma_acreedor}")
    print(f"Diferencia:        {suma_deudor - suma_acreedor}")

    resultado = validar_balance_comprobacion(bc, settings.excel_path)
    print(f"\nFilas comparadas contra el Excel: {resultado.filas_comparadas}")
    print(f"Diferencias:                      {len(resultado.diferencias)}")
    for linea in resultado.diferencias[:15]:
        print(f"  - {linea}")
    print(f"Solo en el sistema (no en BC del Excel): {resultado.solo_en_sistema}")
    print(f"Solo en el Excel (no en el sistema):     {resultado.solo_en_excel}")


if __name__ == "__main__":
    main()
