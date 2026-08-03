import pytest

from sistema_contable.domain.cuenta import (
    NIVEL_ANALITICA,
    NIVEL_CUENTA,
    es_prefijo_valido,
    nivel_por_longitud,
)


@pytest.mark.parametrize(
    ("codigo", "nivel_esperado"),
    [("10", NIVEL_CUENTA), ("101", 2), ("1011", 3), ("10111", 4), ("101111", NIVEL_ANALITICA)],
)
def test_nivel_por_longitud(codigo: str, nivel_esperado: int) -> None:
    assert nivel_por_longitud(codigo) == nivel_esperado


def test_nivel_por_longitud_rechaza_longitud_invalida() -> None:
    with pytest.raises(ValueError):
        nivel_por_longitud("1")


def test_es_prefijo_valido() -> None:
    assert es_prefijo_valido("101", "1011") is True
    assert es_prefijo_valido("101", "2011") is False
