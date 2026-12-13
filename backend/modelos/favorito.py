from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class Favorito(Base):
    """Publicacion guardada por un usuario."""

    __tablename__ = "favoritos"
    __table_args__ = {"schema": "alquiler"}

    usuario_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.usuarios.usuario_id", ondelete="CASCADE"),
        primary_key=True,
    )
    alojamiento_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.alojamientos.alojamiento_id", ondelete="CASCADE"),
        primary_key=True,
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
