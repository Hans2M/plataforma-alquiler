# Sesión 19 — Arquitectura de información y navegación de AlojaRed

Entregables de la práctica de **Diseño Detallado de Software — FIIS-UNAS** aplicados al software real **AlojaRed** (`plataforma-alquiler`). La documentación se basa en la inspección del frontend y del endpoint de registro; **no se modificó ningún archivo de `frontend`, `backend` ni `sql`**.

## 1. Contexto verificado

- **Rama:** `sesion-19`
- **Commit base inspeccionado:** `6866cbf` (`docs: definir la arquitectura en capas en el README`)
- **Roles reales:** Visitante, Buscador, Arrendador, Administrador.
- **Encabezado real:** Explorar, Mi panel, Mis alojamientos, Compartir vivienda, Administración, Identidad, Ingresar, Registrarse; además, “Salir” cuando hay sesión y un control de tema.

### Rutas reales del frontend

| Ruta | Pantalla | Acceso |
|---|---|---|
| `/` | Explorar / catálogo público | Todos |
| `/alojamientos/:id` | Detalle de alojamiento | Todos |
| `/ingresar` | Iniciar sesión | Visitante |
| `/registro` | Crear cuenta | Visitante; sin guardia de sesión (DT-10) |
| `/panel` | Mi panel | Autenticado |
| `/mis-alojamientos` | Mis alojamientos | Arrendador |
| `/companeros` | Compartir vivienda | Buscador |
| `/verificacion` | Identidad / verificación | Autenticado |
| `/administracion` | Supervisión de la plataforma | Administrador |
| `/administracion/catalogos` | Catálogos | Administrador |

## 2. Entregables

| Archivo | Actividad | Contenido |
|---|---|---|
| `inventario_contenidos.csv` | A | Inventario jerárquico de cuatro secciones y diez destinos secundarios, con perfil, tarea y requisito |
| `mapa_sitio.mmd` | A | Mapa jerárquico de AlojaRed con rutas, perfiles y retornos |
| `escenarios.csv` | B | Escenarios E-01 (crear cuenta) y E-02 (consultar/gestionar) |
| `flujo_registro.mmd` | D | Flujo F-01 con validación, error, confirmación, fallo técnico y salidas |
| `wireflow.mmd` | F | Wireflow de nueve pantallas/estados con error de validación y cancelación diferenciados |
| `puntos_interaccion.csv` | E | Catorce puntos de interacción verificados en el frontend |
| `trazabilidad_gui.csv` | G | Matriz requisito → pantalla → flujo → punto → prueba → evidencia |
| `ADR-019.md` | G | Decisión de arquitectura, alternativas, riesgos, deuda UX y vínculo versionado |
| `revision_pares.csv` | Revisión | Cinco criterios listos para que un compañero evalúe y firme |
| `README.md` | Guía | Este documento |

## 3. Cómo leer los diagramas

Los tres diagramas están en **Mermaid**. Se pueden abrir en:

- https://mermaid.live/
- VS Code con una extensión compatible con Mermaid.
- GitHub, si el repositorio renderiza archivos `.mmd` mediante una extensión o una vista previa compatible.

## 4. Hallazgos principales de la interfaz actual

1. **No existe una sección “Ayuda”** en el encabezado. No se inventó un destino en el mapa; la ausencia se registra como deuda técnica **DT-01** en `ADR-019.md`.
2. **“Identidad” es ambiguo.** En el código apunta a `/verificacion` y la pantalla se titula “Verificación de identidad”. Se documenta como **DT-02** y se propone usar el rótulo largo.
3. **El registro no tiene botón “Cancelar”.** Las salidas reales son la marca AlojaRed o “Explorar” (`/`), los enlaces “Iniciar sesión” o “Ingresar” (`/ingresar`) y el botón Atrás. Al salir se pierde el estado local. Se registra como **DT-03** y se modela explícitamente en `flujo_registro.mmd` y `wireflow.mmd`.
4. **La confirmación del registro es transitoria.** El mensaje “Cuenta creada. Ahora puedes ingresar.” se muestra 900 ms y luego se redirige a `/ingresar`. Se registra como **DT-04**.
5. **La validación conserva los datos.** `Registro.jsx` mantiene el estado `f` y no lo reinicia cuando `validar` devuelve un error; esto satisface **RF-03**.
6. **Los errores se anuncian con `role="alert"` y las confirmaciones con `role="status"`.** Es una base correcta para **RNF-UX-02**, aunque falta asociar cada error a su campo.
7. **Existe foco visible** (`:focus-visible` en `estilos.css`) y controles con etiquetas accesibles; no hay enlace “Saltar al contenido”, lo que se registra como **DT-06**.
8. **`/registro` no tiene guardia de sesión.** A diferencia de `/ingresar`, un usuario autenticado puede abrir el formulario por URL; el encabezado no lo muestra, pero la ruta sigue accesible. Se registra como **DT-10**.

## 5. Estructura de información adoptada

| Sección principal | Destinos secundarios |
|---|---|
| **1. Explorar** | Buscar alojamientos (`/`), Detalle de alojamiento (`/alojamientos/:id`) |
| **2. Mi panel y cuenta** | Mi panel (`/panel`), Identidad / Verificación de identidad (`/verificacion`), Ingresar (`/ingresar`), Registrarse (`/registro`) |
| **3. Publicar y convivir** | Mis alojamientos (`/mis-alojamientos`), Compartir vivienda (`/companeros`) |
| **4. Administración** | Supervisión de la plataforma (`/administracion`), Catálogos (`/administracion/catalogos`) |

La agrupación es una decisión de arquitectura; las etiquetas visibles del encabezado se conservan para no romper el reconocimiento. “Mi panel y cuenta” y “Publicar y convivir” son rótulos de sección, no pantallas nuevas.

## 6. Revisión por pares

`revision_pares.csv` contiene los cinco criterios de la guía con las columnas `cumple_parcial_no`, `observacion`, `accion_correctiva` y `revisor` en blanco. Un compañero debe:

1. Evaluar cada criterio con **C** (cumple), **P** (parcial) o **N** (no cumple).
2. Escribir una observación y, si corresponde, una acción correctiva.
3. Firmar con su nombre en la columna `revisor`.

## 7. Vínculo versionado

- **Commit de este entregable:** `[INSERTAR_HASH_COMMIT_AQUI]`
- **Ruta:** `diseno-gui/s19/`
- **Diagramas:** `mapa_sitio.mmd`, `flujo_registro.mmd`, `wireflow.mmd`

El marcador debe reemplazarse por el hash real después del commit de la Sesión 19.

## 8. Nota de honestidad técnica

Este paquete documenta el sistema **tal como está** y distingue entre lo implementado y lo propuesto. Las brechas de “Ayuda”, “Identidad”, cancelación del registro, confirmación transitoria y errores no asociados a campos se presentan como deuda UX, no como funcionalidades existentes. No se alteró el código de la aplicación.
