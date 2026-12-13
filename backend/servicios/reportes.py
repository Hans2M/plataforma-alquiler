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

from dominio.consultas import ReporteAdmin
from dominio.puertos import RepositorioAdministracion


class ServicioReportes:
    def __init__(self, admin: RepositorioAdministracion) -> None:
        self.admin = admin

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
