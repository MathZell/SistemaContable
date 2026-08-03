"""CLI: importa el Libro Mayor (hoja `LM May-26`) a la base de datos.

Uso:
    uv run python scripts/importar_libro_mayor.py
"""

from __future__ import annotations

from decimal import Decimal

from sistema_contable.application.importar_libro_mayor import importar_libro_mayor
from sistema_contable.application.mayorizar import calcular_saldos_por_cuenta
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        resultado = importar_libro_mayor(db, settings.excel_path)
        db.commit()

        saldos = calcular_saldos_por_cuenta(db)

    print(f"Filas leídas:              {resultado.filas_leidas}")
    print(f"Movimientos creados:       {resultado.creados}")
    print(f"Ya existentes:             {resultado.ya_existentes}")
    print(f"Analíticas no encontradas: {len(resultado.analiticas_no_encontradas)}")
    print(f"Partidas inválidas:        {len(resultado.partidas_invalidas)}")

    suma_debito = sum((s.suma_debito for s in saldos), Decimal("0.00"))
    suma_credito = sum((s.suma_credito for s in saldos), Decimal("0.00"))
    print(f"Σ Débito global:           {suma_debito}")
    print(f"Σ Crédito global:          {suma_credito}")
    print(f"Diferencia:                {suma_debito - suma_credito}")


if __name__ == "__main__":
    main()
