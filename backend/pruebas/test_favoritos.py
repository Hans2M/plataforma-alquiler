"""Pruebas del catálogo paginado y de los favoritos de usuario."""

from datetime import datetime, timezone
from decimal import Decimal

import pytest

from api.dependencias import servicio_alojamientos
from dominio.errores import NoEncontrado
from esquemas.datos import AlojamientoEntrada
from modelos.usuario import Usuario
from pruebas.falsos import RepositorioAlojamientosFalso
from seguridad.autenticacion import usuario_actual
from servicios.alojamientos import ServicioAlojamientos


def entrada(**cambios):
    base = {
        "titulo": "Habitación amoblada",
        "descripcion": "Habitación con baño propio y buena iluminación",
        "precio": Decimal("450.00"),
        "direccion": "Av. Ejemplo 123",
        "distrito": "Tingo María",
        "tipo": "habitacion",
        "comodidad_ids": [],
    }
    base.update(cambios)
    return AlojamientoEntrada(**base)


@pytest.fixture
def servicio():
    return ServicioAlojamientos(RepositorioAlojamientosFalso())


def _publicar(servicio, **cambios):
    publicacion = servicio.crear(1, entrada(**cambios))
    publicacion.fecha_publicacion = datetime.now(timezone.utc)
    return publicacion


# --------------------------- Servicio ---------------------------


def test_catalogo_paginado_informa_total_y_hay_mas(servicio):
    for indice in range(5):
        _publicar(servicio, titulo=f"Cuarto {indice}")

    primera = servicio.buscar_paginado(None, None, None, None, 1, 2)
    ultima = servicio.buscar_paginado(None, None, None, None, 3, 2)

    assert primera.total == 5
    assert len(primera.items) == 2
    assert primera.hay_mas is True
    assert ultima.total == 5
    assert len(ultima.items) == 1
    assert ultima.hay_mas is False


def test_favoritos_agrega_quita_y_lista(servicio):
    primera = _publicar(servicio)
    segunda = _publicar(servicio, titulo="Departamento céntrico")

    servicio.agregar_favorito(2, primera.alojamiento_id)
    servicio.agregar_favorito(2, segunda.alojamiento_id)
    # Es idempotente: guardar dos veces no duplica.
    servicio.agregar_favorito(2, primera.alojamiento_id)

    assert set(servicio.favoritos_ids(2)) == {
        primera.alojamiento_id,
        segunda.alojamiento_id,
    }
    assert len(servicio.favoritos(2)) == 2

    servicio.quitar_favorito(2, primera.alojamiento_id)

    assert servicio.favoritos_ids(2) == [segunda.alojamiento_id]
    assert [a.alojamiento_id for a in servicio.favoritos(2)] == [
        segunda.alojamiento_id
    ]


def test_favorito_de_publicacion_inexistente(servicio):
    with pytest.raises(NoEncontrado, match="Alojamiento"):
        servicio.agregar_favorito(2, 999)


# --------------------------- API ---------------------------


@pytest.fixture
def cliente():
    from fastapi.testclient import TestClient

    import main

    with TestClient(main.app) as client:
        yield client
    main.app.dependency_overrides.clear()


@pytest.fixture
def api(servicio):
    import main

    for indice in range(5):
        _publicar(servicio, titulo=f"Cuarto {indice}")
    main.app.dependency_overrides[servicio_alojamientos] = lambda: servicio
    main.app.dependency_overrides[usuario_actual] = lambda: Usuario(
        usuario_id=2,
        nombre_completo="Buscador de prueba",
        correo="buscador@example.com",
        clave_hash="hash",
        rol="buscador",
        estado_cuenta="verificada",
    )
    return servicio


def test_api_catalogo_paginado(cliente, api):
    respuesta = cliente.get('/api/alojamientos/catalogo?pagina=1&limite=2')

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 5
    assert datos["pagina"] == 1
    assert datos["limite"] == 2
    assert datos["hay_mas"] is True
    assert len(datos["items"]) == 2


def test_api_favoritos_guardar_listar_y_quitar(cliente, api):
    alojamiento_id = next(iter(api.alojamientos.items))

    guardado = cliente.post(f'/api/alojamientos/{alojamiento_id}/favorito')
    ids = cliente.get('/api/alojamientos/favoritos/ids')
    listado = cliente.get('/api/alojamientos/favoritos')

    assert guardado.status_code == 204
    assert ids.status_code == 200
    assert ids.json() == {"ids": [alojamiento_id]}
    assert listado.status_code == 200
    assert len(listado.json()) == 1
    assert listado.json()[0]["alojamiento_id"] == alojamiento_id

    quitado = cliente.delete(f'/api/alojamientos/{alojamiento_id}/favorito')
    assert quitado.status_code == 204
    assert cliente.get('/api/alojamientos/favoritos/ids').json() == {"ids": []}


def test_api_favorito_inexistente_responde_404(cliente, api):
    respuesta = cliente.post('/api/alojamientos/999/favorito')

    assert respuesta.status_code == 404
