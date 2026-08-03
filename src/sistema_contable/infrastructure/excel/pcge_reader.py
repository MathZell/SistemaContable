"""Lector de la hoja `Pcge` (Plan de Cuentas) del Excel de origen.

Solo lee y normaliza tipos; no toca la base de datos ni aplica reglas de negocio.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import openpyxl

NOMBRE_HOJA = "Pcge"
FILA_PRIMER_DATO = 2

# Índices de columna (0-based) según el encabezado real de la hoja `Pcge`.
COL_CTA, COL_NOMBRE_CTA = 0, 1
COL_SUB_CTA, COL_NOMBRE_SUB_CTA = 2, 3
COL_DIVIS, COL_NOMBRE_DIVIS = 4, 5
COL_SUB_DIVIS, COL_NOMBRE_SUB_DIVIS = 6, 7
COL_ANAL, COL_NOMBRE_ANAL = 8, 9
COL_ELEMENTO = 11

# Columnas de clasificación para estados financieros (Fase 5): no forman parte del árbol
# PCGE en sí, son la clasificación ERI/ESF que ya trae el Excel por analítica. Ej.: la
# cuenta 422111 "anticipos a proveedores" está codificada bajo la clase PCGE 42 (Cuentas
# por Pagar, normalmente Pasivo) pero aquí Categoría=Balance/Elemento=Activo la marca
# correctamente como Activo — por eso no se puede derivar la sección ESF solo del prefijo
# del código de cuenta, hay que usar esta clasificación explícita.
COL_CATEGORIA_EF = 12
COL_SECCION_EF = 13
COL_PARTIDA_EF = 14
COL_RUBRO_EF = 15


@dataclass(frozen=True)
class FilaPcge:
    cta: str
    nombre_cuenta: str
    sub_cta: str
    nombre_sub_cuenta: str
    divis: str
    nombre_divisionaria: str
    sub_divis: str
    nombre_sub_divisionaria: str
    anal: str
    nombre_analitica: str
    elemento: str | None
    categoria_ef: str | None
    seccion_ef: str | None
    partida_ef: str | None
    rubro_ef: str | None

    def codigos(self) -> list[str]:
        """Códigos de los 5 niveles, en el orden dado por la fila (mayor a menor)."""
        return [self.cta, self.sub_cta, self.divis, self.sub_divis, self.anal]

    def nombres(self) -> list[str]:
        """Nombres de los 5 niveles, en el mismo orden que `codigos()`."""
        return [
            self.nombre_cuenta,
            self.nombre_sub_cuenta,
            self.nombre_divisionaria,
            self.nombre_sub_divisionaria,
            self.nombre_analitica,
        ]


def _codigo(valor: object) -> str:
    if valor is None or str(valor).strip() == "":
        raise ValueError("código de cuenta vacío en la hoja Pcge")
    return str(valor).strip()


def _texto(valor: object) -> str:
    return str(valor).strip() if valor is not None else ""


def leer_pcge(ruta_excel: Path) -> Iterator[FilaPcge]:
    wb = openpyxl.load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        ws = wb[NOMBRE_HOJA]
        for fila in ws.iter_rows(min_row=FILA_PRIMER_DATO, values_only=True):
            if fila[COL_CTA] is None:
                continue
            elemento = fila[COL_ELEMENTO]
            yield FilaPcge(
                cta=_codigo(fila[COL_CTA]),
                nombre_cuenta=_texto(fila[COL_NOMBRE_CTA]),
                sub_cta=_codigo(fila[COL_SUB_CTA]),
                nombre_sub_cuenta=_texto(fila[COL_NOMBRE_SUB_CTA]),
                divis=_codigo(fila[COL_DIVIS]),
                nombre_divisionaria=_texto(fila[COL_NOMBRE_DIVIS]),
                sub_divis=_codigo(fila[COL_SUB_DIVIS]),
                nombre_sub_divisionaria=_texto(fila[COL_NOMBRE_SUB_DIVIS]),
                anal=_codigo(fila[COL_ANAL]),
                nombre_analitica=_texto(fila[COL_NOMBRE_ANAL]),
                elemento=str(elemento).strip() if elemento is not None else None,
                categoria_ef=_texto(fila[COL_CATEGORIA_EF]) or None,
                seccion_ef=_texto(fila[COL_SECCION_EF]) or None,
                partida_ef=_texto(fila[COL_PARTIDA_EF]) or None,
                rubro_ef=_texto(fila[COL_RUBRO_EF]) or None,
            )
    finally:
        wb.close()
