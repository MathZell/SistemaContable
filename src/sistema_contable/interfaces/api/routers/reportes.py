"""Endpoints de reportes: Balance de Comprobación, ERI, ESF (JSON y descarga a Excel)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from sistema_contable.application.exportar_excel import (
    exportar_balance_comprobacion_excel,
    exportar_eri_excel,
    exportar_esf_excel,
)
from sistema_contable.application.generar_balance_comprobacion import generar_balance_comprobacion
from sistema_contable.application.generar_estados_financieros import generar_eri_general, generar_esf
from sistema_contable.infrastructure.db.session import get_db
from sistema_contable.interfaces.api.schemas import BalanceComprobacionFilaOut, LineaReporteOut

router = APIRouter(prefix="/reportes", tags=["Reportes"])

MEDIA_TYPE_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@router.get("/balance-comprobacion", response_model=list[BalanceComprobacionFilaOut])
def balance_comprobacion(db: Session = Depends(get_db)) -> list[BalanceComprobacionFilaOut]:
    return [
        BalanceComprobacionFilaOut(
            codigo=f.codigo,
            saldo_inicial_deudor=f.saldo_inicial_deudor,
            saldo_inicial_acreedor=f.saldo_inicial_acreedor,
            movimientos_debe=f.movimientos_debe,
            movimientos_haber=f.movimientos_haber,
            sumas_deudor=f.sumas_deudor,
            sumas_acreedor=f.sumas_acreedor,
            saldo_deudor=f.saldo_deudor,
            saldo_acreedor=f.saldo_acreedor,
        )
        for f in generar_balance_comprobacion(db)
    ]


@router.get("/balance-comprobacion/excel")
def balance_comprobacion_excel(db: Session = Depends(get_db)) -> StreamingResponse:
    contenido = exportar_balance_comprobacion_excel(generar_balance_comprobacion(db))
    return StreamingResponse(
        contenido,
        media_type=MEDIA_TYPE_XLSX,
        headers={"Content-Disposition": "attachment; filename=balance_comprobacion.xlsx"},
    )


@router.get("/eri", response_model=list[LineaReporteOut])
def eri_general(db: Session = Depends(get_db)) -> list[LineaReporteOut]:
    return [LineaReporteOut(clave=k, valor=v) for k, v in generar_eri_general(db).items()]


@router.get("/eri/excel")
def eri_general_excel(db: Session = Depends(get_db)) -> StreamingResponse:
    contenido = exportar_eri_excel(generar_eri_general(db))
    return StreamingResponse(
        contenido,
        media_type=MEDIA_TYPE_XLSX,
        headers={"Content-Disposition": "attachment; filename=eri_general.xlsx"},
    )


@router.get("/esf", response_model=list[LineaReporteOut])
def esf(db: Session = Depends(get_db)) -> list[LineaReporteOut]:
    return [LineaReporteOut(clave=k, valor=v) for k, v in generar_esf(db).items()]


@router.get("/esf/excel")
def esf_excel(db: Session = Depends(get_db)) -> StreamingResponse:
    contenido = exportar_esf_excel(generar_esf(db))
    return StreamingResponse(
        contenido,
        media_type=MEDIA_TYPE_XLSX,
        headers={"Content-Disposition": "attachment; filename=esf.xlsx"},
    )
