"""Cálculo puro de compatibilidad entre perfiles de convivencia.

El módulo separa cuatro responsabilidades que antes vivían en una sola
función: validar y normalizar la entrada, decidir la política de puntaje,
aplicar el formato público y coordinar el flujo. No depende de FastAPI,
SQLAlchemy ni de la base de datos: recibe datos ya resueltos y devuelve un
porcentaje de 0 a 100. El presupuesto se valida antes (debe existir
solapamiento); este cálculo solo pondera afinidad por hábitos, preferencias
y campos tipados.

La función pública ``calcular_compatibilidad`` conserva exactamente la firma
y el valor de retorno históricos. El detalle del diseño se documenta en
``diseno-gui/s27/ADR-027.md``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any, Protocol


class ErrorCompatibilidad(ValueError):
    """Entrada que no puede interpretarse como un perfil de compatibilidad."""


@dataclass(frozen=True, slots=True)
class PerfilCompatibilidad:
    """Datos de un perfil ya validados y agrupados como un solo valor.

    Agrupar los siete campos elimina la lista larga de parámetros primitivos
    y permite pasar el perfil entre reglas sin repetir su estructura.
    """

    habito_ids: frozenset[int] = frozenset()
    preferencia_ids: frozenset[int] = frozenset()
    fuma: bool | None = None
    tiene_mascotas: bool | None = None
    horario: str | None = None
    nivel_orden: int | None = None
    ocupacion: str | None = None


class ValidadorPerfilCompatibilidad:
    """Convierte los campos crudos en un ``PerfilCompatibilidad`` válido.

    La normalización de textos (espacios y mayúsculas) es opcional y está
    desactivada por defecto para conservar el contrato histórico de
    comparación exacta. Los rangos de negocio (por ejemplo, 1..5 en el nivel
    de orden) se validan en los esquemas de entrada de la API, no aquí.
    """

    def __init__(self, *, normalizar_textos: bool = False) -> None:
        self._normalizar_textos = normalizar_textos

    def validar(
        self,
        *,
        habito_ids: Sequence[int],
        preferencia_ids: Sequence[int],
        fuma: bool | None = None,
        tiene_mascotas: bool | None = None,
        horario: str | None = None,
        nivel_orden: int | None = None,
        ocupacion: str | None = None,
    ) -> PerfilCompatibilidad:
        return PerfilCompatibilidad(
            habito_ids=self._ids(habito_ids, "habito_ids"),
            preferencia_ids=self._ids(preferencia_ids, "preferencia_ids"),
            fuma=self._booleano(fuma, "fuma"),
            tiene_mascotas=self._booleano(tiene_mascotas, "tiene_mascotas"),
            horario=self._texto(horario, "horario"),
            nivel_orden=self._nivel(nivel_orden),
            ocupacion=self._texto(ocupacion, "ocupacion"),
        )

    @staticmethod
    def _ids(valor: object, campo: str) -> frozenset[int]:
        if isinstance(valor, (str, bytes)) or not isinstance(valor, Iterable):
            raise ErrorCompatibilidad(f"{campo} debe ser una colección de enteros")
        identificadores: set[int] = set()
        for elemento in valor:
            if isinstance(elemento, bool) or not isinstance(elemento, int):
                raise ErrorCompatibilidad(f"{campo} debe contener solo enteros")
            identificadores.add(elemento)
        return frozenset(identificadores)

    @staticmethod
    def _booleano(valor: object, campo: str) -> bool | None:
        if valor is not None and not isinstance(valor, bool):
            raise ErrorCompatibilidad(f"{campo} debe ser booleano o None")
        return valor

    @staticmethod
    def _nivel(valor: object) -> int | None:
        if valor is not None and (
            isinstance(valor, bool) or not isinstance(valor, int)
        ):
            raise ErrorCompatibilidad("nivel_orden debe ser un entero o None")
        return valor

    def _texto(self, valor: object, campo: str) -> str | None:
        if valor is None:
            return None
        if not isinstance(valor, str):
            raise ErrorCompatibilidad(f"{campo} debe ser texto o None")
        if self._normalizar_textos:
            return valor.strip().casefold()
        return valor


class ReglaCompatibilidad(Protocol):
    """Aporte parcial de una regla al puntaje total."""

    def aporte(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int: ...


@dataclass(frozen=True, slots=True)
class ReglaHabitosComunes:
    """Cinco puntos por hábito en común, con un máximo de veinte."""

    puntos_por_coincidencia: int = 5
    maximo: int = 20

    def aporte(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        comunes = len(perfil_a.habito_ids & perfil_b.habito_ids)
        return min(self.maximo, self.puntos_por_coincidencia * comunes)


@dataclass(frozen=True, slots=True)
class ReglaPreferenciasComunes:
    """Cinco puntos por preferencia en común, con un máximo de veinte."""

    puntos_por_coincidencia: int = 5
    maximo: int = 20

    def aporte(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        comunes = len(perfil_a.preferencia_ids & perfil_b.preferencia_ids)
        return min(self.maximo, self.puntos_por_coincidencia * comunes)


def _igual_si_declarado(valor_a: Any, valor_b: Any) -> bool:
    return valor_a is not None and valor_a == valor_b


def _nivel_cercano(valor_a: Any, valor_b: Any) -> bool:
    return (
        valor_a is not None
        and valor_b is not None
        and abs(valor_a - valor_b) <= 1
    )


@dataclass(frozen=True, slots=True)
class AtributoTipado:
    """Campo tipado que aporta puntos cuando ambos perfiles lo declaran."""

    nombre: str
    comparador: Callable[[Any, Any], bool]
    puntos: int = 5

    def aporte(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        valor_a = getattr(perfil_a, self.nombre)
        valor_b = getattr(perfil_b, self.nombre)
        return self.puntos if self.comparador(valor_a, valor_b) else 0


ATRIBUTOS_TIPADOS: tuple[AtributoTipado, ...] = (
    AtributoTipado("fuma", _igual_si_declarado),
    AtributoTipado("tiene_mascotas", _igual_si_declarado),
    AtributoTipado("horario", _igual_si_declarado),
    AtributoTipado("ocupacion", _igual_si_declarado),
    AtributoTipado("nivel_orden", _nivel_cercano),
)


@dataclass(frozen=True, slots=True)
class ReglaAtributosTipados:
    """Suma cinco puntos por cada atributo tipado que coincide."""

    atributos: tuple[AtributoTipado, ...] = ATRIBUTOS_TIPADOS

    def aporte(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        return sum(
            atributo.aporte(perfil_a, perfil_b) for atributo in self.atributos
        )


class PoliticaCompatibilidad(Protocol):
    """Contrato de la política de puntaje.

    El orquestador depende de este contrato, no de las reglas concretas;
    así se puede sustituir la política en pruebas o al cambiar el negocio.
    """

    def puntuar(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int: ...


@dataclass(frozen=True, slots=True)
class PoliticaCompatibilidadEstandar:
    """Política histórica de AlojaRed: base 50 más tres grupos de reglas."""

    puntos_base: int = 50
    reglas: tuple[ReglaCompatibilidad, ...] = (
        ReglaHabitosComunes(),
        ReglaPreferenciasComunes(),
        ReglaAtributosTipados(),
    )

    def puntuar(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        return self.puntos_base + sum(
            regla.aporte(perfil_a, perfil_b) for regla in self.reglas
        )


class FormateadorCompatibilidad:
    """Lleva el puntaje al contrato público entero de 0 a 100."""

    def __init__(self, minimo: int = 0, maximo: int = 100) -> None:
        self._minimo = minimo
        self._maximo = maximo

    def formatear(self, puntos: int) -> int:
        return max(self._minimo, min(self._maximo, puntos))

    def describir(self, puntos: int) -> str:
        return f"{self.formatear(puntos)}%"


class CalculadorCompatibilidadRefactor:
    """Coordina política y formato; no conoce reglas, HTTP ni persistencia."""

    def __init__(
        self,
        *,
        politica: PoliticaCompatibilidad,
        formateador: FormateadorCompatibilidad,
    ) -> None:
        self._politica = politica
        self._formateador = formateador

    def calcular(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        return self._formateador.formatear(
            self._politica.puntuar(perfil_a, perfil_b)
        )


_VALIDADOR = ValidadorPerfilCompatibilidad()
_CALCULADOR = CalculadorCompatibilidadRefactor(
    politica=PoliticaCompatibilidadEstandar(),
    formateador=FormateadorCompatibilidad(),
)


def calcular_compatibilidad(
    *,
    habito_ids_a: Sequence[int],
    habito_ids_b: Sequence[int],
    preferencia_ids_a: Sequence[int],
    preferencia_ids_b: Sequence[int],
    fuma_a: bool | None = None,
    fuma_b: bool | None = None,
    tiene_mascotas_a: bool | None = None,
    tiene_mascotas_b: bool | None = None,
    horario_a: str | None = None,
    horario_b: str | None = None,
    nivel_orden_a: int | None = None,
    nivel_orden_b: int | None = None,
    ocupacion_a: str | None = None,
    ocupacion_b: str | None = None,
) -> int:
    """Devuelve 50 por el solo hecho de tener presupuestos compatibles.

    Suma hasta 20 puntos por hábitos en común y 20 por preferencias en
    común; los campos tipados aportan 5 puntos cada uno cuando ambos
    perfiles los declararon y coinciden.
    """

    perfil_a = _VALIDADOR.validar(
        habito_ids=habito_ids_a,
        preferencia_ids=preferencia_ids_a,
        fuma=fuma_a,
        tiene_mascotas=tiene_mascotas_a,
        horario=horario_a,
        nivel_orden=nivel_orden_a,
        ocupacion=ocupacion_a,
    )
    perfil_b = _VALIDADOR.validar(
        habito_ids=habito_ids_b,
        preferencia_ids=preferencia_ids_b,
        fuma=fuma_b,
        tiene_mascotas=tiene_mascotas_b,
        horario=horario_b,
        nivel_orden=nivel_orden_b,
        ocupacion=ocupacion_b,
    )
    return _CALCULADOR.calcular(perfil_a, perfil_b)
