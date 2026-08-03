"""Prueba de humo: el Excel origen existe y tiene las 41 hojas esperadas."""

import openpyxl

from sistema_contable.config import settings

HOJAS_ESPERADAS = {
    "ERI General", "ERI Mensual", "ERI PCL 1", "ERI PCL 5", "ERI Bagua", "ERI YURI",
    "ERI La Merced", "ERI Pangoa", "ERI Almacen", "ESF",
    "10", "12", "13", "14", "16", "17", "18", "20", "28", "29",
    "33", "37", "40", "41", "42", "43", "46", "47", "50", "59",
    "RC", "RV", "Inv.", "LM May-26", "LM vs BC", "BC (Bal)", "BC",
    "Conc. Bco.", "Pcge", "Tienda", "Prov. Clientes",
}


def test_excel_origen_existe_y_tiene_las_hojas_esperadas() -> None:
    assert settings.excel_path.exists(), f"No se encontró el Excel en {settings.excel_path}"

    wb = openpyxl.load_workbook(settings.excel_path, read_only=True)
    try:
        assert len(wb.sheetnames) == 41
        assert set(wb.sheetnames) == HOJAS_ESPERADAS
    finally:
        wb.close()
