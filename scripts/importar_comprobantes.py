"""CLI: importa el Registro de Compras y de Ventas (hojas RC y RV) a la base de datos.

Uso:
    uv run python scripts/importar_comprobantes.py
"""

from __future__ import annotations

from sistema_contable.application.importar_comprobantes import (
    ResultadoImportacionComprobantes,
    importar_registro_compras,
    importar_registro_ventas,
)
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import SessionLocal


def _imprimir(titulo: str, resultado: ResultadoImportacionComprobantes) -> None:
    print(f"--- {titulo} ---")
    print(f"Filas leídas:     {resultado.filas_leidas}")
    print(f"Creados:          {resultado.creados}")
    print(f"Ya existentes:    {resultado.actualizados}")
    print(f"No cuadran:       {len(resultado.no_cuadran)}")
    for linea in resultado.no_cuadran[:10]:
        print(f"  - {linea}")


def main() -> None:
    with SessionLocal() as db:
        resultado_rc = importar_registro_compras(db, settings.excel_path)
        resultado_rv = importar_registro_ventas(db, settings.excel_path)
        db.commit()

    _imprimir("Registro de Compras (RC)", resultado_rc)
    _imprimir("Registro de Ventas (RV)", resultado_rv)


if __name__ == "__main__":
    main()
