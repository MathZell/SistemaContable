from decimal import Decimal

from sistema_contable.domain.conciliacion_bancaria import cuadra_conciliacion


def test_cuadra_conciliacion_con_partidas_en_cero() -> None:
    assert cuadra_conciliacion(Decimal("2189.58"), [Decimal("0")] * 6, Decimal("2189.58")) is True


def test_cuadra_conciliacion_suma_directa_de_partidas() -> None:
    partidas = [Decimal("0"), Decimal("0"), Decimal("-1.55"), Decimal("0"), Decimal("0"), Decimal("1750")]
    assert cuadra_conciliacion(Decimal("12471.51"), partidas, Decimal("14219.96")) is True


def test_cuadra_conciliacion_detecta_descuadre() -> None:
    assert cuadra_conciliacion(Decimal("100.00"), [Decimal("0")] * 6, Decimal("105.00")) is False
