"""Pruebas del panel administrativo y de los reportes."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import main
from api.dependencias import servicio_administracion, servicio_reportes
from dominio.consultas import (
    DetalleUsuarioAdmin,
    ReporteAdmin,
    ResumenAdmin,
)
from dominio.errores import Conflicto
from esquemas.datos import UsuarioAdminEditar
from modelos.usuario import Usuario
from pruebas.falsos import RepositorioUsuariosFalso
from seguridad.autenticacion import usuario_actual
from servicios.administracion import ServicioAdministracion
from servicios.reportes import ServicioReportes


class AdminFalso:
    """Doble mínimo del repositorio administrativo."""

    def __init__(self, usuarios: list[Usuario] | None = None) -> None:
        self._usuarios = usuarios or []
        self.auditoria: list[dict] = []

    def resumen(self):
        return ResumenAdmin(
            usuarios_total=10,
            buscadores=6,
            arrendadores=3,
            administradores=1,
            cuentas_pendientes=2,
            alojamientos_total=5,
            alojamientos_activos=4,
            vistas=30,
            contactos=5,
        )

    def usuarios(self, buscar, rol, estado, pagina, limite):
        filtrados = self._usuarios
        if rol:
            filtrados = [u for u in filtrados if u.rol == rol]
        return filtrados[:limite], len(filtrados)

    def detalle_usuario(self, uid):
        for usuario in self._usuarios:
            if usuario.usuario_id == uid:
                return DetalleUsuarioAdmin(
                    usuario=usuario, alojamientos=1, favoritos=2
                )
        return None

    def actualizar_usuario(self, usuario, campos):
        for clave, valor in campos.items():
            setattr(usuario, clave, valor)

    def alojamientos(self, *args):
        return [], 0

    def detalle_alojamiento(self, aid):
        return None

    def actualizar_alojamiento(self, alojamiento, campos):
        for clave, valor in campos.items():
            setattr(alojamiento, clave, valor)

    def reporte(self, tipo, desde, hasta):
        return ReporteAdmin(
            tipo=tipo,
            titulo="Reporte de prueba",
            periodo="01/01/2026 - 31/01/2026",
            columnas=("Columna", "Total"),
            filas=(("A", 3), ("B", 2)),
            resumen=(("Total", 5),),
        )

    def auditoria(self, pagina, limite, entidad, admin_id):
        return [], 0

    def registrar_auditoria(
        self,
        admin_id,
        accion,
        entidad,
        entidad_id=None,
        detalle=None,
        motivo=None,
        ip=None,
    ):
        self.auditoria.append(
            {
                "admin_id": admin_id,
                "accion": accion,
                "entidad": entidad,
                "entidad_id": entidad_id,
                "detalle": detalle,
                "motivo": motivo,
                "ip": ip,
            }
        )


def usuario(uid=1, rol="administrador"):
    return Usuario(
        usuario_id=uid,
        nombre_completo="Admin de prueba",
        correo=f"admin{uid}@example.com",
        clave_hash="hash",
        rol=rol,
        estado_cuenta="verificada",
        fecha_registro=datetime.now(timezone.utc),
    )


def test_resumen_usa_el_repositorio_administrativo():
    servicio = ServicioAdministracion(
        RepositorioUsuariosFalso(), AdminFalso()
    )

    resumen = servicio.resumen()

    assert resumen.usuarios_total == 10
    assert resumen.alojamientos_activos == 4
    assert resumen.vistas == 30


def test_editar_usuario_registra_auditoria():
    usuarios = RepositorioUsuariosFalso()
    objetivo = usuario(2, "buscador")
    usuarios.agregar(objetivo)
    admin_repo = AdminFalso([objetivo])
    servicio = ServicioAdministracion(usuarios, admin_repo)
    admin = usuario(1)

    actualizado = servicio.editar_usuario(
        admin,
        objetivo.usuario_id,
        UsuarioAdminEditar(nombre_completo="Nombre nuevo"),
        ip="127.0.0.1",
    )

    assert actualizado.nombre_completo == "Nombre nuevo"
    assert admin_repo.auditoria[-1]["accion"] == "editar_usuario"
    assert admin_repo.auditoria[-1]["ip"] == "127.0.0.1"


def test_cambiar_estado_registra_motivo():
    usuarios = RepositorioUsuariosFalso()
    objetivo = usuario(2, "buscador")
    usuarios.agregar(objetivo)
    admin_repo = AdminFalso([objetivo])
    servicio = ServicioAdministracion(usuarios, admin_repo)

    servicio.cambiar_estado(
        usuario(1), objetivo.usuario_id, "suspendida", "Incumplimiento"
    )

    assert objetivo.estado_cuenta == "suspendida"
    assert admin_repo.auditoria[-1]["motivo"] == "Incumplimiento"


def test_no_se_puede_suspender_a_otro_administrador():
    usuarios = RepositorioUsuariosFalso()
    otro_admin = usuario(2, "administrador")
    usuarios.agregar(otro_admin)
    servicio = ServicioAdministracion(usuarios, AdminFalso([otro_admin]))

    with pytest.raises(Conflicto, match="administrador"):
        servicio.cambiar_estado(usuario(1), 2, "suspendida")


def test_reporte_csv_y_pdf_reutilizan_la_misma_tabla():
    servicio = ServicioReportes(AdminFalso())
    desde = datetime.now(timezone.utc) - timedelta(days=7)
    hasta = datetime.now(timezone.utc)
    reporte = servicio.generar("oferta", desde, hasta)

    csv = servicio.csv(reporte)
    pdf = servicio.pdf(reporte)

    assert csv.startswith(b"\xef\xbb\xbf")
    assert "Columna;Total" in csv.decode("utf-8-sig")
    assert pdf.startswith(b"%PDF")


@pytest.fixture
def cliente():
    with TestClient(main.app) as client:
        yield client
    main.app.dependency_overrides.clear()


def test_api_resumen_requiere_administrador(cliente):
    main.app.dependency_overrides[usuario_actual] = lambda: usuario(9, "buscador")

    respuesta = cliente.get('/api/administracion/resumen')

    assert respuesta.status_code == 403


def test_api_resumen_y_reporte_csv(cliente):
    admin_repo = AdminFalso()
    servicio = ServicioAdministracion(RepositorioUsuariosFalso(), admin_repo)
    reportes = ServicioReportes(admin_repo)
    main.app.dependency_overrides[usuario_actual] = lambda: usuario(1)
    main.app.dependency_overrides[servicio_administracion] = lambda: servicio
    main.app.dependency_overrides[servicio_reportes] = lambda: reportes

    resumen = cliente.get('/api/administracion/resumen')
    csv = cliente.get('/api/administracion/reportes/oferta/csv')

    assert resumen.status_code == 200
    assert resumen.json()["usuarios_total"] == 10
    assert csv.status_code == 200
    assert csv.headers["content-type"].startswith("text/csv")
    assert "Columna;Total" in csv.content.decode("utf-8-sig")


def test_api_usuarios_paginados(cliente):
    objetivo = usuario(2, "buscador")
    admin_repo = AdminFalso([objetivo])
    servicio = ServicioAdministracion(RepositorioUsuariosFalso(), admin_repo)
    main.app.dependency_overrides[usuario_actual] = lambda: usuario(1)
    main.app.dependency_overrides[servicio_administracion] = lambda: servicio

    respuesta = cliente.get('/api/administracion/usuarios/buscar?limite=5')

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 1
    assert datos["items"][0]["correo"] == "admin2@example.com"
