"""Prueba de integración: importar la hoja Pcge real a una BD SQLite temporal."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.base import Base
from sistema_contable.infrastructure.db.models import Cuenta


def _sesion_en_memoria() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(bind=engine)


def test_importar_plan_cuentas_carga_arbol_valido() -> None:
    with _sesion_en_memoria() as db:
        resultado = importar_plan_cuentas(db, settings.excel_path)
        db.commit()

        assert resultado.filas_leidas > 0
        assert resultado.analiticas > 0

        cuentas = db.query(Cuenta).all()
        assert len(cuentas) == resultado.cuentas_creadas

        analiticas = [c for c in cuentas if c.imputable]
        assert len(analiticas) == resultado.analiticas
        assert all(c.nivel == 5 for c in analiticas)

        # Cada analítica encadena, subiendo por parent, hasta una raíz (nivel 1) sin ciclos.
        for cuenta in analiticas:
            visitados = {cuenta.id}
            nodo = cuenta
            while nodo.parent is not None:
                nodo = nodo.parent
                assert nodo.id not in visitados, "ciclo detectado en el árbol de cuentas"
                visitados.add(nodo.id)
            assert nodo.nivel == 1

        # Todas las cuentas imputables (analíticas) tienen código de 6 dígitos.
        assert all(len(c.codigo) == 6 for c in analiticas)


def test_importar_plan_cuentas_es_idempotente() -> None:
    with _sesion_en_memoria() as db:
        importar_plan_cuentas(db, settings.excel_path)
        db.commit()
        total_primera_pasada = db.query(Cuenta).count()

        resultado_segunda_pasada = importar_plan_cuentas(db, settings.excel_path)
        db.commit()

        assert resultado_segunda_pasada.cuentas_creadas == 0
        assert db.query(Cuenta).count() == total_primera_pasada
