from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from configuracion.base_datos import obtener_db
from configuracion.configuracion import settings
from modelos.usuario import Usuario
from repositorios.usuarios import RepositorioUsuariosSQLAlchemy

hasher = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)

def hash_clave(valor: str) -> str:
    return hasher.hash(valor)

def verificar_clave(valor: str, clave_hash: str) -> bool:
    try:
        return hasher.verify(valor, clave_hash)
    except Exception:
        return False

def crear_token(usuario_id: int) -> str:
    ahora = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(usuario_id), "iat": ahora, "exp": ahora + timedelta(minutes=settings.access_token_minutes)}, settings.secret_key, algorithm="HS256")

# Vigencia del comprobante de identidad emitido tras una consulta RENIEC.
COMPROBANTE_DNI_MINUTOS = 60

def crear_comprobante_dni(dni: str) -> str:
    """Emite un comprobante firmado tras validar el DNI contra RENIEC.

    Se usa durante el registro para acreditar que el documento fue
    consultado sin volver a depender del servicio externo.
    """
    ahora = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "tipo": "comprobante_dni",
            "dni": dni,
            "iat": ahora,
            "exp": ahora + timedelta(minutes=COMPROBANTE_DNI_MINUTOS),
        },
        settings.secret_key,
        algorithm="HS256",
    )

def comprobante_dni_valido(comprobante: str | None, dni: str) -> bool:
    """Comprueba firma, vigencia y que el comprobante pertenezca al DNI."""
    if not comprobante or not dni:
        return False
    try:
        datos = jwt.decode(
            comprobante, settings.secret_key, algorithms=['HS256']
        )
    except InvalidTokenError:
        return False
    return (
        datos.get("tipo") == "comprobante_dni"
        and datos.get("dni") == dni
    )

def usuario_actual(token: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(obtener_db, scope="function")) -> Usuario:
    if token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Necesitas iniciar sesión")
    try:
        data = jwt.decode(token.credentials, settings.secret_key, algorithms=['HS256'])
        uid = int(data['sub'])
    except (InvalidTokenError, KeyError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Sesión no válida o expirada")
    u = RepositorioUsuariosSQLAlchemy(db).por_id(uid)
    if u is None or u.estado_cuenta == 'suspendida':
        raise HTTPException(status_code=401, detail="Cuenta no disponible")
    return u

def usuario_opcional(
    token: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(obtener_db, scope="function"),
) -> Usuario | None:
    """Devuelve el usuario si hay sesión válida; si no, ``None``.

    Permite atribuir actividad en rutas públicas sin exigir inicio de
    sesión ni romper la navegación de visitantes.
    """
    if token is None:
        return None
    try:
        data = jwt.decode(
            token.credentials, settings.secret_key, algorithms=['HS256']
        )
        uid = int(data['sub'])
    except (InvalidTokenError, KeyError, ValueError, TypeError):
        return None
    u = RepositorioUsuariosSQLAlchemy(db).por_id(uid)
    if u is None or u.estado_cuenta == 'suspendida':
        return None
    return u


def rol_requerido(*roles: str):
    def validar(usuario: Usuario = Depends(usuario_actual)) -> Usuario:
        if usuario.rol not in roles:
            raise HTTPException(status_code=403, detail='No autorizado para este rol')
        return usuario
    return validar
