"""Pruebas de mantenibilidad de la S27 para el cálculo de compatibilidad.

Cubren cinco grupos: paridad combinatoria contra el oráculo, entradas
inválidas con tipo y mensaje, normalización, inyección de la política y
casos límite. No sustituyen una prueba de integración de la API; verifican
el contrato del módulo de dominio.
"""

from __future__ import annotations

import inspect
import random
import re
from itertools import product
from typing import get_type_hints
from unittest.mock import Mock

import pytest

from dominio.compatibilidad import (
    AtributoTipado,
    CalculadorCompatibilidadRefactor,
    ErrorCompatibilidad,
    FormateadorCompatibilidad,
    PerfilCompatibilidad,
    PoliticaCompatibilidadEstandar,
    ReglaAtributosTipados,
    ReglaHabitosComunes,
    ReglaPreferenciasComunes,
    ValidadorPerfilCompatibilidad,
    calcular_compatibilidad,
)
from pruebas.oraculo_compatibilidad import CompatibilidadHeredada

CAMPOS = (
    "habito_ids",
    "preferencia_ids",
    "fuma",
    "tiene_mascotas",
    "horario",
    "nivel_orden",
    "ocupacion",
)

BANCOS: dict[str, tuple[object, ...]] = {
    "habito_ids": ((), (1,), (1, 2), (1, 2, 3), (1, 2, 3, 4, 5), (2, 3), (1, 2, 3, 4, 5, 6, 7)),
    "preferencia_ids": ((), (7,), (7, 8), (7, 8, 9), (7, 8, 9, 10, 11), (8, 9), (7, 8, 9, 10, 11, 12)),
    "fuma": (None, False, True),
    "tiene_mascotas": (None, False, True),
    "horario": (None, "temprano", "tarde", "nocturno", "flexible"),
    "nivel_orden": (None, 1, 2, 3, 4, 5),
    "ocupacion": (None, "estudiante", "trabajador", "ambos", "otro"),
}


def _kwargs(perfil_a: dict[str, object], perfil_b: dict[str, object]) -> dict[str, object]:
    argumentos: dict[str, object] = {}
    for campo in CAMPOS:
        argumentos[f"{campo}_a"] = perfil_a[campo]
        argumentos[f"{campo}_b"] = perfil_b[campo]
    return argumentos


def _perfil_aleatorio(rng: random.Random) -> dict[str, object]:
    return {campo: rng.choice(BANCOS[campo]) for campo in CAMPOS}


def _perfil_valido(**cambios: object) -> dict[str, object]:
    base: dict[str, object] = {
        "habito_ids": [],
        "preferencia_ids": [],
        "fuma": None,
        "tiene_mascotas": None,
        "horario": None,
        "nivel_orden": None,
        "ocupacion": None,
    }
    base.update(cambios)
    return base


def _nuevo() -> CalculadorCompatibilidadRefactor:
    return CalculadorCompatibilidadRefactor(
        politica=PoliticaCompatibilidadEstandar(),
        formateador=FormateadorCompatibilidad(),
    )


# ---------------------------------------------------------------------------
# 1. Paridad combinatoria contra el oráculo congelado
# ---------------------------------------------------------------------------


def test_paridad_aleatoria_contra_oraculo() -> None:
    rng = random.Random(27)
    for _ in range(20_000):
        perfil_a = _perfil_aleatorio(rng)
        perfil_b = _perfil_aleatorio(rng)
        argumentos = _kwargs(perfil_a, perfil_b)
        esperado = CompatibilidadHeredada.calcular(**argumentos)
        observado = calcular_compatibilidad(**argumentos)
        assert observado == esperado, (perfil_a, perfil_b)


@pytest.mark.parametrize("campo", CAMPOS)
def test_paridad_exhaustiva_por_campo(campo: str) -> None:
    base: dict[str, object] = {
        "habito_ids": (),
        "preferencia_ids": (),
        "fuma": None,
        "tiene_mascotas": None,
        "horario": None,
        "nivel_orden": None,
        "ocupacion": None,
    }
    for valor_a, valor_b in product(BANCOS[campo], repeat=2):
        perfil_a = {**base, campo: valor_a}
        perfil_b = {**base, campo: valor_b}
        argumentos = _kwargs(perfil_a, perfil_b)
        assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
            **argumentos
        ), (campo, valor_a, valor_b)


