import json
import re
import unicodedata
from pathlib import Path

from dominio.consultas import PaginaAdmin
from dominio.errores import NoEncontrado
from dominio.puertos import RepositorioAdministracion, RepositorioSoporte
from esquemas.datos import FaqEditar, FaqEntrada, SoporteEntrada
from modelos.soporte_faq import SoporteFaq
from modelos.soporte_mensaje import SoporteMensaje
from modelos.usuario import Usuario

RUTA_FAQS = (
    Path(__file__).resolve().parent.parent / "datos" / "faqs_soporte.json"
)


class ServicioSoporte:
    """Recepción, seguimiento y preguntas configurables del bot."""

    def __init__(
        self,
        soporte: RepositorioSoporte,
        admin: RepositorioAdministracion | None = None,
    ) -> None:
        self.soporte = soporte
        self.admin = admin

    # ------------------------- Mensajes -------------------------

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
        self._auditar(
            admin,
            'actualizar_soporte',
            'soporte',
            mensaje_id,
            f'estado -> {estado}',
            None,
            ip,
        )
        return mensaje

    # ------------------------- Preguntas del bot -------------------------

    def faqs_publicas(self) -> list[SoporteFaq]:
        self._sembrar_faqs()
        return self.soporte.faqs(incluir_inactivas=False)

    def faqs_admin(self) -> list[SoporteFaq]:
        self._sembrar_faqs()
        return self.soporte.faqs(incluir_inactivas=True)

    def crear_faq(
        self,
        datos: FaqEntrada,
        admin: Usuario | None = None,
        ip: str | None = None,
    ) -> SoporteFaq:
        faq = SoporteFaq(
            clave=self._clave_unica(datos.pregunta),
            pregunta=datos.pregunta,
            respuesta=datos.respuesta,
            categoria=datos.categoria,
            palabras_clave='|'.join(datos.palabras),
            orden=datos.orden,
            activo=datos.activo,
        )
        self.soporte.agregar_faq(faq)
        self._auditar(
            admin, 'crear_faq', 'faq', faq.faq_id, datos.pregunta, None, ip
        )
        return faq

    def editar_faq(
        self,
        faq_id: int,
        datos: FaqEditar,
        admin: Usuario | None = None,
        ip: str | None = None,
    ) -> SoporteFaq:
        faq = self.soporte.faq(faq_id)
        if faq is None:
            raise NoEncontrado('Pregunta de soporte no encontrada')
        campos = datos.model_dump(exclude_unset=True)
        if 'palabras' in campos:
            campos['palabras_clave'] = '|'.join(campos.pop('palabras') or [])
        self.soporte.actualizar_faq(faq, campos)
        self._auditar(
            admin,
            'editar_faq',
            'faq',
            faq_id,
            ', '.join(sorted(campos)),
            None,
            ip,
        )
        return faq

    def desactivar_faq(
        self,
        faq_id: int,
        admin: Usuario | None = None,
        ip: str | None = None,
    ) -> None:
        faq = self.soporte.faq(faq_id)
        if faq is None:
            raise NoEncontrado('Pregunta de soporte no encontrada')
        self.soporte.actualizar_faq(faq, {'activo': False})
        self._auditar(
            admin, 'desactivar_faq', 'faq', faq_id, faq.pregunta, None, ip
        )

    # ------------------------- Utilidades -------------------------

    def _sembrar_faqs(self) -> None:
        if self.soporte.contar_faqs() > 0:
            return
        if not RUTA_FAQS.is_file():
            return
        try:
            datos = json.loads(RUTA_FAQS.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return
        for item in datos:
            clave = item.get('clave')
            if not clave or self.soporte.faq_por_clave(clave) is not None:
                continue
            self.soporte.agregar_faq(
                SoporteFaq(
                    clave=clave,
                    pregunta=item.get('pregunta', ''),
                    respuesta=item.get('respuesta', ''),
                    categoria=item.get('categoria', 'General'),
                    palabras_clave='|'.join(item.get('palabras') or []),
                    orden=int(item.get('orden', 10)),
                    activo=True,
                )
            )

    def _clave_unica(self, pregunta: str) -> str:
        base = unicodedata.normalize('NFKD', pregunta)
        base = base.encode('ascii', 'ignore').decode('ascii').lower()
        base = re.sub(r'[^a-z0-9]+', '-', base).strip('-')[:60] or 'faq'
        candidata = base
        numero = 2
        while self.soporte.faq_por_clave(candidata) is not None:
            candidata = f'{base}-{numero}'
            numero += 1
        return candidata

    def _auditar(
        self,
        admin: Usuario | None,
        accion: str,
        entidad: str,
        entidad_id: int | None,
        detalle: str | None,
        motivo: str | None,
        ip: str | None,
    ) -> None:
        if admin is None or self.admin is None:
            return
        self.admin.registrar_auditoria(
            admin_id=admin.usuario_id,
            accion=accion,
            entidad=entidad,
            entidad_id=entidad_id,
            detalle=detalle,
            motivo=motivo,
            ip=ip,
        )
