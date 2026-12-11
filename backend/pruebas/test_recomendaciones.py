"""Pruebas de la Fase 2: recomendaciones personalizadas "Para ti"."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from api.dependencias import servicio_alojamientos
from dominio.recomendaciones import (
    OfertaPublicacion,
    PerfilDemanda,
    evaluar_publicacion,
)
from esquemas.datos import AlojamientoEntrada
from modelos.perfil_companero import PerfilCompanero
from modelos.usuario import Usuario
from pruebas.falsos import RepositorioAlojamientosFalso, RepositorioCompanerosFalso
from seguridad.autenticacion import usuario_actual
from servicios.alojamientos import ServicioAlojamientos


def oferta(**cambios):
    base = {
        "precio": Decimal("450.00"),
        "genero_aceptado": "indiferente",
        "publico_objetivo": "todos",
        "fecha_publicacion": datetime.now(timezone.utc) - timedelta(days=30),
    }
    base.update(cambios)
    return OfertaPublicacion(**base)


def demanda(**cambios):
    base = {
        "presupuesto_min": Decimal("300.00"),
        "presupuesto_max": Decimal("600.00"),
    }
    base.update(cambios)
    return PerfilDemanda(**base)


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


def perfil(uid=1, **cambios):
    base = {
        "buscador_id": uid,
        "presupuesto_min": Decimal("300.00"),
        "presupuesto_max": Decimal("600.00"),
        "estado": "activo",
    }
    base.update(cambios)
    return PerfilCompanero(**base)


# --------------------------- Dominio ---------------------------


def test_publicacion_ideal_alcanza_el_puntaje_maximo():
    evaluacion = evaluar_publicacion(
        demanda(
            genero="femenino",
            edad=22,
            distrito_id=1,
            ocupacion="estudiante",
            tiene_mascotas=True,
        ),
        oferta(
            precio=Decimal("450.00"),
            genero_aceptado="femenino",
            publico_objetivo="estudiantes",
            edad_min=18,
            edad_max=25,
            distrito_id=1,
            capacidad_max=2,
            acepta_mascotas=True,
            normas="No fumar dentro",
            comodidad_ids=(1,),
            fecha_publicacion=datetime.now(timezone.utc),
        ),
    )

    assert evaluacion.compatible is True
    assert evaluacion.puntaje == 100
    assert "Dentro de tu presupuesto" in evaluacion.motivos
    assert "En tu distrito" in evaluacion.motivos
    assert "Acepta mascotas" in evaluacion.motivos


def test_precio_sobre_el_presupuesto_penaliza_pero_no_excluye():
    evaluacion = evaluar_publicacion(
        demanda(), oferta(precio=Decimal("900.00"))
    )

    assert evaluacion.compatible is True
    assert evaluacion.puntaje < 50
    assert "Dentro de tu presupuesto" not in evaluacion.motivos


@pytest.mark.parametrize(
    "cambios",
    [
        {"genero_aceptado": "masculino"},
        {"edad_min": 30, "edad_max": 40},
        {"acepta_mascotas": False},
    ],
)
def test_incompatibilidades_duras_marcan_la_publicacion(cambios):
    evaluacion = evaluar_publicacion(
        demanda(genero="femenino", edad=22, tiene_mascotas=True),
        oferta(**cambios),
    )

    assert evaluacion.compatible is False


def test_sin_datos_personales_no_hay_exclusiones_duras():
    evaluacion = evaluar_publicacion(
        demanda(), oferta(genero_aceptado="masculino", edad_min=30, edad_max=40)
    )

    assert evaluacion.compatible is True


def test_publicacion_reciente_suma_frescura():
    reciente = evaluar_publicacion(
        demanda(),
        oferta(fecha_publicacion=datetime.now(timezone.utc)),
    ).puntaje
    antigua = evaluar_publicacion(
        demanda(),
        oferta(fecha_publicacion=datetime.now(timezone.utc) - timedelta(days=30)),
    ).puntaje

    assert reciente > antigua


# --------------------------- Servicio ---------------------------


@pytest.fixture
def entorno():
    alojamientos = RepositorioAlojamientosFalso()
    companeros = RepositorioCompanerosFalso()
    return ServicioAlojamientos(alojamientos, companeros), alojamientos, companeros


def test_sin_perfil_activo_devuelve_recientes_sin_personalizar(entorno):
    servicio, repositorio, companeros = entorno
    servicio.crear(5, entrada(titulo="Primera"))
    servicio.crear(5, entrada(titulo="Segunda"))
    repositorio.items[1].fecha_publicacion = datetime.now(timezone.utc)
    repositorio.items[2].fecha_publicacion = datetime.now(timezone.utc) - timedelta(days=10)

    resultado = servicio.recomendados(1)

    assert resultado.personalizado is False
    assert resultado.perfil_activo is False
    assert resultado.total_catalogo == 2
    assert [r.alojamiento.titulo for r in resultado.recomendaciones] == [
        "Primera",
        "Segunda",
    ]
    assert resultado.recomendaciones[0].puntaje == 0


def test_perfil_inactivo_tampoco_personaliza(entorno):
    servicio, _, companeros = entorno
    servicio.crear(5, entrada())
    companeros.perfiles[1] = perfil(1, estado="inactivo")

    resultado = servicio.recomendados(1)

    assert resultado.personalizado is False
    assert resultado.perfil_activo is False


def test_perfil_activo_excluye_incompatibilidades_y_ordena(entorno):
    servicio, repositorio, companeros = entorno
    companeros.perfiles[1] = perfil(
        1,
        genero="femenino",
        edad=22,
        distrito_id=1,
        ocupacion="estudiante",
        tiene_mascotas=True,
    )

    ideal = servicio.crear(
        5,
        entrada(
            titulo="Ideal",
            precio=Decimal("450.00"),
            distrito_id=1,
            genero_aceptado="femenino",
            publico_objetivo="estudiantes",
            edad_min=18,
            edad_max=25,
            capacidad_max=2,
            acepta_mascotas=True,
            normas="No fumar",
        ),
    )
    servicio.crear(
        5,
        entrada(titulo="Solo varones", precio=Decimal("350.00"), genero_aceptado="masculino"),
    )
    servicio.crear(
        5,
        entrada(titulo="Sin mascotas", precio=Decimal("350.00"), acepta_mascotas=False),
    )
    barata = servicio.crear(
        5,
        entrada(titulo="Barata", precio=Decimal("320.00"), comodidad_ids=[]),
    )

    ahora = datetime.now(timezone.utc)
    repositorio.items[ideal.alojamiento_id].fecha_publicacion = ahora
    repositorio.items[barata.alojamiento_id].fecha_publicacion = ahora

    resultado = servicio.recomendados(1)

    titulos = [r.alojamiento.titulo for r in resultado.recomendaciones]
    assert resultado.personalizado is True
    assert resultado.perfil_activo is True
    assert titulos == ["Ideal", "Barata"]
    assert resultado.recomendaciones[0].puntaje > resultado.recomendaciones[1].puntaje
    assert "Acepta mascotas" in resultado.recomendaciones[0].motivos


def test_limite_acota_las_recomendaciones_sin_ocultar_el_total(entorno):
    servicio, _, companeros = entorno
    companeros.perfiles[1] = perfil(1)
    for indice in range(5):
        servicio.crear(5, entrada(titulo=f"Publicación {indice}"))

    resultado = servicio.recomendados(1, limite=2)

    assert len(resultado.recomendaciones) == 2
    assert resultado.total_catalogo == 5


# --------------------------- API ---------------------------


@pytest.fixture
def cliente():
    from fastapi.testclient import TestClient

    import main

    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


@pytest.fixture
def api(entorno):
    import main

    servicio, _, companeros = entorno
    companeros.perfiles[1] = perfil(
        1,
        genero="femenino",
        edad=22,
        distrito_id=1,
        ocupacion="estudiante",
        tiene_mascotas=True,
    )
    servicio.crear(5, entrada(titulo="Ideal para ti", distrito_id=1))
    servicio.alojamientos.items[1].fecha_publicacion = datetime.now(timezone.utc)

    main.app.dependency_overrides[servicio_alojamientos] = lambda: servicio
    main.app.dependency_overrides[usuario_actual] = lambda: Usuario(
        usuario_id=1,
        nombre_completo="Buscador",
        correo="buscador@example.com",
        clave_hash="hash",
        rol="buscador",
        estado_cuenta="verificada",
    )
    return servicio


def test_api_recomendados_requiere_rol_buscador(cliente):
    class ServicioFalso:
        def recomendados(self, uid, limite):
            raise AssertionError("No debería ejecutarse")

    import main

    main.app.dependency_overrides[servicio_alojamientos] = lambda: ServicioFalso()
    main.app.dependency_overrides[usuario_actual] = lambda: Usuario(
        usuario_id=2,
        nombre_completo="Arrendador",
        correo="arrendador@example.com",
        clave_hash="hash",
        rol="arrendador",
        estado_cuenta="verificada",
    )

    respuesta = cliente.get("/api/alojamientos/recomendados")

    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "No autorizado para este rol"}


def test_api_recomendados_serializa_alojamiento_puntaje_y_motivos(cliente, api):
    respuesta = cliente.get("/api/alojamientos/recomendados?limite=5")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["personalizado"] is True
    assert datos["perfil_activo"] is True
    assert datos["total_catalogo"] == 1
    recomendacion = datos["recomendaciones"][0]
    assert recomendacion["alojamiento"]["titulo"] == "Ideal para ti"
    assert recomendacion["alojamiento"]["alojamiento_id"] == 1
    assert recomendacion["puntaje"] > 0
    assert isinstance(recomendacion["motivos"], list)
