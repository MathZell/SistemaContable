from decimal import Decimal

import pytest

from sistema_contable.domain.estados_financieros import netear


def test_netear_acreedor_es_credito_menos_debito() -> None:
    assert netear(Decimal("10"), Decimal("30"), "acreedor") == Decimal("20")


def test_netear_deudor_es_debito_menos_credito() -> None:
    assert netear(Decimal("30"), Decimal("10"), "deudor") == Decimal("20")


def test_netear_rechaza_signo_invalido() -> None:
    with pytest.raises(ValueError):
        netear(Decimal("1"), Decimal("1"), "otro")
