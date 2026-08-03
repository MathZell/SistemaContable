"""Prueba de integración: el BC generado cuadra y coincide con la hoja BC real."""

from decimal import Decimal

from sqlalchemy.orm import Session

from sistema_contable.application.generar_balance_comprobacion import generar_balance_comprobacion
from sistema_contable.application.validar_balance_comprobacion import validar_balance_comprobacion
from sistema_contable.config import settings

# Cuentas de cierre/resultado (utilidad del ejercicio, impuesto a la renta) que el Excel
# origen no incluye en la hoja `BC` porque son posteriores al balance de comprobación
# operativo. Ver README, hallazgos de la Fase 4.
ANALITICAS_DE_CIERRE_FUERA_DEL_BC = {"401711", "591112", "881111", "891111"}


def test_balance_comprobacion_cuadra_y_coincide_con_el_excel(db_importada_completa: Session) -> None:
    bc = generar_balance_comprobacion(db_importada_completa)

    assert len(bc) > 0
    suma_deudor = sum((f.saldo_deudor for f in bc), Decimal("0.00"))
    suma_acreedor = sum((f.saldo_acreedor for f in bc), Decimal("0.00"))
    assert suma_deudor == suma_acreedor
    assert suma_deudor > 0

    resultado = validar_balance_comprobacion(bc, settings.excel_path)

    assert resultado.diferencias == []
    assert resultado.filas_comparadas > 0
    assert resultado.solo_en_excel == []
    assert set(resultado.solo_en_sistema) == ANALITICAS_DE_CIERRE_FUERA_DEL_BC
