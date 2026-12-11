"""Pruebas de la Fase 3: panel de demanda del arrendador."""

from datetime import datetime, timezone
from decimal import Decimal

import pytest

from api.dependencias import servicio_alojamientos
from esquemas.datos import AlojamientoEntrada
from modelos.perfil_companero import PerfilCompanero
from modelos.usuario import Usuario
from pruebas.falsos import (
    RepositorioAlojamientosFalso,
    RepositorioCompanerosFalso,
    RepositorioDemandaFalso,
)
from seguridad.autenticacion import usuario_actual
from servicios.alojamientos import ServicioAlojamientos


def entrada(**cambios):
    base = {
        "titulo": "Habitación céntrica",
        "descripcion": "Habitación amoblada con escritorio",
        "precio": Decimal("450.00"),
        "direccion": "Av. Ejemplo 123",
        "distrito": "Tingo María",
        "tipo": "habitacion",
        "comodidad_ids": [1],
    }
    base.update(cambios)
    return AlojamientoEntrada(**base)


def perfil(uid, **cambios):
    base = {
        "buscador_id": uid,
        "presupuesto_min": Decimal("300.00"),
        "presupuesto_max": Decimal("600.00"),
        "estado": "activo",
    }
    base.update(cambios)
    return PerfilCompanero(**base)


@pytest.fixture
def entorno():
    alojamientos = RepositorioAlojamientosFalso()
    companeros = RepositorioCompanerosFalso()
    demanda = RepositorioDemandaFalso()
    servicio = ServicioAlojamientos(alojamientos, companeros, demanda)
    return servicio, alojamientos, companeros, demanda


@pytest.fixture
def cliente():
    from fastapi.testclient import TestClient

    import main

    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


def publicar(servicio, uid=5, **cambios):
    item = servicio.crear(uid, entrada(**cambios))
    servicio.alojamientos.items[item.alojamiento_id].fecha_publicacion = (
        datetime.now(timezone.utc)
    )
    return item


def test_registrar_vista_ignora_al_propietario_y_a_inactivas(entorno):
    servicio, _, _, demanda = entorno
    item = publicar(servicio)

    servicio.registrar_vista(item.alojamiento_id, usuario_id=5)
    assert demanda.eventos == []

    servicio.registrar_vista(item.alojamiento_id, usuario_id=1)
    assert [evento.tipo for evento in demanda.eventos] == ["vista"]

    servicio.desactivar(5, item.alojamiento_id)
    servicio.registrar_vista(item.alojamiento_id, usuario_id=1)
    assert len(demanda.eventos) == 1


def test_registrar_contacto_y_rechazar_el_propio(entorno):
    servicio, _, _, demanda = entorno
    item = publicar(servicio)

    servicio.registrar_contacto(1, item.alojamiento_id)

    assert [(e.tipo, e.usuario_id) for e in demanda.eventos] == [
        ("contacto", 1)
    ]

    with pytest.raises(Exception, match="propia"):
        servicio.registrar_contacto(5, item.alojamiento_id)


def test_panel_demanda_agrega_actividad_y_demanda_potencial(entorno):
    servicio, _, companeros, _ = entorno
    principal = publicar(
        servicio,
        titulo="Habitación para damas",
        precio=Decimal("450.00"),
        distrito_id=1,
        genero_aceptado="femenino",
        edad_min=18,
        edad_max=25,
        acepta_mascotas=True,
    )
    segunda = publicar(
        servicio,
        titulo="Suite céntrica",
        precio=Decimal("700.00"),
        distrito_id=1,
    )
    publicar(
        servicio,
        uid=6,
        titulo="Comparable",
        precio=Decimal("600.00"),
        distrito_id=1,
    )

    companeros.perfiles[1] = perfil(
        1, genero="femenino", edad=22, tiene_mascotas=True
    )
    companeros.perfiles[2] = perfil(
        2,
        genero="masculino",
        edad=30,
        presupuesto_max=Decimal("800.00"),
    )
    companeros.perfiles[3] = perfil(
        3, genero="femenino", edad=22, presupuesto_max=Decimal("400.00")
    )

    servicio.registrar_vista(principal.alojamiento_id, usuario_id=1)
    servicio.registrar_vista(principal.alojamiento_id, usuario_id=1)
    servicio.registrar_vista(principal.alojamiento_id, usuario_id=5)
    servicio.registrar_contacto(1, principal.alojamiento_id)

    panel = servicio.panel_demanda(5)

    assert panel.total_publicaciones == 2
    assert panel.publicaciones_activas == 2
    assert panel.total_vistas == 2
    assert panel.total_contactos == 1
    assert panel.total_vistas_recientes == 2
    assert panel.total_contactos_recientes == 1
    assert panel.total_buscadores_compatibles == 2

    fila = next(
        f for f in panel.publicaciones
        if f.alojamiento_id == principal.alojamiento_id
    )
    assert fila.vistas == 2
    assert fila.contactos == 1
    # Perfil 1 encaja; el perfil 3 no puede pagar y el 2 no cumple género.
    assert fila.buscadores_compatibles == 1
    # Otras publicaciones comparables en el distrito: 700 y 600.
    assert fila.precio_promedio_zona == Decimal("650.00")
    assert fila.ultima_actividad is not None

    segunda_fila = next(
        f for f in panel.publicaciones
        if f.alojamiento_id == segunda.alojamiento_id
    )
    # El perfil 2 puede pagar 700 y no tiene restricciones duras.
    assert segunda_fila.buscadores_compatibles == 1


