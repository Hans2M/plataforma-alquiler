"""Oráculo congelado del cálculo de compatibilidad anterior a la S27.

Este módulo es una copia intencional de la función original. Las pruebas de
paridad comparan la implementación refactorizada contra este oráculo para
detectar regresiones de comportamiento. No debe usarse en producción ni
modificarse durante el taller: cambiarlo invalidaría la comparación.
"""

from collections.abc import Sequence


class CompatibilidadHeredada:
    """Comportamiento observable de ``calcular_compatibilidad`` en S26."""

    @staticmethod
    def calcular(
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

        puntos = 50
        puntos += min(20, 5 * len(set(habito_ids_a) & set(habito_ids_b)))
        puntos += min(20, 5 * len(set(preferencia_ids_a) & set(preferencia_ids_b)))

        if fuma_a is not None and fuma_a == fuma_b:
            puntos += 5
        if tiene_mascotas_a is not None and tiene_mascotas_a == tiene_mascotas_b:
            puntos += 5
        if horario_a is not None and horario_a == horario_b:
            puntos += 5
        if ocupacion_a is not None and ocupacion_a == ocupacion_b:
            puntos += 5
        if (
            nivel_orden_a is not None
            and nivel_orden_b is not None
            and abs(nivel_orden_a - nivel_orden_b) <= 1
        ):
            puntos += 5

        return min(100, puntos)
