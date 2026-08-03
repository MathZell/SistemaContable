"""CLI: corre todos los importadores disponibles, en orden, sobre la misma sesión.

Uso:
    uv run python scripts/importar.py
"""

from __future__ import annotations

from sistema_contable.application.importar_comprobantes import (
    importar_registro_compras,
    importar_registro_ventas,
)
from sistema_contable.application.importar_conciliacion_bancaria import importar_conciliacion_bancaria
from sistema_contable.application.importar_libro_mayor import importar_libro_mayor
from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        resultado_pcge = importar_plan_cuentas(db, settings.excel_path)
        db.commit()
        print(
            f"Plan de cuentas: {resultado_pcge.cuentas_creadas} creadas, "
            f"{resultado_pcge.analiticas} analíticas, "
            f"{len(resultado_pcge.advertencias_prefijo)} advertencias de prefijo"
        )

        resultado_rc = importar_registro_compras(db, settings.excel_path)
        resultado_rv = importar_registro_ventas(db, settings.excel_path)
        db.commit()
        print(
            f"Registro de Compras: {resultado_rc.creados} creados, "
            f"{len(resultado_rc.no_cuadran)} no cuadran"
        )
        print(
            f"Registro de Ventas:  {resultado_rv.creados} creados, "
            f"{len(resultado_rv.no_cuadran)} no cuadran"
        )

        resultado_lm = importar_libro_mayor(db, settings.excel_path)
        db.commit()
        print(
            f"Libro Mayor: {resultado_lm.creados} movimientos creados, "
            f"{len(resultado_lm.analiticas_no_encontradas)} analíticas no encontradas, "
            f"{len(resultado_lm.partidas_invalidas)} partidas inválidas"
        )

        resultado_cb = importar_conciliacion_bancaria(db, settings.excel_path)
        db.commit()
        print(
            f"Conciliación Bancaria: {resultado_cb.creadas} creadas, "
            f"{len(resultado_cb.no_cuadran)} no cuadran"
        )


if __name__ == "__main__":
    main()
