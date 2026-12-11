import json

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from modelos.alerta_alojamiento import AlertaAlojamiento


class RepositorioAlertasSQLAlchemy:
    """Implementación del puerto RepositorioAlertas."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def crear(
        self,
        buscador_id: int,
        alojamiento_id: int,
        puntaje: int,
        motivos: tuple[str, ...],
    ) -> bool:
        existente = self.db.scalar(
            select(AlertaAlojamiento.alerta_id)
            .where(
                AlertaAlojamiento.buscador_id == buscador_id,
                AlertaAlojamiento.alojamiento_id == alojamiento_id,
            )
            .limit(1)
        )
        if existente is not None:
            return False
        self.db.add(
            AlertaAlojamiento(
                buscador_id=buscador_id,
                alojamiento_id=alojamiento_id,
                puntaje=puntaje,
                motivos=json.dumps(list(motivos), ensure_ascii=False),
            )
        )
        self.db.flush()
        return True

    def listar(
        self, buscador_id: int, limite: int = 20
    ) -> list[AlertaAlojamiento]:
        return list(
            self.db.scalars(
                select(AlertaAlojamiento)
                .where(AlertaAlojamiento.buscador_id == buscador_id)
                .order_by(
                    AlertaAlojamiento.creada_en.desc(),
                    AlertaAlojamiento.alerta_id.desc(),
                )
                .limit(limite)
            )
        )

    def contar(self, buscador_id: int) -> int:
        return int(
            self.db.scalar(
                select(func.count())
                .select_from(AlertaAlojamiento)
                .where(AlertaAlojamiento.buscador_id == buscador_id)
            )
            or 0
        )

    def contar_no_leidas(self, buscador_id: int) -> int:
        return int(
            self.db.scalar(
                select(func.count())
                .select_from(AlertaAlojamiento)
                .where(
                    AlertaAlojamiento.buscador_id == buscador_id,
                    AlertaAlojamiento.leida.is_(False),
                )
            )
            or 0
        )

    def marcar_leida(self, buscador_id: int, alerta_id: int) -> bool:
        resultado = self.db.execute(
            update(AlertaAlojamiento)
            .where(
                AlertaAlojamiento.alerta_id == alerta_id,
                AlertaAlojamiento.buscador_id == buscador_id,
            )
            .values(leida=True)
        )
        return bool(resultado.rowcount)

    def marcar_todas(self, buscador_id: int) -> int:
        resultado = self.db.execute(
            update(AlertaAlojamiento)
            .where(
                AlertaAlojamiento.buscador_id == buscador_id,
                AlertaAlojamiento.leida.is_(False),
            )
            .values(leida=True)
        )
        return int(resultado.rowcount or 0)
