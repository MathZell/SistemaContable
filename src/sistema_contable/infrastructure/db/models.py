"""Registro central de modelos ORM (SQLAlchemy). Se completa fase a fase.

Alembic importa este módulo para que `Base.metadata` conozca todas las
tablas al generar migraciones con autogenerate.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sistema_contable.infrastructure.db.base import Base

Importe = Annotated[Decimal, mapped_column(Numeric(14, 2))]


class Cuenta(Base):
    """Nodo del árbol PCGE (Cuenta, Sub Cuenta, Divisionaria, Sub Divisionaria o Analítica).

    El código no es único a nivel global: la Sub Divisionaria de la hoja `Pcge` real
    repite códigos de 5 dígitos bajo distintas Sub Cuentas padre (ver README, hallazgos
    de la Fase 0/1). Por eso la unicidad se define sobre (parent_id, codigo), no sobre
    codigo solo.
    """

    __tablename__ = "cuenta"
    __table_args__ = (UniqueConstraint("parent_id", "codigo", name="uq_cuenta_parent_codigo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(index=True)
    nombre: Mapped[str]
    nivel: Mapped[int]
    elemento: Mapped[str | None] = mapped_column(default=None)
    imputable: Mapped[bool] = mapped_column(default=False)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("cuenta.id"), default=None)

    # Clasificación para estados financieros (Fase 5), solo poblada en analíticas (nivel 5):
    # viene tal cual del Excel (columnas Categoría/Elemento/Partidas/Rubros de la hoja Pcge),
    # no se deriva del código de cuenta porque hay excepciones reales (ver docstring arriba
    # sobre 422111, codificada bajo Cta=42 pero clasificada como Activo, no Pasivo).
    categoria_ef: Mapped[str | None] = mapped_column(default=None)
    seccion_ef: Mapped[str | None] = mapped_column(default=None)
    partida_ef: Mapped[str | None] = mapped_column(default=None)
    rubro_ef: Mapped[str | None] = mapped_column(default=None)

    parent: Mapped[Cuenta | None] = relationship(remote_side=[id], back_populates="hijos")
    hijos: Mapped[list[Cuenta]] = relationship(back_populates="parent")

    def __repr__(self) -> str:
        return f"Cuenta(codigo={self.codigo!r}, nivel={self.nivel}, nombre={self.nombre!r})"


class ComprobanteCompra(Base):
    """Fila del Registro de Compras (`RC`, formato PLE-SUNAT).

    `cuo` no es único por sí solo en el Excel real (colisiona entre series distintas);
    la clave natural del comprobante es (tipo_comprobante, serie, numero,
    numero_doc_identidad), verificada única sobre las 760 filas reales.
    """

    __tablename__ = "comprobante_compra"
    __table_args__ = (
        UniqueConstraint(
            "tipo_comprobante", "serie", "numero", "numero_doc_identidad", name="uq_rc_comprobante"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cuo: Mapped[str] = mapped_column(index=True)
    fecha_emision: Mapped[date]
    fecha_vencimiento: Mapped[date | None] = mapped_column(default=None)
    tipo_comprobante: Mapped[str]
    serie: Mapped[str]
    dua_dsi: Mapped[str | None] = mapped_column(default=None)
    numero: Mapped[str]
    tipo_doc_identidad: Mapped[str]
    numero_doc_identidad: Mapped[str]
    razon_social: Mapped[str]
    base_op_gravada: Mapped[Importe]
    igv_op_gravada: Mapped[Importe]
    base_op_gravada_y_no_gravada: Mapped[Importe]
    igv_op_gravada_y_no_gravada: Mapped[Importe]
    base_op_no_gravada: Mapped[Importe]
    igv_op_no_gravada: Mapped[Importe]
    valor_no_gravadas: Mapped[Importe]
    isc: Mapped[Importe]
    otros_tributos: Mapped[Importe]
    importe_total: Mapped[Importe]
    tipo_cambio: Mapped[Decimal | None] = mapped_column(Numeric(10, 6), default=None)
    cuadra: Mapped[bool] = mapped_column(default=True)


class Movimiento(Base):
    """Fila del Libro Mayor (hoja `LM May-26`): un movimiento de débito o crédito.

    `item` es el correlativo de fila de la propia hoja (1..47106, verificado único y
    secuencial); se usa como clave de idempotencia de este importador.
    """

    __tablename__ = "movimiento"

    id: Mapped[int] = mapped_column(primary_key=True)
    item: Mapped[int] = mapped_column(unique=True, index=True)
    cuenta_id: Mapped[int] = mapped_column(ForeignKey("cuenta.id"), index=True)
    fecha: Mapped[date]
    numero: Mapped[str]
    tipo: Mapped[str]
    descripcion: Mapped[str]
    debito: Mapped[Importe]
    credito: Mapped[Importe]
    ficha: Mapped[str | None] = mapped_column(default=None)
    documento: Mapped[str | None] = mapped_column(default=None)
    mes: Mapped[str]

    cuenta: Mapped[Cuenta] = relationship()


class ComprobanteVenta(Base):
    """Fila del Registro de Ventas (`RV`, formato PLE-SUNAT).

    Misma observación que `ComprobanteCompra`: la clave natural es (tipo_comprobante,
    serie, numero, numero_doc_identidad), única sobre las 5136 filas reales.
    """

    __tablename__ = "comprobante_venta"
    __table_args__ = (
        UniqueConstraint(
            "tipo_comprobante", "serie", "numero", "numero_doc_identidad", name="uq_rv_comprobante"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cuo: Mapped[str] = mapped_column(index=True)
    fecha_emision: Mapped[date]
    fecha_vencimiento: Mapped[date | None] = mapped_column(default=None)
    tipo_comprobante: Mapped[str]
    serie: Mapped[str]
    numero: Mapped[str]
    tipo_doc_identidad: Mapped[str]
    numero_doc_identidad: Mapped[str]
    razon_social: Mapped[str]
    valor_facturado_exportacion: Mapped[Importe]
    base_imponible_gravada: Mapped[Importe]
    exonerada: Mapped[Importe]
    inafecta: Mapped[Importe]
    isc: Mapped[Importe]
    igv: Mapped[Importe]
    otros_tributos: Mapped[Importe]
    importe_total: Mapped[Importe]
    tipo_cambio: Mapped[Decimal | None] = mapped_column(Numeric(10, 6), default=None)
    cuadra: Mapped[bool] = mapped_column(default=True)


class ConciliacionBancaria(Base):
    """Conciliación bancaria de una cuenta (hoja `Conc. Bco.`): saldo según estado de
    cuenta bancario vs. saldo según libros, y las partidas que explican la diferencia.
    """

    __tablename__ = "conciliacion_bancaria"

    id: Mapped[int] = mapped_column(primary_key=True)
    cuenta_id: Mapped[int] = mapped_column(ForeignKey("cuenta.id"), unique=True, index=True)
    nombre_banco: Mapped[str]
    saldo_segun_estado: Mapped[Importe]
    remesas_transito: Mapped[Importe]
    cargos_banco_no_registrados: Mapped[Importe]
    cargos_libros_no_registrados: Mapped[Importe]
    cheques_girados_no_cobrados: Mapped[Importe]
    abonos_banco_no_cargados: Mapped[Importe]
    abonos_libros_no_cargados: Mapped[Importe]
    saldo_segun_libros: Mapped[Importe]
    cuadra: Mapped[bool] = mapped_column(default=True)

    cuenta: Mapped[Cuenta] = relationship()
