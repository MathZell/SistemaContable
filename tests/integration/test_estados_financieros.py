"""Prueba de integración: ERI General y ESF generados coinciden con el Excel real."""

from decimal import Decimal

from sqlalchemy.orm import Session

from sistema_contable.application.generar_estados_financieros import generar_eri_general, generar_esf
from sistema_contable.config import TOLERANCIA_CUADRE, settings
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.excel.estados_financieros_reader import buscar_valor_por_etiqueta

TOLERANCIA = Decimal(TOLERANCIA_CUADRE)


def test_eri_general_coincide_con_el_excel(db_importada_completa: Session) -> None:
    eri = generar_eri_general(db_importada_completa)

    ingresos_excel = a_decimal(
        buscar_valor_por_etiqueta(
            settings.excel_path, "ERI General", "Ingresos de Actividades Ordinarias", fila_inicio=7
        )
    )
    utilidad_bruta_excel = a_decimal(
        buscar_valor_por_etiqueta(settings.excel_path, "ERI General", "Utilidad bruta", fila_inicio=7)
    )

    assert abs(eri["ingresos_actividades_ordinarias"] - ingresos_excel) <= TOLERANCIA
    assert abs(eri["utilidad_bruta"] - utilidad_bruta_excel) <= TOLERANCIA


def test_esf_coincide_con_el_excel_y_cuadra(db_importada_completa: Session) -> None:
    esf = generar_esf(db_importada_completa)

    total_activo_excel = a_decimal(
        buscar_valor_por_etiqueta(settings.excel_path, "ESF", "Total Activo", fila_inicio=9)
    )
    total_pasivo_patrimonio_excel = a_decimal(
        buscar_valor_por_etiqueta(settings.excel_path, "ESF", "Total Pasivo y Patrimonio", fila_inicio=9)
    )

    assert abs(esf["total_activo"] - total_activo_excel) <= TOLERANCIA
    assert abs(esf["total_pasivo_y_patrimonio"] - total_pasivo_patrimonio_excel) <= TOLERANCIA

    # Identidad contable: Total Activo = Total Pasivo + Patrimonio.
    assert esf["total_activo"] == esf["total_pasivo_y_patrimonio"]
    assert esf["total_pasivo_y_patrimonio"] == esf["total_pasivo"] + esf["total_patrimonio"]
