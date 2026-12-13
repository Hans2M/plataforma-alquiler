from dominio.consultas import (
    DetalleAlojamientoAdmin,
    DetalleUsuarioAdmin,
    PaginaAdmin,
    ResumenAdmin,
)
from dominio.errores import Conflicto, NoEncontrado, ValidacionInvalida
from dominio.puertos import RepositorioAdministracion, RepositorioUsuarios
from esquemas.datos import AlojamientoAdminEditar, UsuarioAdminEditar
from modelos.usuario import Usuario


class ServicioAdministracion:
    """Casos de uso de supervisión de cuentas y publicaciones."""

    def __init__(
        self,
        usuarios: RepositorioUsuarios,
        admin: RepositorioAdministracion | None = None,
    ) -> None:
        self.usuarios = usuarios
        self.admin = admin

    def _panel(self) -> RepositorioAdministracion:
        if self.admin is None:
            raise RuntimeError("El repositorio administrativo no está configurado")
        return self.admin

    # ------------------------- Resumen -------------------------

    def resumen(self) -> ResumenAdmin:
        return self._panel().resumen()

    # ------------------------- Usuarios -------------------------

    def listar_usuarios(self, limite: int = 100) -> list[Usuario]:
        return self.usuarios.listar(limite)

    def usuarios_paginados(
        self,
        buscar: str | None,
        rol: str | None,
        estado: str | None,
        pagina: int,
        limite: int,
    ) -> PaginaAdmin:
        items, total = self._panel().usuarios(
            buscar, rol, estado, pagina, limite
        )
        return PaginaAdmin(items, total, pagina, limite)

    def detalle_usuario(self, uid: int) -> DetalleUsuarioAdmin:
        detalle = self._panel().detalle_usuario(uid)
        if detalle is None:
            raise NoEncontrado("Usuario no encontrado")
        return detalle

    def editar_usuario(
        self,
        admin: Usuario,
        uid: int,
        datos: UsuarioAdminEditar,
        ip: str | None = None,
    ) -> Usuario:
        detalle = self.detalle_usuario(uid)
        campos = datos.model_dump(exclude_unset=True)
        if not campos:
            raise ValidacionInvalida("No hay cambios para guardar")
        self._panel().actualizar_usuario(detalle.usuario, campos)
        self._auditar(
            admin,
            "editar_usuario",
            "usuario",
            uid,
            ", ".join(sorted(campos)),
            None,
            ip,
        )
        return detalle.usuario

    def cambiar_estado(
        self,
        admin: Usuario,
        uid: int,
        estado: str,
        motivo: str | None = None,
        ip: str | None = None,
    ) -> Usuario:
        objetivo = self.usuarios.por_id(uid)
        if objetivo is None:
            raise NoEncontrado("Usuario no encontrado")
        if objetivo.usuario_id == admin.usuario_id and estado == "suspendida":
            raise Conflicto("No puedes suspender tu propia cuenta")
        if objetivo.rol == "administrador" and estado == "suspendida":
            raise Conflicto("No se puede suspender a un administrador")
        anterior = objetivo.estado_cuenta
        objetivo.estado_cuenta = estado
        if self.admin is not None:
            self._auditar(
                admin,
                "cambiar_estado_cuenta",
                "usuario",
                uid,
                f"{anterior} -> {estado}",
                motivo,
                ip,
            )
        return objetivo

    # ---------------------- Alojamientos -----------------------

    def alojamientos_paginados(
        self,
        buscar: str | None,
        estado: str | None,
        tipo: str | None,
        arrendador_id: int | None,
        pagina: int,
        limite: int,
    ) -> PaginaAdmin:
        items, total = self._panel().alojamientos(
            buscar, estado, tipo, arrendador_id, pagina, limite
        )
        return PaginaAdmin(items, total, pagina, limite)

    def detalle_alojamiento(self, aid: int) -> DetalleAlojamientoAdmin:
        detalle = self._panel().detalle_alojamiento(aid)
        if detalle is None:
            raise NoEncontrado("Alojamiento no encontrado")
        return detalle

    def editar_alojamiento(
        self,
        admin: Usuario,
        aid: int,
        datos: AlojamientoAdminEditar,
        ip: str | None = None,
    ):
        detalle = self.detalle_alojamiento(aid)
        campos = datos.model_dump(exclude_unset=True)
        if not campos:
            raise ValidacionInvalida("No hay cambios para guardar")
        self._panel().actualizar_alojamiento(detalle.alojamiento, campos)
        self._auditar(
            admin,
            "editar_alojamiento",
            "alojamiento",
            aid,
            ", ".join(sorted(campos)),
            None,
            ip,
        )
        return detalle.alojamiento

    # ------------------------- Auditoria -------------------------

    def auditoria(
        self,
        pagina: int,
        limite: int,
        entidad: str | None = None,
        admin_id: int | None = None,
    ) -> PaginaAdmin:
        items, total = self._panel().auditoria(
            pagina, limite, entidad, admin_id
        )
        return PaginaAdmin(items, total, pagina, limite)

    def _auditar(
        self,
        admin: Usuario,
        accion: str,
        entidad: str,
        entidad_id: int | None,
        detalle: str | None,
        motivo: str | None,
        ip: str | None,
    ) -> None:
        self._panel().registrar_auditoria(
            admin_id=admin.usuario_id,
            accion=accion,
            entidad=entidad,
            entidad_id=entidad_id,
            detalle=detalle,
            motivo=motivo,
            ip=ip,
        )
