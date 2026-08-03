"""Caso de uso: generar el Balance de Comprobación a partir de los movimientos mayorizados."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from sistema_contable.domain.balance_comprobacion import CERO, FilaBalanceComprobacion
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.db.models import Cuenta, Movimiento

# El Excel es de Mayo-26 con acumulados desde Enero: los meses previos entran netos como
# "saldo inicial" y Mayo entra en bruto como "movimientos del mes" (ver domain.balance_comprobacion).
MESES_SALDO_INICIAL = ("Apertura", "Enero", "Febrero", "Marzo", "Abril")
MES_ACTUAL = "Mayo"


def generar_balance_comprobacion(db: Session) -> list[FilaBalanceComprobacion]:
    """Una fila por cada analítica con movimientos, ordenadas por código."""
    filas = (
        db.query(
            Cuenta.codigo,
            func.sum(case((Movimiento.mes.in_(MESES_SALDO_INICIAL), Movimiento.debito), else_=0)),
            func.sum(case((Movimiento.mes.in_(MESES_SALDO_INICIAL), Movimiento.credito), else_=0)),
            func.sum(case((Movimiento.mes == MES_ACTUAL, Movimiento.debito), else_=0)),
            func.sum(case((Movimiento.mes == MES_ACTUAL, Movimiento.credito), else_=0)),
        )
        .join(Movimiento, Movimiento.cuenta_id == Cuenta.id)
        .group_by(Cuenta.codigo)
        .order_by(Cuenta.codigo)
        .all()
    )

    resultado = []
    for codigo, deb_previo, cred_previo, deb_mayo, cred_mayo in filas:
        neto_previo: Decimal = a_decimal(deb_previo) - a_decimal(cred_previo)
        resultado.append(
            FilaBalanceComprobacion(
                codigo=codigo,
                saldo_inicial_deudor=neto_previo if neto_previo > 0 else CERO,
                saldo_inicial_acreedor=-neto_previo if neto_previo < 0 else CERO,
                movimientos_debe=a_decimal(deb_mayo),
                movimientos_haber=a_decimal(cred_mayo),
            )
        )
    return resultado
