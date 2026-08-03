"""Caso de uso: importar la conciliación bancaria (hoja `Conc. Bco.`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from sistema_contable.domain.conciliacion_bancaria import cuadra_conciliacion
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.db.models import ConciliacionBancaria, Cuenta
from sistema_contable.infrastructure.excel.conc_bco_reader import leer_conc_bco


@dataclass
class ResultadoImportacionConcBco:
    filas_leidas: int = 0
    creadas: int = 0
    actualizadas: int = 0
    cuentas_no_encontradas: list[str] = field(default_factory=list)
    no_cuadran: list[str] = field(default_factory=list)


def importar_conciliacion_bancaria(db: Session, ruta_excel: Path) -> ResultadoImportacionConcBco:
    resultado = ResultadoImportacionConcBco()

    cuentas_por_codigo: dict[str, int] = {
        codigo: id_ for codigo, id_ in db.query(Cuenta.codigo, Cuenta.id).filter_by(imputable=True).all()
    }
    existentes: dict[int, ConciliacionBancaria] = {
        c.cuenta_id: c for c in db.query(ConciliacionBancaria).all()
    }

    for fila in leer_conc_bco(ruta_excel):
        resultado.filas_leidas += 1

        cuenta_id = cuentas_por_codigo.get(fila.codigo_cuenta)
        if cuenta_id is None:
            resultado.cuentas_no_encontradas.append(fila.codigo_cuenta)
            continue

        saldo_estado = a_decimal(fila.saldo_segun_estado)
        partidas = [
            a_decimal(fila.remesas_transito),
            a_decimal(fila.cargos_banco_no_registrados),
            a_decimal(fila.cargos_libros_no_registrados),
            a_decimal(fila.cheques_girados_no_cobrados),
            a_decimal(fila.abonos_banco_no_cargados),
            a_decimal(fila.abonos_libros_no_cargados),
        ]
        saldo_libros = a_decimal(fila.saldo_segun_libros)
        cuadra = cuadra_conciliacion(saldo_estado, partidas, saldo_libros)
        if not cuadra:
            resultado.no_cuadran.append(f"{fila.codigo_cuenta}: estado + partidas != libros")

        conciliacion = existentes.get(cuenta_id)
        if conciliacion is None:
            conciliacion = ConciliacionBancaria(
                cuenta_id=cuenta_id,
                nombre_banco=fila.nombre_banco,
                saldo_segun_estado=saldo_estado,
                remesas_transito=partidas[0],
                cargos_banco_no_registrados=partidas[1],
                cargos_libros_no_registrados=partidas[2],
                cheques_girados_no_cobrados=partidas[3],
                abonos_banco_no_cargados=partidas[4],
                abonos_libros_no_cargados=partidas[5],
                saldo_segun_libros=saldo_libros,
                cuadra=cuadra,
            )
            db.add(conciliacion)
            existentes[cuenta_id] = conciliacion
            resultado.creadas += 1
        else:
            conciliacion.nombre_banco = fila.nombre_banco
            conciliacion.saldo_segun_estado = saldo_estado
            conciliacion.remesas_transito = partidas[0]
            conciliacion.cargos_banco_no_registrados = partidas[1]
            conciliacion.cargos_libros_no_registrados = partidas[2]
            conciliacion.cheques_girados_no_cobrados = partidas[3]
            conciliacion.abonos_banco_no_cargados = partidas[4]
            conciliacion.abonos_libros_no_cargados = partidas[5]
            conciliacion.saldo_segun_libros = saldo_libros
            conciliacion.cuadra = cuadra
            resultado.actualizadas += 1

    db.flush()
    return resultado
