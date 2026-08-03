"""Endpoints de comprobantes de compra/venta (RC/RV)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from sistema_contable.infrastructure.db.models import ComprobanteCompra, ComprobanteVenta
from sistema_contable.infrastructure.db.session import get_db
from sistema_contable.interfaces.api.schemas import ComprobanteCompraOut, ComprobanteVentaOut, ListaOut

router = APIRouter(prefix="/comprobantes", tags=["Comprobantes"])


@router.get("/compras", response_model=ListaOut[ComprobanteCompraOut])
def listar_compras(
    limite: int = Query(default=50, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    total = db.query(ComprobanteCompra).count()
    items = (
        db.query(ComprobanteCompra)
        .order_by(ComprobanteCompra.fecha_emision, ComprobanteCompra.id)
        .offset(offset)
        .limit(limite)
        .all()
    )
    return {"total": total, "items": items}


@router.get("/ventas", response_model=ListaOut[ComprobanteVentaOut])
def listar_ventas(
    limite: int = Query(default=50, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    total = db.query(ComprobanteVenta).count()
    items = (
        db.query(ComprobanteVenta)
        .order_by(ComprobanteVenta.fecha_emision, ComprobanteVenta.id)
        .offset(offset)
        .limit(limite)
        .all()
    )
    return {"total": total, "items": items}
