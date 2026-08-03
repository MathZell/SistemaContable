"""Caso de uso: comparar el Balance de Comprobación generado contra la hoja `BC` del Excel."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from sistema_contable.config import TOLERANCIA_CUADRE
from sistema_contable.domain.balance_comprobacion import FilaBalanceComprobacion, coincide
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.excel.bc_reader import leer_bc

# (atributo en FilaBalanceComprobacion, atributo en FilaBC)
CAMPOS_COMPARADOS = (
    ("saldo_inicial_deudor", "saldo_inicial_deudor"),
    ("saldo_inicial_acreedor", "saldo_inicial_acreedor"),
    ("movimientos_debe", "movimientos_debe"),
    ("movimientos_haber", "movimientos_haber"),
    ("sumas_deudor", "sumas_deudor"),
    ("sumas_acreedor", "sumas_acreedor"),
    ("saldo_deudor", "saldos_deudor"),
    ("saldo_acreedor", "saldos_acreedor"),
)


@dataclass
class ResultadoValidacionBC:
    filas_comparadas: int = 0
    diferencias: list[str] = field(default_factory=list)
    solo_en_sistema: list[str] = field(default_factory=list)
    solo_en_excel: list[str] = field(default_factory=list)


def validar_balance_comprobacion(
    generado: list[FilaBalanceComprobacion], ruta_excel: Path, tolerancia: Decimal | None = None
) -> ResultadoValidacionBC:
    """Compara celda a celda el BC generado contra la hoja `BC` real, dentro de tolerancia."""
    tolerancia = tolerancia if tolerancia is not None else Decimal(TOLERANCIA_CUADRE)
    resultado = ResultadoValidacionBC()

    generado_por_codigo = {fila.codigo: fila for fila in generado}
    codigos_excel: set[str] = set()

    for fila_excel in leer_bc(ruta_excel):
        codigos_excel.add(fila_excel.codigo)
        fila_generada = generado_por_codigo.get(fila_excel.codigo)
        if fila_generada is None:
            resultado.solo_en_excel.append(fila_excel.codigo)
            continue

        resultado.filas_comparadas += 1
        for atributo_generado, atributo_excel in CAMPOS_COMPARADOS:
            valor_generado = getattr(fila_generada, atributo_generado)
            valor_excel = a_decimal(getattr(fila_excel, atributo_excel))
            if not coincide(valor_generado, valor_excel, tolerancia):
                resultado.diferencias.append(
                    f"{fila_excel.codigo} {atributo_generado}: "
                    f"sistema={valor_generado} excel={valor_excel}"
                )

    resultado.solo_en_sistema = sorted(set(generado_por_codigo) - codigos_excel)
    return resultado
