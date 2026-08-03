"""Caso de uso: reproducir y validar los cruces Mayor vs BC vs Conciliación Bancaria."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session

from sistema_contable.application.generar_balance_comprobacion import generar_balance_comprobacion
from sistema_contable.application.mayorizar import calcular_saldos_por_cuenta
from sistema_contable.config import TOLERANCIA_CUADRE
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.db.models import ConciliacionBancaria, Cuenta
from sistema_contable.infrastructure.excel.cruces_reader import leer_cruce_efectivo, leer_marcadores_bc

TOLERANCIA = Decimal(TOLERANCIA_CUADRE)


@dataclass
class ResultadoValidacionCruces:
    cuentas_efectivo_comparadas: int = 0
    diferencias_efectivo: list[str] = field(default_factory=list)
    marcadores_bc_comparados: int = 0
    diferencias_marcadores_bc: list[str] = field(default_factory=list)


def _neto_saldo(saldo_deudor: Decimal, saldo_acreedor: Decimal) -> Decimal:
    """Convención "Mayor"/"BC" del Excel: positivo si deudor, negativo si acreedor."""
    return saldo_deudor - saldo_acreedor


def validar_cruce_efectivo(db: Session, ruta_excel: Path) -> ResultadoValidacionCruces:
    """Cruza, para las cuentas de la hoja `10` (Efectivo), el Mayor/BC/Conc.Bancaria del
    sistema contra los mismos tres valores de la hoja real."""
    resultado = ResultadoValidacionCruces()

    saldos_mayor = {
        s.codigo: _neto_saldo(s.saldo_deudor, s.saldo_acreedor) for s in calcular_saldos_por_cuenta(db)
    }
    saldos_bc = {
        f.codigo: _neto_saldo(f.saldo_deudor, f.saldo_acreedor) for f in generar_balance_comprobacion(db)
    }
    conciliaciones = {
        c.codigo: c.saldo_segun_libros
        for c in db.query(Cuenta.codigo, ConciliacionBancaria.saldo_segun_libros)
        .join(ConciliacionBancaria, ConciliacionBancaria.cuenta_id == Cuenta.id)
        .all()
    }

    for fila in leer_cruce_efectivo(ruta_excel):
        resultado.cuentas_efectivo_comparadas += 1
        comparaciones = {
            "mayor": (saldos_mayor.get(fila.codigo), a_decimal(fila.mayor)),
            "bc": (saldos_bc.get(fila.codigo), a_decimal(fila.bc)),
            "conc_bancaria": (conciliaciones.get(fila.codigo), a_decimal(fila.conc_bancaria)),
        }
        for etiqueta, (calculado, esperado) in comparaciones.items():
            if calculado is None or abs(calculado - esperado) > TOLERANCIA:
                resultado.diferencias_efectivo.append(
                    f"{fila.codigo} {etiqueta}: sistema={calculado} excel={esperado}"
                )

    return resultado


def validar_marcadores_bc(db: Session, ruta_excel: Path) -> ResultadoValidacionCruces:
    """Cruza los valores 'BC' incrustados en las hojas numeradas (clases 12..59) contra
    el Balance de Comprobación generado por el sistema."""
    resultado = ResultadoValidacionCruces()

    saldos_bc = {
        f.codigo: _neto_saldo(f.saldo_deudor, f.saldo_acreedor) for f in generar_balance_comprobacion(db)
    }

    for hoja, codigo, valor in leer_marcadores_bc(ruta_excel):
        resultado.marcadores_bc_comparados += 1
        calculado = saldos_bc.get(codigo)
        esperado = a_decimal(valor)
        if calculado is None or abs(calculado - esperado) > TOLERANCIA:
            resultado.diferencias_marcadores_bc.append(
                f"hoja {hoja} {codigo}: sistema={calculado} excel={esperado}"
            )

    return resultado
