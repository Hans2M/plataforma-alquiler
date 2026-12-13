"""Puertos (interfaces) que los servicios usan para acceder a persistencia.

Los servicios dependen de estos Protocol, no de las clases concretas de
repositorios, de modo que puedan probarse con dobles en memoria.

Nota de alcance: las entidades siguen siendo los modelos SQLAlchemy. Separar
entidades de dominio puras es un siguiente paso; aquí ya se invierte la
dependencia respecto a los repositorios concretos.
"""

from datetime import datetime
from decimal import Decimal
from typing import Protocol

from dominio.consultas import (
    CoincidenciaCompanero,
    ConteoEventos,
    DetalleAlojamientoAdmin,
    DetalleUsuarioAdmin,
    ReporteAdmin,
    ResumenAdmin,
)
from modelos.alerta_alojamiento import AlertaAlojamiento
from modelos.alojamiento import Alojamiento, Comodidad, ImagenAlojamiento
from modelos.catalogos import CatalogoEstado, TipoAlojamiento
from modelos.perfil_companero import (
    CatalogoHabito,
    CatalogoPreferencia,
    PerfilCompanero,
)
from modelos.registro_acceso import RegistroAcceso
from modelos.soporte_faq import SoporteFaq
from modelos.soporte_mensaje import SoporteMensaje
from modelos.ubigeo import Departamento, Distrito
from modelos.usuario import Usuario
from modelos.verificacion_identidad import VerificacionIdentidad


class RepositorioUsuarios(Protocol):
    def por_correo(self, correo: str) -> Usuario | None: ...

    def por_documento(self, documento: str) -> Usuario | None: ...

    def por_id(self, uid: int) -> Usuario | None: ...

    def agregar(self, usuario: Usuario) -> None: ...

    def agregar_buscador(self, uid: int) -> None: ...

    def agregar_arrendador(self, uid: int, ruc: str | None) -> None: ...

    def listar(self, limite: int = 100) -> list[Usuario]: ...


class RepositorioAccesos(Protocol):
    def registrar(
        self,
        usuario_id: int,
        accion: str,
        ip: str | None = None,
        dispositivo: str | None = None,
    ) -> None: ...

    def de_usuario(self, uid: int) -> list[RegistroAcceso]: ...


class RepositorioAlojamientos(Protocol):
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
    ) -> list[Alojamiento]: ...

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
    ) -> int: ...

    def de_arrendador(self, uid: int) -> list[Alojamiento]: ...

    def favoritos(self, uid: int) -> list[Alojamiento]: ...

    def favoritos_ids(self, uid: int) -> list[int]: ...

    def agregar_favorito(self, uid: int, alojamiento_id: int) -> None: ...

    def quitar_favorito(self, uid: int, alojamiento_id: int) -> None: ...

    def activos(self, limite: int = 100) -> list[Alojamiento]: ...

    def promedio_precio_zona(
        self,
        distrito_id: int | None,
        distrito: str,
        tipo: str,
        excluir_id: int,
    ) -> Decimal | None: ...

    def por_id(self, alojamiento_id: int) -> Alojamiento | None: ...

    def agregar(self, alojamiento: Alojamiento) -> None: ...

    def comodidades(self) -> list[Comodidad]: ...

    def comodidades_validas(self, ids: list[int]) -> bool: ...

    def asignar_comodidades(self, alojamiento_id: int, ids: list[int]) -> None: ...

    def imagenes_de(self, alojamiento_id: int) -> list[ImagenAlojamiento]: ...

    def imagen_por_id(self, imagen_id: int) -> ImagenAlojamiento | None: ...

    def agregar_imagen(self, imagen: ImagenAlojamiento) -> None: ...

    def propietario_de(self, alojamiento_id: int) -> Usuario | None: ...

    def distrito(self, distrito_id: int) -> Distrito | None: ...

    def tipo(self, tipo_id: int) -> TipoAlojamiento | None: ...


class RepositorioCompaneros(Protocol):
    def por_buscador(self, uid: int) -> PerfilCompanero | None: ...

    def perfiles_activos(self) -> list[PerfilCompanero]: ...

    def coincidencias(
        self,
        uid: int,
        perfil: PerfilCompanero,
        filtros: dict | None = None,
    ) -> list[CoincidenciaCompanero]: ...

    def agregar(self, perfil: PerfilCompanero) -> None: ...

    def catalogos(self) -> tuple[list, list]: ...

    def habitos_validos(self, ids: list[int]) -> bool: ...

    def preferencias_validas(self, ids: list[int]) -> bool: ...

    def asignar_habitos(self, perfil: PerfilCompanero, ids: list[int]) -> None: ...

    def asignar_preferencias(
        self, perfil: PerfilCompanero, ids: list[int]
    ) -> None: ...

    def distrito(self, distrito_id: int) -> Distrito | None: ...


