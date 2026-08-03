"""Esquemas Pydantic de la API. No se usan fuera de la capa `interfaces`."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ListaOut(BaseModel, Generic[T]):
    total: int
    items: list[T]


class CuentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    nombre: str
    nivel: int
    imputable: bool
    parent_id: int | None


class ComprobanteCompraOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cuo: str
    fecha_emision: date
    tipo_comprobante: str
    serie: str
    numero: str
    razon_social: str
    importe_total: Decimal
    cuadra: bool


class ComprobanteVentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cuo: str
    fecha_emision: date
    tipo_comprobante: str
    serie: str
    numero: str
    razon_social: str
    importe_total: Decimal
    cuadra: bool


class MovimientoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item: int
    fecha: date
    numero: str
    tipo: str
    descripcion: str
    debito: Decimal
    credito: Decimal
    mes: str


class LineaReporteOut(BaseModel):
    clave: str
    valor: Decimal


class BalanceComprobacionFilaOut(BaseModel):
    codigo: str
    saldo_inicial_deudor: Decimal
    saldo_inicial_acreedor: Decimal
    movimientos_debe: Decimal
    movimientos_haber: Decimal
    sumas_deudor: Decimal
    sumas_acreedor: Decimal
    saldo_deudor: Decimal
    saldo_acreedor: Decimal
