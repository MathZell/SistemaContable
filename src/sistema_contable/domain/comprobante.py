"""Reglas de negocio de comprobantes de compra/venta (RC/RV, formato PLE-SUNAT)."""

from __future__ import annotations

from decimal import Decimal

# Tolerancia de redondeo al comparar la suma de componentes contra el importe total.
TOLERANCIA_CUADRE = Decimal("0.02")


def cuadra_totales(
    componentes: list[Decimal], importe_total: Decimal, tolerancia: Decimal = TOLERANCIA_CUADRE
) -> bool:
    """True si la suma de los componentes (bases, IGV, ISC, otros...) coincide con el importe total."""
    return abs(sum(componentes, Decimal("0")) - importe_total) <= tolerancia