def test_paridad_en_el_tope_de_puntaje() -> None:
    perfil = {
        "habito_ids": (1, 2, 3, 4, 5, 6),
        "preferencia_ids": (7, 8, 9, 10, 11, 12),
        "fuma": False,
        "tiene_mascotas": True,
        "horario": "flexible",
        "nivel_orden": 3,
        "ocupacion": "estudiante",
    }
    argumentos = _kwargs(perfil, perfil)
    assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
        **argumentos
    )
    assert calcular_compatibilidad(**argumentos) == 100


def test_firma_publica_conserva_parametros() -> None:
    firma = inspect.signature(calcular_compatibilidad)
    assert list(firma.parameters) == [
        "habito_ids_a",
        "habito_ids_b",
        "preferencia_ids_a",
        "preferencia_ids_b",
        "fuma_a",
        "fuma_b",
        "tiene_mascotas_a",
        "tiene_mascotas_b",
        "horario_a",
        "horario_b",
        "nivel_orden_a",
        "nivel_orden_b",
        "ocupacion_a",
        "ocupacion_b",
    ]
    assert all(
        parametro.kind is inspect.Parameter.KEYWORD_ONLY
        for parametro in firma.parameters.values()
    )
    assert get_type_hints(calcular_compatibilidad)["return"] is int
    assert firma.parameters["fuma_a"].default is None


# ---------------------------------------------------------------------------
# 2. Entradas inválidas: tipo y mensaje observables
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("campo", "valor", "mensaje"),
    [
        ("habito_ids", None, "habito_ids debe ser una colección de enteros"),
        ("habito_ids", "12", "habito_ids debe ser una colección de enteros"),
        ("habito_ids", [1, "2"], "habito_ids debe contener solo enteros"),
        ("preferencia_ids", [True], "preferencia_ids debe contener solo enteros"),
        ("fuma", "si", "fuma debe ser booleano o None"),
        ("tiene_mascotas", 1, "tiene_mascotas debe ser booleano o None"),
        ("horario", 5, "horario debe ser texto o None"),
        ("ocupacion", [], "ocupacion debe ser texto o None"),
        ("nivel_orden", "3", "nivel_orden debe ser un entero o None"),
        ("nivel_orden", True, "nivel_orden debe ser un entero o None"),
    ],
)
def test_validador_rechaza_tipos_invalidos(
    campo: str, valor: object, mensaje: str
) -> None:
    datos = _perfil_valido()
    datos[campo] = valor
    with pytest.raises(ErrorCompatibilidad, match=re.escape(mensaje)):
        ValidadorPerfilCompatibilidad().validar(**datos)


def test_error_compatibilidad_es_value_error() -> None:
    assert issubclass(ErrorCompatibilidad, ValueError)


def test_funcion_publica_propaga_error_legible() -> None:
    with pytest.raises(ErrorCompatibilidad) as excinfo:
        calcular_compatibilidad(
            habito_ids_a=None,
            habito_ids_b=[],
            preferencia_ids_a=[],
            preferencia_ids_b=[],
        )
    assert str(excinfo.value) == "habito_ids debe ser una colección de enteros"


# ---------------------------------------------------------------------------
# 3. Normalización: contrato exacto y variante explícita
# ---------------------------------------------------------------------------


def test_por_defecto_no_normaliza_espacios_ni_mayusculas() -> None:
    perfil_a = _perfil_valido(horario=" Mañana ")
    perfil_b = _perfil_valido(horario="mañana")
    argumentos = _kwargs(perfil_a, perfil_b)
    assert calcular_compatibilidad(**argumentos) == 50
    assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
        **argumentos
    )

    perfil_c = _perfil_valido(horario="TEMPRANO")
    perfil_d = _perfil_valido(horario="temprano")
    argumentos = _kwargs(perfil_c, perfil_d)
    assert calcular_compatibilidad(**argumentos) == 50
    assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
        **argumentos
    )


