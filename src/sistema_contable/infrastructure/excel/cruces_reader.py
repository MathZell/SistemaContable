"""Lectores de las validaciones cruzadas del Excel de origen (hoja `10` y hojas numeradas).

Solo se usan para comparar contra lo que genera el sistema (Fase 6); no son fuentes de
verdad que se importen a la base de datos.

La hoja `10` (clase PCGE 10, Efectivo) tiene el único formato limpio de 4 columnas
`Descripción | Mayor | BC | Conc. Banc.` que describe la especificación para las "hojas
numeradas". Las otras 17 hojas numeradas con datos de cruce (`12,13,14,16,17,18,28,29,
33... `) en realidad traen el detalle de movimientos de cada analítica seguido de un
mini bloque de verificación por cuenta con filas marcadas `Total`/`BC`/`Diario` en las
columnas K-M — no la tabla de 4 columnas que describe el prompt maestro. Dos hojas (`20`
inventario por mes, `33` detalle de activo fijo) no son cruces de analítica en absoluto,
son anexos de otro tipo; se excluyen. Ver README, hallazgos de la Fase 6.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import openpyxl

NOMBRE_HOJA_EFECTIVO = "10"
FILA_PRIMER_DATO_EFECTIVO = 4

# Hojas numeradas con el patrón de bloques "Total"/"BC"/"Diario" por analítica (todas las
# de la especificación salvo `10`, que tiene su propio formato, y `20`/`33`, que no son
# cruces de analítica).
HOJAS_CON_BLOQUES_BC = (
    "12", "13", "14", "16", "17", "18", "28", "29", "37",
    "40", "41", "42", "43", "46", "47", "50", "59",
)

COL_MARCADOR = 11
COL_CODIGO = 12
COL_VALOR = 13


@dataclass(frozen=True)
class FilaCruceEfectivo:
    codigo: str
    mayor: object
    bc: object
    conc_bancaria: object


def leer_cruce_efectivo(ruta_excel: Path) -> Iterator[FilaCruceEfectivo]:
    """Lee la hoja `10`: Descripción (código - nombre) | Mayor | BC | Conc. Banc."""
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA_EFECTIVO]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO_EFECTIVO, values_only=True):
            descripcion = fila[1]
            if descripcion is None:
                continue
            codigo = str(descripcion)[:6]
            if not codigo.isdigit():
                continue
            yield FilaCruceEfectivo(codigo=codigo, mayor=fila[2], bc=fila[3], conc_bancaria=fila[4])
    finally:
        wb.close()


def leer_marcadores_bc(
    ruta_excel: Path, nombres_hojas: tuple[str, ...] = HOJAS_CON_BLOQUES_BC
) -> Iterator[tuple[str, str, object]]:
    """Escanea las hojas de bloques por analítica y extrae (hoja, código, valor BC)
    de cada fila marcada 'BC' en la columna L (idx 11)."""
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        for nombre in nombres_hojas:
            ws = wb[nombre]
            for fila in ws.iter_rows(values_only=True):
                if len(fila) <= COL_VALOR:
                    continue
                if fila[COL_MARCADOR] == "BC":
                    codigo = str(fila[COL_CODIGO]).strip()
                    if codigo.isdigit():
                        yield nombre, codigo, fila[COL_VALOR]
    finally:
        wb.close()
