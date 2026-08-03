"""Conversión y redondeo de importes monetarios: regla única para todo el sistema."""

from __future__ import annotations

from decimal import Decimal

from sistema_contable.config import DECIMALES_IMPORTE, REDONDEO_IMPORTE

CUANTO = Decimal(1).scaleb(-DECIMALES_IMPORTE)


def a_decimal(valor: object) -> Decimal:
    """Convierte un valor crudo del Excel (float/int/None) a Decimal, redondeado a 2 decimales."""
    if valor is None:
        valor = 0
    return Decimal(str(valor)).quantize(CUANTO, rounding=REDONDEO_IMPORTE)
