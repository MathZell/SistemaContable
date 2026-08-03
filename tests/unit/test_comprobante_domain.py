from decimal import Decimal

from sistema_contable.domain.comprobante import cuadra_totales
from sistema_contable.domain.importes import a_decimal


def test_cuadra_totales_dentro_de_tolerancia() -> None:
    componentes = [Decimal("100.00"), Decimal("18.00")]
    assert cuadra_totales(componentes, Decimal("118.00")) is True
    assert cuadra_totales(componentes, Decimal("118.01")) is True  # dentro de la tolerancia 0.02
    assert cuadra_totales(componentes, Decimal("120.00")) is False


def test_a_decimal_redondea_a_dos_decimales() -> None:
    assert a_decimal(1080) == Decimal("1080.00")
    assert a_decimal(10.005) == Decimal("10.01")
    assert a_decimal(None) == Decimal("0.00")
