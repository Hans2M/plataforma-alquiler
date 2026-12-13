"""Consulta de identidad por DNI (RENIEC a través de Factiliza).

El servicio vive en la capa de servicios y no conoce FastAPI. La credencial se
recibe por configuración; nunca se registra en los logs ni se devuelve al
cliente.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable
from typing import Any

import httpx

from dominio.errores import (
    ErrorDependencia,
    NoDisponible,
    NoEncontrado,
    SolicitudInvalida,
)

logger = logging.getLogger(__name__)

_PATRON_DNI = re.compile(r"\d{8}")


class ServicioReniec:
    """Consulta nombres y apellidos de un DNI peruano.

    `cliente` permite inyectar un doble de pruebas con la misma firma que
    `httpx.get`; en producción se usa `httpx` directamente.
    """

    def __init__(
        self,
        token: str,
        base_url: str = "https://api.factiliza.com/v1",
        timeout: float = 45.0,
        cliente: Callable[..., Any] | None = None,
    ) -> None:
        self.token = (token or "").strip()
        self.base_url = (base_url or "").rstrip("/")
        self.timeout = timeout
        self._pedir = cliente or httpx.get

    def consultar(self, dni: str) -> dict[str, str]:
        documento = (dni or "").strip()
        if not _PATRON_DNI.fullmatch(documento):
            raise SolicitudInvalida("El DNI debe tener exactamente 8 dígitos")
        if not self.token:
            raise NoDisponible(
                "La consulta de DNI no está disponible en este momento"
            )

        url = f"{self.base_url}/dni/info/{documento}"
        try:
            respuesta = self._pedir(
                url,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Accept": "application/json",
                    "User-Agent": "AlojaRed/1.0",
                },
                timeout=self.timeout,
            )
        except httpx.TimeoutException as exc:
            logger.warning("Consulta DNI agotó el tiempo de espera")
            raise ErrorDependencia(
                "La consulta de DNI tardó demasiado. Inténtalo nuevamente."
            ) from exc
        except httpx.RequestError as exc:
            logger.warning(
                "No se pudo conectar con el servicio de consulta: %s",
                type(exc).__name__,
            )
            raise ErrorDependencia(
                "No se pudo conectar con el servicio de consulta de DNI."
            ) from exc

        return self._interpretar(respuesta, documento)

    def _interpretar(self, respuesta: Any, dni: str) -> dict[str, str]:
        estado = respuesta.status_code
        if estado == 404:
            raise NoEncontrado("No se encontró información para ese DNI")
        if estado in (401, 403):
            logger.error("Consulta DNI rechazada por credenciales (HTTP %s)", estado)
            raise NoDisponible(
                "La consulta de DNI no está disponible en este momento"
            )
        if estado == 429:
            raise ErrorDependencia(
                "Se realizaron demasiadas consultas. Espera unos segundos e "
                "inténtalo nuevamente."
            )
        if estado >= 500:
            logger.warning("Consulta DNI respondió HTTP %s", estado)
            raise ErrorDependencia(
                "El servicio de consulta de DNI no está disponible en este momento"
            )
        if estado != 200:
            logger.warning("Consulta DNI respondió un estado inesperado HTTP %s", estado)
            raise ErrorDependencia("No se pudo completar la consulta de DNI")

        try:
            cuerpo = respuesta.json()
        except ValueError as exc:
            logger.warning("Consulta DNI devolvió una respuesta que no es JSON")
            raise ErrorDependencia(
                "El servicio de consulta devolvió una respuesta no válida"
            ) from exc

        datos = cuerpo.get("data") if isinstance(cuerpo, dict) else None
        if (
            not isinstance(cuerpo, dict)
            or not cuerpo.get("success")
            or not isinstance(datos, dict)
        ):
            raise NoEncontrado("No se encontró información para ese DNI")

        nombres = self._texto(datos.get("nombres"))
        paterno = self._texto(datos.get("apellido_paterno"))
        materno = self._texto(datos.get("apellido_materno"))
        if not nombres or not paterno:
            raise NoEncontrado("No se encontró información para ese DNI")

        return {
            "numero_documento": self._texto(datos.get("numero")) or dni,
            "nombres": nombres,
            "apellido_paterno": paterno,
            "apellido_materno": materno,
            "nombre_completo": " ".join(
                parte for parte in (nombres, paterno, materno) if parte
            ),
        }

    @staticmethod
    def _texto(valor: Any) -> str:
        """Normaliza espacios y presentación sin alterar el contenido."""
        if not isinstance(valor, str):
            return ""
        return " ".join(valor.split()).title()
