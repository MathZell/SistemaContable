"""Caso de uso: importar el Plan de Cuentas PCGE desde la hoja `Pcge` del Excel."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.orm import Session

from sistema_contable.domain.cuenta import NIVEL_ANALITICA, es_prefijo_valido
from sistema_contable.infrastructure.db.models import Cuenta
from sistema_contable.infrastructure.excel.pcge_reader import leer_pcge


@dataclass
class ResultadoImportacionPcge:
    filas_leidas: int = 0
    cuentas_creadas: int = 0
    cuentas_actualizadas: int = 0
    analiticas: int = 0
    advertencias_prefijo: list[str] = field(default_factory=list)


ClaveCuenta = tuple[int, str, str | None]


def _clave(nivel: int, codigo: str, padre: Cuenta | None) -> ClaveCuenta:
    return (nivel, codigo, padre.codigo if padre is not None else None)


def importar_plan_cuentas(db: Session, ruta_excel: Path) -> ResultadoImportacionPcge:
    """Importa la hoja `Pcge`, creando o actualizando el árbol de cuentas. Idempotente."""
    resultado = ResultadoImportacionPcge()

    existentes: dict[ClaveCuenta, Cuenta] = {
        _clave(c.nivel, c.codigo, c.parent): c for c in db.query(Cuenta).all()
    }

    for fila in leer_pcge(ruta_excel):
        resultado.filas_leidas += 1
        padre: Cuenta | None = None
        for nivel, (codigo, nombre) in enumerate(zip(fila.codigos(), fila.nombres(), strict=True), start=1):
            clave = _clave(nivel, codigo, padre)
            nodo = existentes.get(clave)
            es_analitica = nivel == NIVEL_ANALITICA
            if nodo is None:
                nodo = Cuenta(
                    codigo=codigo,
                    nombre=nombre,
                    nivel=nivel,
                    elemento=fila.elemento if nivel == 1 else None,
                    imputable=es_analitica,
                    parent=padre,
                    categoria_ef=fila.categoria_ef if es_analitica else None,
                    seccion_ef=fila.seccion_ef if es_analitica else None,
                    partida_ef=fila.partida_ef if es_analitica else None,
                    rubro_ef=fila.rubro_ef if es_analitica else None,
                )
                db.add(nodo)
                existentes[clave] = nodo
                resultado.cuentas_creadas += 1
            else:
                if nodo.nombre != nombre:
                    nodo.nombre = nombre
                    resultado.cuentas_actualizadas += 1
                if es_analitica:
                    nodo.categoria_ef = fila.categoria_ef
                    nodo.seccion_ef = fila.seccion_ef
                    nodo.partida_ef = fila.partida_ef
                    nodo.rubro_ef = fila.rubro_ef

            if padre is not None and not es_prefijo_valido(padre.codigo, codigo):
                resultado.advertencias_prefijo.append(
                    f"analítica {fila.anal}: {codigo!r} (nivel {nivel}) no es prefijo-consistente "
                    f"con su padre {padre.codigo!r}"
                )
            padre = nodo

    db.flush()
    resultado.analiticas = sum(1 for c in existentes.values() if c.imputable)
    return resultado
