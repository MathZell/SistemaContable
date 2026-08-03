"""Sondeo del Excel fuente: lista hojas, dimensiones y encabezados reales.

Uso:
    uv run python scripts/explore_excel.py [--sheet NOMBRE] [--rows N] [--data]

Sin argumentos, recorre las 41 hojas e imprime nombre, dimensiones y las
primeras filas (para localizar en qué fila real empiezan los encabezados).
No escribe nada en la base de datos: es solo un script de exploración de
la Fase 0, para confirmar el esquema antes de programar los importadores.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import openpyxl

DEFAULT_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "00__Mayo_2026_-_Import_Estado_Financiero.xlsx"
)


def preview_sheet(ws, max_rows: int) -> None:
    print(f"\n=== Hoja: {ws.title!r} ===")
    print(f"max_row={ws.max_row}, max_col={ws.max_column}")
    for row_idx, row in enumerate(
        ws.iter_rows(min_row=1, max_row=min(max_rows, ws.max_row), values_only=True), start=1
    ):
        trimmed = row[:20]
        suffix = " ..." if len(row) > 20 else ""
        print(f"  fila {row_idx}: {trimmed}{suffix}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, default=DEFAULT_PATH, help="Ruta al Excel fuente")
    parser.add_argument("--sheet", type=str, default=None, help="Sondear solo esta hoja")
    parser.add_argument("--rows", type=int, default=5, help="Cuántas filas mostrar por hoja")
    args = parser.parse_args()

    if not args.path.exists():
        raise SystemExit(f"No existe el archivo: {args.path}")

    print(f"Abriendo {args.path} (solo lectura, read_only=True)...")
    wb = openpyxl.load_workbook(args.path, read_only=True, data_only=True)

    print(f"\nTotal de hojas: {len(wb.sheetnames)}")
    for i, name in enumerate(wb.sheetnames, start=1):
        print(f"  {i:2d}. {name!r}")

    if args.sheet:
        if args.sheet not in wb.sheetnames:
            raise SystemExit(f"Hoja no encontrada: {args.sheet!r}")
        preview_sheet(wb[args.sheet], args.rows)
    else:
        for name in wb.sheetnames:
            preview_sheet(wb[name], args.rows)

    wb.close()


if __name__ == "__main__":
    main()
