"""Helpers de normalización compartidos por los lectores de hojas del Excel de origen."""

from __future__ import annotations

from datetime import date, datetime


def texto(valor: object) -> str:
    return str(valor).strip() if valor is not None else ""


def fecha(valor: object) -> date | None:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    raise ValueError(f"valor de fecha inesperado: {valor!r}")
