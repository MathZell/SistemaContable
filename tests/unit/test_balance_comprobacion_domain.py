from decimal import Decimal

from sistema_contable.domain.balance_comprobacion import FilaBalanceComprobacion, coincide


def test_fila_balance_comprobacion_calcula_sumas_y_saldo_deudor() -> None:
    fila = FilaBalanceComprobacion(
        codigo="101111",
        saldo_inicial_deudor=Decimal("90718.48"),
        saldo_inicial_acreedor=Decimal("0.00"),
        movimientos_debe=Decimal("0.00"),
        movimientos_haber=Decimal("88528.90"),
    )
    assert fila.sumas_deudor == Decimal("90718.48")
    assert fila.sumas_acreedor == Decimal("88528.90")
    assert fila.saldo_deudor == Decimal("2189.58")
    assert fila.saldo_acreedor == Decimal("0.00")


def test_fila_balance_comprobacion_calcula_saldo_acreedor() -> None:
    fila = FilaBalanceComprobacion(
        codigo="421111",
        saldo_inicial_deudor=Decimal("0.00"),
        saldo_inicial_acreedor=Decimal("500.00"),
        movimientos_debe=Decimal("100.00"),
        movimientos_haber=Decimal("300.00"),
    )
    assert fila.sumas_deudor == Decimal("100.00")
    assert fila.sumas_acreedor == Decimal("800.00")
    assert fila.saldo_deudor == Decimal("0.00")
    assert fila.saldo_acreedor == Decimal("700.00")


def test_coincide_respeta_tolerancia() -> None:
    tolerancia = Decimal("0.01")
    assert coincide(Decimal("100.00"), Decimal("100.01"), tolerancia) is True
    assert coincide(Decimal("100.00"), Decimal("100.02"), tolerancia) is False
