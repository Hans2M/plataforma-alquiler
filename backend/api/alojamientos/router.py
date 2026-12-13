from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from api.dependencias import servicio_alojamientos
from esquemas.datos import (
    AlertasSalida,
    AlojamientoEditar,
    AlojamientoEntrada,
    AlojamientoSalida,
    CatalogoSalida,
    ContactoArrendadorSalida,
    PanelDemandaSalida,
    RecomendacionesSalida,
)
from modelos.usuario import Usuario
from seguridad.autenticacion import rol_requerido, usuario_actual, usuario_opcional
from servicios.alojamientos import ServicioAlojamientos
from utilidades.archivos import guardar_archivo, ruta_segura

router = APIRouter(prefix='/api/alojamientos', tags=['Alojamientos'])

@router.get('', response_model=list[AlojamientoSalida])
def buscar(
    distrito: str | None = None,
    tipo: str | None = None,
    texto: str | None = None,
    precio_min: float | None = Query(None, ge=0),
    precio_max: float | None = Query(None, gt=0),
    dias: int | None = Query(None, ge=1, le=365),
    orden: Literal['recientes', 'precio_asc', 'precio_desc'] = 'recientes',
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    distrito_id: int | None = Query(None, gt=0),
    provincia_id: int | None = Query(None, gt=0),
    departamento_id: int | None = Query(None, gt=0),
    genero_aceptado: Literal[
        'femenino', 'masculino', 'mixto', 'indiferente'
    ] | None = Query(None),
    publico_objetivo: Literal[
        'estudiantes', 'trabajadores', 'familias', 'todos'
    ] | None = Query(None),
    personas: int | None = Query(None, ge=1, le=20),
    acepta_mascotas: bool | None = Query(None),
    comodidad_ids: list[int] | None = Query(None),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    return servicio.buscar(
        distrito,
        tipo,
        precio_max,
        texto,
        pagina,
        limite,
        precio_min,
        dias,
        orden,
        distrito_id,
        provincia_id,
        departamento_id,
        genero_aceptado,
        publico_objetivo,
        personas,
        acepta_mascotas,
        comodidad_ids,
    )

@router.get('/catalogo', response_model=CatalogoSalida)
def catalogo(
    distrito: str | None = None,
    tipo: str | None = None,
    texto: str | None = None,
    precio_min: float | None = Query(None, ge=0),
    precio_max: float | None = Query(None, gt=0),
    dias: int | None = Query(None, ge=1, le=365),
    orden: Literal['recientes', 'precio_asc', 'precio_desc'] = 'recientes',
    pagina: int = Query(1, ge=1),
    limite: int = Query(12, ge=1, le=50),
    distrito_id: int | None = Query(None, gt=0),
    provincia_id: int | None = Query(None, gt=0),
    departamento_id: int | None = Query(None, gt=0),
    genero_aceptado: Literal[
        'femenino', 'masculino', 'mixto', 'indiferente'
    ] | None = Query(None),
    publico_objetivo: Literal[
        'estudiantes', 'trabajadores', 'familias', 'todos'
    ] | None = Query(None),
    personas: int | None = Query(None, ge=1, le=20),
    acepta_mascotas: bool | None = Query(None),
    comodidad_ids: list[int] | None = Query(None),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Catálogo con total de resultados y soporte de "Cargar más"."""
    return servicio.buscar_paginado(
        distrito,
        tipo,
        precio_max,
        texto,
        pagina,
        limite,
        precio_min,
        dias,
        orden,
        distrito_id,
        provincia_id,
        departamento_id,
        genero_aceptado,
        publico_objetivo,
        personas,
        acepta_mascotas,
        comodidad_ids,
    )


@router.get('/comodidades')
def comodidades(servicio: ServicioAlojamientos = Depends(servicio_alojamientos)):
    return [
        {'comodidad_id': c.comodidad_id, 'nombre': c.nombre}
        for c in servicio.comodidades()
    ]

@router.get('/mis-publicaciones', response_model=list[AlojamientoSalida])
def propias(
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    return servicio.de_arrendador(u.usuario_id)

@router.get('/mis-publicaciones/demanda', response_model=PanelDemandaSalida)
def demanda_publicaciones(
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Panel de demanda real y potencial de las publicaciones propias."""
    return servicio.panel_demanda(u.usuario_id)

@router.post('', response_model=AlojamientoSalida, status_code=201)
def publicar(
    datos: AlojamientoEntrada,
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    return servicio.crear(u.usuario_id, datos)

@router.get('/imagenes/{imagen_id}')
def descargar_imagen(
    imagen_id: int,
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    destino = ruta_segura(servicio.ruta_imagen(imagen_id))
    if not destino.is_file():
        raise HTTPException(status_code=404, detail='Archivo no disponible')
    return FileResponse(destino)

@router.get('/recomendados', response_model=RecomendacionesSalida)
def recomendados(
    limite: int = Query(6, ge=1, le=20),
    u: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Sección personalizada "Para ti".

    Se declara antes de ``/{id_alojamiento}`` para que "recomendados" no se
    interprete como un identificador numérico.
    """
    return servicio.recomendados(u.usuario_id, limite)

@router.get('/alertas', response_model=AlertasSalida)
def alertas(
    limite: int = Query(20, ge=1, le=50),
    u: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Alertas de publicaciones compatibles para el buscador."""
    return servicio.alertas_buscador(u.usuario_id, limite)

@router.post('/alertas/leidas')
def marcar_todas_las_alertas(
    u: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    marcadas = servicio.marcar_todas_alertas(u.usuario_id)
    return {'marcadas': marcadas, 'no_leidas': 0}

@router.post('/alertas/{alerta_id}/leida')
def marcar_alerta_leida(
    alerta_id: int,
    u: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    no_leidas = servicio.marcar_alerta(u.usuario_id, alerta_id)
    return {'marcada': True, 'no_leidas': no_leidas}

@router.get('/favoritos', response_model=list[AlojamientoSalida])
def favoritos(
    u: Usuario = Depends(usuario_actual),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Publicaciones guardadas por el usuario autenticado."""
    return servicio.favoritos(u.usuario_id)


@router.get('/favoritos/ids')
def favoritos_ids(
    u: Usuario = Depends(usuario_actual),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Identificadores guardados, para marcar corazones en el catálogo."""
    return {'ids': servicio.favoritos_ids(u.usuario_id)}


@router.post('/{id_alojamiento}/favorito', status_code=204)
def guardar_favorito(
    id_alojamiento: int,
    u: Usuario = Depends(usuario_actual),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
) -> None:
    servicio.agregar_favorito(u.usuario_id, id_alojamiento)


@router.delete('/{id_alojamiento}/favorito', status_code=204)
def quitar_favorito(
    id_alojamiento: int,
    u: Usuario = Depends(usuario_actual),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
) -> None:
    servicio.quitar_favorito(u.usuario_id, id_alojamiento)


@router.get('/{id_alojamiento}', response_model=AlojamientoSalida)
def detalle(
    id_alojamiento: int,
    u: Usuario | None = Depends(usuario_opcional),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    obj = servicio.detalle(id_alojamiento)
    # La vista se registra solo si la publicación está disponible.
    servicio.registrar_vista(
        id_alojamiento, u.usuario_id if u is not None else None
    )
    return obj

@router.get('/{id_alojamiento}/contacto', response_model=ContactoArrendadorSalida)
def contacto(
    id_alojamiento: int,
    _: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    # El catálogo es público, pero los datos personales del arrendador solo
    # se entregan a buscadores que podrían alquilar la publicación.
    return servicio.contacto(id_alojamiento)


@router.post('/{id_alojamiento}/contacto', status_code=204)
def registrar_contacto(
    id_alojamiento: int,
    u: Usuario = Depends(rol_requerido('buscador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    """Registra una intención de contacto real para el panel de demanda."""
    servicio.registrar_contacto(u.usuario_id, id_alojamiento)

@router.get('/{id_alojamiento}/imagenes')
def imagenes(
    id_alojamiento: int,
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    return [
        {'imagen_id': i.imagen_id, 'url': f'/api/alojamientos/imagenes/{i.imagen_id}'}
        for i in servicio.imagenes(id_alojamiento)
    ]

@router.patch('/{id_alojamiento}', response_model=AlojamientoSalida)
def actualizar(
    id_alojamiento: int,
    datos: AlojamientoEditar,
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    return servicio.modificar(u.usuario_id, id_alojamiento, datos)

@router.delete('/{id_alojamiento}')
def desactivar(
    id_alojamiento: int,
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    servicio.desactivar(u.usuario_id, id_alojamiento)
    return {'mensaje': 'Publicación desactivada (eliminación lógica)'}

@router.post('/{id_alojamiento}/imagenes', status_code=201)
async def subir_imagen(
    id_alojamiento: int,
    archivo: UploadFile = File(...),
    u: Usuario = Depends(rol_requerido('arrendador')),
    servicio: ServicioAlojamientos = Depends(servicio_alojamientos),
):
    ruta = await guardar_archivo(archivo, f'publicos/alojamientos/{id_alojamiento}')
    try:
        imagen = servicio.registrar_imagen(u.usuario_id, id_alojamiento, ruta)
    except Exception:
        ruta_segura(ruta).unlink(missing_ok=True)
        raise
    return {
        'imagen_id': imagen.imagen_id,
        'url': f'/api/alojamientos/imagenes/{imagen.imagen_id}',
    }