class RepositorioCatalogos(Protocol):
    def tipos(self, incluir_inactivos: bool = False) -> list[TipoAlojamiento]: ...

    def tipo(self, tipo_id: int) -> TipoAlojamiento | None: ...

    def tipo_por_codigo(self, codigo: str) -> TipoAlojamiento | None: ...

    def tipo_por_nombre(self, nombre: str) -> TipoAlojamiento | None: ...

    def agregar_tipo(self, tipo: TipoAlojamiento) -> None: ...

    def estados(
        self, dominio: str | None = None, incluir_inactivos: bool = False
    ) -> list[CatalogoEstado]: ...

    def estado(self, dominio: str, codigo: str) -> CatalogoEstado | None: ...

    def habitos(self, incluir_inactivos: bool = False) -> list[CatalogoHabito]: ...

    def habito(self, habito_id: int) -> CatalogoHabito | None: ...

    def habito_por_nombre(self, nombre: str) -> CatalogoHabito | None: ...

    def agregar_habito(self, habito: CatalogoHabito) -> None: ...

    def preferencias(
        self, incluir_inactivos: bool = False
    ) -> list[CatalogoPreferencia]: ...

    def preferencia(self, preferencia_id: int) -> CatalogoPreferencia | None: ...

    def preferencia_por_nombre(self, nombre: str) -> CatalogoPreferencia | None: ...

    def agregar_preferencia(self, preferencia: CatalogoPreferencia) -> None: ...

    def comodidades(self) -> list[Comodidad]: ...

    def comodidad(self, comodidad_id: int) -> Comodidad | None: ...

    def comodidad_por_nombre(self, nombre: str) -> Comodidad | None: ...

    def agregar_comodidad(self, comodidad: Comodidad) -> None: ...

    def comodidad_en_uso(self, comodidad_id: int) -> bool: ...

    def eliminar_comodidad(self, comodidad: Comodidad) -> None: ...

    def departamentos(self) -> list[Departamento]: ...

    def distrito(self, distrito_id: int) -> Distrito | None: ...


class RepositorioDemanda(Protocol):
    def registrar(
        self,
        alojamiento_id: int,
        tipo: str,
        usuario_id: int | None = None,
    ) -> None: ...

    def conteos(
        self,
        alojamiento_ids: list[int],
        desde: datetime,
    ) -> dict[int, ConteoEventos]: ...


class RepositorioAlertas(Protocol):
    def crear(
        self,
        buscador_id: int,
        alojamiento_id: int,
        puntaje: int,
        motivos: tuple[str, ...],
    ) -> bool: ...

    def listar(
        self, buscador_id: int, limite: int = 20
    ) -> list[AlertaAlojamiento]: ...

    def contar(self, buscador_id: int) -> int: ...

    def contar_no_leidas(self, buscador_id: int) -> int: ...

    def marcar_leida(self, buscador_id: int, alerta_id: int) -> bool: ...

    def marcar_todas(self, buscador_id: int) -> int: ...


class RepositorioVerificaciones(Protocol):
    def ultima_por_usuario(self, uid: int) -> VerificacionIdentidad | None: ...

    def pendientes(self) -> list[VerificacionIdentidad]: ...

    def por_id(self, verificacion_id: int, bloquear: bool = False) -> VerificacionIdentidad | None: ...

    def agregar(self, verificacion: VerificacionIdentidad) -> None: ...


class RepositorioAdministracion(Protocol):
    """Consultas y mutaciones exclusivas del panel administrativo."""

    def resumen(self) -> ResumenAdmin: ...

    def usuarios(
        self,
        buscar: str | None,
        rol: str | None,
        estado: str | None,
        pagina: int,
        limite: int,
    ) -> tuple[list[Usuario], int]: ...

    def detalle_usuario(self, uid: int) -> DetalleUsuarioAdmin | None: ...

    def actualizar_usuario(self, usuario: Usuario, campos: dict) -> None: ...

    def alojamientos(
        self,
        buscar: str | None,
        estado: str | None,
        tipo: str | None,
        arrendador_id: int | None,
        pagina: int,
        limite: int,
    ) -> tuple[list[Alojamiento], int]: ...

    def detalle_alojamiento(
        self, alojamiento_id: int
    ) -> DetalleAlojamientoAdmin | None: ...

    def actualizar_alojamiento(
        self, alojamiento: Alojamiento, campos: dict
    ) -> None: ...

    def reporte(
        self, tipo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin: ...

    def auditoria(
        self,
        pagina: int,
        limite: int,
        entidad: str | None,
        admin_id: int | None,
    ) -> tuple[list[dict], int]: ...

    def registrar_auditoria(
        self,
        admin_id: int,
        accion: str,
        entidad: str,
        entidad_id: int | None = None,
        detalle: str | None = None,
        motivo: str | None = None,
        ip: str | None = None,
    ) -> None: ...


class RepositorioSoporte(Protocol):
    def registrar(self, mensaje: SoporteMensaje) -> None: ...

    def listar(
        self, estado: str | None, pagina: int, limite: int
    ) -> tuple[list[SoporteMensaje], int]: ...

    def resumen_estados(self) -> dict[str, int]: ...

    def por_id(self, mensaje_id: int) -> SoporteMensaje | None: ...

    def actualizar(self, mensaje: SoporteMensaje, campos: dict) -> None: ...

    def faqs(self, incluir_inactivas: bool = False) -> list[SoporteFaq]: ...

    def faq(self, faq_id: int) -> SoporteFaq | None: ...

    def faq_por_clave(self, clave: str) -> SoporteFaq | None: ...

    def agregar_faq(self, faq: SoporteFaq) -> None: ...

    def actualizar_faq(self, faq: SoporteFaq, campos: dict) -> None: ...

    def contar_faqs(self) -> int: ...
