"""Pruebas de la Fase 4: alertas de publicaciones compatibles."""

from datetime import datetime, timezone
from decimal import Decimal

import pytest

from api.dependencias import servicio_alojamientos
from dominio.errores import NoEncontrado
from esquemas.datos import AlojamientoEditar, AlojamientoEntrada
from modelos.perfil_companero import PerfilCompanero
from modelos.usuario import Usuario
from pruebas.falsos import (
    RepositorioAlertasFalso,
    RepositorioAlojamientosFalso,
    RepositorioCompanerosFalso,
    RepositorioDemandaFalso,
)
from seguridad.autenticacion import usuario_actual
from servicios.alojamientos import ServicioAlojamientos


def entrada(**cambios):
    base = {
        "titulo": "Habitación para damas",
        "descripcion": "Habitación amoblada y luminosa",
        "precio": Decimal("450.00"),
        "direccion": "Av. Ejemplo 123",
        "distrito": "Tingo María",
        "tipo": "habitacion",
        "genero_aceptado": "femenino",
        "edad_min": 18,
        "edad_max": 25,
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
        "genero": "femenino",
        "edad": 22,
    }
    base.update(cambios)
    return PerfilCompanero(**base)


@pytest.fixture
def entorno():
    alojamientos = RepositorioAlojamientosFalso()
    companeros = RepositorioCompanerosFalso()
    demanda = RepositorioDemandaFalso()
    alertas = RepositorioAlertasFalso()
    servicio = ServicioAlojamientos(
        alojamientos, companeros, demanda, alertas
    )
    return servicio, alojamientos, companeros, alertas


@pytest.fixture
def cliente():
    from fastapi.testclient import TestClient

    import main

    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


def test_crear_publicacion_genera_alertas_solo_a_compatibles(entorno):
    servicio, _, companeros, alertas = entorno
    companeros.perfiles[1] = perfil(1)
    companeros.perfiles[2] = perfil(2, genero="masculino", edad=30)
    companeros.perfiles[3] = perfil(3, presupuesto_max=Decimal("400.00"))
    companeros.perfiles[4] = perfil(4, estado="inactivo")

    publicacion = servicio.crear(5, entrada())

    registros = list(alertas.items.values())
    assert len(registros) == 1
    assert registros[0].buscador_id == 1
    assert registros[0].alojamiento_id == publicacion.alojamiento_id
    assert registros[0].puntaje > 0
    assert "Dentro de tu presupuesto" in registros[0].motivos


def test_publicacion_inactiva_no_genera_alertas(entorno):
    servicio, _, companeros, alertas = entorno
    companeros.perfiles[1] = perfil(1)

    servicio.crear(5, entrada(estado="inactivo"))

    assert alertas.items == {}


def test_editar_no_duplica_alerta_y_reactivar_solo_agrega_nuevas(entorno):
    servicio, _, companeros, alertas = entorno
    companeros.perfiles[1] = perfil(1)
    publicacion = servicio.crear(5, entrada())
    assert len(alertas.items) == 1

    servicio.modificar(
        5, publicacion.alojamiento_id, AlojamientoEditar(titulo="Otro título")
    )
    assert len(alertas.items) == 1

    # Un perfil que se crea después también recibe el aviso al reactivar.
    companeros.perfiles[2] = perfil(2)
    servicio.desactivar(5, publicacion.alojamiento_id)
    servicio.modificar(
        5, publicacion.alojamiento_id, AlojamientoEditar(estado="activo")
    )

    assert sorted(alerta.buscador_id for alerta in alertas.items.values()) == [
        1,
        2,
    ]


def test_alertas_buscador_cuenta_y_marca_como_leidas(entorno):
    servicio, _, companeros, alertas = entorno
    companeros.perfiles[1] = perfil(1)
    servicio.crear(5, entrada(titulo="Primera"))
    servicio.crear(5, entrada(titulo="Segunda", precio=Decimal("500.00")))

    listado = servicio.alertas_buscador(1)

    assert listado.total == 2
    assert listado.no_leidas == 2
    assert len(listado.items) == 2
    assert listado.items[0].alojamiento.titulo in {"Primera", "Segunda"}
    assert isinstance(listado.items[0].motivos, tuple)

    primera = listado.items[0]
    restantes = servicio.marcar_alerta(1, primera.alerta_id)

    assert restantes == 1
    assert alertas.items[primera.alerta_id].leida is True

    marcadas = servicio.marcar_todas_alertas(1)

    assert marcadas == 1
    assert servicio.alertas_buscador(1).no_leidas == 0


def test_marcar_alerta_ajena_o_inexistente_falla(entorno):
    servicio, _, companeros, _ = entorno
    companeros.perfiles[1] = perfil(1)
    servicio.crear(5, entrada())
    alerta_id = next(iter(servicio.alertas.items))

    with pytest.raises(NoEncontrado, match="Alerta"):
        servicio.marcar_alerta(2, alerta_id)

    with pytest.raises(NoEncontrado, match="Alerta"):
        servicio.marcar_alerta(1, 999)


# --------------------------- API ---------------------------


@pytest.fixture
def api(entorno):
    import main

    servicio, _, companeros, _ = entorno
    companeros.perfiles[1] = perfil(1)
    publicacion = servicio.crear(5, entrada())
    servicio.alojamientos.items[
        publicacion.alojamiento_id
    ].fecha_publicacion = datetime.now(timezone.utc)
    main.app.dependency_overrides[servicio_alojamientos] = lambda: servicio
    return servicio


def _usuario(rol="buscador", uid=1):
    return Usuario(
        usuario_id=uid,
        nombre_completo="Usuario de prueba",
        correo="usuario@example.com",
        clave_hash="hash",
        rol=rol,
        estado_cuenta="verificada",
    )


def test_api_alertas_requiere_buscador(cliente, api):
    import main

    main.app.dependency_overrides[usuario_actual] = lambda: _usuario(
        "arrendador", 5
    )

    respuesta = cliente.get("/api/alojamientos/alertas")

    assert respuesta.status_code == 403


def test_api_alertas_serializa_publicacion_y_motivos(cliente, api):
    import main

    main.app.dependency_overrides[usuario_actual] = lambda: _usuario(
        "buscador", 1
    )

    respuesta = cliente.get("/api/alojamientos/alertas")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 1
    assert datos["no_leidas"] == 1
    alerta = datos["items"][0]
    assert alerta["alojamiento"]["titulo"] == "Habitación para damas"
    assert alerta["leida"] is False
    assert isinstance(alerta["motivos"], list)


def test_api_marcar_alerta_y_todas(cliente, api):
    import main

    main.app.dependency_overrides[usuario_actual] = lambda: _usuario(
        "buscador", 1
    )
    alerta_id = next(iter(api.alertas.items))

    una = cliente.post(f"/api/alojamientos/alertas/{alerta_id}/leida")
    todas = cliente.post("/api/alojamientos/alertas/leidas")

    assert una.status_code == 200
    assert una.json() == {"marcada": True, "no_leidas": 0}
    assert todas.status_code == 200
    assert todas.json()["no_leidas"] == 0
