"""CLI: importa el Plan de Cuentas PCGE (hoja `Pcge`) a la base de datos.

Uso:
    uv run python scripts/importar_pcge.py
"""

from __future__ import annotations

from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        resultado = importar_plan_cuentas(db, settings.excel_path)
        db.commit()

    print(f"Filas leídas:          {resultado.filas_leidas}")
    print(f"Cuentas creadas:       {resultado.cuentas_creadas}")
    print(f"Cuentas actualizadas:  {resultado.cuentas_actualizadas}")
    print(f"Analíticas (hojas):    {resultado.analiticas}")
    print(f"Advertencias prefijo:  {len(resultado.advertencias_prefijo)}")
    for advertencia in resultado.advertencias_prefijo[:10]:
        print(f"  - {advertencia}")


if __name__ == "__main__":
    main()
