from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from modelos.alojamiento import (
    Alojamiento,
    AlojamientoComodidad,
    Comodidad,
    ImagenAlojamiento,
)
from modelos.catalogos import TipoAlojamiento
from modelos.favorito import Favorito
from modelos.ubigeo import Departamento, Distrito, Provincia
from modelos.usuario import Usuario


class RepositorioAlojamientosSQLAlchemy:
    """Implementación del puerto RepositorioAlojamientos."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def _consulta(
        self,
        distrito: str | None,
        tipo: str | None,
        precio_max: float | None,
        texto: str | None,
        precio_min: float | None = None,
        dias: int | None = None,
        distrito_id: int | None = None,
        provincia_id: int | None = None,
        departamento_id: int | None = None,
        genero_aceptado: str | None = None,
        publico_objetivo: str | None = None,
        personas: int | None = None,
        acepta_mascotas: bool | None = None,
        comodidad_ids: list[int] | None = None,
    ):
        """Consulta base con los filtros compartidos por catálogo y conteo."""
        st = select(Alojamiento).where(Alojamiento.estado == "activo")
        if distrito:
            st = st.where(Alojamiento.distrito.ilike(f"%{distrito.strip()}%"))
        if tipo:
            st = st.where(Alojamiento.tipo.ilike(f"%{tipo.strip()}%"))
        if distrito_id is not None:
            st = st.where(Alojamiento.distrito_id == distrito_id)
        if provincia_id is not None or departamento_id is not None:
            st = st.join(
                Distrito, Distrito.distrito_id == Alojamiento.distrito_id
            )
            if provincia_id is not None:
                st = st.where(Distrito.provincia_id == provincia_id)
            if departamento_id is not None:
                st = st.join(
                    Provincia, Provincia.provincia_id == Distrito.provincia_id
                ).where(Provincia.departamento_id == departamento_id)
        if precio_min is not None:
            st = st.where(Alojamiento.precio >= precio_min)
        if precio_max is not None:
            st = st.where(Alojamiento.precio <= precio_max)
        if texto:
            st = st.where(Alojamiento.titulo.ilike(f"%{texto.strip()}%"))
        if dias is not None:
            desde = datetime.now(timezone.utc) - timedelta(days=dias)
            st = st.where(Alojamiento.fecha_publicacion >= desde)
        if genero_aceptado:
            # Un filtro por genero muestra las publicaciones que aceptan ese
            # genero y tambien las mixtas o sin restriccion.
            permitidos = {
                "femenino": ("femenino", "mixto", "indiferente"),
                "masculino": ("masculino", "mixto", "indiferente"),
                "mixto": ("mixto", "indiferente"),
                "indiferente": ("indiferente",),
            }.get(genero_aceptado, (genero_aceptado,))
            st = st.where(Alojamiento.genero_aceptado.in_(permitidos))
        if publico_objetivo:
            permitidos = {
                "estudiantes": ("estudiantes", "todos"),
                "trabajadores": ("trabajadores", "todos"),
                "familias": ("familias", "todos"),
                "todos": ("todos",),
            }.get(publico_objetivo, (publico_objetivo,))
            st = st.where(Alojamiento.publico_objetivo.in_(permitidos))
        if personas is not None:
            st = st.where(Alojamiento.capacidad_max >= personas)
        if acepta_mascotas:
            st = st.where(Alojamiento.acepta_mascotas.is_(True))
        for comodidad_id in dict.fromkeys(comodidad_ids or []):
            st = st.where(
                Alojamiento.comodidades.any(
                    Comodidad.comodidad_id == comodidad_id
                )
            )
        return st

    def buscar(
        self,
        distrito: str | None,
        tipo: str | None,
        precio_max: float | None,
        texto: str | None,
        pagina: int,
        limite: int,
        precio_min: float | None = None,
        dias: int | None = None,
        orden: str = "recientes",
        distrito_id: int | None = None,
        provincia_id: int | None = None,
        departamento_id: int | None = None,
        genero_aceptado: str | None = None,
        publico_objetivo: str | None = None,
        personas: int | None = None,
        acepta_mascotas: bool | None = None,
        comodidad_ids: list[int] | None = None,
    ) -> list[Alojamiento]:
        st = self._consulta(
            distrito,
            tipo,
            precio_max,
            texto,
            precio_min,
            dias,
            distrito_id,
            provincia_id,
            departamento_id,
            genero_aceptado,
            publico_objetivo,
            personas,
            acepta_mascotas,
            comodidad_ids,
        )
        criterios = {
            "precio_asc": (
                Alojamiento.precio.asc(),
                Alojamiento.fecha_publicacion.desc(),
            ),
            "precio_desc": (
                Alojamiento.precio.desc(),
                Alojamiento.fecha_publicacion.desc(),
            ),
        }.get(
            orden,
            # Por defecto: destacados y luego los más recientes.
            (Alojamiento.destacado.desc(), Alojamiento.fecha_publicacion.desc()),
        )
        return list(
            self.db.scalars(
                st.order_by(*criterios)
                .offset((pagina - 1) * limite)
                .limit(limite)
            )
        )

    def contar(
        self,
        distrito: str | None,
        tipo: str | None,
        precio_max: float | None,
        texto: str | None,
        precio_min: float | None = None,
        dias: int | None = None,
        distrito_id: int | None = None,
        provincia_id: int | None = None,
        departamento_id: int | None = None,
        genero_aceptado: str | None = None,
        publico_objetivo: str | None = None,
        personas: int | None = None,
        acepta_mascotas: bool | None = None,
        comodidad_ids: list[int] | None = None,
    ) -> int:
        """Total de publicaciones que cumplen los filtros, sin paginar."""
        st = self._consulta(
            distrito,
            tipo,
            precio_max,
            texto,
            precio_min,
            dias,
            distrito_id,
            provincia_id,
            departamento_id,
            genero_aceptado,
            publico_objetivo,
            personas,
            acepta_mascotas,
            comodidad_ids,
        )
        total = self.db.scalar(select(func.count()).select_from(st.subquery()))
        return int(total or 0)

    def de_arrendador(self, uid: int) -> list[Alojamiento]:
        return list(
            self.db.scalars(
                select(Alojamiento)
                .where(Alojamiento.arrendador_id == uid)
                .order_by(Alojamiento.fecha_publicacion.desc())
            )
        )

    def activos(self, limite: int = 100) -> list[Alojamiento]:
        """Publicaciones activas más recientes, para el ranking "Para ti".

        El límite acota la carga de candidatas; el orden personalizado se
        calcula en el servicio con reglas de negocio puras.
        """
        return list(
            self.db.scalars(
                select(Alojamiento)
                .where(Alojamiento.estado == "activo")
                .order_by(
                    Alojamiento.destacado.desc(),
                    Alojamiento.fecha_publicacion.desc(),
                )
                .limit(limite)
            )
        )

    def promedio_precio_zona(
        self,
        distrito_id: int | None,
        distrito: str,
        tipo: str,
        excluir_id: int,
    ) -> Decimal | None:
        """Precio promedio de publicaciones comparables en la misma zona.

        Se excluye la publicación evaluada para que el arrendador compare
        su precio con el resto del catálogo, no consigo mismo.
        """
        consulta = select(func.avg(Alojamiento.precio)).where(
            Alojamiento.estado == "activo",
            Alojamiento.alojamiento_id != excluir_id,
            Alojamiento.tipo == tipo,
        )
        if distrito_id is not None:
            consulta = consulta.where(Alojamiento.distrito_id == distrito_id)
        else:
            consulta = consulta.where(Alojamiento.distrito == distrito)
        valor = self.db.scalar(consulta)
        if valor is None:
            return None
        return Decimal(str(valor)).quantize(Decimal("0.01"))

    def por_id(self, alojamiento_id: int) -> Alojamiento | None:
        return self.db.get(Alojamiento, alojamiento_id)

    def favoritos(self, uid: int) -> list[Alojamiento]:
        """Publicaciones activas guardadas por el usuario, las últimas primero."""
        return list(
            self.db.scalars(
                select(Alojamiento)
                .join(
                    Favorito,
                    Favorito.alojamiento_id == Alojamiento.alojamiento_id,
                )
                .where(
                    Favorito.usuario_id == uid,
                    Alojamiento.estado == "activo",
                )
                .order_by(Favorito.creado_en.desc())
            )
        )

    def favoritos_ids(self, uid: int) -> list[int]:
        return list(
            self.db.scalars(
                select(Favorito.alojamiento_id).where(
                    Favorito.usuario_id == uid
                )
            )
        )

    def agregar_favorito(self, uid: int, alojamiento_id: int) -> None:
        if self.db.get(Favorito, (uid, alojamiento_id)) is None:
            self.db.add(
                Favorito(usuario_id=uid, alojamiento_id=alojamiento_id)
            )
            self.db.flush()

    def quitar_favorito(self, uid: int, alojamiento_id: int) -> None:
        favorito = self.db.get(Favorito, (uid, alojamiento_id))
        if favorito is not None:
            self.db.delete(favorito)
            self.db.flush()

    def agregar(self, alojamiento: Alojamiento) -> None:
        self.db.add(alojamiento)
        self.db.flush()

    def comodidades(self) -> list[Comodidad]:
        return list(self.db.scalars(select(Comodidad).order_by(Comodidad.nombre)))

    def comodidades_validas(self, ids: list[int]) -> bool:
        if not ids:
            return True
        encontrados = set(
            self.db.scalars(
                select(Comodidad.comodidad_id).where(Comodidad.comodidad_id.in_(set(ids)))
            )
        )
        return encontrados == set(ids)

    def asignar_comodidades(self, alojamiento_id: int, ids: list[int]) -> None:
        for item in list(
            self.db.scalars(
                select(AlojamientoComodidad).where(
                    AlojamientoComodidad.alojamiento_id == alojamiento_id
                )
            )
        ):
            self.db.delete(item)
        self.db.flush()
        for comodidad_id in set(ids):
            self.db.add(
                AlojamientoComodidad(
                    alojamiento_id=alojamiento_id,
                    comodidad_id=comodidad_id,
                )
            )
        # autoflush está desactivado; el flush asegura que la relación
        # comodidades refleje los cambios al serializar la respuesta.
        self.db.flush()
        alojamiento = self.db.get(Alojamiento, alojamiento_id)
        if alojamiento is not None:
            # La colección pudo haberse cargado antes de reasignar.
            self.db.expire(alojamiento, ["comodidades"])

    def imagenes_de(self, alojamiento_id: int) -> list[ImagenAlojamiento]:
        return list(
            self.db.scalars(
                select(ImagenAlojamiento)
                .where(ImagenAlojamiento.alojamiento_id == alojamiento_id)
                .order_by(ImagenAlojamiento.orden)
            )
        )

    def imagen_por_id(self, imagen_id: int) -> ImagenAlojamiento | None:
        return self.db.get(ImagenAlojamiento, imagen_id)

    def agregar_imagen(self, imagen: ImagenAlojamiento) -> None:
        self.db.add(imagen)
        self.db.flush()

    def propietario_de(self, alojamiento_id: int) -> Usuario | None:
        alojamiento = self.db.get(Alojamiento, alojamiento_id)
        if alojamiento is None:
            return None
        return self.db.get(Usuario, alojamiento.arrendador_id)

    def distrito(self, distrito_id: int) -> Distrito | None:
        return self.db.get(Distrito, distrito_id)

    def tipo(self, tipo_id: int) -> TipoAlojamiento | None:
        return self.db.get(TipoAlojamiento, tipo_id)
