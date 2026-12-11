from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from dominio.consultas import ConteoEventos
from modelos.evento_alojamiento import EventoAlojamiento


class RepositorioDemandaSQLAlchemy:
    """Implementación del puerto RepositorioDemanda."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def registrar(
        self,
        alojamiento_id: int,
        tipo: str,
        usuario_id: int | None = None,
    ) -> None:
        self.db.add(
            EventoAlojamiento(
                alojamiento_id=alojamiento_id,
                usuario_id=usuario_id,
                tipo=tipo,
            )
        )
        self.db.flush()

    def conteos(
        self,
        alojamiento_ids: list[int],
        desde: datetime,
    ) -> dict[int, ConteoEventos]:
        if not alojamiento_ids:
            return {}

        totales = self.db.execute(
            select(
                EventoAlojamiento.alojamiento_id,
                EventoAlojamiento.tipo,
                func.count().label("cantidad"),
                func.max(EventoAlojamiento.fecha_hora).label("ultima"),
            )
            .where(EventoAlojamiento.alojamiento_id.in_(alojamiento_ids))
            .group_by(
                EventoAlojamiento.alojamiento_id,
                EventoAlojamiento.tipo,
            )
        ).all()

        recientes = {
            (fila.alojamiento_id, fila.tipo): fila.cantidad
            for fila in self.db.execute(
                select(
                    EventoAlojamiento.alojamiento_id,
                    EventoAlojamiento.tipo,
                    func.count().label("cantidad"),
                )
                .where(
                    EventoAlojamiento.alojamiento_id.in_(alojamiento_ids),
                    EventoAlojamiento.fecha_hora >= desde,
                )
                .group_by(
                    EventoAlojamiento.alojamiento_id,
                    EventoAlojamiento.tipo,
                )
            )
        }

        acumulado = {
            alojamiento_id: {
                "vistas": 0,
                "contactos": 0,
                "vistas_recientes": 0,
                "contactos_recientes": 0,
                "ultima_actividad": None,
            }
            for alojamiento_id in alojamiento_ids
        }

        for fila in totales:
            datos = acumulado[fila.alojamiento_id]
            if fila.tipo == "vista":
                datos["vistas"] = fila.cantidad
            elif fila.tipo == "contacto":
                datos["contactos"] = fila.cantidad
            ultima = datos["ultima_actividad"]
            if ultima is None or fila.ultima > ultima:
                datos["ultima_actividad"] = fila.ultima

        for (alojamiento_id, tipo), cantidad in recientes.items():
            datos = acumulado[alojamiento_id]
            if tipo == "vista":
                datos["vistas_recientes"] = cantidad
            elif tipo == "contacto":
                datos["contactos_recientes"] = cantidad

        return {
            alojamiento_id: ConteoEventos(**datos)
            for alojamiento_id, datos in acumulado.items()
        }