def test_normalizacion_optativa_recorta_y_unifica_mayusculas() -> None:
    validador = ValidadorPerfilCompatibilidad(normalizar_textos=True)
    perfil_a = validador.validar(
        habito_ids=[], preferencia_ids=[], horario="  Mañana  ", ocupacion=" Estudiante "
    )
    perfil_b = validador.validar(
        habito_ids=[], preferencia_ids=[], horario="mañana", ocupacion="estudiante"
    )
    assert perfil_a.horario == "mañana"
    assert perfil_a.ocupacion == "estudiante"
    assert _nuevo().calcular(perfil_a, perfil_b) == 60


def test_normalizacion_optativa_no_se_activa_en_la_funcion_publica() -> None:
    perfil_a = _perfil_valido(ocupacion=" Estudiante ")
    perfil_b = _perfil_valido(ocupacion="estudiante")
    assert calcular_compatibilidad(**_kwargs(perfil_a, perfil_b)) == 50


def test_identificadores_duplicados_y_tipos_de_coleccion() -> None:
    argumentos = {
        "habito_ids_a": [1, 1, 2],
        "habito_ids_b": (2, 2, 1, 3),
        "preferencia_ids_a": {7},
        "preferencia_ids_b": range(7, 9),
    }
    assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
        **argumentos
    )
    validado = ValidadorPerfilCompatibilidad().validar(
        habito_ids=[1, 1, 2], preferencia_ids=[7, 7]
    )
    assert validado.habito_ids == frozenset({1, 2})
    assert validado.preferencia_ids == frozenset({7})


# ---------------------------------------------------------------------------
# 4. Inyección de política y sustitución de colaboradores
# ---------------------------------------------------------------------------


class PoliticaFija:
    def __init__(self, valor: int) -> None:
        self.valor = valor
        self.llamadas: list[tuple[PerfilCompatibilidad, PerfilCompatibilidad]] = []

    def puntuar(
        self, perfil_a: PerfilCompatibilidad, perfil_b: PerfilCompatibilidad
    ) -> int:
        self.llamadas.append((perfil_a, perfil_b))
        return self.valor


class FormateadorFijo:
    def __init__(self, valor: int) -> None:
        self.valor = valor
        self.recibidos: list[int] = []

    def formatear(self, puntos: int) -> int:
        self.recibidos.append(puntos)
        return self.valor


def test_calculador_usa_la_politica_inyectada() -> None:
    politica = PoliticaFija(77)
    calculador = CalculadorCompatibilidadRefactor(
        politica=politica, formateador=FormateadorCompatibilidad()
    )
    perfil = PerfilCompatibilidad()
    assert calculador.calcular(perfil, perfil) == 77
    assert politica.llamadas == [(perfil, perfil)]


def test_calculador_usa_el_formateador_inyectado() -> None:
    formateador = FormateadorFijo(42)
    calculador = CalculadorCompatibilidadRefactor(
        politica=PoliticaFija(61), formateador=formateador
    )
    assert calculador.calcular(PerfilCompatibilidad(), PerfilCompatibilidad()) == 42
    assert formateador.recibidos == [61]


def test_politica_mock_confirma_el_contrato() -> None:
    politica = Mock()
    politica.puntuar.return_value = 61
    calculador = CalculadorCompatibilidadRefactor(
        politica=politica, formateador=FormateadorCompatibilidad()
    )
    perfil_a = PerfilCompatibilidad(horario="temprano")
    perfil_b = PerfilCompatibilidad(horario="temprano")
    assert calculador.calcular(perfil_a, perfil_b) == 61
    politica.puntuar.assert_called_once_with(perfil_a, perfil_b)


def test_politica_compuesta_solo_con_regla_de_habitos() -> None:
    politica = PoliticaCompatibilidadEstandar(reglas=(ReglaHabitosComunes(),))
    perfil = PerfilCompatibilidad(habito_ids=frozenset({1, 2}))
    assert politica.puntuar(perfil, perfil) == 60


