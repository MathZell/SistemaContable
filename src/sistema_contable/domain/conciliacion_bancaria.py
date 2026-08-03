"""Reglas de negocio de la conciliación bancaria.

`Saldo según Libros` = `Saldo según Estado` + suma de las seis partidas conciliatorias
(remesas en tránsito, cargos y abonos no registrados en cada lado). Verificado contra las
8 cuentas bancarias reales del Excel: la suma directa (sin invertir signos) cuadra exacto,
así que el signo correcto ya viene cargado en cada partida, no se infiere de la etiqueta
"(+)"/"(−)" de la hoja.
"""

from __future__ import annotations

from decimal import Decimal

TOLERANCIA_CUADRE = Decimal("0.02")


def cuadra_conciliacion(
    saldo_segun_estado: Decimal,
    partidas: list[Decimal],
    saldo_segun_libros: Decimal,
    tolerancia: Decimal = TOLERANCIA_CUADRE,
) -> bool:
    calculado = saldo_segun_estado + sum(partidas, Decimal("0.00"))
    return abs(calculado - saldo_segun_libros) <= tolerancia
