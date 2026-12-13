from sqlalchemy import func, select
from sqlalchemy.orm import Session

from modelos.soporte_mensaje import SoporteMensaje


class RepositorioSoporteSQLAlchemy:
    """Persistencia de las consultas enviadas al centro de soporte."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def registrar(self, mensaje: SoporteMensaje) -> None:
        self.db.add(mensaje)
        self.db.flush()

    def listar(
        self, estado: str | None, pagina: int, limite: int
    ) -> tuple[list[SoporteMensaje], int]:
        stmt = select(SoporteMensaje)
        if estado:
            stmt = stmt.where(SoporteMensaje.estado == estado)
        total = int(
            self.db.scalar(select(func.count()).select_from(stmt.subquery()))
            or 0
        )
        items = list(
            self.db.scalars(
                stmt.order_by(
                    SoporteMensaje.creado_en.desc(),
                    SoporteMensaje.mensaje_id.desc(),
                )
                .offset((pagina - 1) * limite)
                .limit(limite)
            )
        )
        return items, total

    def resumen_estados(self) -> dict[str, int]:
        return dict(
            self.db.execute(
                select(SoporteMensaje.estado, func.count()).group_by(
                    SoporteMensaje.estado
                )
            ).all()
        )

    def por_id(self, mensaje_id: int) -> SoporteMensaje | None:
        return self.db.get(SoporteMensaje, mensaje_id)

    def actualizar(self, mensaje: SoporteMensaje, campos: dict) -> None:
        for clave, valor in campos.items():
            setattr(mensaje, clave, valor)
        self.db.flush()
