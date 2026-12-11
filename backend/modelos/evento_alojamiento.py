from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, func
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class EventoAlojamiento(Base):
    """Vista de detalle o intención de contacto sobre una publicación.

    Es actividad agregada para el panel del arrendador: nunca se expone
    qué usuario generó cada evento.
    """

    __tablename__ = "eventos_alojamiento"
    __table_args__ = {"schema": "alquiler"}

    evento_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    alojamiento_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "alquiler.alojamientos.alojamiento_id", ondelete="CASCADE"
        ),
        nullable=False,
    )
    usuario_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("alquiler.usuarios.usuario_id", ondelete="SET NULL"),
    )
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
