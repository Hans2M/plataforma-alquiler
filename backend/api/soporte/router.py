from fastapi import APIRouter, Depends

from api.dependencias import servicio_soporte
from esquemas.datos import FaqSalida, SoporteEntrada, SoporteSalida
from modelos.soporte_faq import SoporteFaq
from modelos.usuario import Usuario
from seguridad.autenticacion import usuario_opcional
from servicios.soporte import ServicioSoporte

router = APIRouter(prefix='/api/soporte', tags=['Soporte'])


def _faq_salida(faq: SoporteFaq) -> FaqSalida:
    return FaqSalida(
        faq_id=faq.faq_id,
        pregunta=faq.pregunta,
        respuesta=faq.respuesta,
        categoria=faq.categoria,
        palabras=[
            palabra
            for palabra in faq.palabras_clave.split('|')
            if palabra
        ],
        orden=faq.orden,
    )


@router.get('/faqs', response_model=list[FaqSalida])
def faqs(
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    """Preguntas activas que utiliza el asistente virtual."""
    return [_faq_salida(faq) for faq in servicio.faqs_publicas()]


@router.post('/mensajes', response_model=SoporteSalida, status_code=201)
def crear_mensaje(
    entrada: SoporteEntrada,
    u: Usuario | None = Depends(usuario_opcional),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    """Registra una consulta y devuelve su código de seguimiento."""
    return servicio.registrar(entrada, u.usuario_id if u else None)
