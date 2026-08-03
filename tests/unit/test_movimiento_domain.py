from decimal import Decimal

from sistema_contable.domain.mayorizacion import SaldoCuenta
from sistema_contable.domain.movimiento import es_partida_valida


def test_es_partida_valida_exige_debito_xor_credito() -> None:
    assert es_partida_valida(Decimal("100.00"), Decimal("0.00")) is True
    assert es_partida_valida(Decimal("0.00"), Decimal("100.00")) is True
    assert es_partida_valida(Decimal("0.00"), Decimal("0.00")) is False
    assert es_partida_valida(Decimal("50.00"), Decimal("50.00")) is False


def test_saldo_cuenta_deudor_y_acreedor() -> None:
    deudor = SaldoCuenta(codigo="101111", suma_debito=Decimal("300.00"), suma_credito=Decimal("100.00"))
    assert deudor.saldo_deudor == Decimal("200.00")
    assert deudor.saldo_acreedor == Decimal("0.00")

    acreedor = SaldoCuenta(codigo="421111", suma_debito=Decimal("50.00"), suma_credito=Decimal("80.00"))
    assert acreedor.saldo_deudor == Decimal("0.00")
    assert acreedor.saldo_acreedor == Decimal("30.00")
