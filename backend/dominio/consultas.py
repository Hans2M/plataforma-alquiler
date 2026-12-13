"""Objetos de lectura que cruzan la frontera entre repositorios y servicios.

No son entidades persistidas: representan consultas de solo lectura con los
datos justos para la interfaz (por ejemplo, una coincidencia con el perfil
público y el teléfono de la otra persona).
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modelos.alojamiento import Alojamiento
    from modelos.usuario import Usuario


@dataclass(frozen=True)
class CoincidenciaCompanero:
    """Perfil de convivencia de otra persona con la que hay compatibilidad.

    ``foto_perfil`` solo indica si existe una imagen; la ruta interna nunca
    se publica. La interfaz arma la URL pública a partir de ``buscador_id``.
    """

    perfil_id: int
    buscador_id: int
    nombre_completo: str
    telefono: str | None
    presupuesto_min: Decimal
    presupuesto_max: Decimal
    # Texto heredado; se mantiene para clientes anteriores.
    habitos: str | None
    preferencias: str | None
    descripcion: str | None
    estado: str
    foto_perfil: bool = False
    # Datos estructurados y compatibilidad calculada.
    habito_ids: tuple[int, ...] = ()
    habito_nombres: tuple[str, ...] = ()
    preferencia_ids: tuple[int, ...] = ()
    preferencia_nombres: tuple[str, ...] = ()
    fuma: bool | None = None
    tiene_mascotas: bool | None = None
    horario: str | None = None
    nivel_orden: int | None = None
    ocupacion: str | None = None
    genero: str | None = None
    genero_preferido: str | None = None
    edad: int | None = None
    distrito_id: int | None = None
    distrito_completo: str | None = None
    compatibilidad: int = 0


@dataclass(frozen=True)
class PaginaCatalogo:
    """Bloque de catálogo con el total de coincidencias y si hay más."""

    items: list["Alojamiento"]
    total: int
    pagina: int
    limite: int
    hay_mas: bool


@dataclass(frozen=True)
class ContactoArrendador:
    arrendador_id: int
    nombre_completo: str
    telefono: str | None
    correo: str


@dataclass(frozen=True)
class RecomendacionAlojamiento:
    """Publicación ordenada para un buscador, con su puntaje y motivos."""

    alojamiento: "Alojamiento"
    puntaje: int = 0
    motivos: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RecomendacionesBuscador:
    """Resultado de la sección personalizada "Para ti".

    ``personalizado`` distingue el ranking real de la simple lista de
    publicaciones recientes que se devuelve cuando no hay perfil activo.
    El catálogo completo nunca se oculta: esto es solo una selección.
    """

    personalizado: bool
    perfil_activo: bool
    total_catalogo: int
    recomendaciones: tuple[RecomendacionAlojamiento, ...] = field(
        default_factory=tuple
    )


@dataclass(frozen=True)
class ConteoEventos:
    """Actividad agregada de una publicación, sin datos personales."""

    vistas: int = 0
    contactos: int = 0
    vistas_recientes: int = 0
    contactos_recientes: int = 0
    ultima_actividad: datetime | None = None


@dataclass(frozen=True)
class DemandaPublicacion:
    """Demanda real y potencial de una publicación del arrendador."""

    alojamiento_id: int
    titulo: str
    estado: str
    precio: Decimal
    vistas: int = 0
    contactos: int = 0
    vistas_recientes: int = 0
    contactos_recientes: int = 0
    buscadores_compatibles: int = 0
    precio_promedio_zona: Decimal | None = None
    ultima_actividad: datetime | None = None


@dataclass(frozen=True)
class PanelDemanda:
    """Resumen de demanda para todas las publicaciones de un arrendador."""

    total_publicaciones: int
    publicaciones_activas: int
    total_vistas: int
    total_contactos: int
    total_vistas_recientes: int
    total_contactos_recientes: int
    total_buscadores_compatibles: int
    publicaciones: tuple[DemandaPublicacion, ...] = field(
        default_factory=tuple
    )


@dataclass(frozen=True)
class AlertaPublicacion:
    """Aviso de una publicación compatible para un buscador."""

    alerta_id: int
    alojamiento: "Alojamiento"
    puntaje: int
    motivos: tuple[str, ...]
    leida: bool
    creada_en: datetime


@dataclass(frozen=True)
class AlertasBuscador:
    """Listado de alertas del buscador, con su contador de no leídas."""

    total: int
    no_leidas: int
    items: tuple[AlertaPublicacion, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ResumenAdmin:
    """Indicadores agregados para el panel de administracion."""

    usuarios_total: int = 0
    buscadores: int = 0
    arrendadores: int = 0
    administradores: int = 0
    cuentas_pendientes: int = 0
    cuentas_suspendidas: int = 0
    usuarios_verificados: int = 0
    alojamientos_total: int = 0
    alojamientos_activos: int = 0
    alojamientos_inactivos: int = 0
    alojamientos_alquilados: int = 0
    alojamientos_destacados: int = 0
    vistas: int = 0
    contactos: int = 0
    favoritos: int = 0
    alertas: int = 0
    verificaciones_pendientes: int = 0
    accesos_24h: int = 0
    registros_30d: int = 0


@dataclass(frozen=True)
class PaginaAdmin:
    """Listado paginado del panel administrativo."""

    items: list[object]
    total: int
    pagina: int
    limite: int


@dataclass(frozen=True)
class DetalleUsuarioAdmin:
    """Cuenta con sus metricas de actividad para revision."""

    usuario: "Usuario"
    alojamientos: int = 0
    favoritos: int = 0
    alertas: int = 0
    accesos: int = 0
    ultimo_acceso: datetime | None = None
    verificaciones: int = 0


@dataclass(frozen=True)
class DetalleAlojamientoAdmin:
    """Publicacion con sus metricas de demanda para moderacion."""

    alojamiento: "Alojamiento"
    vistas: int = 0
    contactos: int = 0
    favoritos: int = 0
    imagenes: int = 0


@dataclass(frozen=True)
class ReporteAdmin:
    """Reporte tabular reutilizable para JSON, CSV y PDF."""

    tipo: str
    titulo: str
    periodo: str
    columnas: tuple[str, ...]
    filas: tuple[tuple[str | int | float, ...], ...] = ()
    resumen: tuple[tuple[str, str | int | float], ...] = ()
