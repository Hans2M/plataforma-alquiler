import re
from decimal import Decimal
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator, model_validator

class LecturaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

TiposDocumento = Literal["DNI", "CE", "PASAPORTE"]

_PATRONES_DOCUMENTO = {
    "DNI": (r"\d{8}", "El DNI debe tener exactamente 8 dígitos"),
    "CE": (r"\d{9}", "El carné de extranjería debe tener exactamente 9 dígitos"),
    "PASAPORTE": (
        r"[A-Za-z0-9]{8,12}",
        "El pasaporte debe tener entre 8 y 12 letras o números",
    ),
}

class RegistroBuscador(BaseModel):
    nombre_completo: str = Field(min_length=2, max_length=150)
    correo: EmailStr
    contrasena: str = Field(min_length=10, max_length=128)
    telefono: str | None = None
    tipo_documento: TiposDocumento = "DNI"
    numero_documento: str
    # Comprobante firmado que emite /consulta-dni tras validar en RENIEC.
    comprobante_identidad: str | None = Field(default=None, max_length=2048)

    @field_validator("nombre_completo", mode="before")
    @classmethod
    def limpiar_nombre(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("telefono", "numero_documento", mode="before")
    @classmethod
    def limpiar_codigos(cls, valor):
        if isinstance(valor, str):
            return re.sub(r"[\s-]", "", valor)
        return valor

    @model_validator(mode="after")
    def validar_documento_y_telefono(self):
        patron, mensaje = _PATRONES_DOCUMENTO[self.tipo_documento]
        if not re.fullmatch(patron, self.numero_documento):
            raise ValueError(mensaje)
        if self.tipo_documento == "PASAPORTE":
            self.numero_documento = self.numero_documento.upper()
        if self.telefono and not re.fullmatch(r"\d{7,9}", self.telefono):
            raise ValueError("El teléfono debe tener entre 7 y 9 dígitos")
        return self

class RegistroArrendador(RegistroBuscador):
    # El teléfono es obligatorio: es el canal de contacto con el buscador.
    telefono: str
    ruc: str

    @field_validator("telefono")
    @classmethod
    def validar_telefono_arrendador(cls, valor: str) -> str:
        if not re.fullmatch(r"\d{9}", valor):
            raise ValueError(
                "El teléfono del arrendador debe tener 9 dígitos "
                "(celular para WhatsApp)"
            )
        return valor

    @field_validator("ruc", mode="before")
    @classmethod
    def limpiar_ruc(cls, valor):
        if isinstance(valor, str):
            return re.sub(r"[\s-]", "", valor)
        return valor

    @field_validator("ruc")
    @classmethod
    def validar_ruc(cls, valor: str) -> str:
        if not re.fullmatch(r"\d{11}", valor):
            raise ValueError("El RUC debe tener exactamente 11 dígitos")
        return valor

class ConsultaDniSalida(BaseModel):
    """Datos mínimos que el formulario de registro usa para autocompletar."""

    numero_documento: str
    nombres: str
    apellido_paterno: str
    apellido_materno: str = ""
    nombre_completo: str
    # Prueba firmada de la consulta; el registro la usa para verificar.
    comprobante_identidad: str | None = None

class Credenciales(BaseModel):
    correo: EmailStr
    contrasena: str


class CorreoDisponibleSalida(BaseModel):
    correo: EmailStr
    disponible: bool
    mensaje: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UsuarioSalida(LecturaBase):
    usuario_id: int
    nombre_completo: str
    correo: str
    rol: str
    estado_cuenta: str
    telefono: str | None
    # La ruta interna no se publica; la interfaz solo necesita la URL.
    foto_perfil: str | None = Field(default=None, exclude=True)
    fecha_registro: datetime

    @computed_field
    @property
    def foto_url(self) -> str | None:
        return (
            f'/api/usuarios/{self.usuario_id}/foto' if self.foto_perfil else None
        )

class UsuarioEdicion(BaseModel):
    nombre_completo: str | None = Field(default=None, min_length=2, max_length=150)
    telefono: str | None = Field(default=None, max_length=25)

class AlojamientoEntrada(BaseModel):
    titulo: str = Field(min_length=3, max_length=150)
    descripcion: str = Field(min_length=5)
    precio: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    direccion: str = Field(min_length=5, max_length=250)
    # Compatibilidad: clientes anteriores envían texto; los nuevos envían ids.
    distrito: str | None = Field(default=None, min_length=2, max_length=100)
    distrito_id: int | None = Field(default=None, gt=0)
    tipo: str | None = Field(default=None, min_length=2, max_length=40)
    tipo_id: int | None = Field(default=None, gt=0)
    estado: Literal['activo','inactivo','alquilado'] = 'activo'
    comodidad_ids: list[int] = Field(default_factory=list)

    # Politicas de admision: permisivas por defecto para no romper clientes.
    genero_aceptado: Literal['femenino','masculino','mixto','indiferente'] = 'indiferente'
    publico_objetivo: Literal['estudiantes','trabajadores','familias','todos'] = 'todos'
    edad_min: int | None = Field(default=None, ge=18, le=99)
    edad_max: int | None = Field(default=None, ge=18, le=99)
    capacidad_max: int | None = Field(default=None, ge=1, le=20)
    acepta_parejas: bool | None = None
    acepta_mascotas: bool | None = None
    normas: str | None = Field(default=None, max_length=500)

    @field_validator('normas', mode='before')
    @classmethod
    def limpiar_normas(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            return valor or None
        return valor

    @model_validator(mode='after')
    def ubicacion_o_texto(self):
        if self.distrito_id is None and not self.distrito:
            raise ValueError('Indica el distrito')
        if self.tipo_id is None and not self.tipo:
            raise ValueError('Indica el tipo de alojamiento')
        if (
            self.edad_min is not None
            and self.edad_max is not None
            and self.edad_min > self.edad_max
        ):
            raise ValueError('La edad mínima no puede superar a la edad máxima')
        return self

class AlojamientoEditar(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    descripcion: str | None = Field(default=None, min_length=5)
    precio: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    direccion: str | None = Field(default=None, min_length=5, max_length=250)
    distrito: str | None = Field(default=None, min_length=2, max_length=100)
    distrito_id: int | None = Field(default=None, gt=0)
    tipo: str | None = Field(default=None, min_length=2, max_length=40)
    tipo_id: int | None = Field(default=None, gt=0)
    estado: Literal['activo','inactivo','alquilado'] | None = None
    comodidad_ids: list[int] | None = None

    genero_aceptado: Literal['femenino','masculino','mixto','indiferente'] | None = None
    publico_objetivo: Literal['estudiantes','trabajadores','familias','todos'] | None = None
    edad_min: int | None = Field(default=None, ge=18, le=99)
    edad_max: int | None = Field(default=None, ge=18, le=99)
    capacidad_max: int | None = Field(default=None, ge=1, le=20)
    acepta_parejas: bool | None = None
    acepta_mascotas: bool | None = None
    normas: str | None = Field(default=None, max_length=500)

    @field_validator('normas', mode='before')
    @classmethod
    def limpiar_normas(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            return valor or None
        return valor

class ComodidadSalida(LecturaBase):
    comodidad_id: int
    nombre: str

class AlojamientoSalida(LecturaBase):
    alojamiento_id: int
    arrendador_id: int
    titulo: str
    descripcion: str
    precio: Decimal
    direccion: str
    distrito: str
    distrito_id: int | None = None
    distrito_completo: str | None = None
    provincia_nombre: str | None = None
    departamento_nombre: str | None = None
    tipo: str
    tipo_id: int | None = None
    tipo_nombre: str | None = None
    estado: str
    destacado: bool
    fecha_publicacion: datetime
    imagen_principal_id: int | None = None
    imagenes_ids: list[int] = Field(default_factory=list)
    # Condiciones declaradas por el arrendador.
    genero_aceptado: str | None = None
    publico_objetivo: str | None = None
    edad_min: int | None = None
    edad_max: int | None = None
    capacidad_max: int | None = None
    acepta_parejas: bool | None = None
    acepta_mascotas: bool | None = None
    normas: str | None = None
    comodidades: list[ComodidadSalida] = Field(default_factory=list)
    comodidad_ids: list[int] = Field(default_factory=list)

class CatalogoSalida(LecturaBase):
    total: int
    pagina: int
    limite: int
    hay_mas: bool
    items: list[AlojamientoSalida] = Field(default_factory=list)

class RecomendacionSalida(LecturaBase):
    alojamiento: AlojamientoSalida
    puntaje: int = 0
    motivos: list[str] = Field(default_factory=list)

class RecomendacionesSalida(LecturaBase):
    personalizado: bool
    perfil_activo: bool
    total_catalogo: int
    recomendaciones: list[RecomendacionSalida] = Field(default_factory=list)

class DemandaPublicacionSalida(LecturaBase):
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

class PanelDemandaSalida(LecturaBase):
    total_publicaciones: int
    publicaciones_activas: int
    total_vistas: int
    total_contactos: int
    total_vistas_recientes: int
    total_contactos_recientes: int
    total_buscadores_compatibles: int
    publicaciones: list[DemandaPublicacionSalida] = Field(default_factory=list)

class AlertaSalida(LecturaBase):
    alerta_id: int
    alojamiento: AlojamientoSalida
    puntaje: int = 0
    motivos: list[str] = Field(default_factory=list)
    leida: bool = False
    creada_en: datetime

class AlertasSalida(LecturaBase):
    total: int
    no_leidas: int
    items: list[AlertaSalida] = Field(default_factory=list)

class ContactoArrendadorSalida(LecturaBase):
    arrendador_id: int
    nombre_completo: str
    telefono: str | None
    correo: str

class PerfilEntrada(BaseModel):
    presupuesto_min: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    presupuesto_max: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    # Catálogos estructurados (recomendado). None = no modificar.
    habito_ids: list[int] | None = None
    preferencia_ids: list[int] | None = None

    # Campos tipados y acotados.
    fuma: bool | None = None
    tiene_mascotas: bool | None = None
    horario: Literal['temprano', 'tarde', 'nocturno', 'flexible'] | None = None
    nivel_orden: int | None = Field(default=None, ge=1, le=5)
    ocupacion: Literal['estudiante', 'trabajador', 'ambos', 'otro'] | None = None
    genero: Literal['femenino', 'masculino', 'otro', 'prefiero_no_decir'] | None = None
    genero_preferido: Literal['femenino', 'masculino', 'mixto', 'indiferente'] | None = None
    edad: int | None = Field(default=None, ge=18, le=99)
    distrito_id: int | None = Field(default=None, gt=0)

    descripcion: str | None = Field(default=None, max_length=500)
    estado: Literal['activo','inactivo'] = 'activo'

    # Compatibilidad con clientes anteriores: texto libre opcional.
    habitos: str | None = None
    preferencias: str | None = None

    @field_validator('habito_ids', 'preferencia_ids')
    @classmethod
    def catalogos_unicos(cls, valor: list[int] | None) -> list[int] | None:
        if valor is None:
            return None
        if any(identificador <= 0 for identificador in valor):
            raise ValueError('Los identificadores del catálogo deben ser positivos')
        unicos = list(dict.fromkeys(valor))
        if len(unicos) > 15:
            raise ValueError('Selecciona como máximo 15 opciones por catálogo')
        return unicos

    @field_validator('descripcion')
    @classmethod
    def descripcion_util(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        valor = valor.strip()
        if not valor:
            return None
        if len(valor) < 10:
            raise ValueError('La descripción debe tener al menos 10 caracteres')
        return valor

    @model_validator(mode='after')
    def presupuesto_ordenado(self):
        if self.presupuesto_max < self.presupuesto_min:
            raise ValueError('El presupuesto máximo debe ser mayor o igual al mínimo')
        return self


class PerfilSalida(PerfilEntrada, LecturaBase):
    perfil_id: int
    buscador_id: int
    habito_nombres: list[str] = Field(default_factory=list)
    preferencia_nombres: list[str] = Field(default_factory=list)
    distrito_completo: str | None = None
    actualizado_en: datetime | None = None


class CoincidenciaSalida(LecturaBase):
    """Perfil público de una coincidencia y su canal de contacto."""

    perfil_id: int
    buscador_id: int
    nombre_completo: str
    telefono: str | None
    presupuesto_min: Decimal
    presupuesto_max: Decimal
    habitos: str | None
    preferencias: str | None
    descripcion: str | None
    estado: str
    habito_ids: list[int] = Field(default_factory=list)
    habito_nombres: list[str] = Field(default_factory=list)
    preferencia_ids: list[int] = Field(default_factory=list)
    preferencia_nombres: list[str] = Field(default_factory=list)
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
    # La ruta interna no se publica; la interfaz solo necesita la URL.
    foto_perfil: bool = Field(default=False, exclude=True)

    @computed_field
    @property
    def foto_url(self) -> str | None:
        return (
            f'/api/usuarios/{self.buscador_id}/foto' if self.foto_perfil else None
        )

class VerificacionSalida(LecturaBase):
    verificacion_id: int
    usuario_id: int
    estado: str
    fecha_solicitud: datetime
    revisor_id: int | None
    fecha_revision: datetime | None
    observacion: str | None

class RevisionEntrada(BaseModel):
    decision: Literal['aprobada','rechazada']
    observacion: str | None = Field(default=None, max_length=1000)

class EstadoCuentaEntrada(BaseModel):
    estado_cuenta: Literal['pendiente','verificada','suspendida']
    motivo: str | None = Field(default=None, max_length=300)


class HabitoCatalogoSalida(LecturaBase):
    habito_id: int
    nombre: str
    categoria: str
    orden: int = 0
    activo: bool = True


class PreferenciaCatalogoSalida(LecturaBase):
    preferencia_id: int
    nombre: str
    categoria: str
    orden: int = 0
    activo: bool = True


class OpcionSalida(BaseModel):
    valor: str
    etiqueta: str


class OpcionesPerfilSalida(BaseModel):
    horarios: list[OpcionSalida]
    ocupaciones: list[OpcionSalida]
    generos: list[OpcionSalida]
    generos_preferidos: list[OpcionSalida]


class CatalogosSalida(BaseModel):
    habitos: list[HabitoCatalogoSalida]
    preferencias: list[PreferenciaCatalogoSalida]
    opciones: OpcionesPerfilSalida


# --- UBIGEO -----------------------------------------------------------------

class DistritoSalida(LecturaBase):
    distrito_id: int
    codigo: str
    nombre: str


class ProvinciaSalida(LecturaBase):
    provincia_id: int
    codigo: str
    nombre: str
    distritos: list[DistritoSalida] = Field(default_factory=list)


class DepartamentoSalida(LecturaBase):
    departamento_id: int
    codigo: str
    nombre: str
    provincias: list[ProvinciaSalida] = Field(default_factory=list)


# --- Catálogos administrables -------------------------------------------------

class TipoAlojamientoSalida(LecturaBase):
    tipo_id: int
    codigo: str
    nombre: str
    descripcion: str | None = None
    orden: int
    activo: bool


class TipoAlojamientoEntrada(BaseModel):
    codigo: str = Field(min_length=2, max_length=40, pattern=r'^[a-z0-9_]+$')
    nombre: str = Field(min_length=2, max_length=60)
    descripcion: str | None = Field(default=None, max_length=200)
    orden: int = Field(default=0, ge=0, le=999)


class TipoAlojamientoEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=60)
    descripcion: str | None = Field(default=None, max_length=200)
    orden: int | None = Field(default=None, ge=0, le=999)
    activo: bool | None = None


class EstadoCatalogoSalida(LecturaBase):
    dominio: str
    codigo: str
    nombre: str
    descripcion: str | None = None
    orden: int
    activo: bool


class EstadoCatalogoEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=60)
    descripcion: str | None = Field(default=None, max_length=200)
    orden: int | None = Field(default=None, ge=0, le=999)
    activo: bool | None = None


class HabitoCatalogoEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    categoria: Literal['convivencia', 'rutina', 'ocio'] = 'convivencia'
    orden: int = Field(default=0, ge=0, le=999)
    activo: bool = True


class HabitoCatalogoEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=80)
    categoria: Literal['convivencia', 'rutina', 'ocio'] | None = None
    orden: int | None = Field(default=None, ge=0, le=999)
    activo: bool | None = None


class PreferenciaCatalogoEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    categoria: Literal['convivencia', 'perfil'] = 'convivencia'
    orden: int = Field(default=0, ge=0, le=999)
    activo: bool = True


class PreferenciaCatalogoEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    categoria: Literal['convivencia', 'perfil'] | None = None
    orden: int | None = Field(default=None, ge=0, le=999)
    activo: bool | None = None


class CatalogosAlojamientoSalida(BaseModel):
    tipos: list[TipoAlojamientoSalida]
    departamentos: list[DepartamentoSalida]


class CatalogosAdminSalida(BaseModel):
    tipos: list[TipoAlojamientoSalida]
    estados: list[EstadoCatalogoSalida]
    habitos: list[HabitoCatalogoSalida]
    preferencias: list[PreferenciaCatalogoSalida]
    comodidades: list[ComodidadSalida] = Field(default_factory=list)


# ---------------------- Panel administrativo ----------------------

class ResumenAdminSalida(LecturaBase):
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


class UsuarioAdminEditar(BaseModel):
    nombre_completo: str | None = Field(
        default=None, min_length=2, max_length=150
    )
    telefono: str | None = Field(default=None, max_length=25)

    @field_validator("nombre_completo", "telefono", mode="before")
    @classmethod
    def limpiar_texto(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            return valor or None
        return valor


class PaginaUsuariosAdminSalida(BaseModel):
    items: list[UsuarioSalida] = Field(default_factory=list)
    total: int
    pagina: int
    limite: int


class UsuarioAdminDetalleSalida(BaseModel):
    usuario: UsuarioSalida
    tipo_documento: str | None = None
    documento: str | None = None
    metricas: dict[str, int | str | None] = Field(default_factory=dict)


class AlojamientoAdminSalida(AlojamientoSalida):
    arrendador_nombre: str | None = None
    arrendador_correo: str | None = None


class PaginaAlojamientosAdminSalida(BaseModel):
    items: list[AlojamientoAdminSalida] = Field(default_factory=list)
    total: int
    pagina: int
    limite: int


class AlojamientoAdminDetalleSalida(BaseModel):
    alojamiento: AlojamientoAdminSalida
    metricas: dict[str, int | str | None] = Field(default_factory=dict)


class AlojamientoAdminEditar(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    descripcion: str | None = Field(default=None, min_length=5)
    precio: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    estado: Literal['activo', 'inactivo', 'alquilado'] | None = None
    destacado: bool | None = None
    genero_aceptado: Literal[
        'femenino', 'masculino', 'mixto', 'indiferente'
    ] | None = None
    publico_objetivo: Literal[
        'estudiantes', 'trabajadores', 'familias', 'todos'
    ] | None = None
    capacidad_max: int | None = Field(default=None, ge=1, le=20)
    acepta_parejas: bool | None = None
    acepta_mascotas: bool | None = None
    normas: str | None = Field(default=None, max_length=500)

    @field_validator("titulo", "descripcion", "normas", mode="before")
    @classmethod
    def limpiar_alojamiento(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            return valor or None
        return valor


class ReporteSalida(BaseModel):
    tipo: str
    titulo: str
    periodo: str
    columnas: list[str] = Field(default_factory=list)
    filas: list[list[str | int | float]] = Field(default_factory=list)
    resumen: dict[str, str | int | float] = Field(default_factory=dict)


class AuditoriaSalida(BaseModel):
    auditoria_id: int
    admin_id: int
    admin_nombre: str | None = None
    accion: str
    entidad: str
    entidad_id: int | None = None
    detalle: str | None = None
    motivo: str | None = None
    ip: str | None = None
    fecha_hora: datetime


class PaginaAuditoriaSalida(BaseModel):
    items: list[AuditoriaSalida] = Field(default_factory=list)
    total: int
    pagina: int
    limite: int


class ComodidadEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)


class ComodidadEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)


# ---------------------- Soporte ----------------------

CategoriaSoporte = Literal[
    'cuenta',
    'busqueda',
    'publicaciones',
    'seguridad',
    'tecnico',
    'sugerencia',
    'otro',
]

EstadoSoporte = Literal['nuevo', 'en_revision', 'atendido', 'cerrado']


class SoporteEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    correo: EmailStr
    categoria: CategoriaSoporte = 'otro'
    asunto: str = Field(min_length=3, max_length=150)
    mensaje: str = Field(min_length=10, max_length=2000)

    @field_validator('nombre', 'asunto', 'mensaje', mode='before')
    @classmethod
    def limpiar_soporte(cls, valor):
        if isinstance(valor, str):
            return ' '.join(valor.split())
        return valor


class SoporteSalida(LecturaBase):
    mensaje_id: int
    estado: str
    creado_en: datetime

    @computed_field
    @property
    def codigo(self) -> str:
        return f'SOP-{self.mensaje_id:05d}'


class SoporteAdminSalida(LecturaBase):
    mensaje_id: int
    usuario_id: int | None = None
    nombre: str
    correo: str
    categoria: str
    asunto: str
    mensaje: str
    estado: str
    respuesta: str | None = None
    creado_en: datetime
    actualizado_en: datetime

    @computed_field
    @property
    def codigo(self) -> str:
        return f'SOP-{self.mensaje_id:05d}'


class PaginaSoporteAdminSalida(BaseModel):
    items: list[SoporteAdminSalida] = Field(default_factory=list)
    total: int
    pagina: int
    limite: int


class SoporteEstadoEntrada(BaseModel):
    estado: EstadoSoporte
    respuesta: str | None = Field(default=None, max_length=2000)

    @field_validator('respuesta', mode='before')
    @classmethod
    def limpiar_respuesta(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip()
            return valor or None
        return valor


class FaqEntrada(BaseModel):
    pregunta: str = Field(min_length=5, max_length=200)
    respuesta: str = Field(min_length=10, max_length=4000)
    categoria: str = Field(default='General', min_length=2, max_length=40)
    palabras: list[str] = Field(default_factory=list)
    orden: int = Field(default=10, ge=0, le=999)
    activo: bool = True

    @field_validator('pregunta', 'respuesta', 'categoria', mode='before')
    @classmethod
    def limpiar_faq(cls, valor):
        if isinstance(valor, str):
            return ' '.join(valor.split())
        return valor

    @field_validator('palabras')
    @classmethod
    def limpiar_palabras(cls, valores):
        resultado = []
        vistos = set()
        for valor in valores:
            if not isinstance(valor, str):
                continue
            limpio = ' '.join(valor.split())[:80]
            if not limpio:
                continue
            clave = limpio.lower()
            if clave in vistos:
                continue
            vistos.add(clave)
            resultado.append(limpio)
        return resultado[:50]


class FaqEditar(BaseModel):
    pregunta: str | None = Field(default=None, min_length=5, max_length=200)
    respuesta: str | None = Field(default=None, min_length=10, max_length=4000)
    categoria: str | None = Field(default=None, min_length=2, max_length=40)
    palabras: list[str] | None = None
    orden: int | None = Field(default=None, ge=0, le=999)
    activo: bool | None = None

    @field_validator('pregunta', 'respuesta', 'categoria', mode='before')
    @classmethod
    def limpiar_faq_editar(cls, valor):
        if isinstance(valor, str):
            return ' '.join(valor.split())
        return valor

    @field_validator('palabras')
    @classmethod
    def limpiar_palabras_editar(cls, valores):
        if valores is None:
            return None
        resultado = []
        vistos = set()
        for valor in valores:
            if not isinstance(valor, str):
                continue
            limpio = ' '.join(valor.split())[:80]
            if not limpio:
                continue
            clave = limpio.lower()
            if clave in vistos:
                continue
            vistos.add(clave)
            resultado.append(limpio)
        return resultado[:50]


class FaqSalida(BaseModel):
    faq_id: int
    pregunta: str
    respuesta: str
    categoria: str
    palabras: list[str] = Field(default_factory=list)
    orden: int = 10


class FaqAdminSalida(FaqSalida):
    clave: str
    activo: bool
    creado_en: datetime
    actualizado_en: datetime
