from fastapi import APIRouter, Depends

from api.dependencias import servicio_soporte
from esquemas.datos import SoporteEntrada, SoporteSalida
from modelos.usuario import Usuario
from seguridad.autenticacion import usuario_opcional
from servicios.soporte import ServicioSoporte

router = APIRouter(prefix='/api/soporte', tags=['Soporte'])


@router.post('/mensajes', response_model=SoporteSalida, status_code=201)
def crear_mensaje(
    entrada: SoporteEntrada,
    u: Usuario | None = Depends(usuario_opcional),
    servicio: ServicioSoporte = Depends(servicio_soporte),
):
    """Registra una consulta y devuelve su código de seguimiento."""
    return servicio.registrar(entrada, u.usuario_id if u else None)
