"""Lector de la hoja `BC` (Balance de Comprobación) del Excel de origen.

Se usa solo para comparar contra el BC generado por el sistema (Fase 4); el sistema no
importa esta hoja como fuente de verdad. Encabezados en las filas 1-2, datos desde la 3.
La última fila es un total (`Analítica` = "TOTAL", no numérico) y se descarta.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import openpyxl

from sistema_contable.infrastructure.excel.utilidades import texto as _texto

NOMBRE_HOJA = "BC"
FILA_PRIMER_DATO = 3


@dataclass(frozen=True)
class FilaBC:
    codigo: str
    nombre: str
    saldo_inicial_deudor: object
    saldo_inicial_acreedor: object
    movimientos_debe: object
    movimientos_haber: object
    eliminacion_debe: object
    eliminacion_haber: object
    sumas_deudor: object
    sumas_acreedor: object
    saldos_deudor: object
    saldos_acreedor: object


def leer_bc(ruta_excel: Path) -> Iterator[FilaBC]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO, values_only=True):
            if fila[0] is None or not str(fila[0]).strip().isdigit():
                continue  # descarta filas vacías y la fila "TOTAL"
            yield FilaBC(
                codigo=str(fila[0]).strip(),
                nombre=_texto(fila[1]),
                saldo_inicial_deudor=fila[2],
                saldo_inicial_acreedor=fila[3],
                movimientos_debe=fila[4],
                movimientos_haber=fila[5],
                eliminacion_debe=fila[6],
                eliminacion_haber=fila[7],
                sumas_deudor=fila[8],
                sumas_acreedor=fila[9],
                saldos_deudor=fila[10],
                saldos_acreedor=fila[11],
            )
    finally:
        wb.close()
