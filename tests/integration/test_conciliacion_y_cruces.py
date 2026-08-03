"""Prueba de integración: conciliación bancaria y cruces Mayor vs BC vs Conc. Bancaria."""

from sqlalchemy.orm import Session

from sistema_contable.application.validar_cruces import validar_cruce_efectivo, validar_marcadores_bc
from sistema_contable.config import settings
from sistema_contable.infrastructure.db.models import ConciliacionBancaria

# La cuenta 104124 (BCP USD) aparece en dólares nativos en `Conc. Bco.` (fuente de
# ConciliacionBancaria.saldo_segun_libros) pero convertida a soles en la columna "Conc.
# Banc." de la hoja `10` — inconsistencia de unidades entre dos hojas del propio Excel,
# no un error del sistema. Ver README, hallazgos de la Fase 6.
DIFERENCIA_ESPERADA_EFECTIVO = "104124 conc_bancaria"


def test_conciliacion_bancaria_cuadra_para_las_8_cuentas(db_importada_completa: Session) -> None:
    conciliaciones = db_importada_completa.query(ConciliacionBancaria).all()
    assert len(conciliaciones) == 8
    assert all(c.cuadra for c in conciliaciones)


def test_cruce_efectivo_coincide_salvo_la_cuenta_usd(db_importada_completa: Session) -> None:
    resultado = validar_cruce_efectivo(db_importada_completa, settings.excel_path)

    assert resultado.cuentas_efectivo_comparadas == 8
    otras_diferencias = [d for d in resultado.diferencias_efectivo if DIFERENCIA_ESPERADA_EFECTIVO not in d]
    assert otras_diferencias == []
    assert len(resultado.diferencias_efectivo) == 1


def test_marcadores_bc_de_las_hojas_numeradas_coinciden(db_importada_completa: Session) -> None:
    resultado = validar_marcadores_bc(db_importada_completa, settings.excel_path)

    assert resultado.marcadores_bc_comparados > 0
    assert resultado.diferencias_marcadores_bc == []
