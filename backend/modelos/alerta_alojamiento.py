from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Identity,
    SmallInteger,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class AlertaAlojamiento(Base):
    """Aviso de una publicación compatible para un buscador concreto."""

    __tablename__ = "alertas_alojamiento"
    __table_args__ = {"schema": "alquiler"}

    alerta_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    buscador_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.buscadores.usuario_id", ondelete="CASCADE"),
        nullable=False,
    )
    alojamiento_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "alquiler.alojamientos.alojamiento_id", ondelete="CASCADE"
        ),
        nullable=False,
    )
    puntaje: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default="0"
    )
    motivos: Mapped[str | None] = mapped_column(Text)
    leida: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    creada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
