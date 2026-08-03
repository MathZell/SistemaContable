"""Registro central de modelos ORM (SQLAlchemy). Se completa fase a fase.

Alembic importa este módulo para que `Base.metadata` conozca todas las
tablas al generar migraciones con autogenerate.
"""

from __future__ import annotations

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sistema_contable.infrastructure.db.base import Base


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

    parent: Mapped[Cuenta | None] = relationship(remote_side=[id], back_populates="hijos")
    hijos: Mapped[list[Cuenta]] = relationship(back_populates="parent")

    def __repr__(self) -> str:
        return f"Cuenta(codigo={self.codigo!r}, nivel={self.nivel}, nombre={self.nombre!r})"
