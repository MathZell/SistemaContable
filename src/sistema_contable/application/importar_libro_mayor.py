"""Caso de uso: importar el Libro Mayor (hoja `LM May-26`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from sistema_contable.domain.importes import a_decimal
from sistema_contable.domain.movimiento import es_partida_valida
from sistema_contable.infrastructure.db.models import Cuenta, Movimiento
from sistema_contable.infrastructure.excel.lm_reader import leer_lm


@dataclass
class ResultadoImportacionLM:
    filas_leidas: int = 0
    creados: int = 0
    ya_existentes: int = 0
    analiticas_no_encontradas: list[str] = field(default_factory=list)
    partidas_invalidas: list[str] = field(default_factory=list)


def importar_libro_mayor(db: Session, ruta_excel: Path) -> ResultadoImportacionLM:
    """Importa los movimientos del Libro Mayor. Idempotente por `item` (correlativo de fila)."""
    resultado = ResultadoImportacionLM()

    cuentas_por_codigo: dict[str, int] = {
        codigo: id_ for codigo, id_ in db.query(Cuenta.codigo, Cuenta.id).filter_by(imputable=True).all()
    }
    items_existentes: set[int] = {item for (item,) in db.query(Movimiento.item).all()}

    for fila in leer_lm(ruta_excel):
        resultado.filas_leidas += 1

        cuenta_id = cuentas_por_codigo.get(fila.analitica)
        if cuenta_id is None:
            resultado.analiticas_no_encontradas.append(
                f"item {fila.item}: analítica {fila.analitica} no existe en el Plan de Cuentas"
            )
            continue

        debito = a_decimal(fila.debito)
        credito = a_decimal(fila.credito)
        if not es_partida_valida(debito, credito):
            resultado.partidas_invalidas.append(f"item {fila.item}: débito={debito} crédito={credito}")

        if fila.item in items_existentes:
            resultado.ya_existentes += 1
            continue

        db.add(
            Movimiento(
                item=fila.item,
                cuenta_id=cuenta_id,
                fecha=fila.fecha,
                numero=fila.numero,
                tipo=fila.tipo,
                descripcion=fila.descripcion,
                debito=debito,
                credito=credito,
                ficha=fila.ficha,
                documento=fila.documento,
                mes=fila.mes,
            )
        )
        items_existentes.add(fila.item)
        resultado.creados += 1

    db.flush()
    return resultado
