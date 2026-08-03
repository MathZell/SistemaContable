"""Pruebas de integración de la API (TestClient) contra los datos ya importados."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from sistema_contable.infrastructure.db.session import get_db
from sistema_contable.interfaces.api.main import app


@pytest.fixture
def cliente(db_importada_completa: Session) -> Generator[TestClient, None, None]:
    def _get_db_prueba() -> Generator[Session, None, None]:
        yield db_importada_completa

    app.dependency_overrides[get_db] = _get_db_prueba
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_salud(cliente: TestClient) -> None:
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"


def test_listar_cuentas_imputables(cliente: TestClient) -> None:
    respuesta = cliente.get("/cuentas", params={"solo_imputables": True})
    assert respuesta.status_code == 200
    cuentas = respuesta.json()
    assert len(cuentas) == 1894
    assert all(c["imputable"] for c in cuentas)


def test_obtener_cuenta_por_codigo(cliente: TestClient) -> None:
    respuesta = cliente.get("/cuentas/101111")
    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "caja soles"


def test_obtener_cuenta_inexistente_da_404(cliente: TestClient) -> None:
    respuesta = cliente.get("/cuentas/999999")
    assert respuesta.status_code == 404


def test_listar_comprobantes_compras_paginado(cliente: TestClient) -> None:
    respuesta = cliente.get("/comprobantes/compras", params={"limite": 5})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 760
    assert len(cuerpo["items"]) == 5


def test_mayor_por_cuenta(cliente: TestClient) -> None:
    respuesta = cliente.get("/mayor/101111", params={"limite": 3})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] > 0
    assert len(cuerpo["items"]) == 3


def test_mayor_por_cuenta_inexistente_da_404(cliente: TestClient) -> None:
    respuesta = cliente.get("/mayor/999999")
    assert respuesta.status_code == 404


def test_reporte_eri_general(cliente: TestClient) -> None:
    respuesta = cliente.get("/reportes/eri")
    assert respuesta.status_code == 200
    lineas = {linea["clave"]: linea["valor"] for linea in respuesta.json()}
    assert lineas["utilidad_bruta"] == "469574.19"


def test_reporte_esf(cliente: TestClient) -> None:
    respuesta = cliente.get("/reportes/esf")
    assert respuesta.status_code == 200
    lineas = {linea["clave"]: linea["valor"] for linea in respuesta.json()}
    assert lineas["total_activo"] == "5513709.84"


def test_reporte_balance_comprobacion_excel_descarga_xlsx(cliente: TestClient) -> None:
    respuesta = cliente.get("/reportes/balance-comprobacion/excel")
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"].startswith("application/vnd.openxmlformats")
    assert len(respuesta.content) > 0
