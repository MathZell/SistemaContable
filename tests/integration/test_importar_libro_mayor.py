"""Prueba de integración: importar el Libro Mayor real y mayorizar."""

from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from sistema_contable.application.importar_libro_mayor import importar_libro_mayor
from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.application.mayorizar import calcular_saldos_por_cuenta
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.base import Base
from sistema_contable.infrastructure.db.models import Movimiento


def _sesion_con_plan_de_cuentas() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    db = Session(bind=engine)
    importar_plan_cuentas(db, settings.excel_path)
    db.commit()
    return db


def test_importar_libro_mayor_cuadra_global_y_es_idempotente() -> None:
    with _sesion_con_plan_de_cuentas() as db:
        resultado = importar_libro_mayor(db, settings.excel_path)
        db.commit()

        assert resultado.filas_leidas > 0
        assert resultado.analiticas_no_encontradas == []
        assert resultado.partidas_invalidas == []
        assert db.query(Movimiento).count() == resultado.creados

        saldos = calcular_saldos_por_cuenta(db)
        suma_debito = sum((s.suma_debito for s in saldos), Decimal("0.00"))
        suma_credito = sum((s.suma_credito for s in saldos), Decimal("0.00"))
        assert suma_debito == suma_credito
        assert suma_debito > 0

        resultado_2 = importar_libro_mayor(db, settings.excel_path)
        db.commit()
        assert resultado_2.creados == 0
        assert db.query(Movimiento).count() == resultado.creados
