from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class SoporteMensaje(Base):
    """Consulta enviada desde el centro de soporte."""

    __tablename__ = "soporte_mensajes"
    __table_args__ = {"schema": "alquiler"}

    mensaje_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    usuario_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.usuarios.usuario_id", ondelete="SET NULL"),
    )
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    correo: Mapped[str] = mapped_column(String(180), nullable=False)
    categoria: Mapped[str] = mapped_column(String(40), nullable=False)
    asunto: Mapped[str] = mapped_column(String(150), nullable=False)
    mensaje: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="nuevo"
    )
    respuesta: Mapped[str | None] = mapped_column(Text)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
