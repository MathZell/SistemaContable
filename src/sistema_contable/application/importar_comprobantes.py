"""Caso de uso: importar los comprobantes de compra/venta (hojas RC y RV)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from sistema_contable.domain.comprobante import cuadra_totales
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.db.models import ComprobanteCompra, ComprobanteVenta
from sistema_contable.infrastructure.excel.rc_reader import leer_rc
from sistema_contable.infrastructure.excel.rv_reader import leer_rv

ClaveComprobante = tuple[str, str, str, str]


@dataclass
class ResultadoImportacionComprobantes:
    filas_leidas: int = 0
    creados: int = 0
    actualizados: int = 0
    no_cuadran: list[str] = field(default_factory=list)


def _clave(tipo: str, serie: str, numero: str, doc_identidad: str) -> ClaveComprobante:
    return (tipo, serie, numero, doc_identidad)


def importar_registro_compras(db: Session, ruta_excel: Path) -> ResultadoImportacionComprobantes:
    resultado = ResultadoImportacionComprobantes()
    existentes: dict[ClaveComprobante, ComprobanteCompra] = {
        _clave(c.tipo_comprobante, c.serie, c.numero, c.numero_doc_identidad): c
        for c in db.query(ComprobanteCompra).all()
    }

    for fila in leer_rc(ruta_excel):
        resultado.filas_leidas += 1
        componentes = [
            a_decimal(fila.base_op_gravada),
            a_decimal(fila.igv_op_gravada),
            a_decimal(fila.base_op_gravada_y_no_gravada),
            a_decimal(fila.igv_op_gravada_y_no_gravada),
            a_decimal(fila.base_op_no_gravada),
            a_decimal(fila.igv_op_no_gravada),
            a_decimal(fila.valor_no_gravadas),
            a_decimal(fila.isc),
            a_decimal(fila.otros_tributos),
        ]
        importe_total = a_decimal(fila.importe_total)
        cuadra = cuadra_totales(componentes, importe_total)
        if not cuadra:
            resultado.no_cuadran.append(f"RC {fila.cuo}: componentes no cuadran con importe total")

        clave = _clave(fila.tipo_comprobante, fila.serie, fila.numero, fila.numero_doc_identidad)
        comprobante = existentes.get(clave)
        if comprobante is None:
            comprobante = ComprobanteCompra(
                cuo=fila.cuo,
                fecha_emision=fila.fecha_emision,
                fecha_vencimiento=fila.fecha_vencimiento,
                tipo_comprobante=fila.tipo_comprobante,
                serie=fila.serie,
                dua_dsi=fila.dua_dsi,
                numero=fila.numero,
                tipo_doc_identidad=fila.tipo_doc_identidad,
                numero_doc_identidad=fila.numero_doc_identidad,
                razon_social=fila.razon_social,
                base_op_gravada=componentes[0],
                igv_op_gravada=componentes[1],
                base_op_gravada_y_no_gravada=componentes[2],
                igv_op_gravada_y_no_gravada=componentes[3],
                base_op_no_gravada=componentes[4],
                igv_op_no_gravada=componentes[5],
                valor_no_gravadas=componentes[6],
                isc=componentes[7],
                otros_tributos=componentes[8],
                importe_total=importe_total,
                tipo_cambio=a_decimal(fila.tipo_cambio) if fila.tipo_cambio is not None else None,
                cuadra=cuadra,
            )
            db.add(comprobante)
            existentes[clave] = comprobante
            resultado.creados += 1
        else:
            resultado.actualizados += 1

    db.flush()
    return resultado


def importar_registro_ventas(db: Session, ruta_excel: Path) -> ResultadoImportacionComprobantes:
    resultado = ResultadoImportacionComprobantes()
    existentes: dict[ClaveComprobante, ComprobanteVenta] = {
        _clave(c.tipo_comprobante, c.serie, c.numero, c.numero_doc_identidad): c
        for c in db.query(ComprobanteVenta).all()
    }

    for fila in leer_rv(ruta_excel):
        resultado.filas_leidas += 1
        componentes = [
            a_decimal(fila.valor_facturado_exportacion),
            a_decimal(fila.base_imponible_gravada),
            a_decimal(fila.exonerada),
            a_decimal(fila.inafecta),
            a_decimal(fila.isc),
            a_decimal(fila.igv),
            a_decimal(fila.otros_tributos),
        ]
        importe_total = a_decimal(fila.importe_total)
        cuadra = cuadra_totales(componentes, importe_total)
        if not cuadra:
            resultado.no_cuadran.append(f"RV {fila.cuo}: componentes no cuadran con importe total")

        clave = _clave(fila.tipo_comprobante, fila.serie, fila.numero, fila.numero_doc_identidad)
        comprobante = existentes.get(clave)
        if comprobante is None:
            comprobante = ComprobanteVenta(
                cuo=fila.cuo,
                fecha_emision=fila.fecha_emision,
                fecha_vencimiento=fila.fecha_vencimiento,
                tipo_comprobante=fila.tipo_comprobante,
                serie=fila.serie,
                numero=fila.numero,
                tipo_doc_identidad=fila.tipo_doc_identidad,
                numero_doc_identidad=fila.numero_doc_identidad,
                razon_social=fila.razon_social,
                valor_facturado_exportacion=componentes[0],
                base_imponible_gravada=componentes[1],
                exonerada=componentes[2],
                inafecta=componentes[3],
                isc=componentes[4],
                igv=componentes[5],
                otros_tributos=componentes[6],
                importe_total=importe_total,
                tipo_cambio=a_decimal(fila.tipo_cambio) if fila.tipo_cambio is not None else None,
                cuadra=cuadra,
            )
            db.add(comprobante)
            existentes[clave] = comprobante
            resultado.creados += 1
        else:
            resultado.actualizados += 1

    db.flush()
    return resultado