def test_nueva_regla_se_agrega_sin_tocar_el_orquestador() -> None:
    regla_extra = ReglaAtributosTipados(
        atributos=(AtributoTipado("horario", lambda _a, _b: True, puntos=7),)
    )
    politica = PoliticaCompatibilidadEstandar(
        reglas=(ReglaHabitosComunes(), ReglaPreferenciasComunes(), regla_extra)
    )
    calculador = CalculadorCompatibilidadRefactor(
        politica=politica, formateador=FormateadorCompatibilidad()
    )
    assert calculador.calcular(PerfilCompatibilidad(), PerfilCompatibilidad()) == 57


def test_formateador_recorta_al_rango_publico() -> None:
    formateador = FormateadorCompatibilidad()
    assert formateador.formatear(-5) == 0
    assert formateador.formatear(115) == 100
    assert formateador.formatear(70) == 70
    assert formateador.describir(70) == "70%"


# ---------------------------------------------------------------------------
# 5. Casos límite y reglas puntuales
# ---------------------------------------------------------------------------


def test_perfiles_vacios_parten_de_cincuenta() -> None:
    assert calcular_compatibilidad(
        habito_ids_a=[], habito_ids_b=[], preferencia_ids_a=[], preferencia_ids_b=[]
    ) == 50


def test_nivel_de_orden_adyacente_y_lejano() -> None:
    adyacente = {
        "habito_ids_a": [],
        "habito_ids_b": [],
        "preferencia_ids_a": [],
        "preferencia_ids_b": [],
        "nivel_orden_a": 2,
        "nivel_orden_b": 3,
    }
    lejano = {**adyacente, "nivel_orden_b": 5}
    assert calcular_compatibilidad(**adyacente) == 55
    assert calcular_compatibilidad(**lejano) == 50


def test_nivel_de_orden_requiere_ambos_valores() -> None:
    argumentos = {
        "habito_ids_a": [],
        "habito_ids_b": [],
        "preferencia_ids_a": [],
        "preferencia_ids_b": [],
        "nivel_orden_a": 3,
        "nivel_orden_b": None,
    }
    assert calcular_compatibilidad(**argumentos) == 50


def test_booleanos_solo_suman_si_el_primero_fue_declarado() -> None:
    base = {
        "habito_ids_a": [],
        "habito_ids_b": [],
        "preferencia_ids_a": [],
        "preferencia_ids_b": [],
    }
    assert calcular_compatibilidad(**base, fuma_a=False, fuma_b=False) == 55
    assert calcular_compatibilidad(**base, fuma_a=None, fuma_b=False) == 50
    assert calcular_compatibilidad(**base, fuma_a=True, fuma_b=None) == 50


def test_texto_vacio_cuenta_como_coincidencia_heredada() -> None:
    argumentos = {
        "habito_ids_a": [],
        "habito_ids_b": [],
        "preferencia_ids_a": [],
        "preferencia_ids_b": [],
        "horario_a": "",
        "horario_b": "",
        "ocupacion_a": "",
        "ocupacion_b": "",
    }
    assert calcular_compatibilidad(**argumentos) == 60
    assert calcular_compatibilidad(**argumentos) == CompatibilidadHeredada.calcular(
        **argumentos
    )


def test_topes_de_habitos_y_preferencias() -> None:
    muchos = {
        "habito_ids_a": list(range(10)),
        "habito_ids_b": list(range(10)),
        "preferencia_ids_a": list(range(100, 110)),
        "preferencia_ids_b": list(range(100, 110)),
    }
    # 50 + 20 (tope hábitos) + 20 (tope preferencias).
    assert calcular_compatibilidad(**muchos) == 90


def test_el_puntaje_nunca_sale_del_rango_publico() -> None:
    perfil = {
        "habito_ids_a": list(range(50)),
        "habito_ids_b": list(range(50)),
        "preferencia_ids_a": list(range(50)),
        "preferencia_ids_b": list(range(50)),
        "fuma_a": True,
        "fuma_b": True,
        "tiene_mascotas_a": True,
        "tiene_mascotas_b": True,
        "horario_a": "flexible",
        "horario_b": "flexible",
        "nivel_orden_a": 3,
        "nivel_orden_b": 3,
        "ocupacion_a": "estudiante",
        "ocupacion_b": "estudiante",
    }
    assert calcular_compatibilidad(**perfil) == 100
