"""Fixtures compartidos para pruebas de integración contra el Excel real."""

from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from sistema_contable.application.importar_comprobantes import (
    importar_registro_compras,
    importar_registro_ventas,
)
from sistema_contable.application.importar_conciliacion_bancaria import importar_conciliacion_bancaria
from sistema_contable.application.importar_libro_mayor import importar_libro_mayor
from sistema_contable.application.importar_plan_cuentas import importar_plan_cuentas
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.base import Base


@pytest.fixture(scope="session")
def db_importada_completa() -> Iterator[Session]:
    """Sesión de solo lectura con Pcge + RC/RV + Libro Mayor ya importados una sola vez.

    Reimportar el Libro Mayor (~47 mil filas) por cada módulo de prueba es lento; los
    tests que solo necesitan datos ya cargados (no que prueban el propio importador)
    comparten esta sesión. Los tests de idempotencia de cada importador siguen usando
    su propia sesión vacía, porque necesitan controlar el estado desde cero.

    `StaticPool` + `check_same_thread=False`: los tests de la API usan `TestClient`, que
    ejecuta las peticiones en otro hilo. Sin esto, SQLite in-memory revienta con "SQLite
    objects created in a thread can only be used in that same thread" y corrompe la
    conexión para el resto de la sesión de pytest (no solo para el test de la API).
    """
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    db = Session(bind=engine)
    importar_plan_cuentas(db, settings.excel_path)
    db.commit()
    importar_registro_compras(db, settings.excel_path)
    importar_registro_ventas(db, settings.excel_path)
    db.commit()
    importar_libro_mayor(db, settings.excel_path)
    db.commit()
    importar_conciliacion_bancaria(db, settings.excel_path)
    db.commit()
    try:
        yield db
    finally:
        db.close()
