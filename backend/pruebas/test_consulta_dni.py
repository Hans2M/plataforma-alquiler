import httpx
import pytest
from fastapi.testclient import TestClient

import main
from api.dependencias import servicio_reniec
from dominio.errores import (
    ErrorDependencia,
    NoDisponible,
    NoEncontrado,
    SolicitudInvalida,
)
from seguridad.autenticacion import (
    comprobante_dni_valido,
    crear_comprobante_dni,
)
from servicios.reniec import ServicioReniec


class RespuestaFalsa:
    def __init__(self, estado: int, cuerpo):
        self.status_code = estado
        self._cuerpo = cuerpo

    def json(self):
        if isinstance(self._cuerpo, Exception):
            raise self._cuerpo
        return self._cuerpo


CUERPO_OK = {
    "status": 200,
    "message": "Exito",
    "success": True,
    "data": {
        "numero": "12345678",
        "nombres": "JHON",
        "apellido_paterno": "CALDERON",
        "apellido_materno": "PEREZ",
        "nombre_completo": "CALDERON , JHON",
    },
}


@pytest.fixture
def cliente():
    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


def test_servicio_reniec_consulta_y_normaliza_los_datos():
    capturado = {}

    def pedir(url, headers=None, timeout=None):
        capturado["url"] = url
        capturado["headers"] = headers
        capturado["timeout"] = timeout
        return RespuestaFalsa(200, CUERPO_OK)

    servicio = ServicioReniec("token-secreto", timeout=12, cliente=pedir)
    datos = servicio.consultar("12345678")

    assert datos == {
        "numero_documento": "12345678",
        "nombres": "Jhon",
        "apellido_paterno": "Calderon",
        "apellido_materno": "Perez",
        "nombre_completo": "Jhon Calderon Perez",
    }
    assert capturado["url"].endswith("/dni/info/12345678")
    assert capturado["headers"]["Authorization"] == "Bearer token-secreto"
    assert capturado["timeout"] == 12


def test_servicio_reniec_rechaza_dni_con_formato_invalido():
    servicio = ServicioReniec("token")

    with pytest.raises(SolicitudInvalida, match="8 dígitos"):
        servicio.consultar("123")


def test_servicio_reniec_sin_token_indica_no_disponible():
    servicio = ServicioReniec("")

    with pytest.raises(NoDisponible):
        servicio.consultar("12345678")


def test_servicio_reniec_dni_inexistente_es_no_encontrado():
    servicio = ServicioReniec(
        "token", cliente=lambda *a, **k: RespuestaFalsa(404, {"success": False})
    )

    with pytest.raises(NoEncontrado):
        servicio.consultar("12345678")


def test_servicio_reniec_respuesta_sin_exito_es_no_encontrado():
    servicio = ServicioReniec(
        "token",
        cliente=lambda *a, **k: RespuestaFalsa(
            200, {"success": False, "data": None}
        ),
    )

    with pytest.raises(NoEncontrado):
        servicio.consultar("12345678")


def test_servicio_reniec_tiempo_agotado_es_error_de_dependencia():
    def pedir(*args, **kwargs):
        raise httpx.TimeoutException("agotado")

    servicio = ServicioReniec("token", cliente=pedir)

    with pytest.raises(ErrorDependencia, match="tardó demasiado"):
        servicio.consultar("12345678")


def test_servicio_reniec_error_de_red_es_error_de_dependencia():
    def pedir(*args, **kwargs):
        raise httpx.ConnectError("sin red")

    servicio = ServicioReniec("token", cliente=pedir)

    with pytest.raises(ErrorDependencia, match="conectar"):
        servicio.consultar("12345678")


def test_servicio_reniec_limita_las_consultas_excesivas():
    servicio = ServicioReniec(
        "token", cliente=lambda *a, **k: RespuestaFalsa(429, {})
    )

    with pytest.raises(ErrorDependencia, match="demasiadas consultas"):
        servicio.consultar("12345678")


def test_comprobante_dni_es_firmado_y_queda_atado_al_documento():
    comprobante = crear_comprobante_dni("12345678")

    assert comprobante_dni_valido(comprobante, "12345678")
    assert not comprobante_dni_valido(comprobante, "87654321")
    assert not comprobante_dni_valido("comprobante-falso", "12345678")
    assert not comprobante_dni_valido(None, "12345678")


def test_endpoint_consulta_dni_devuelve_los_datos(cliente):
    class ServicioFalso:
        def consultar(self, dni):
            return {
                "numero_documento": dni,
                "nombres": "Jhon",
                "apellido_paterno": "Calderon",
                "apellido_materno": "Perez",
                "nombre_completo": "Jhon Calderon Perez",
            }

    main.app.dependency_overrides[servicio_reniec] = lambda: ServicioFalso()

    respuesta = cliente.get("/api/autenticacion/consulta-dni/12345678")

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre_completo"] == "Jhon Calderon Perez"
    comprobante = respuesta.json()["comprobante_identidad"]
    assert comprobante_dni_valido(comprobante, "12345678")
    assert not comprobante_dni_valido(comprobante, "87654321")


def test_endpoint_consulta_dni_traduce_dni_inexistente(cliente):
    class ServicioFalso:
        def consultar(self, dni):
            raise NoEncontrado("No se encontró información para ese DNI")

    main.app.dependency_overrides[servicio_reniec] = lambda: ServicioFalso()

    respuesta = cliente.get("/api/autenticacion/consulta-dni/87654321")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "No se encontró información para ese DNI"


def test_endpoint_consulta_dni_valida_el_formato(cliente):
    respuesta = cliente.get("/api/autenticacion/consulta-dni/123")

    assert respuesta.status_code == 400
    assert "8 dígitos" in respuesta.json()["detail"]
