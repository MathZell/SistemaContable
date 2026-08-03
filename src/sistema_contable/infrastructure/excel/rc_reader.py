"""Lector de la hoja `RC` (Registro de Compras, formato PLE-SUNAT) del Excel de origen.

Encabezados repartidos en las filas 1-3; los datos empiezan en la fila 4.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import openpyxl

from sistema_contable.infrastructure.excel.utilidades import fecha as _fecha
from sistema_contable.infrastructure.excel.utilidades import texto as _texto

NOMBRE_HOJA = "RC"
FILA_PRIMER_DATO = 4


@dataclass(frozen=True)
class FilaRC:
    cuo: str
    fecha_emision: date
    fecha_vencimiento: date | None
    tipo_comprobante: str
    serie: str
    dua_dsi: str | None
    numero: str
    tipo_doc_identidad: str
    numero_doc_identidad: str
    razon_social: str
    base_op_gravada: object
    igv_op_gravada: object
    base_op_gravada_y_no_gravada: object
    igv_op_gravada_y_no_gravada: object
    base_op_no_gravada: object
    igv_op_no_gravada: object
    valor_no_gravadas: object
    isc: object
    otros_tributos: object
    importe_total: object
    tipo_cambio: object


def leer_rc(ruta_excel: Path) -> Iterator[FilaRC]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO, values_only=True):
            if fila[0] is None:
                continue
            fecha_emision = _fecha(fila[1])
            if fecha_emision is None:
                raise ValueError(f"RC Cuo={fila[0]!r}: fecha de emisión vacía")
            yield FilaRC(
                cuo=_texto(fila[0]),
                fecha_emision=fecha_emision,
                fecha_vencimiento=_fecha(fila[2]),
                tipo_comprobante=_texto(fila[3]),
                serie=_texto(fila[4]),
                dua_dsi=_texto(fila[5]) or None,
                numero=_texto(fila[6]),
                tipo_doc_identidad=_texto(fila[7]),
                numero_doc_identidad=_texto(fila[8]),
                razon_social=_texto(fila[9]),
                base_op_gravada=fila[10],
                igv_op_gravada=fila[11],
                base_op_gravada_y_no_gravada=fila[12],
                igv_op_gravada_y_no_gravada=fila[13],
                base_op_no_gravada=fila[14],
                igv_op_no_gravada=fila[15],
                valor_no_gravadas=fila[16],
                isc=fila[17],
                otros_tributos=fila[18],
                importe_total=fila[19],
                tipo_cambio=fila[23],
            )
    finally:
        wb.close()
