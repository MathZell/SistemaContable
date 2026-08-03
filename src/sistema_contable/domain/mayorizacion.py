"""Motor de mayorización: saldos por analítica a partir de sumas de débito/crédito."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

CERO = Decimal("0.00")


@dataclass(frozen=True)
class SaldoCuenta:
    """Sumas del mayor y saldo del período de una analítica."""

    codigo: str
    suma_debito: Decimal
    suma_credito: Decimal

    @property
    def saldo_deudor(self) -> Decimal:
        diferencia = self.suma_debito - self.suma_credito
        return diferencia if diferencia > 0 else CERO

    @property
    def saldo_acreedor(self) -> Decimal:
        diferencia = self.suma_credito - self.suma_debito
        return diferencia if diferencia > 0 else CERO
