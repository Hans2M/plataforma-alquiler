"""Pruebas de disponibilidad de correo para el registro."""

import pytest
from fastapi.testclient import TestClient

import main
from api.dependencias import servicio_autenticacion
from esquemas.datos import RegistroBuscador
from pruebas.falsos import RepositorioAccesosFalso, RepositorioUsuariosFalso
from servicios.autenticacion import ServicioAutenticacion


def crear_servicio():
    return ServicioAutenticacion(
        RepositorioUsuariosFalso(),
        RepositorioAccesosFalso(),
        hasher=lambda clave: f"hash:{clave}",
        verificador=lambda clave, guardado: guardado == f"hash:{clave}",
        emisor_token=lambda uid: f"token-{uid}",
    )


def registrar(servicio, correo="ana@example.com"):
    return servicio.registrar(
        RegistroBuscador(
            nombre_completo="Ana Torres",
            correo=correo,
            contrasena="unaClaveSegura1",
            telefono="987654321",
            numero_documento="12345678",
        ),
        "buscador",
    )


@pytest.fixture
def api():
    servicio = crear_servicio()
    registrar(servicio)
    main.app.dependency_overrides[servicio_autenticacion] = lambda: servicio
    return servicio


@pytest.fixture
def cliente():
    with TestClient(main.app) as client:
        yield client
    main.app.dependency_overrides.clear()


def test_servicio_detecta_correo_registrado(api):
    assert api.correo_registrado("ANA@example.com") is True
    assert api.correo_registrado("nueva@example.com") is False


def test_api_correo_registrado_no_esta_disponible(cliente, api):
    respuesta = cliente.get(
        '/api/autenticacion/correo-disponible?correo=ana@example.com'
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["disponible"] is False
    assert "registrado" in respuesta.json()["mensaje"]


def test_api_correo_nuevo_esta_disponible(cliente, api):
    respuesta = cliente.get(
        '/api/autenticacion/correo-disponible?correo=nueva@example.com'
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["disponible"] is True
    assert respuesta.json()["correo"] == "nueva@example.com"


def test_api_correo_invalido_responde_422(cliente, api):
    respuesta = cliente.get(
        '/api/autenticacion/correo-disponible?correo=no-es-correo'
    )

    assert respuesta.status_code == 422
