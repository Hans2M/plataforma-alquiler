from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse

from api.dependencias import (
    servicio_administracion,
    servicio_catalogos,
    servicio_reportes,
    servicio_soporte,
    servicio_verificaciones,
)
from esquemas.datos import (
    AlojamientoAdminDetalleSalida,
    AlojamientoAdminEditar,
    AlojamientoAdminSalida,
    AuditoriaSalida,
    CatalogosAdminSalida,
    ComodidadEditar,
    ComodidadEntrada,
    ComodidadSalida,
    EstadoCatalogoEditar,
    EstadoCatalogoSalida,
    EstadoCuentaEntrada,
    FaqAdminSalida,
    FaqEditar,
    FaqEntrada,
    HabitoCatalogoEditar,
    HabitoCatalogoEntrada,
    HabitoCatalogoSalida,
    PaginaAlojamientosAdminSalida,
    PaginaAuditoriaSalida,
    PaginaSoporteAdminSalida,
    PaginaUsuariosAdminSalida,
    PreferenciaCatalogoEditar,
    PreferenciaCatalogoEntrada,
    PreferenciaCatalogoSalida,
    ReporteSalida,
    ResumenAdminSalida,
    RevisionEntrada,
    SoporteAdminSalida,
    SoporteEstadoEntrada,
    TipoAlojamientoEditar,
    TipoAlojamientoEntrada,
    TipoAlojamientoSalida,
    UsuarioAdminDetalleSalida,
    UsuarioAdminEditar,
    UsuarioSalida,
    VerificacionSalida,
)
from modelos.soporte_faq import SoporteFaq
from modelos.usuario import Usuario
from seguridad.autenticacion import rol_requerido
from servicios.administracion import ServicioAdministracion
from servicios.catalogos import ServicioCatalogos
from servicios.reportes import ServicioReportes
from servicios.soporte import ServicioSoporte
from servicios.verificaciones import ServicioVerificaciones
from utilidades.archivos import ruta_segura

router = APIRouter(prefix='/api/administracion', tags=['Administración'])


def _ip(req: Request) -> str | None:
    return req.client.host if req.client else None


def _rango(
    desde: date | None, hasta: date | None
) -> tuple[datetime, datetime]:
    hoy = datetime.now(timezone.utc).date()
    fin = hasta or hoy
    inicio = desde or (fin - timedelta(days=30))
    if inicio > fin:
        raise HTTPException(
            status_code=400,
            detail='La fecha inicial no puede superar a la fecha final',
        )
    return (
        datetime.combine(inicio, time.min, tzinfo=timezone.utc),
        datetime.combine(fin, time.max, tzinfo=timezone.utc),
    )


def _faq_salida(faq: SoporteFaq) -> FaqAdminSalida:
    return FaqAdminSalida(
        faq_id=faq.faq_id,
        clave=faq.clave,
        pregunta=faq.pregunta,
        respuesta=faq.respuesta,
        categoria=faq.categoria,
        palabras=[
            palabra
            for palabra in faq.palabras_clave.split('|')
            if palabra
        ],
        orden=faq.orden,
        activo=faq.activo,
        creado_en=faq.creado_en,
        actualizado_en=faq.actualizado_en,
    )


def _reporte_salida(reporte) -> ReporteSalida:
    return ReporteSalida(
        tipo=reporte.tipo,
        titulo=reporte.titulo,
        periodo=reporte.periodo,
        columnas=list(reporte.columnas),
        filas=[list(fila) for fila in reporte.filas],
        resumen={clave: valor for clave, valor in reporte.resumen},
    )


# ------------------------- Resumen -------------------------

