"""Caso de uso: mayorizar — calcular saldos por analítica a partir de los movimientos."""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from sistema_contable.domain.importes import a_decimal
from sistema_contable.domain.mayorizacion import SaldoCuenta
from sistema_contable.infrastructure.db.models import Cuenta, Movimiento


def calcular_saldos_por_cuenta(db: Session) -> list[SaldoCuenta]:
    """Suma débito/crédito por analítica sobre todos los movimientos importados."""
    filas = (
        db.query(Cuenta.codigo, func.sum(Movimiento.debito), func.sum(Movimiento.credito))
        .join(Movimiento, Movimiento.cuenta_id == Cuenta.id)
        .group_by(Cuenta.codigo)
        .all()
    )
    return [
        SaldoCuenta(codigo=codigo, suma_debito=a_decimal(debito), suma_credito=a_decimal(credito))
        for codigo, debito, credito in filas
    ]
