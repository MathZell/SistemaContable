"""Lector puntual de líneas de `ERI General` y `ESF` del Excel de origen, por etiqueta.

Se usa solo para validar (Fase 5): busca una fila por el texto exacto de su etiqueta y
devuelve el valor de la columna "Acum. May-26". No importa la hoja como fuente de verdad
(las líneas son jerárquicas por indentación textual, sin columna de nivel — ver README).
"""

from __future__ import annotations

from pathlib import Path

import openpyxl

COL_ETIQUETA = 1
COL_ACUM_MAYO = 2


def buscar_valor_por_etiqueta(
    ruta_excel: Path, nombre_hoja: str, etiqueta: str, fila_inicio: int = 1
) -> float:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[nombre_hoja]
        for fila in ws.iter_rows(min_row=fila_inicio, values_only=True):
            if fila[COL_ETIQUETA] == etiqueta:
                return fila[COL_ACUM_MAYO]
    finally:
        wb.close()
    raise ValueError(f"no se encontró la etiqueta {etiqueta!r} en la hoja {nombre_hoja!r}")
