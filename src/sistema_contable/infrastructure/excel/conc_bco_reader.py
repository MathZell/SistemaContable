"""Lector de la hoja `Conc. Bco.` (Conciliación Bancaria) del Excel de origen.

El bloque resumen está en las filas 7-15: encabezado con una columna por cuenta bancaria
desde la columna E, `SALDO SEGÚN ESTADO`, seis partidas conciliatorias (A.1-A.3, B.1-B.3)
y `SALDO SEGÚN LIBROS`. Pese a que las etiquetas dicen "AL 30/04/2026", los valores
corresponden al cierre de Mayo (ver README, hallazgos de la Fase 6): es otra etiqueta
heredada / desactualizada del Excel origen, no se corrige el dato, se documenta.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import openpyxl

NOMBRE_HOJA = "Conc. Bco."
FILA_ENCABEZADO = 7
FILA_SALDO_ESTADO = 8
FILA_A1 = 9
FILA_A2 = 10
FILA_A3 = 11
FILA_B1 = 12
FILA_B2 = 13
FILA_B3 = 14
FILA_SALDO_LIBROS = 15
COL_PRIMERA_CUENTA = 4


@dataclass(frozen=True)
class FilaConcBco:
    codigo_cuenta: str
    nombre_banco: str
    saldo_segun_estado: object
    remesas_transito: object
    cargos_banco_no_registrados: object
    cargos_libros_no_registrados: object
    cheques_girados_no_cobrados: object
    abonos_banco_no_cargados: object
    abonos_libros_no_cargados: object
    saldo_segun_libros: object


def leer_conc_bco(ruta_excel: Path) -> Iterator[FilaConcBco]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        filas = list(
            ws.iter_rows(min_row=FILA_ENCABEZADO, max_row=FILA_SALDO_LIBROS, values_only=True)
        )
        encabezado, estado, a1, a2, a3, b1, b2, b3, libros = filas

        for col in range(COL_PRIMERA_CUENTA, len(encabezado)):
            etiqueta = encabezado[col]
            if etiqueta is None:
                continue
            texto = str(etiqueta).strip()
            codigo, _, nombre_banco = texto.partition(" ")
            if not codigo.isdigit():
                continue
            yield FilaConcBco(
                codigo_cuenta=codigo,
                nombre_banco=nombre_banco.strip(),
                saldo_segun_estado=estado[col],
                remesas_transito=a1[col],
                cargos_banco_no_registrados=a2[col],
                cargos_libros_no_registrados=a3[col],
                cheques_girados_no_cobrados=b1[col],
                abonos_banco_no_cargados=b2[col],
                abonos_libros_no_cargados=b3[col],
                saldo_segun_libros=libros[col],
            )
    finally:
        wb.close()
