"""Endpoint del Libro Mayor por cuenta."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from sistema_contable.infrastructure.db.models import Cuenta, Movimiento
from sistema_contable.infrastructure.db.session import get_db
from sistema_contable.interfaces.api.schemas import ListaOut, MovimientoOut

router = APIRouter(prefix="/mayor", tags=["Libro Mayor"])


@router.get("/{codigo}", response_model=ListaOut[MovimientoOut])
def mayor_por_cuenta(
    codigo: str,
    limite: int = Query(default=100, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    cuenta = db.query(Cuenta).filter_by(codigo=codigo, imputable=True).first()
    if cuenta is None:
        raise HTTPException(status_code=404, detail=f"Cuenta {codigo!r} no encontrada")

    query = db.query(Movimiento).filter_by(cuenta_id=cuenta.id)
    total = query.count()
    items = query.order_by(Movimiento.fecha, Movimiento.item).offset(offset).limit(limite).all()
    return {"total": total, "items": items}
