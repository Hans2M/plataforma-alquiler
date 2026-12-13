from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Identity,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from configuracion.base_datos import Base


class SoporteFaq(Base):
    """Pregunta frecuente configurable del asistente de soporte."""

    __tablename__ = "soporte_faqs"
    __table_args__ = {"schema": "alquiler"}

    faq_id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    clave: Mapped[str] = mapped_column(
        String(80), unique=True, nullable=False
    )
    pregunta: Mapped[str] = mapped_column(String(200), nullable=False)
    respuesta: Mapped[str] = mapped_column(Text, nullable=False)
    categoria: Mapped[str] = mapped_column(
        String(40), nullable=False, server_default="General"
    )
    palabras_clave: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=""
    )
    orden: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="10"
    )
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true"
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
