"""Prueba de integración: importar RC/RV reales a una BD SQLite temporal."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from sistema_contable.application.importar_comprobantes import (
    importar_registro_compras,
    importar_registro_ventas,
)
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.base import Base
from sistema_contable.infrastructure.db.models import ComprobanteCompra, ComprobanteVenta


def _sesion_en_memoria() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(bind=engine)


def test_importar_rc_cuadra_totales_y_es_idempotente() -> None:
    with _sesion_en_memoria() as db:
        resultado = importar_registro_compras(db, settings.excel_path)
        db.commit()

        assert resultado.filas_leidas > 0
        assert resultado.no_cuadran == []
        assert db.query(ComprobanteCompra).count() == resultado.creados
        assert all(c.cuadra for c in db.query(ComprobanteCompra).all())

        resultado_2 = importar_registro_compras(db, settings.excel_path)
        db.commit()
        assert resultado_2.creados == 0
        assert db.query(ComprobanteCompra).count() == resultado.creados


def test_importar_rv_cuadra_totales_y_es_idempotente() -> None:
    with _sesion_en_memoria() as db:
        resultado = importar_registro_ventas(db, settings.excel_path)
        db.commit()

        assert resultado.filas_leidas > 0
        assert resultado.no_cuadran == []
        assert db.query(ComprobanteVenta).count() == resultado.creados
        assert all(c.cuadra for c in db.query(ComprobanteVenta).all())

        resultado_2 = importar_registro_ventas(db, settings.excel_path)
        db.commit()
        assert resultado_2.creados == 0
        assert db.query(ComprobanteVenta).count() == resultado.creados
