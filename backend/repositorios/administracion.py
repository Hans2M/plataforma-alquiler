from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from dominio.consultas import (
    DetalleAlojamientoAdmin,
    DetalleUsuarioAdmin,
    ReporteAdmin,
    ResumenAdmin,
)
from dominio.errores import ValidacionInvalida
from modelos.alerta_alojamiento import AlertaAlojamiento
from modelos.alojamiento import Alojamiento, ImagenAlojamiento
from modelos.auditoria_admin import AuditoriaAdmin
from modelos.evento_alojamiento import EventoAlojamiento
from modelos.favorito import Favorito
from modelos.registro_acceso import RegistroAcceso
from modelos.usuario import Usuario
from modelos.verificacion_identidad import VerificacionIdentidad


class RepositorioAdministracionSQLAlchemy:
    """Consultas del panel administrativo sobre PostgreSQL."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # ------------------------- Resumen -------------------------

    def resumen(self) -> ResumenAdmin:
        ahora = datetime.now(timezone.utc)
        roles = dict(
            self.db.execute(
                select(Usuario.rol, func.count()).group_by(Usuario.rol)
            ).all()
        )
        estados = dict(
            self.db.execute(
                select(Usuario.estado_cuenta, func.count()).group_by(
                    Usuario.estado_cuenta
                )
            ).all()
        )
        eventos = dict(
            self.db.execute(
                select(EventoAlojamiento.tipo, func.count()).group_by(
                    EventoAlojamiento.tipo
                )
            ).all()
        )
        alojamientos = dict(
            self.db.execute(
                select(Alojamiento.estado, func.count()).group_by(
                    Alojamiento.estado
                )
            ).all()
        )
        return ResumenAdmin(
            usuarios_total=sum(roles.values()),
            buscadores=int(roles.get("buscador", 0)),
            arrendadores=int(roles.get("arrendador", 0)),
            administradores=int(roles.get("administrador", 0)),
            cuentas_pendientes=int(estados.get("pendiente", 0)),
            cuentas_suspendidas=int(estados.get("suspendida", 0)),
            usuarios_verificados=int(estados.get("verificada", 0)),
            alojamientos_total=sum(alojamientos.values()),
            alojamientos_activos=int(alojamientos.get("activo", 0)),
            alojamientos_inactivos=int(alojamientos.get("inactivo", 0)),
            alojamientos_alquilados=int(alojamientos.get("alquilado", 0)),
            alojamientos_destacados=int(
                self.db.scalar(
                    select(func.count()).select_from(Alojamiento).where(
                        Alojamiento.destacado.is_(True)
                    )
                )
                or 0
            ),
            vistas=int(eventos.get("vista", 0)),
            contactos=int(eventos.get("contacto", 0)),
            favoritos=int(
                self.db.scalar(select(func.count()).select_from(Favorito)) or 0
            ),
            alertas=int(
                self.db.scalar(
                    select(func.count()).select_from(AlertaAlojamiento)
                )
                or 0
            ),
            verificaciones_pendientes=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(VerificacionIdentidad)
                    .where(VerificacionIdentidad.estado == "pendiente")
                )
                or 0
            ),
            accesos_24h=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(RegistroAcceso)
                    .where(
                        RegistroAcceso.fecha_hora
                        >= ahora - timedelta(hours=24)
                    )
                )
                or 0
            ),
            registros_30d=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(Usuario)
                    .where(
                        Usuario.fecha_registro
                        >= ahora - timedelta(days=30)
                    )
                )
                or 0
            ),
        )

    # ------------------------- Usuarios -------------------------

    def usuarios(
        self,
        buscar: str | None,
        rol: str | None,
        estado: str | None,
        pagina: int,
        limite: int,
    ) -> tuple[list[Usuario], int]:
        stmt = select(Usuario)
        if buscar:
            termino = f"%{buscar.strip()}%"
            stmt = stmt.where(
                or_(
                    Usuario.nombre_completo.ilike(termino),
                    Usuario.correo.ilike(termino),
                    Usuario.numero_documento.ilike(termino),
                )
            )
        if rol:
            stmt = stmt.where(Usuario.rol == rol)
        if estado:
            stmt = stmt.where(Usuario.estado_cuenta == estado)
        total = int(
            self.db.scalar(select(func.count()).select_from(stmt.subquery()))
            or 0
        )
        items = list(
            self.db.scalars(
                stmt.order_by(
                    Usuario.fecha_registro.desc(), Usuario.usuario_id.desc()
                )
                .offset((pagina - 1) * limite)
                .limit(limite)
            )
        )
        return items, total

    def detalle_usuario(self, uid: int) -> DetalleUsuarioAdmin | None:
        usuario = self.db.get(Usuario, uid)
        if usuario is None:
            return None
        return DetalleUsuarioAdmin(
            usuario=usuario,
            alojamientos=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(Alojamiento)
                    .where(Alojamiento.arrendador_id == uid)
                )
                or 0
            ),
            favoritos=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(Favorito)
                    .where(Favorito.usuario_id == uid)
                )
                or 0
            ),
            alertas=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(AlertaAlojamiento)
                    .where(AlertaAlojamiento.buscador_id == uid)
                )
                or 0
            ),
            accesos=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(RegistroAcceso)
                    .where(RegistroAcceso.usuario_id == uid)
                )
                or 0
            ),
            ultimo_acceso=self.db.scalar(
                select(func.max(RegistroAcceso.fecha_hora)).where(
                    RegistroAcceso.usuario_id == uid
                )
            ),
            verificaciones=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(VerificacionIdentidad)
                    .where(VerificacionIdentidad.usuario_id == uid)
                )
                or 0
            ),
        )

    def actualizar_usuario(self, usuario: Usuario, campos: dict) -> None:
        for clave, valor in campos.items():
            setattr(usuario, clave, valor)
        self.db.flush()

    # ---------------------- Alojamientos -----------------------

    def alojamientos(
        self,
        buscar: str | None,
        estado: str | None,
        tipo: str | None,
        arrendador_id: int | None,
        pagina: int,
        limite: int,
    ) -> tuple[list[Alojamiento], int]:
        stmt = select(Alojamiento)
        if buscar:
            termino = f"%{buscar.strip()}%"
            stmt = stmt.where(
                or_(
                    Alojamiento.titulo.ilike(termino),
                    Alojamiento.distrito.ilike(termino),
                    Alojamiento.direccion.ilike(termino),
                )
            )
        if estado:
            stmt = stmt.where(Alojamiento.estado == estado)
        if tipo:
            stmt = stmt.where(Alojamiento.tipo == tipo)
        if arrendador_id is not None:
            stmt = stmt.where(Alojamiento.arrendador_id == arrendador_id)
        total = int(
            self.db.scalar(select(func.count()).select_from(stmt.subquery()))
            or 0
        )
        items = list(
            self.db.scalars(
                stmt.order_by(
                    Alojamiento.fecha_publicacion.desc(),
                    Alojamiento.alojamiento_id.desc(),
                )
                .offset((pagina - 1) * limite)
                .limit(limite)
            )
        )
        return items, total

    def detalle_alojamiento(
        self, alojamiento_id: int
    ) -> DetalleAlojamientoAdmin | None:
        alojamiento = self.db.get(Alojamiento, alojamiento_id)
        if alojamiento is None:
            return None
        eventos = dict(
            self.db.execute(
                select(EventoAlojamiento.tipo, func.count())
                .where(EventoAlojamiento.alojamiento_id == alojamiento_id)
                .group_by(EventoAlojamiento.tipo)
            ).all()
        )
        return DetalleAlojamientoAdmin(
            alojamiento=alojamiento,
            vistas=int(eventos.get("vista", 0)),
            contactos=int(eventos.get("contacto", 0)),
            favoritos=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(Favorito)
                    .where(Favorito.alojamiento_id == alojamiento_id)
                )
                or 0
            ),
            imagenes=int(
                self.db.scalar(
                    select(func.count())
                    .select_from(ImagenAlojamiento)
                    .where(
                        ImagenAlojamiento.alojamiento_id == alojamiento_id
                    )
                )
                or 0
            ),
        )

    def actualizar_alojamiento(
        self, alojamiento: Alojamiento, campos: dict
    ) -> None:
        for clave, valor in campos.items():
            setattr(alojamiento, clave, valor)
        self.db.flush()

    # ------------------------- Reportes -------------------------

    def reporte(
        self, tipo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        generadores = {
            "oferta": self._reporte_oferta,
            "demanda": self._reporte_demanda,
            "usuarios": self._reporte_usuarios,
            "actividad": self._reporte_actividad,
        }
        generador = generadores.get(tipo)
        if generador is None:
            raise ValidacionInvalida("Tipo de reporte no válido")
        periodo = f"{desde:%d/%m/%Y} - {hasta:%d/%m/%Y}"
        return generador(periodo, desde, hasta)

    def _reporte_oferta(
        self, periodo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        filas = self.db.execute(
            select(
                Alojamiento.tipo,
                Alojamiento.estado,
                func.count(),
                func.avg(Alojamiento.precio),
                func.min(Alojamiento.precio),
                func.max(Alojamiento.precio),
            )
            .where(Alojamiento.fecha_publicacion.between(desde, hasta))
            .group_by(Alojamiento.tipo, Alojamiento.estado)
            .order_by(func.count().desc(), Alojamiento.tipo.asc())
        ).all()
        datos = tuple(
            (
                tipo or "sin tipo",
                estado,
                int(total),
                self._dinero(promedio),
                self._dinero(minimo),
                self._dinero(maximo),
            )
            for tipo, estado, total, promedio, minimo, maximo in filas
        )
        publicaciones = sum(int(fila[2]) for fila in datos)
        return ReporteAdmin(
            tipo="oferta",
            titulo="Reporte de oferta de alojamientos",
            periodo=periodo,
            columnas=(
                "Tipo",
                "Estado",
                "Publicaciones",
                "Precio promedio",
                "Precio mínimo",
                "Precio máximo",
            ),
            filas=datos,
            resumen=(
                ("Publicaciones en el periodo", publicaciones),
                ("Combinaciones tipo-estado", len(datos)),
            ),
        )

    def _reporte_demanda(
        self, periodo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        actividad = (
            select(
                EventoAlojamiento.alojamiento_id.label("alojamiento_id"),
                func.sum(
                    case((EventoAlojamiento.tipo == "vista", 1), else_=0)
                ).label("vistas"),
                func.sum(
                    case((EventoAlojamiento.tipo == "contacto", 1), else_=0)
                ).label("contactos"),
            )
            .where(EventoAlojamiento.fecha_hora.between(desde, hasta))
            .group_by(EventoAlojamiento.alojamiento_id)
            .subquery()
        )
        filas = self.db.execute(
            select(
                Alojamiento.alojamiento_id,
                Alojamiento.titulo,
                Alojamiento.distrito,
                func.coalesce(actividad.c.vistas, 0),
                func.coalesce(actividad.c.contactos, 0),
            )
            .outerjoin(
                actividad,
                actividad.c.alojamiento_id == Alojamiento.alojamiento_id,
            )
            .order_by(
                func.coalesce(actividad.c.contactos, 0).desc(),
                func.coalesce(actividad.c.vistas, 0).desc(),
                Alojamiento.titulo.asc(),
            )
            .limit(50)
        ).all()
        datos = []
        total_vistas = 0
        total_contactos = 0
        for aid, titulo, distrito, vistas, contactos in filas:
            vistas = int(vistas or 0)
            contactos = int(contactos or 0)
            total_vistas += vistas
            total_contactos += contactos
            conversion = (
                round(contactos * 100 / vistas, 1) if vistas else 0.0
            )
            datos.append(
                (titulo, distrito, vistas, contactos, conversion)
            )
        return ReporteAdmin(
            tipo="demanda",
            titulo="Reporte de demanda y conversión",
            periodo=periodo,
            columnas=(
                "Publicación",
                "Distrito",
                "Vistas",
                "Contactos",
                "Conversión %",
            ),
            filas=tuple(datos),
            resumen=(
                ("Vistas del periodo", total_vistas),
                ("Contactos del periodo", total_contactos),
                (
                    "Conversión global %",
                    round(total_contactos * 100 / total_vistas, 1)
                    if total_vistas
                    else 0.0,
                ),
            ),
        )

    def _reporte_usuarios(
        self, periodo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        filas = self.db.execute(
            select(Usuario.rol, Usuario.estado_cuenta, func.count())
            .group_by(Usuario.rol, Usuario.estado_cuenta)
            .order_by(Usuario.rol.asc(), Usuario.estado_cuenta.asc())
        ).all()
        datos = tuple(
            (rol, estado, int(total)) for rol, estado, total in filas
        )
        nuevos = int(
            self.db.scalar(
                select(func.count())
                .select_from(Usuario)
                .where(Usuario.fecha_registro.between(desde, hasta))
            )
            or 0
        )
        return ReporteAdmin(
            tipo="usuarios",
            titulo="Reporte de usuarios por rol y estado",
            periodo=periodo,
            columnas=("Rol", "Estado", "Usuarios"),
            filas=datos,
            resumen=(
                ("Usuarios totales", sum(fila[2] for fila in datos)),
                ("Registros en el periodo", nuevos),
            ),
        )

    def _reporte_actividad(
        self, periodo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        filas = self.db.execute(
            select(RegistroAcceso.accion, func.count())
            .where(RegistroAcceso.fecha_hora.between(desde, hasta))
            .group_by(RegistroAcceso.accion)
            .order_by(func.count().desc())
        ).all()
        datos = tuple((accion, int(total)) for accion, total in filas)
        activos = int(
            self.db.scalar(
                select(func.count(func.distinct(RegistroAcceso.usuario_id)))
                .where(RegistroAcceso.fecha_hora.between(desde, hasta))
            )
            or 0
        )
        return ReporteAdmin(
            tipo="actividad",
            titulo="Reporte de actividad de la plataforma",
            periodo=periodo,
            columnas=("Acción", "Total"),
            filas=datos,
            resumen=(
                ("Acciones registradas", sum(fila[1] for fila in datos)),
                ("Usuarios activos", activos),
            ),
        )

    @staticmethod
    def _dinero(valor: Decimal | None) -> float:
        return round(float(valor), 2) if valor is not None else 0.0

    # ------------------------- Auditoria -------------------------

    def auditoria(
        self,
        pagina: int,
        limite: int,
        entidad: str | None,
        admin_id: int | None,
    ) -> tuple[list[dict], int]:
        stmt = select(AuditoriaAdmin, Usuario.nombre_completo).join(
            Usuario, Usuario.usuario_id == AuditoriaAdmin.admin_id
        )
        if entidad:
            stmt = stmt.where(AuditoriaAdmin.entidad == entidad)
        if admin_id is not None:
            stmt = stmt.where(AuditoriaAdmin.admin_id == admin_id)
        total = int(
            self.db.scalar(select(func.count()).select_from(stmt.subquery()))
            or 0
        )
        filas = self.db.execute(
            stmt.order_by(
                AuditoriaAdmin.fecha_hora.desc(),
                AuditoriaAdmin.auditoria_id.desc(),
            )
            .offset((pagina - 1) * limite)
            .limit(limite)
        ).all()
        return [
            {
                "auditoria_id": auditoria.auditoria_id,
                "admin_id": auditoria.admin_id,
                "admin_nombre": admin_nombre,
                "accion": auditoria.accion,
                "entidad": auditoria.entidad,
                "entidad_id": auditoria.entidad_id,
                "detalle": auditoria.detalle,
                "motivo": auditoria.motivo,
                "ip": auditoria.ip,
                "fecha_hora": auditoria.fecha_hora,
            }
            for auditoria, admin_nombre in filas
        ], total

    def registrar_auditoria(
        self,
        admin_id: int,
        accion: str,
        entidad: str,
        entidad_id: int | None = None,
        detalle: str | None = None,
        motivo: str | None = None,
        ip: str | None = None,
    ) -> None:
        self.db.add(
            AuditoriaAdmin(
                admin_id=admin_id,
                accion=accion,
                entidad=entidad,
                entidad_id=entidad_id,
                detalle=detalle,
                motivo=motivo,
                ip=ip,
            )
        )
        self.db.flush()
