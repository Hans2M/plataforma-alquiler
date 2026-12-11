"""Puntuación explicable de publicaciones para un buscador.

No depende de FastAPI, SQLAlchemy ni de la base de datos: recibe el perfil
resumido del buscador y una publicación resumida, y devuelve un puntaje de
0 a 100 con motivos legibles para la interfaz.

La personalización nunca oculta el catálogo completo: solo ordena y excluye
de la sección "Para ti" las publicaciones que incumplen una condición dura
declarada por el arrendador (género, edad o mascotas).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

# Géneros con los que una publicación declarada es compatible.
GENEROS_COMPATIBLES = {
    "femenino": {"femenino", "mixto", "indiferente"},
    "masculino": {"masculino", "mixto", "indiferente"},
}


@dataclass(frozen=True)
class PerfilDemanda:
    """Datos del buscador que influyen en la recomendación."""

    presupuesto_min: Decimal | None = None
    presupuesto_max: Decimal | None = None
    genero: str | None = None
    genero_preferido: str | None = None
    edad: int | None = None
    distrito_id: int | None = None
    ocupacion: str | None = None
    tiene_mascotas: bool | None = None
    habito_ids: tuple[int, ...] = ()
    preferencia_ids: tuple[int, ...] = ()


@dataclass(frozen=True)
class OfertaPublicacion:
    """Datos de la publicación que influyen en la recomendación."""

    precio: Decimal
    genero_aceptado: str = "indiferente"
    publico_objetivo: str = "todos"
    edad_min: int | None = None
    edad_max: int | None = None
    distrito_id: int | None = None
    capacidad_max: int | None = None
    acepta_parejas: bool | None = None
    acepta_mascotas: bool | None = None
    normas: str | None = None
    comodidad_ids: tuple[int, ...] = ()
    fecha_publicacion: datetime | None = None


@dataclass(frozen=True)
class EvaluacionPublicacion:
    puntaje: int
    motivos: tuple[str, ...]
    compatible: bool


def evaluar_publicacion(
    perfil: PerfilDemanda,
    oferta: OfertaPublicacion,
    ahora: datetime | None = None,
) -> EvaluacionPublicacion:
    """Devuelve un puntaje 0-100 y los motivos que lo explican."""
    motivos: list[str] = []
    puntos = 50
    compatible = True

    # 1. Presupuesto: el rango declarado por el buscador es la referencia.
    if perfil.presupuesto_max is not None:
        if oferta.precio <= perfil.presupuesto_max:
            if (
                perfil.presupuesto_min is None
                or oferta.precio >= perfil.presupuesto_min
            ):
                puntos += 25
                motivos.append("Dentro de tu presupuesto")
            else:
                puntos += 10
                motivos.append("Por debajo de tu presupuesto")
        else:
            puntos -= 20

    # 2. Cercanía: coincidencia exacta de distrito declarado.
    if (
        perfil.distrito_id is not None
        and oferta.distrito_id is not None
        and perfil.distrito_id == oferta.distrito_id
    ):
        puntos += 20
        motivos.append("En tu distrito")

    # 3. Género: condición dura cuando el arrendador la declara.
    if perfil.genero in GENEROS_COMPATIBLES:
        aceptados = GENEROS_COMPATIBLES[perfil.genero]
        if oferta.genero_aceptado not in aceptados:
            compatible = False
        elif oferta.genero_aceptado != "indiferente":
            puntos += 5
            motivos.append("Compatible con tu género")

    # 4. Edad: condición dura solo si el arrendador fijó un rango.
    if perfil.edad is not None:
        if oferta.edad_min is not None and perfil.edad < oferta.edad_min:
            compatible = False
        elif oferta.edad_max is not None and perfil.edad > oferta.edad_max:
            compatible = False
        elif oferta.edad_min is not None or oferta.edad_max is not None:
            puntos += 10
            motivos.append("Dentro del rango de edad")

    # 5. Público objetivo: afinidad informativa, no excluyente.
    if perfil.ocupacion == "estudiante":
        if oferta.publico_objetivo == "estudiantes":
            puntos += 5
            motivos.append("Orientada a estudiantes")
        elif oferta.publico_objetivo == "todos":
            puntos += 5
            motivos.append("Abierta a todo público")
    elif perfil.ocupacion == "trabajador":
        if oferta.publico_objetivo == "trabajadores":
            puntos += 5
            motivos.append("Orientada a trabajadores")
        elif oferta.publico_objetivo == "todos":
            puntos += 5
            motivos.append("Abierta a todo público")

    # 6. Mascotas: si el buscador tiene mascotas, la publicación debe aceptarlas.
    if perfil.tiene_mascotas is True:
        if oferta.acepta_mascotas is True:
            puntos += 10
            motivos.append("Acepta mascotas")
        elif oferta.acepta_mascotas is False:
            compatible = False

    # 7. Información declarada: más datos permiten decidir con confianza.
    if oferta.comodidad_ids and (
        oferta.normas
        or oferta.genero_aceptado != "indiferente"
        or oferta.publico_objetivo != "todos"
        or oferta.capacidad_max is not None
    ):
        puntos += 5
        motivos.append("Información completa")

    # 8. Frescura: una publicación reciente tiene más probabilidad de estar libre.
    if oferta.fecha_publicacion is not None:
        referencia = ahora or datetime.now(timezone.utc)
        fecha = oferta.fecha_publicacion
        if fecha.tzinfo is None:
            fecha = fecha.replace(tzinfo=timezone.utc)
        if referencia - fecha <= timedelta(days=7):
            puntos += 5
            motivos.append("Publicación reciente")

    return EvaluacionPublicacion(
        puntaje=max(0, min(100, puntos)),
        motivos=tuple(motivos),
        compatible=compatible,
    )
