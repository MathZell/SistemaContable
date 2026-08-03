"""Reglas de negocio de los movimientos del Libro Mayor."""

from __future__ import annotations

from decimal import Decimal


def es_partida_valida(debito: Decimal, credito: Decimal) -> bool:
    """Un movimiento del Libro Mayor es o débito o crédito, nunca ambos ni ninguno."""
    return (debito > 0) != (credito > 0)
