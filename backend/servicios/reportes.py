"""Reportes administrativos y exportacion a CSV/PDF.

Los reportes se construyen una sola vez como tablas y se reutilizan en
JSON, CSV y PDF, de modo que las tres salidas siempre coincidan.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from dominio.consultas import ReporteAdmin, ResumenAdmin
from dominio.puertos import RepositorioAdministracion, RepositorioSoporte


class ServicioReportes:
    def __init__(
        self,
        admin: RepositorioAdministracion,
        soporte: RepositorioSoporte | None = None,
    ) -> None:
        self.admin = admin
        self.soporte = soporte

    def generar(
        self, tipo: str, desde: datetime, hasta: datetime
    ) -> ReporteAdmin:
        return self.admin.reporte(tipo, desde, hasta)

    def csv(self, reporte: ReporteAdmin) -> bytes:
        salida = io.StringIO()
        salida.write("\ufeff")
        escritor = csv.writer(salida, delimiter=";", lineterminator="\r\n")
        escritor.writerow([reporte.titulo])
        escritor.writerow(["Periodo", reporte.periodo])
        for clave, valor in reporte.resumen:
            escritor.writerow([clave, valor])
        escritor.writerow([])
        escritor.writerow(reporte.columnas)
        escritor.writerows(reporte.filas)
        return salida.getvalue().encode("utf-8")

    def pdf(self, reporte: ReporteAdmin) -> bytes:
        pdf = _ReportePdf()
        pdf.set_auto_page_break(auto=True, margin=14)
        pdf.set_margins(10, 10, 10)
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 17)
        pdf.set_text_color(15, 45, 75)
        pdf.cell(
            0,
            10,
            _texto(reporte.titulo),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(90, 105, 120)
        pdf.cell(
            0,
            5,
            _texto(f"Periodo: {reporte.periodo}"),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        pdf.cell(
            0,
            5,
            _texto(
                "Generado: "
                + datetime.now().strftime("%d/%m/%Y %H:%M")
            ),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        pdf.ln(3)

        if reporte.resumen:
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(15, 45, 75)
            pdf.cell(
                0,
                6,
                "Resumen",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.set_font("Helvetica", "", 8.5)
            pdf.set_text_color(40, 55, 70)
            for clave, valor in reporte.resumen:
                pdf.cell(
                    95,
                    5,
                    _texto(f"{clave}:"),
                    new_x=XPos.RIGHT,
                    new_y=YPos.TOP,
                )
                pdf.cell(
                    95,
                    5,
                    _texto(valor),
                    new_x=XPos.LMARGIN,
                    new_y=YPos.NEXT,
                )
            pdf.ln(3)

        _tabla(pdf, reporte)
        return bytes(pdf.output())

    def completo_pdf(self, desde: datetime, hasta: datetime) -> bytes:
        reportes = {
            tipo: self.admin.reporte(tipo, desde, hasta)
            for tipo in ("oferta", "demanda", "usuarios", "actividad")
        }
        resumen = self.admin.resumen()
        auditoria, _ = self.admin.auditoria(1, 8, None, None)
        soporte = None
        if self.soporte is not None:
            estados = self.soporte.resumen_estados()
            recientes, total = self.soporte.listar(None, 1, 6)
            soporte = {
                "estados": estados,
                "recientes": recientes,
                "total": total,
            }
        return _pdf_completo(
            resumen, reportes, auditoria, soporte, desde, hasta
        )


class _ReportePdf(FPDF):
    def __init__(self) -> None:
        super().__init__(orientation="L", unit="mm", format="A4")
        self.alias_nb_pages()
        self.set_title("AlojaRed - Reporte administrativo")

    def footer(self) -> None:
        self.set_y(-10)
        self.set_font("Helvetica", "", 7.5)
        self.set_text_color(130, 140, 150)
        self.cell(
            0,
            5,
            _texto(f"AlojaRed - pagina {self.page_no()}/{{nb}}"),
            align="C",
        )


class _ReporteCompletoPdf(_ReportePdf):
    def __init__(self) -> None:
        super().__init__()
        self.set_title("AlojaRed - Reporte general")


def _pdf_completo(
    resumen: ResumenAdmin,
    reportes: dict[str, ReporteAdmin],
    auditoria: list[dict],
    soporte: dict | None,
    desde: datetime,
    hasta: datetime,
) -> bytes:
    pdf = _ReporteCompletoPdf()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.set_margins(10, 10, 10)
    pdf.add_page()
    periodo = f"{desde:%d/%m/%Y} - {hasta:%d/%m/%Y}"
    _portada(pdf, resumen, periodo)

    pdf.add_page()
    _seccion(
        pdf,
        "Oferta de alojamientos",
        reportes["oferta"],
        _datos_oferta(reportes["oferta"]),
        "Publicaciones por tipo y estado",
    )

    pdf.add_page()
    _seccion(
        pdf,
        "Demanda y conversión",
        reportes["demanda"],
        _datos_demanda(reportes["demanda"]),
        "Publicaciones con más vistas",
    )

    pdf.add_page()
    _seccion(
        pdf,
        "Usuarios por rol y estado",
        reportes["usuarios"],
        _datos_usuarios(reportes["usuarios"]),
        "Usuarios por rol y estado",
    )

    pdf.add_page()
    _seccion(
        pdf,
        "Actividad de la plataforma",
        reportes["actividad"],
        _datos_actividad(reportes["actividad"]),
        "Acciones registradas",
    )

    if auditoria:
        pdf.add_page()
        _seccion_auditoria(pdf, auditoria)
    if soporte is not None:
        pdf.add_page()
        _seccion_soporte(pdf, soporte)

    return bytes(pdf.output())


def _portada(pdf: FPDF, resumen: ResumenAdmin, periodo: str) -> None:
    _logo(pdf, 12, 12)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(90, 105, 120)
    pdf.set_xy(pdf.w - 126, 13)
    pdf.cell(116, 5, _texto(f"Periodo: {periodo}"), align="R")
    pdf.set_xy(pdf.w - 126, 19)
    pdf.cell(
        116,
        5,
        _texto("Generado: " + datetime.now().strftime("%d/%m/%Y %H:%M")),
        align="R",
    )

    pdf.set_draw_color(220, 229, 236)
    pdf.line(12, 34, pdf.w - 12, 34)
    pdf.set_xy(12, 40)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(
        0,
        12,
        _texto("Reporte general de la plataforma"),
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.set_x(12)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(80, 100, 118)
    pdf.cell(
        0,
        6,
        _texto(
            "Usuarios, oferta, demanda, actividad, auditoría y soporte "
            "en un solo documento."
        ),
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(7)

    _kpi_cards(
        pdf,
        [
            ("Usuarios", resumen.usuarios_total),
            ("Publicaciones activas", resumen.alojamientos_activos),
            ("Vistas", resumen.vistas),
            ("Contactos", resumen.contactos),
            ("Cuentas pendientes", resumen.cuentas_pendientes),
            ("Favoritos", resumen.favoritos),
            ("Alertas", resumen.alertas),
            ("Accesos 24 h", resumen.accesos_24h),
        ],
    )
    pdf.ln(5)

    conversion = (
        round(resumen.contactos * 100 / resumen.vistas, 1)
        if resumen.vistas
        else 0.0
    )
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(
        0,
        6,
        "Lectura ejecutiva",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(45, 60, 75)
    pdf.multi_cell(
        0,
        5,
        _texto(
            f"La plataforma reúne {resumen.usuarios_total} cuentas, de las "
            f"cuales {resumen.usuarios_verificados} están verificadas y "
            f"{resumen.cuentas_pendientes} siguen pendientes. Hay "
            f"{resumen.alojamientos_activos} publicaciones activas de "
            f"{resumen.alojamientos_total} registradas. La actividad "
            f"acumulada registra {resumen.vistas} vistas y "
            f"{resumen.contactos} contactos, con una conversión de "
            f"{conversion}%."
        ),
    )

    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(
        0,
        6,
        "Contenido del reporte",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    secciones = [
        "Oferta de alojamientos",
        "Demanda y conversión",
        "Usuarios por rol y estado",
        "Actividad de la plataforma",
        "Auditoría reciente",
        "Soporte",
    ]
    base = pdf.get_y() + 1
    for indice, seccion in enumerate(secciones):
        columna = indice % 2
        fila = indice // 2
        pdf.set_xy(12 + columna * 132, base + fila * 6)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(29, 134, 204)
        pdf.cell(7, 5, f"{indice + 1:02d}")
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(45, 60, 75)
        pdf.cell(115, 5, _texto(seccion))


def _logo(pdf: FPDF, x: float, y: float) -> None:
    pdf.set_fill_color(29, 134, 204)
    pdf.rect(x, y, 15, 15, style="F", round_corners=True, corner_radius=3)
    pdf.set_draw_color(255, 255, 255)
    pdf.set_line_width(1.2)
    pdf.line(x + 3, y + 9, x + 7.5, y + 4)
    pdf.line(x + 7.5, y + 4, x + 12, y + 9)
    pdf.line(x + 4.8, y + 8.2, x + 4.8, y + 12)
    pdf.line(x + 10.2, y + 8.2, x + 10.2, y + 12)
    pdf.line(x + 4.8, y + 12, x + 10.2, y + 12)

    pdf.set_xy(x + 19, y + 0.5)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(16, 40, 68)
    ancho_aloja = pdf.get_string_width("Aloja")
    pdf.cell(ancho_aloja, 10, "Aloja")
    pdf.set_text_color(13, 163, 148)
    pdf.cell(pdf.get_string_width("Red") + 1, 10, "Red")
    pdf.set_xy(x + 19, y + 10)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(90, 105, 120)
    pdf.cell(90, 4, _texto("Alojamiento y convivencia"))


def _kpi_cards(pdf: FPDF, items: list[tuple[str, int]]) -> None:
    ancho = (pdf.w - 20 - 3 * 6) / 4
    base = pdf.get_y()
    for indice, (etiqueta, valor) in enumerate(items):
        columna = indice % 4
        fila = indice // 4
        x = 10 + columna * (ancho + 6)
        y = base + fila * 27
        pdf.set_draw_color(220, 229, 236)
        pdf.set_fill_color(247, 251, 254)
        pdf.rect(x, y, ancho, 23, style="DF", round_corners=True, corner_radius=2)
        pdf.set_xy(x + 4, y + 4)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(100, 115, 130)
        pdf.cell(ancho - 8, 4, _texto(etiqueta.upper()))
        pdf.set_xy(x + 4, y + 10)
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(15, 45, 75)
        pdf.cell(ancho - 8, 9, _texto(valor))
    pdf.set_y(base + 54)


def _seccion(
    pdf: FPDF,
    titulo: str,
    reporte: ReporteAdmin,
    datos_grafico: list[tuple[str, int | float]],
    titulo_grafico: str,
) -> None:
    if pdf.get_y() > 135:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(0, 7, _texto(titulo), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(90, 105, 120)
    resumen = " · ".join(
        f"{clave}: {valor}" for clave, valor in reporte.resumen
    )
    pdf.cell(
        0,
        4.5,
        _texto(resumen or "Sin datos para el periodo"),
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(1)
    _tabla(pdf, reporte)
    if datos_grafico:
        if pdf.get_y() > 125:
            pdf.add_page()
        _grafico_barras(pdf, datos_grafico, titulo_grafico)
    pdf.ln(4)


def _seccion_auditoria(pdf: FPDF, auditoria: list[dict]) -> None:
    if not auditoria:
        return
    if pdf.get_y() > 135:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(0, 7, "Auditoría reciente", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(90, 105, 120)
    pdf.cell(
        0,
        4.5,
        "Últimas acciones administrativas registradas.",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(1)
    filas = []
    for item in auditoria:
        fecha = item.get("fecha_hora")
        filas.append(
            (
                fecha.strftime("%d/%m/%Y %H:%M") if fecha else "—",
                item.get("admin_nombre") or f"Usuario #{item.get('admin_id')}",
                item.get("accion", "—"),
                f"{item.get('entidad', '—')} #{item.get('entidad_id') or '—'}",
                item.get("detalle") or "—",
                item.get("motivo") or "—",
            )
        )
    reporte = ReporteAdmin(
        tipo="auditoria",
        titulo="Auditoría reciente",
        periodo="",
        columnas=("Fecha", "Administrador", "Acción", "Entidad", "Detalle", "Motivo"),
        filas=tuple(filas),
    )
    _tabla(pdf, reporte)
    pdf.ln(4)


def _seccion_soporte(pdf: FPDF, soporte: dict) -> None:
    if pdf.get_y() > 130:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(0, 7, "Soporte", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(90, 105, 120)
    estados = soporte.get("estados") or {}
    resumen = " · ".join(
        f"{estado.replace('_', ' ')}: {total}"
        for estado, total in estados.items()
    )
    pdf.cell(
        0,
        4.5,
        _texto(
            f"Total de mensajes: {soporte.get('total', 0)}"
            + (f" · {resumen}" if resumen else "")
        ),
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(1)
    filas = []
    for item in soporte.get("recientes") or []:
        filas.append(
            (
                f"SOP-{item.mensaje_id:05d}",
                item.nombre,
                item.categoria,
                item.asunto,
                item.estado,
                item.creado_en.strftime("%d/%m/%Y"),
            )
        )
    reporte = ReporteAdmin(
        tipo="soporte",
        titulo="Últimos mensajes de soporte",
        periodo="",
        columnas=("Código", "Persona", "Categoría", "Asunto", "Estado", "Fecha"),
        filas=tuple(filas),
    )
    _tabla(pdf, reporte)
    pdf.ln(4)


def _grafico_barras(
    pdf: FPDF,
    datos: list[tuple[str, int | float]],
    titulo: str,
) -> None:
    datos = datos[:8]
    alto = 12 + len(datos) * 8
    if pdf.get_y() + alto > pdf.page_break_trigger:
        pdf.add_page()
    x = 10
    y = pdf.get_y()
    ancho = pdf.w - 20
    pdf.set_draw_color(220, 229, 236)
    pdf.set_fill_color(250, 253, 255)
    pdf.rect(x, y, ancho, alto, style="DF", round_corners=True, corner_radius=2)
    pdf.set_xy(x + 4, y + 3)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(15, 45, 75)
    pdf.cell(0, 4, _texto(titulo))

    maximo = max((float(valor) for _, valor in datos), default=1) or 1
    etiqueta_ancho = min(90, ancho * 0.35)
    barra_x = x + etiqueta_ancho + 8
    barra_ancho = ancho - etiqueta_ancho - 30
    for indice, (etiqueta, valor) in enumerate(datos):
        fila_y = y + 10 + indice * 8
        pdf.set_xy(x + 4, fila_y)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(60, 78, 95)
        pdf.cell(
            etiqueta_ancho,
            6,
            _recortar(pdf, etiqueta, etiqueta_ancho),
        )
        if indice % 2 == 0:
            pdf.set_fill_color(29, 134, 204)
        else:
            pdf.set_fill_color(13, 163, 148)
        pdf.rect(
            barra_x,
            fila_y + 1.5,
            max(1, barra_ancho * float(valor) / maximo),
            3.5,
            style="F",
            round_corners=True,
            corner_radius=1,
        )
        pdf.set_xy(barra_x + barra_ancho + 2, fila_y)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(15, 45, 75)
        pdf.cell(16, 6, _texto(valor), align="R")
    pdf.set_y(y + alto + 3)


def _datos_oferta(reporte: ReporteAdmin) -> list[tuple[str, int | float]]:
    return [
        (f"{fila[0]} · {fila[1]}", fila[2])
        for fila in reporte.filas
        if len(fila) > 2
    ][:8]


def _datos_demanda(reporte: ReporteAdmin) -> list[tuple[str, int | float]]:
    return [
        (str(fila[0]), fila[2])
        for fila in reporte.filas
        if len(fila) > 2
    ][:8]


def _datos_usuarios(reporte: ReporteAdmin) -> list[tuple[str, int | float]]:
    return [
        (f"{fila[0]} · {fila[1]}", fila[2])
        for fila in reporte.filas
        if len(fila) > 2
    ][:8]


def _datos_actividad(reporte: ReporteAdmin) -> list[tuple[str, int | float]]:
    return [
        (str(fila[0]), fila[1])
        for fila in reporte.filas
        if len(fila) > 1
    ][:8]


def _tabla(pdf: FPDF, reporte: ReporteAdmin) -> None:
    columnas = reporte.columnas
    if not columnas:
        return
    disponible = pdf.w - pdf.l_margin - pdf.r_margin
    ancho = disponible / len(columnas)
    _cabecera(pdf, columnas, ancho)
    if not reporte.filas:
        pdf.set_font("Helvetica", "I", 8.5)
        pdf.set_text_color(110, 120, 130)
        pdf.cell(
            0,
            7,
            _texto("Sin datos para el periodo seleccionado."),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        return
    for indice, fila in enumerate(reporte.filas):
        if pdf.get_y() + 7 > pdf.page_break_trigger:
            pdf.add_page()
            _cabecera(pdf, columnas, ancho)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(35, 50, 65)
        relleno = indice % 2 == 0
        if relleno:
            pdf.set_fill_color(242, 247, 251)
        for valor in fila:
            pdf.cell(
                ancho,
                6.5,
                _recortar(pdf, valor, ancho),
                border=1,
                fill=relleno,
            )
        pdf.ln()


def _cabecera(pdf: FPDF, columnas: tuple[str, ...], ancho: float) -> None:
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(16, 55, 88)
    for columna in columnas:
        pdf.cell(
            ancho,
            7,
            _recortar(pdf, columna, ancho),
            border=1,
            fill=True,
            align="C",
        )
    pdf.ln()


def _recortar(pdf: FPDF, valor, ancho: float) -> str:
    texto = _texto(valor)
    limite = max(ancho - 3, 5)
    if pdf.get_string_width(texto) <= limite:
        return texto
    while texto and pdf.get_string_width(texto + "...") > limite:
        texto = texto[:-1]
    return texto + "..."


def _texto(valor) -> str:
    """Normaliza a Latin-1, que es lo que admiten las fuentes base del PDF."""
    return (
        str(valor)
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .encode("latin-1", "replace")
        .decode("latin-1")
    )
