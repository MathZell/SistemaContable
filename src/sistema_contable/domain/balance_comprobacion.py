"""Reglas de negocio del Balance de Comprobación.

`Saldos Iniciales` = saldo neto (deudor si es positivo, acreedor si es negativo) de los
movimientos previos al mes del cierre; `Movimientos del mes` son las sumas brutas de
débito/crédito del mes que se está cerrando. Verificado contra las 155 filas reales de
la hoja `BC` del Excel (ver README, hallazgos de la Fase 4): 100% de coincidencia.

La eliminación (columnas de consolidación) siempre vale 0 en este sistema: no hay una
fuente de datos de asientos de eliminación en el Excel de origen.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

CERO = Decimal("0.00")


@dataclass(frozen=True)
class FilaBalanceComprobacion:
    codigo: str
    saldo_inicial_deudor: Decimal
    saldo_inicial_acreedor: Decimal
    movimientos_debe: Decimal
    movimientos_haber: Decimal

    @property
    def sumas_deudor(self) -> Decimal:
        return self.saldo_inicial_deudor + self.movimientos_debe

    @property
    def sumas_acreedor(self) -> Decimal:
        return self.saldo_inicial_acreedor + self.movimientos_haber

    @property
    def saldo_deudor(self) -> Decimal:
        diferencia = self.sumas_deudor - self.sumas_acreedor
        return diferencia if diferencia > 0 else CERO

    @property
    def saldo_acreedor(self) -> Decimal:
        diferencia = self.sumas_acreedor - self.sumas_deudor
        return diferencia if diferencia > 0 else CERO


def coincide(valor_generado: Decimal, valor_excel: Decimal, tolerancia: Decimal) -> bool:
    return abs(valor_generado - valor_excel) <= tolerancia
