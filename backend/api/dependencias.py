"""Composición de dependencias de la capa API.

Aquí (y solo aquí) se unen puertos, implementaciones concretas y servicios.
Los routers piden servicios; los tests pueden sustituirlos con
app.dependency_overrides.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from configuracion.base_datos import obtener_db
from configuracion.configuracion import settings
from dominio.puertos import (
    RepositorioAccesos,
    RepositorioAdministracion,
    RepositorioAlertas,
    RepositorioAlojamientos,
    RepositorioSoporte,
    RepositorioCatalogos,
    RepositorioCompaneros,
    RepositorioDemanda,
    RepositorioUsuarios,
    RepositorioVerificaciones,
)
from repositorios.administracion import RepositorioAdministracionSQLAlchemy
from repositorios.alertas import RepositorioAlertasSQLAlchemy
from repositorios.alojamientos import RepositorioAlojamientosSQLAlchemy
from repositorios.catalogos import RepositorioCatalogosSQLAlchemy
from repositorios.companeros import RepositorioCompanerosSQLAlchemy
from repositorios.demanda import RepositorioDemandaSQLAlchemy
from repositorios.registros_acceso import RepositorioAccesosSQLAlchemy
from repositorios.soporte import RepositorioSoporteSQLAlchemy
from repositorios.usuarios import RepositorioUsuariosSQLAlchemy
from repositorios.verificaciones import RepositorioVerificacionesSQLAlchemy
from servicios.administracion import ServicioAdministracion
from servicios.alojamientos import ServicioAlojamientos
from servicios.autenticacion import ServicioAutenticacion
from servicios.catalogos import ServicioCatalogos
from servicios.companeros import ServicioCompaneros
from servicios.reniec import ServicioReniec
from servicios.reportes import ServicioReportes
from servicios.soporte import ServicioSoporte
from servicios.usuarios import ServicioUsuarios
from servicios.verificaciones import ServicioVerificaciones


def repositorio_usuarios(db: Session = Depends(obtener_db, scope="function")) -> RepositorioUsuarios:
    return RepositorioUsuariosSQLAlchemy(db)


def repositorio_accesos(db: Session = Depends(obtener_db, scope="function")) -> RepositorioAccesos:
    return RepositorioAccesosSQLAlchemy(db)


def repositorio_alojamientos(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioAlojamientos:
    return RepositorioAlojamientosSQLAlchemy(db)


def repositorio_companeros(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioCompaneros:
    return RepositorioCompanerosSQLAlchemy(db)


def repositorio_verificaciones(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioVerificaciones:
    return RepositorioVerificacionesSQLAlchemy(db)


def repositorio_demanda(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioDemanda:
    return RepositorioDemandaSQLAlchemy(db)


def repositorio_alertas(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioAlertas:
    return RepositorioAlertasSQLAlchemy(db)


def repositorio_catalogos(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioCatalogos:
    return RepositorioCatalogosSQLAlchemy(db)


def servicio_autenticacion(
    usuarios: RepositorioUsuarios = Depends(repositorio_usuarios),
    accesos: RepositorioAccesos = Depends(repositorio_accesos),
) -> ServicioAutenticacion:
    return ServicioAutenticacion(usuarios, accesos)


def servicio_reniec() -> ServicioReniec:
    """Consulta de identidad; si no hay token configurado responde 503."""
    return ServicioReniec(
        token=settings.factiliza_token,
        base_url=settings.factiliza_base_url,
        timeout=settings.factiliza_timeout,
    )


def servicio_alojamientos(
    alojamientos: RepositorioAlojamientos = Depends(repositorio_alojamientos),
    companeros: RepositorioCompaneros = Depends(repositorio_companeros),
    demanda: RepositorioDemanda = Depends(repositorio_demanda),
    alertas: RepositorioAlertas = Depends(repositorio_alertas),
) -> ServicioAlojamientos:
    return ServicioAlojamientos(alojamientos, companeros, demanda, alertas)


def servicio_companeros(
    companeros: RepositorioCompaneros = Depends(repositorio_companeros),
) -> ServicioCompaneros:
    return ServicioCompaneros(companeros)


def servicio_usuarios(
    accesos: RepositorioAccesos = Depends(repositorio_accesos),
    usuarios: RepositorioUsuarios = Depends(repositorio_usuarios),
) -> ServicioUsuarios:
    return ServicioUsuarios(accesos, usuarios)


def servicio_verificaciones(
    verificaciones: RepositorioVerificaciones = Depends(repositorio_verificaciones),
    usuarios: RepositorioUsuarios = Depends(repositorio_usuarios),
) -> ServicioVerificaciones:
    return ServicioVerificaciones(verificaciones, usuarios)


def repositorio_administracion(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioAdministracion:
    return RepositorioAdministracionSQLAlchemy(db)


def servicio_administracion(
    usuarios: RepositorioUsuarios = Depends(repositorio_usuarios),
    admin: RepositorioAdministracion = Depends(repositorio_administracion),
) -> ServicioAdministracion:
    return ServicioAdministracion(usuarios, admin)


def repositorio_soporte(
    db: Session = Depends(obtener_db, scope="function"),
) -> RepositorioSoporte:
    return RepositorioSoporteSQLAlchemy(db)


def servicio_reportes(
    admin: RepositorioAdministracion = Depends(repositorio_administracion),
    soporte: RepositorioSoporte = Depends(repositorio_soporte),
) -> ServicioReportes:
    return ServicioReportes(admin, soporte)


def servicio_soporte(
    soporte: RepositorioSoporte = Depends(repositorio_soporte),
    admin: RepositorioAdministracion = Depends(repositorio_administracion),
) -> ServicioSoporte:
    return ServicioSoporte(soporte, admin)


def servicio_catalogos(
    catalogos: RepositorioCatalogos = Depends(repositorio_catalogos),
) -> ServicioCatalogos:
    return ServicioCatalogos(catalogos)