@router.get('/resumen', response_model=ResumenAdminSalida)
def resumen(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    return servicio.resumen()


@router.get('/usuarios/buscar', response_model=PaginaUsuariosAdminSalida)
def buscar_usuarios(
    buscar: str | None = None,
    rol: str | None = None,
    estado: str | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    pagina_datos = servicio.usuarios_paginados(
        buscar, rol, estado, pagina, limite
    )
    return PaginaUsuariosAdminSalida(
        items=[
            UsuarioSalida.model_validate(item)
            for item in pagina_datos.items
        ],
        total=pagina_datos.total,
        pagina=pagina_datos.pagina,
        limite=pagina_datos.limite,
    )


@router.get('/usuarios', response_model=list[UsuarioSalida])
def usuarios(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    """Listado histórico; se conserva para clientes anteriores."""
    return servicio.listar_usuarios()


@router.get(
    '/usuarios/{uid}', response_model=UsuarioAdminDetalleSalida
)
def detalle_usuario(
    uid: int,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    detalle = servicio.detalle_usuario(uid)
    return UsuarioAdminDetalleSalida(
        usuario=UsuarioSalida.model_validate(detalle.usuario),
        tipo_documento=detalle.usuario.tipo_documento,
        documento=detalle.usuario.numero_documento,
        metricas={
            'alojamientos': detalle.alojamientos,
            'favoritos': detalle.favoritos,
            'alertas': detalle.alertas,
            'accesos': detalle.accesos,
            'ultimo_acceso': (
                detalle.ultimo_acceso.isoformat()
                if detalle.ultimo_acceso
                else None
            ),
            'verificaciones': detalle.verificaciones,
        },
    )


@router.patch('/usuarios/{uid}', response_model=UsuarioSalida)
def editar_usuario(
    uid: int,
    entrada: UsuarioAdminEditar,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    return servicio.editar_usuario(u, uid, entrada, _ip(req))


@router.patch('/usuarios/{uid}/estado', response_model=UsuarioSalida)
def estado_cuenta(
    uid: int,
    entrada: EstadoCuentaEntrada,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    return servicio.cambiar_estado(
        u, uid, entrada.estado_cuenta, entrada.motivo, _ip(req)
    )


# ---------------------- Alojamientos -----------------------

@router.get(
    '/alojamientos', response_model=PaginaAlojamientosAdminSalida
)
def alojamientos(
    buscar: str | None = None,
    estado: str | None = None,
    tipo: str | None = None,
    arrendador_id: int | None = Query(None, gt=0),
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    pagina_datos = servicio.alojamientos_paginados(
        buscar, estado, tipo, arrendador_id, pagina, limite
    )
    return PaginaAlojamientosAdminSalida(
        items=[
            AlojamientoAdminSalida.model_validate(item)
            for item in pagina_datos.items
        ],
        total=pagina_datos.total,
        pagina=pagina_datos.pagina,
        limite=pagina_datos.limite,
    )


@router.get(
    '/alojamientos/{aid}', response_model=AlojamientoAdminDetalleSalida
)
def detalle_alojamiento(
    aid: int,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    detalle = servicio.detalle_alojamiento(aid)
    return AlojamientoAdminDetalleSalida(
        alojamiento=AlojamientoAdminSalida.model_validate(
            detalle.alojamiento
        ),
        metricas={
            'vistas': detalle.vistas,
            'contactos': detalle.contactos,
            'favoritos': detalle.favoritos,
            'imagenes': detalle.imagenes,
        },
    )


@router.patch(
    '/alojamientos/{aid}', response_model=AlojamientoAdminSalida
)
def editar_alojamiento(
    aid: int,
    entrada: AlojamientoAdminEditar,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    alojamiento = servicio.editar_alojamiento(u, aid, entrada, _ip(req))
    return AlojamientoAdminSalida.model_validate(alojamiento)


# ------------------------- Reportes -------------------------

@router.get('/reporte-completo/pdf')
def reporte_completo_pdf(
    desde: date | None = None,
    hasta: date | None = None,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioReportes = Depends(servicio_reportes),
):
    inicio, fin = _rango(desde, hasta)
    nombre = f"aloja-red-reporte-completo-{date.today():%Y%m%d}.pdf"
    return Response(
        content=servicio.completo_pdf(inicio, fin),
        media_type='application/pdf',
        headers={
            'Content-Disposition': f'attachment; filename="{nombre}"',
            'Cache-Control': 'no-store',
        },
    )


@router.get('/reportes/{tipo}', response_model=ReporteSalida)
def reporte(
    tipo: str,
    desde: date | None = None,
    hasta: date | None = None,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioReportes = Depends(servicio_reportes),
):
    inicio, fin = _rango(desde, hasta)
    return _reporte_salida(servicio.generar(tipo, inicio, fin))


@router.get('/reportes/{tipo}/csv')
def reporte_csv(
    tipo: str,
    desde: date | None = None,
    hasta: date | None = None,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioReportes = Depends(servicio_reportes),
):
    inicio, fin = _rango(desde, hasta)
    reporte_datos = servicio.generar(tipo, inicio, fin)
    nombre = f"aloja-red-{tipo}-{date.today():%Y%m%d}.csv"
    return Response(
        content=servicio.csv(reporte_datos),
        media_type='text/csv; charset=utf-8',
        headers={
            'Content-Disposition': f'attachment; filename="{nombre}"',
            'Cache-Control': 'no-store',
        },
    )


@router.get('/reportes/{tipo}/pdf')
def reporte_pdf(
    tipo: str,
    desde: date | None = None,
    hasta: date | None = None,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioReportes = Depends(servicio_reportes),
):
    inicio, fin = _rango(desde, hasta)
    reporte_datos = servicio.generar(tipo, inicio, fin)
    nombre = f"aloja-red-{tipo}-{date.today():%Y%m%d}.pdf"
    return Response(
        content=servicio.pdf(reporte_datos),
        media_type='application/pdf',
        headers={
            'Content-Disposition': f'attachment; filename="{nombre}"',
            'Cache-Control': 'no-store',
        },
    )


# ------------------------- Auditoria -------------------------

@router.get('/auditoria', response_model=PaginaAuditoriaSalida)
def auditoria(
    entidad: str | None = None,
    admin_id: int | None = Query(None, gt=0),
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioAdministracion = Depends(servicio_administracion),
):
    pagina_datos = servicio.auditoria(
        pagina, limite, entidad, admin_id
    )
    return PaginaAuditoriaSalida(
        items=[AuditoriaSalida(**item) for item in pagina_datos.items],
        total=pagina_datos.total,
        pagina=pagina_datos.pagina,
        limite=pagina_datos.limite,
    )


# ------------------------- Soporte -------------------------

@router.get('/soporte', response_model=PaginaSoporteAdminSalida)
def soporte(
    estado: str | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    pagina_datos = servicio.listar(estado, pagina, limite)
    return PaginaSoporteAdminSalida(
        items=[
            SoporteAdminSalida.model_validate(item)
            for item in pagina_datos.items
        ],
        total=pagina_datos.total,
        pagina=pagina_datos.pagina,
        limite=pagina_datos.limite,
    )


@router.get('/soporte/faqs', response_model=list[FaqAdminSalida])
def faqs_admin(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    return [_faq_salida(faq) for faq in servicio.faqs_admin()]


@router.post(
    '/soporte/faqs', response_model=FaqAdminSalida, status_code=201
)
def crear_faq(
    entrada: FaqEntrada,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    return _faq_salida(servicio.crear_faq(entrada, u, _ip(req)))


@router.patch(
    '/soporte/faqs/{faq_id}', response_model=FaqAdminSalida
)
def editar_faq(
    faq_id: int,
    entrada: FaqEditar,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    return _faq_salida(
        servicio.editar_faq(faq_id, entrada, u, _ip(req))
    )


@router.delete('/soporte/faqs/{faq_id}', status_code=204)
def desactivar_faq(
    faq_id: int,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
) -> None:
    servicio.desactivar_faq(faq_id, u, _ip(req))


@router.patch(
    '/soporte/{mensaje_id}', response_model=SoporteAdminSalida
)
def actualizar_soporte(
    mensaje_id: int,
    entrada: SoporteEstadoEntrada,
    req: Request,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    mensaje = servicio.actualizar_estado(
        u, mensaje_id, entrada.estado, entrada.respuesta, _ip(req)
    )
    return SoporteAdminSalida.model_validate(mensaje)


# ------------------------- Catálogos -------------------------

@router.get('/catalogos', response_model=CatalogosAdminSalida)
def catalogos(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    """Todos los catálogos, incluidos los inactivos, para su gestión."""
    return {
        'tipos': servicio.tipos(incluir_inactivos=True),
        'estados': servicio.estados(incluir_inactivos=True),
        'habitos': servicio.habitos(incluir_inactivos=True),
        'preferencias': servicio.preferencias(incluir_inactivos=True),
        'comodidades': servicio.comodidades(),
    }


@router.get(
    '/catalogos/comodidades', response_model=list[ComodidadSalida]
)
def comodidades(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.comodidades()


@router.post(
    '/catalogos/comodidades',
    response_model=ComodidadSalida,
    status_code=201,
)
def crear_comodidad(
    entrada: ComodidadEntrada,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.crear_comodidad(entrada)


@router.patch(
    '/catalogos/comodidades/{comodidad_id}',
    response_model=ComodidadSalida,
)
def editar_comodidad(
    comodidad_id: int,
    entrada: ComodidadEditar,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.editar_comodidad(comodidad_id, entrada)


@router.delete('/catalogos/comodidades/{comodidad_id}', status_code=204)
def eliminar_comodidad(
    comodidad_id: int,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
) -> None:
    servicio.eliminar_comodidad(comodidad_id)


@router.post('/catalogos/tipos', response_model=TipoAlojamientoSalida, status_code=201)
def crear_tipo(
    entrada: TipoAlojamientoEntrada,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.crear_tipo(entrada)


@router.patch('/catalogos/tipos/{tipo_id}', response_model=TipoAlojamientoSalida)
def editar_tipo(
    tipo_id: int,
    entrada: TipoAlojamientoEditar,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.editar_tipo(tipo_id, entrada)


@router.patch(
    '/catalogos/estados/{dominio}/{codigo}', response_model=EstadoCatalogoSalida
)
def editar_estado(
    dominio: str,
    codigo: str,
    entrada: EstadoCatalogoEditar,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.editar_estado(dominio, codigo, entrada)


@router.post(
    '/catalogos/habitos', response_model=HabitoCatalogoSalida, status_code=201
)
def crear_habito(
    entrada: HabitoCatalogoEntrada,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.crear_habito(entrada)


@router.patch(
    '/catalogos/habitos/{habito_id}', response_model=HabitoCatalogoSalida
)
def editar_habito(
    habito_id: int,
    entrada: HabitoCatalogoEditar,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.editar_habito(habito_id, entrada)


@router.post(
    '/catalogos/preferencias',
    response_model=PreferenciaCatalogoSalida,
    status_code=201,
)
def crear_preferencia(
    entrada: PreferenciaCatalogoEntrada,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.crear_preferencia(entrada)


@router.patch(
    '/catalogos/preferencias/{preferencia_id}',
    response_model=PreferenciaCatalogoSalida,
)
def editar_preferencia(
    preferencia_id: int,
    entrada: PreferenciaCatalogoEditar,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioCatalogos = Depends(servicio_catalogos),
):
    return servicio.editar_preferencia(preferencia_id, entrada)


# ---------------------- Verificaciones ----------------------

@router.get('/verificaciones', response_model=list[VerificacionSalida])
def verificaciones(
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioVerificaciones = Depends(servicio_verificaciones),
):
    return servicio.pendientes()


@router.get('/verificaciones/{vid}/documento')
def documento(
    vid: int,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioVerificaciones = Depends(servicio_verificaciones),
):
    ruta = ruta_segura(servicio.documento(vid))
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail='Archivo no encontrado')
    return FileResponse(
        ruta,
        headers={'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'},
    )


@router.post('/verificaciones/{vid}/revision', response_model=VerificacionSalida)
def revision(
    vid: int,
    entrada: RevisionEntrada,
    u: Usuario = Depends(rol_requerido('administrador')),
    servicio: ServicioVerificaciones = Depends(servicio_verificaciones),
):
    return servicio.revisar(vid, u, entrada.decision, entrada.observacion)
