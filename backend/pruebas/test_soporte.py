"""Pruebas del centro de soporte y de su bandeja administrativa."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

import main
from api.dependencias import servicio_soporte
from esquemas.datos import SoporteEntrada
from modelos.soporte_faq import SoporteFaq
from modelos.soporte_mensaje import SoporteMensaje
from modelos.usuario import Usuario
from seguridad.autenticacion import usuario_actual
from servicios.soporte import ServicioSoporte


class SoporteFalso:
    def __init__(self) -> None:
        self.items: dict[int, SoporteMensaje] = {}
        self.siguiente = 1
        self.faqs_guardadas: dict[int, SoporteFaq] = {}
        self.siguiente_faq = 1
        self.auditoria: list[dict] = []

    def registrar(self, mensaje: SoporteMensaje) -> None:
        mensaje.mensaje_id = self.siguiente
        mensaje.creado_en = datetime.now(timezone.utc)
        mensaje.actualizado_en = mensaje.creado_en
        self.items[mensaje.mensaje_id] = mensaje
        self.siguiente += 1

    def listar(self, estado, pagina, limite):
        items = list(self.items.values())
        if estado:
            items = [item for item in items if item.estado == estado]
        items.sort(key=lambda item: item.mensaje_id, reverse=True)
        return items[:limite], len(items)

    def por_id(self, mensaje_id):
        return self.items.get(mensaje_id)

    def actualizar(self, mensaje, campos):
        for clave, valor in campos.items():
            setattr(mensaje, clave, valor)
        mensaje.actualizado_en = datetime.now(timezone.utc)

    def registrar_auditoria(self, **datos):
        self.auditoria.append(datos)

    def faqs(self, incluir_inactivas=False):
        items = list(self.faqs_guardadas.values())
        if not incluir_inactivas:
            items = [faq for faq in items if faq.activo]
        return sorted(items, key=lambda faq: (faq.orden, faq.faq_id))

    def faq(self, faq_id):
        return self.faqs_guardadas.get(faq_id)

    def faq_por_clave(self, clave):
        return next(
            (faq for faq in self.faqs_guardadas.values() if faq.clave == clave),
            None,
        )

    def agregar_faq(self, faq):
        faq.faq_id = self.siguiente_faq
        faq.creado_en = datetime.now(timezone.utc)
        faq.actualizado_en = faq.creado_en
        self.faqs_guardadas[faq.faq_id] = faq
        self.siguiente_faq += 1

    def actualizar_faq(self, faq, campos):
        for clave, valor in campos.items():
            setattr(faq, clave, valor)
        faq.actualizado_en = datetime.now(timezone.utc)

    def contar_faqs(self):
        return len(self.faqs_guardadas)


def entrada(**cambios):
    base = {
        "nombre": "Ana Torres",
        "correo": "ana@example.com",
        "categoria": "cuenta",
        "asunto": "No puedo ingresar",
        "mensaje": "Olvidé mi contraseña y necesito recuperar mi cuenta.",
    }
    base.update(cambios)
    return SoporteEntrada(**base)


def admin(uid=1):
    return Usuario(
        usuario_id=uid,
        nombre_completo="Admin de prueba",
        correo="admin@example.com",
        clave_hash="hash",
        rol="administrador",
        estado_cuenta="verificada",
    )


@pytest.fixture
def servicio():
    return ServicioSoporte(SoporteFalso(), SoporteFalso())


def test_registrar_mensaje_genera_codigo_y_estado_nuevo(servicio):
    mensaje = servicio.registrar(entrada(), usuario_id=7)

    assert mensaje.mensaje_id == 1
    assert mensaje.estado == "nuevo"
    assert mensaje.usuario_id == 7


def test_listar_y_actualizar_con_auditoria(servicio):
    servicio.registrar(entrada())
    pagina = servicio.listar(None, 1, 10)
    assert pagina.total == 1

    actualizado = servicio.actualizar_estado(
        admin(), 1, "atendido", "Te enviamos las instrucciones."
    )

    assert actualizado.estado == "atendido"
    assert actualizado.respuesta.startswith("Te enviamos")


@pytest.fixture
def cliente():
    with TestClient(main.app) as client:
        yield client
    main.app.dependency_overrides.clear()


def test_api_soporte_publico_crea_ticket(cliente, servicio):
    main.app.dependency_overrides[servicio_soporte] = lambda: servicio

    respuesta = cliente.post(
        '/api/soporte/mensajes',
        json={
            "nombre": "Ana Torres",
            "correo": "ana@example.com",
            "categoria": "cuenta",
            "asunto": "No puedo ingresar",
            "mensaje": "Olvidé mi contraseña y necesito recuperar mi cuenta.",
        },
    )

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["codigo"] == "SOP-00001"
    assert datos["estado"] == "nuevo"


def test_api_soporte_rechaza_mensaje_corto(cliente, servicio):
    main.app.dependency_overrides[servicio_soporte] = lambda: servicio

    respuesta = cliente.post(
        '/api/soporte/mensajes',
        json={
            "nombre": "Ana",
            "correo": "ana@example.com",
            "categoria": "otro",
            "asunto": "Hola",
            "mensaje": "corto",
        },
    )

    assert respuesta.status_code == 422


def test_api_faqs_publicas_se_siembran_y_listan(cliente, servicio):
    main.app.dependency_overrides[servicio_soporte] = lambda: servicio

    respuesta = cliente.get('/api/soporte/faqs')

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert len(datos) >= 15
    assert any("AlojaRed" in faq["pregunta"] for faq in datos)
    assert all("palabras" in faq for faq in datos)


def test_api_admin_crud_faqs(cliente, servicio):
    main.app.dependency_overrides[servicio_soporte] = lambda: servicio
    main.app.dependency_overrides[usuario_actual] = lambda: admin()

    listado = cliente.get('/api/administracion/soporte/faqs')
    creada = cliente.post(
        '/api/administracion/soporte/faqs',
        json={
            "pregunta": "¿Cómo funciona el bot?",
            "respuesta": "Responde preguntas frecuentes configuradas por el equipo.",
            "categoria": "General",
            "palabras": ["bot", "asistente"],
            "orden": 5,
            "activo": True,
        },
    )
    assert listado.status_code == 200
    assert creada.status_code == 201
    faq_id = creada.json()["faq_id"]

    editada = cliente.patch(
        f'/api/administracion/soporte/faqs/{faq_id}',
        json={"activo": False, "orden": 9},
    )
    assert editada.status_code == 200
    assert editada.json()["activo"] is False

    eliminada = cliente.delete(f'/api/administracion/soporte/faqs/{faq_id}')
    assert eliminada.status_code == 204
    assert servicio.soporte.faq(faq_id).activo is False


def test_api_admin_lista_y_responde_soporte(cliente, servicio):
    servicio.registrar(entrada())
    main.app.dependency_overrides[servicio_soporte] = lambda: servicio
    main.app.dependency_overrides[usuario_actual] = lambda: admin()

    listado = cliente.get('/api/administracion/soporte')
    actualizado = cliente.patch(
        '/api/administracion/soporte/1',
        json={"estado": "atendido", "respuesta": "Caso resuelto."},
    )

    assert listado.status_code == 200
    assert listado.json()["total"] == 1
    assert listado.json()["items"][0]["codigo"] == "SOP-00001"
    assert actualizado.status_code == 200
    assert actualizado.json()["estado"] == "atendido"
