from fastapi import APIRouter, Depends, Request
from pydantic import EmailStr

from api.dependencias import servicio_autenticacion, servicio_reniec
from esquemas.datos import (
    ConsultaDniSalida,
    CorreoDisponibleSalida,
    Credenciales,
    RegistroArrendador,
    RegistroBuscador,
    Token,
    UsuarioSalida,
)
from modelos.usuario import Usuario
from seguridad.autenticacion import crear_comprobante_dni, usuario_actual
from servicios.autenticacion import ServicioAutenticacion
from servicios.reniec import ServicioReniec

router = APIRouter(prefix='/api/autenticacion', tags=['Autenticación'])

def metadatos(req: Request):
    return (req.client.host if req.client else None), req.headers.get('user-agent','')[:500]

@router.post('/registro/buscador', response_model=UsuarioSalida, status_code=201)
def registrar_buscador(
    datos: RegistroBuscador,
    req: Request,
    servicio: ServicioAutenticacion = Depends(servicio_autenticacion),
):
    return servicio.registrar(datos, 'buscador', *metadatos(req))

@router.post('/registro/arrendador', response_model=UsuarioSalida, status_code=201)
def registrar_arrendador(
    datos: RegistroArrendador,
    req: Request,
    servicio: ServicioAutenticacion = Depends(servicio_autenticacion),
):
    return servicio.registrar(datos, 'arrendador', *metadatos(req))

@router.get('/correo-disponible', response_model=CorreoDisponibleSalida)
def correo_disponible(
    correo: EmailStr,
    servicio: ServicioAutenticacion = Depends(servicio_autenticacion),
):
    """Comprueba si el correo puede usarse en un nuevo registro.

    No confirma que el buzón exista o pertenezca a la persona: eso se
    resuelve con un código de verificación enviado al correo.
    """
    disponible = not servicio.correo_registrado(str(correo))
    return CorreoDisponibleSalida(
        correo=str(correo).lower(),
        disponible=disponible,
        mensaje=(
            'Correo disponible.'
            if disponible
            else 'Este correo ya está registrado.'
        ),
    )


@router.post('/login', response_model=Token)
def login(
    datos: Credenciales,
    req: Request,
    servicio: ServicioAutenticacion = Depends(servicio_autenticacion),
):
    return servicio.ingresar(datos, *metadatos(req))

@router.get('/consulta-dni/{dni}', response_model=ConsultaDniSalida)
def consultar_dni(
    dni: str,
    servicio: ServicioReniec = Depends(servicio_reniec),
):
    """Autocompleta el registro con los datos oficiales del DNI.

    Es público porque el registro ocurre antes de iniciar sesión. Si el
    servicio externo no está disponible, el formulario sigue permitiendo el
    ingreso manual de los datos.

    La respuesta incluye un comprobante firmado y temporal que el registro
    usa para marcar la cuenta como verificada, sin repetir la consulta.
    """
    datos = servicio.consultar(dni)
    return {**datos, "comprobante_identidad": crear_comprobante_dni(dni)}

@router.post('/logout')
def logout(
    req: Request,
    u: Usuario = Depends(usuario_actual),
    servicio: ServicioAutenticacion = Depends(servicio_autenticacion),
):
    servicio.cerrar_sesion(u.usuario_id, *metadatos(req))
    return {'mensaje': 'Cierra la sesión eliminando el token del navegador. En esta base JWT no se revoca anticipadamente.'}
