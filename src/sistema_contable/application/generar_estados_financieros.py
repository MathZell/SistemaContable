"""Caso de uso: generar líneas de ERI/ESF a partir del mapa `config/estados_financieros.yaml`."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import yaml
from sqlalchemy import func
from sqlalchemy.orm import Session

from sistema_contable.config import BASE_DIR
from sistema_contable.domain.estados_financieros import netear
from sistema_contable.domain.importes import a_decimal
from sistema_contable.infrastructure.db.models import Cuenta, Movimiento

RUTA_MAPA_POR_DEFECTO = BASE_DIR / "config" / "estados_financieros.yaml"

CAMPOS_FILTRO = ("categoria_ef", "seccion_ef", "partida_ef", "rubro_ef")


def cargar_mapa(ruta_mapa: Path = RUTA_MAPA_POR_DEFECTO) -> dict:
    with ruta_mapa.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def _calcular_linea(db: Session, filtro: dict) -> Decimal:
    query = db.query(func.sum(Movimiento.debito), func.sum(Movimiento.credito)).join(
        Cuenta, Movimiento.cuenta_id == Cuenta.id
    )
    for campo in CAMPOS_FILTRO:
        valor = filtro.get(campo)
        if valor is not None:
            query = query.filter(getattr(Cuenta, campo) == valor)

    debito_total, credito_total = query.one()
    return netear(a_decimal(debito_total), a_decimal(credito_total), filtro["signo"])


def generar_lineas(db: Session, seccion: str, ruta_mapa: Path = RUTA_MAPA_POR_DEFECTO) -> dict[str, Decimal]:
    """`seccion` es la clave de primer nivel del YAML ('eri' o 'esf')."""
    mapa = cargar_mapa(ruta_mapa)
    return {clave: _calcular_linea(db, filtro) for clave, filtro in mapa[seccion].items()}


def generar_eri_general(db: Session, ruta_mapa: Path = RUTA_MAPA_POR_DEFECTO) -> dict[str, Decimal]:
    lineas = generar_lineas(db, "eri", ruta_mapa)
    lineas["utilidad_bruta"] = lineas["ingresos_actividades_ordinarias"] + lineas["costo_de_ventas"]
    return lineas


def generar_esf(db: Session, ruta_mapa: Path = RUTA_MAPA_POR_DEFECTO) -> dict[str, Decimal]:
    lineas = generar_lineas(db, "esf", ruta_mapa)
    lineas["total_pasivo"] = lineas["total_pasivo_y_patrimonio"] - lineas["total_patrimonio"]
    return lineas
