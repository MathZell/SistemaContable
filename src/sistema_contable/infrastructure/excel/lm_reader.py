"""Lector de la hoja `LM May-26` (Libro Mayor) del Excel de origen.

Hoja gigante (~47 mil filas): se recorre en streaming con openpyxl `read_only=True`,
nunca se materializa completa en memoria.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import openpyxl

from sistema_contable.infrastructure.excel.utilidades import fecha as _fecha
from sistema_contable.infrastructure.excel.utilidades import texto as _texto

NOMBRE_HOJA = "LM May-26"
FILA_PRIMER_DATO = 2

COL_ITEM = 0
COL_FECHA = 3
COL_NUMERO = 4
COL_TIPO = 5
COL_DESCRIPCION = 6
COL_DEBITO = 7
COL_CREDITO = 8
COL_FICHA = 11
COL_DOCUMENTO = 12
COL_MES = 28
COL_ANALITICA = 40

# Solo se leen las columnas hasta Analítica (idx 40, 1-based = 41): el resto de la
# hoja no se usa y recortar el rango acelera bastante el parseo de ~47 mil filas.
MAX_COL_NECESARIA = COL_ANALITICA + 1


@dataclass(frozen=True)
class FilaLM:
    item: int
    analitica: str
    fecha: date
    numero: str
    tipo: str
    descripcion: str
    debito: object
    credito: object
    ficha: str | None
    documento: str | None
    mes: str


def leer_lm(ruta_excel: Path) -> Iterator[FilaLM]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO, max_col=MAX_COL_NECESARIA, values_only=True):
            if fila[COL_ITEM] is None:
                continue
            fecha_mov = _fecha(fila[COL_FECHA])
            if fecha_mov is None:
                raise ValueError(f"LM item={fila[COL_ITEM]!r}: fecha vacía")
            analitica = fila[COL_ANALITICA]
            if analitica is None or not str(analitica)[:6].isdigit():
                raise ValueError(f"LM item={fila[COL_ITEM]!r}: columna Analítica mal formada {analitica!r}")
            yield FilaLM(
                item=int(fila[COL_ITEM]),
                analitica=str(analitica)[:6],
                fecha=fecha_mov,
                numero=_texto(fila[COL_NUMERO]),
                tipo=_texto(fila[COL_TIPO]),
                descripcion=_texto(fila[COL_DESCRIPCION]),
                debito=fila[COL_DEBITO],
                credito=fila[COL_CREDITO],
                ficha=_texto(fila[COL_FICHA]) or None,
                documento=_texto(fila[COL_DOCUMENTO]) or None,
                mes=_texto(fila[COL_MES]),
            )
    finally:
        wb.close()
