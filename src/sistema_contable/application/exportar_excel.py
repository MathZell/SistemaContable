"""Exportadores a Excel de los reportes generados (BC, ERI, ESF)."""

from __future__ import annotations

from decimal import Decimal
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.worksheet.worksheet import Worksheet

from sistema_contable.domain.balance_comprobacion import FilaBalanceComprobacion

ENCABEZADO_FONT = Font(bold=True)


def _libro_a_bytes(wb: Workbook) -> BytesIO:
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def _escribir_encabezado(ws: Worksheet, columnas: list[str]) -> None:
    ws.append(columnas)
    for celda in ws[1]:
        celda.font = ENCABEZADO_FONT


def exportar_balance_comprobacion_excel(filas: list[FilaBalanceComprobacion]) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Balance de Comprobación"
    _escribir_encabezado(
        ws,
        [
            "Analítica",
            "Saldo Inicial Deudor",
            "Saldo Inicial Acreedor",
            "Movimientos Debe",
            "Movimientos Haber",
            "Sumas Deudor",
            "Sumas Acreedor",
            "Saldo Deudor",
            "Saldo Acreedor",
        ],
    )
    for fila in filas:
        ws.append(
            [
                fila.codigo,
                float(fila.saldo_inicial_deudor),
                float(fila.saldo_inicial_acreedor),
                float(fila.movimientos_debe),
                float(fila.movimientos_haber),
                float(fila.sumas_deudor),
                float(fila.sumas_acreedor),
                float(fila.saldo_deudor),
                float(fila.saldo_acreedor),
            ]
        )
    return _libro_a_bytes(wb)


def _exportar_lineas_excel(titulo: str, lineas: dict[str, Decimal]) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = titulo[:31]  # límite de Excel para el nombre de una hoja
    _escribir_encabezado(ws, ["Línea", "Valor"])
    for clave, valor in lineas.items():
        ws.append([clave, float(valor)])
    return _libro_a_bytes(wb)


def exportar_eri_excel(lineas: dict[str, Decimal]) -> BytesIO:
    return _exportar_lineas_excel("ERI General", lineas)


def exportar_esf_excel(lineas: dict[str, Decimal]) -> BytesIO:
    return _exportar_lineas_excel("ESF", lineas)
