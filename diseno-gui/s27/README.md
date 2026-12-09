# Sesión 27 — Mantenibilidad, cohesión, complejidad y Clean Code en AlojaRed

**Curso:** Diseño Detallado de Software — IS040603 — Unidad IV
**Caso adaptado:** Plataforma Web de Gestión y Búsqueda de Alojamientos (AlojaRed)
**Fecha:** 2026-12-09
**Rama:** `sesion-27`

Este paquete adapta el taller de la S27 al módulo real de compatibilidad de convivencia de AlojaRed. La práctica original usa un clasificador de incidencias TI en Java 17; sus conceptos —diagnóstico, separación de validación/política/formato, paridad y ADR— se trasladaron al stack real del proyecto (Python 3.13 + FastAPI + SQLAlchemy), sin cambiar la API pública ni la base de datos.

## 1. Qué se refactorizó

El archivo `backend/dominio/compatibilidad.py` contenía una función de 55 líneas con 14 parámetros keyword-only. En un solo cuerpo acumulaba el puntaje base, las reglas de hábitos y preferencias, cinco reglas tipadas y el recorte a 100.

La versión nueva separa:

| Componente                                     | Responsabilidad                                                                  |
| ---------------------------------------------- | -------------------------------------------------------------------------------- |
| `PerfilCompatibilidad`                       | Objeto de valor inmutable con los siete datos de un perfil.                      |
| `ValidadorPerfilCompatibilidad`              | Valida tipos, convierte listas a `frozenset` y ofrece normalización opt-in.   |
| `PoliticaCompatibilidad`                     | Protocolo `puntuar(perfil_a, perfil_b)`.                                       |
| `PoliticaCompatibilidadEstandar`             | Suma 50 puntos base y compone las reglas.                                        |
| `ReglaHabitosComunes`                        | 5 puntos por hábito común, tope 20.                                            |
| `ReglaPreferenciasComunes`                   | 5 puntos por preferencia común, tope 20.                                        |
| `ReglaAtributosTipados` + `AtributoTipado` | 5 puntos por campo tipado coincidente; lista extensible.                         |
| `FormateadorCompatibilidad`                  | Lleva el puntaje al entero público 0..100.                                      |
| `CalculadorCompatibilidadRefactor`           | Coordina política y formateador; no conoce reglas concretas ni infraestructura. |
| `calcular_compatibilidad`                    | Fachada con la firma y el retorno históricos.                                   |
| `CompatibilidadHeredada`                     | Oráculo congelado para pruebas de paridad.                                      |

**Contrato preservado:** mismos 14 parámetros keyword-only, mismos valores por defecto y retorno `int`. Los llamadores `backend/repositorios/companeros.py` y `backend/pruebas/falsos.py` no se modificaron.

## 2. Archivos de la entrega

| Archivo                                                | Contenido                                                                                                               |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| `S27_Informe_Mantenibilidad_CleanCode_AlojaRed.docx` | Informe consolidado: portada, índice, diagnóstico, diseño, código, pruebas, ADR y anexos.                           |
| `S27_Informe_Mantenibilidad_CleanCode_AlojaRed.pdf`  | Misma versión en PDF para revisión y verificación visual.                                                            |
| `01_diagnostico_inicial.csv`                         | Diez hallazgos con archivo:línea, impacto y severidad.                                                                 |
| `02_diseno_responsabilidades.csv`                    | Doce elementos de diseño con responsabilidad, razón de cambio y dependencia.                                          |
| `03_verificacion_pruebas.csv`                        | Quince casos TC-27-01 a TC-27-15 con resultado observado.                                                               |
| `matriz_antes_despues.csv`                           | Comparación honesta por cohesión, complejidad, nombres, responsabilidades, dependencias, contrato, pruebas y tamaño. |
| `trazabilidad.csv`                                   | Requisito → decisión → componente → prueba → resultado.                                                            |
| `diagrama_componentes.mmd`                           | Diagrama Mermaid de componentes y dirección de dependencia.                                                            |
| `diagrama_componentes.png`                           | Render del diagrama para el informe.                                                                                    |
| `ADR-027.md`                                         | Contexto, opciones, decisión, consecuencias, evidencias, revisión por pares y declaración de IA.                     |
| `revision_pares.md` / `revision_pares.csv`         | Plantilla sin firmar para un revisor distinto del autor.                                                                |
| `README.md`                                          | Este documento.                                                                                                         |

Código y pruebas:

- `backend/dominio/compatibilidad.py` (refactorizado)
- `backend/pruebas/test_mantenibilidad_s27.py` (39 pruebas)
- `backend/pruebas/oraculo_compatibilidad.py` (oráculo congelado)

## 3. Resultados verificados

