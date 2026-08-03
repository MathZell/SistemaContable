"""Reglas de negocio del Plan de Cuentas PCGE (árbol de 5 niveles)."""

from __future__ import annotations

NIVEL_CUENTA = 1
NIVEL_SUB_CUENTA = 2
NIVEL_DIVISIONARIA = 3
NIVEL_SUB_DIVISIONARIA = 4
NIVEL_ANALITICA = 5

# Longitud (nº de dígitos) del código de cuenta esperada en cada nivel del PCGE.
LONGITUD_CODIGO_POR_NIVEL = {
    NIVEL_CUENTA: 2,
    NIVEL_SUB_CUENTA: 3,
    NIVEL_DIVISIONARIA: 4,
    NIVEL_SUB_DIVISIONARIA: 5,
    NIVEL_ANALITICA: 6,
}


def nivel_por_longitud(codigo: str) -> int:
    """Nivel del árbol PCGE que corresponde a un código, según su nº de dígitos."""
    for nivel, longitud in LONGITUD_CODIGO_POR_NIVEL.items():
        if longitud == len(codigo):
            return nivel
    raise ValueError(f"Código de cuenta con longitud inválida: {codigo!r}")


def es_prefijo_valido(codigo_padre: str, codigo_hijo: str) -> bool:
    """True si `codigo_hijo` extiende a `codigo_padre` (nesting estándar del PCGE).

    En el Excel real, la columna "Sub Divis." (nivel 4) no siempre es prefijo de
    la propia Analítica de su fila (~23% de las filas, sobre todo en cuentas de
    gasto por centro de costo). Esta función solo evalúa la condición; no se usa
    para rechazar filas al importar, sino para reportarlo como diagnóstico.
    """
    return codigo_hijo.startswith(codigo_padre)
