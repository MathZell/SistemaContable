"""Endpoint para disparar la importación completa del Excel de origen."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from sistema_contable.application.importar_comprobantes import (
    importar_registro_compras,
    importar_registro_ventas,
)
from sistema_contable.application.importar_conciliacion_bancaria import importar_conciliacion_bancaria
from sistema_contable.application.importar_libro_mayor import importar_libro_mayor
from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.session import get_db

router = APIRouter(prefix="/importar", tags=["Importación"])


@router.post("")
def importar(db: Session = Depends(get_db)) -> dict[str, Any]:
    """Corre el pipeline completo de importación (idempotente). Tarda ~1 minuto: la hoja
    del Libro Mayor tiene ~47 mil filas y se procesa de forma síncrona en esta llamada."""
    resultado_pcge = importar_plan_cuentas(db, settings.excel_path)
    db.commit()
    resultado_rc = importar_registro_compras(db, settings.excel_path)
    resultado_rv = importar_registro_ventas(db, settings.excel_path)
    db.commit()
    resultado_lm = importar_libro_mayor(db, settings.excel_path)
    db.commit()
    resultado_cb = importar_conciliacion_bancaria(db, settings.excel_path)
    db.commit()

    return {
        "plan_de_cuentas": {
            "creadas": resultado_pcge.cuentas_creadas,
            "analiticas": resultado_pcge.analiticas,
        },
        "registro_compras": {"creados": resultado_rc.creados, "no_cuadran": len(resultado_rc.no_cuadran)},
        "registro_ventas": {"creados": resultado_rv.creados, "no_cuadran": len(resultado_rv.no_cuadran)},
        "libro_mayor": {
            "creados": resultado_lm.creados,
            "analiticas_no_encontradas": len(resultado_lm.analiticas_no_encontradas),
        },
        "conciliacion_bancaria": {
            "creadas": resultado_cb.creadas,
            "no_cuadran": len(resultado_cb.no_cuadran),
        },
    }
