from dominio.consultas import PaginaAdmin
from dominio.errores import NoEncontrado
from dominio.puertos import RepositorioAdministracion, RepositorioSoporte
from esquemas.datos import SoporteEntrada
from modelos.soporte_mensaje import SoporteMensaje
from modelos.usuario import Usuario


class ServicioSoporte:
    """Recepción y seguimiento de consultas de soporte."""

    def __init__(
        self,
        soporte: RepositorioSoporte,
        admin: RepositorioAdministracion | None = None,
    ) -> None:
        self.soporte = soporte
        self.admin = admin

    def registrar(
        self, datos: SoporteEntrada, usuario_id: int | None = None
    ) -> SoporteMensaje:
        mensaje = SoporteMensaje(
            usuario_id=usuario_id,
            nombre=datos.nombre.strip(),
            correo=str(datos.correo).strip().lower(),
            categoria=datos.categoria,
            asunto=datos.asunto.strip(),
            mensaje=datos.mensaje.strip(),
            estado='nuevo',
        )
        self.soporte.registrar(mensaje)
        return mensaje

    def listar(
        self,
        estado: str | None,
        pagina: int,
        limite: int,
    ) -> PaginaAdmin:
        items, total = self.soporte.listar(estado, pagina, limite)
        return PaginaAdmin(items, total, pagina, limite)

    def detalle(self, mensaje_id: int) -> SoporteMensaje:
        mensaje = self.soporte.por_id(mensaje_id)
        if mensaje is None:
            raise NoEncontrado('Mensaje de soporte no encontrado')
        return mensaje

    def actualizar_estado(
        self,
        admin: Usuario,
        mensaje_id: int,
        estado: str,
        respuesta: str | None = None,
        ip: str | None = None,
    ) -> SoporteMensaje:
        mensaje = self.detalle(mensaje_id)
        mensaje.estado = estado
        if respuesta is not None:
            mensaje.respuesta = respuesta
        self.soporte.actualizar(mensaje, {})
        if self.admin is not None:
            self.admin.registrar_auditoria(
                admin_id=admin.usuario_id,
                accion='actualizar_soporte',
                entidad='soporte',
                entidad_id=mensaje_id,
                detalle=f'estado -> {estado}',
                motivo=None,
                ip=ip,
            )
        return mensaje
