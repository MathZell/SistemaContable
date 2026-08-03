"""Reglas de negocio para las líneas de Estados Financieros (ERI/ESF).

Cada línea de reporte se identifica sumando débito/crédito de las analíticas que
cumplen un filtro de clasificación (`categoria_ef`/`seccion_ef`/`partida_ef`/`rubro_ef`,
ver `config/estados_financieros.yaml`) y neteando según su naturaleza contable.
"""

from __future__ import annotations

from decimal import Decimal

SIGNO_ACREEDOR = "acreedor"
SIGNO_DEUDOR = "deudor"


def netear(debito: Decimal, credito: Decimal, signo: str) -> Decimal:
    """Neto de una línea: `acreedor` = crédito - débito (Ingresos/Pasivo/Patrimonio),
    `deudor` = débito - crédito (Activo/Costos/Gastos)."""
    if signo == SIGNO_ACREEDOR:
        return credito - debito
    if signo == SIGNO_DEUDOR:
        return debito - credito
    raise ValueError(f"signo inválido: {signo!r} (debe ser {SIGNO_ACREEDOR!r} o {SIGNO_DEUDOR!r})")
