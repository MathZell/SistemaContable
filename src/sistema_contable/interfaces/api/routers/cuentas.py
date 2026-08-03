"""Endpoints del Plan de Cuentas."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from sistema_contable.infrastructure.db.models import Cuenta
from sistema_contable.infrastructure.db.session import get_db
from sistema_contable.interfaces.api.schemas import CuentaOut

router = APIRouter(prefix="/cuentas", tags=["Plan de cuentas"])


@router.get("", response_model=list[CuentaOut])
def listar_cuentas(
    solo_imputables: bool = Query(default=True, description="Solo analíticas (nivel 5, imputables)"),
    db: Session = Depends(get_db),
) -> list[Cuenta]:
    query = db.query(Cuenta)
    if solo_imputables:
        query = query.filter_by(imputable=True)
    return query.order_by(Cuenta.codigo).all()


@router.get("/{codigo}", response_model=CuentaOut)
def obtener_cuenta(codigo: str, db: Session = Depends(get_db)) -> Cuenta:
    """El código solo es único a nivel global en las analíticas imputables (ver README,
    hallazgos de la Fase 1); esta búsqueda se restringe a esas."""
    cuenta = db.query(Cuenta).filter_by(codigo=codigo, imputable=True).first()
    if cuenta is None:
        raise HTTPException(status_code=404, detail=f"Cuenta {codigo!r} no encontrada")
    return cuenta
