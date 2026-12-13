from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class AuditoriaAdmin(Base):
    """Accion administrativa registrada para trazabilidad."""

    __tablename__ = "auditoria_admin"
    __table_args__ = {"schema": "alquiler"}

    auditoria_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    admin_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.usuarios.usuario_id", ondelete="RESTRICT"),
        nullable=False,
    )
    accion: Mapped[str] = mapped_column(String(40), nullable=False)
    entidad: Mapped[str] = mapped_column(String(30), nullable=False)
    entidad_id: Mapped[int | None] = mapped_column(BigInteger)
    detalle: Mapped[str | None] = mapped_column(Text)
    motivo: Mapped[str | None] = mapped_column(Text)
    ip: Mapped[str | None] = mapped_column(String(64))
    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
