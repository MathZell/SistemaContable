"""Lector de la hoja `RV` (Registro de Ventas, formato PLE-SUNAT) del Excel de origen.

Encabezados en las filas 1-2; los datos empiezan en la fila 3.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import openpyxl

from sistema_contable.infrastructure.excel.utilidades import fecha as _fecha
from sistema_contable.infrastructure.excel.utilidades import texto as _texto

NOMBRE_HOJA = "RV"
FILA_PRIMER_DATO = 3


@dataclass(frozen=True)
class FilaRV:
    cuo: str
    fecha_emision: date
    fecha_vencimiento: date | None
    tipo_comprobante: str
    serie: str
    numero: str
    tipo_doc_identidad: str
    numero_doc_identidad: str
    razon_social: str
    valor_facturado_exportacion: object
    base_imponible_gravada: object
    exonerada: object
    inafecta: object
    isc: object
    igv: object
    otros_tributos: object
    importe_total: object
    tipo_cambio: object


def leer_rv(ruta_excel: Path) -> Iterator[FilaRV]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO, values_only=True):
            if fila[0] is None:
                continue
            fecha_emision = _fecha(fila[1])
            if fecha_emision is None:
                raise ValueError(f"RV Cuo={fila[0]!r}: fecha de emisión vacía")
            yield FilaRV(
                cuo=_texto(fila[0]),
                fecha_emision=fecha_emision,
                fecha_vencimiento=_fecha(fila[2]),
                tipo_comprobante=_texto(fila[3]),
                serie=_texto(fila[4]),
                numero=_texto(fila[5]),
                tipo_doc_identidad=_texto(fila[6]),
                numero_doc_identidad=_texto(fila[7]),
                razon_social=_texto(fila[8]),
                valor_facturado_exportacion=fila[9],
                base_imponible_gravada=fila[10],
                exonerada=fila[11],
                inafecta=fila[12],
                isc=fila[13],
                igv=fila[14],
                otros_tributos=fila[15],
                importe_total=fila[16],
                tipo_cambio=fila[17],
            )
    finally:
        wb.close()