| Verificación                   | Resultado                                 |
| ------------------------------- | ----------------------------------------- |
| Pruebas S27                     | **39 passed** en 0.52 s             |
| Suite completa del backend      | **144 passed, 1 warning** en 2.22 s |
| Paridad aleatoria               | 20 000/20 000 pares iguales al oráculo   |
| Complejidad máxima (radon)     | **12 (C) → 6 (B)**                 |
| Complejidad promedio por bloque | **12.00 → 2.03**                   |
| Bloques analizados              | 1 → 33                                   |
| Índice de mantenibilidad       | **79.00 (A) → 49.79 (A)**          |
| LOC / SLOC                      | 55 / 36 → 313 / 206                      |

Lectura honesta de las métricas: la complejidad **local** baja, pero el módulo crece y la complejidad **total** sube de 12 a 67 porque ahora hay 33 bloques. El índice de mantenibilidad baja por el volumen, aunque sigue en categoría A. No se presenta una cifra aislada como garantía de calidad; el detalle está en `matriz_antes_despues.csv`, en el informe y en el ADR-027.

## 4. Cómo reproducir

Requisitos: Python 3.11 o superior (probado con 3.13.0), pytest 9.x, radon 6.x. Las dependencias del backend están en `backend/requirements.txt`.

```bash
# Desde la raíz del repositorio plataforma-alquiler
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r backend/requirements.txt radon

cd backend
..\.venv\Scripts\python.exe -m pytest pruebas/test_mantenibilidad_s27.py -v
..\.venv\Scripts\python.exe -m pytest pruebas -q

# Métricas
..\.venv\Scripts\python.exe -m radon cc -s -a dominio/compatibilidad.py
..\.venv\Scripts\python.exe -m radon mi -s dominio/compatibilidad.py
..\.venv\Scripts\python.exe -m radon raw -s dominio/compatibilidad.py
```

En Linux/macOS, sustituir `.venv/Scripts/python.exe` por `.venv/bin/python`.

Entorno usado para las salidas del informe:

- Windows 11, Python 3.13.0, pytest 9.2.0, radon 6.0.1.
- Mermaid CLI 12.2.0 para `diagrama_componentes.png`.
- LibreOffice 26.8.3.1 para convertir el DOCX a PDF y verificar la maquetación.

## 5. Decisiones de diseño y límites

1. **La fachada conserva los 14 parámetros.** No se puede eliminar la lista larga del contrato público sin romper a los llamadores; el objetivo fue que esa lista no se propague a los componentes internos.
2. **La normalización es opt-in.** El modo por defecto compara exactamente como antes. Normalizar espacios y mayúsculas por defecto habría cambiado el puntaje de perfiles existentes; se documenta como una decisión de negocio pendiente, no como un refactor silencioso.
3. **Los tipos inválidos ahora producen `ErrorCompatibilidad`.** Antes podían producir `TypeError` en una comparación interna. Es un endurecimiento deliberado para entradas fuera del dominio; los llamadores actuales envían datos tipados por los esquemas y modelos.
4. **El oráculo es una copia manual.** Se mantiene separado del código de producción y no debe cambiarse durante el taller. Si la lógica heredada cambia, la copia debe actualizarse de forma consciente.
5. **El diseño no es gratuitamente genérico.** Se descartó un motor de reglas configurado por datos: habría añadido un DSL y errores de interpretación que el caso no necesita.
6. **Las pruebas no demuestran ausencia total de defectos.** Cubren paridad, bordes, normalización, sustitución y errores de tipo en el dominio; la integración con la API sigue verificándose con la suite completa.

## 6. Recursos de la sesión

`recursos-s27/` son referencias de solo lectura. No se modificaron ni se eliminaron. La entrega incluye una comparación SHA-256 de sus 46 archivos antes y después, y el `git status` del repositorio demuestra que los cambios se limitan a:

- `backend/dominio/compatibilidad.py` (modificado)
- `backend/pruebas/oraculo_compatibilidad.py` (nuevo)
- `backend/pruebas/test_mantenibilidad_s27.py` (nuevo)
- `diseno-gui/s27/` (nuevo)

## 7. Declaración de uso de inteligencia artificial

Se utilizó asistencia de IA para ordenar el diagnóstico y proponer la separación de responsabilidades. Las decisiones se contrastaron con el código real y con la guía de la S27. Las pruebas, métricas y salidas de terminal se ejecutaron en este equipo y se copiaron sin inventar cifras. No se usaron credenciales, datos personales reales ni datos de producción.

La revisión por pares queda pendiente de la firma de un compañero distinto del autor. La plantilla está lista y sin firmar, tal como exige la guía.

## 8. Vínculo versionado

- **Ruta de la entrega:** `plataforma-alquiler/diseno-gui/s27/`
- **Archivo principal:** `S27_Informe_Mantenibilidad_CleanCode_AlojaRed.docx`

El marcador debe reemplazarse por el hash real después del commit de la Sesión 27. No se realizó commit sin pedido expreso.