def test_panel_sin_actividad_devuelve_ceros_reales(entorno):
    servicio, _, _, _ = entorno
    publicar(servicio)

    panel = servicio.panel_demanda(5)

    assert panel.total_vistas == 0
    assert panel.total_contactos == 0
    assert panel.total_buscadores_compatibles == 0
    assert panel.publicaciones[0].precio_promedio_zona is None


# --------------------------- API ---------------------------


@pytest.fixture
def api(entorno):
    import main

    servicio, _, companeros, _ = entorno
    item = publicar(servicio)
    companeros.perfiles[1] = perfil(1, genero="femenino", edad=22)

    main.app.dependency_overrides[servicio_alojamientos] = lambda: servicio
    return servicio, item


def _usuario(rol="arrendador", uid=5):
    return Usuario(
        usuario_id=uid,
        nombre_completo="Usuario de prueba",
        correo="usuario@example.com",
        clave_hash="hash",
        rol=rol,
        estado_cuenta="verificada",
    )


def test_api_panel_demanda_requiere_arrendador(cliente, api):
    import main

    main.app.dependency_overrides[usuario_actual] = lambda: _usuario("buscador", 1)

    respuesta = cliente.get("/api/alojamientos/mis-publicaciones/demanda")

    assert respuesta.status_code == 403


def test_api_panel_demanda_serializa_conteos(cliente, api):
    import main

    servicio, item = api
    servicio.registrar_vista(item.alojamiento_id, usuario_id=1)
    servicio.registrar_contacto(1, item.alojamiento_id)
    main.app.dependency_overrides[usuario_actual] = lambda: _usuario(
        "arrendador", 5
    )

    respuesta = cliente.get("/api/alojamientos/mis-publicaciones/demanda")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total_publicaciones"] == 1
    assert datos["total_vistas"] == 1
    assert datos["total_contactos"] == 1
    assert datos["publicaciones"][0]["precio_promedio_zona"] is None
    assert isinstance(datos["publicaciones"], list)


def test_api_contacto_registra_evento(cliente, api):
    import main

    servicio, item = api
    main.app.dependency_overrides[usuario_actual] = lambda: _usuario(
        "buscador", 1
    )

    respuesta = cliente.post(f"/api/alojamientos/{item.alojamiento_id}/contacto")

    assert respuesta.status_code == 204
    assert [e.tipo for e in servicio.demanda.eventos] == ["contacto"]


def test_api_detalle_publico_registra_vista(cliente, api):
    import main

    servicio, item = api

    respuesta = cliente.get(f"/api/alojamientos/{item.alojamiento_id}")

    assert respuesta.status_code == 200
    assert [(e.tipo, e.usuario_id) for e in servicio.demanda.eventos] == [
        ("vista", None)
    ]


def test_api_detalle_con_token_invalido_sigue_siendo_publico(cliente, api):
    import main

    servicio, item = api

    respuesta = cliente.get(
        f"/api/alojamientos/{item.alojamiento_id}",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert respuesta.status_code == 200
    assert servicio.demanda.eventos[-1].usuario_id is None
