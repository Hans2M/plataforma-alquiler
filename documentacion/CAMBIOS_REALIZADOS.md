# Cambios realizados en la base de datos y en el sistema

**Proyecto:** Plataforma Web de Gestión y Búsqueda de Alojamientos
**Repositorio:** <https://github.com/Hans2M/plataforma-alquiler>
**Periodo documentado:** mejoras de perfil de convivencia (fase 1) y UBIGEO + catálogos administrables (fase 2)

---

## 1. Enlaces

| Elemento | Enlace |
|---|---|
| Repositorio | <https://github.com/Hans2M/plataforma-alquiler> |
| Commit fase 1 (perfil de convivencia) | <https://github.com/Hans2M/plataforma-alquiler/commit/3367ed6> |
| Commit fase 2 (UBIGEO y catálogos) | <https://github.com/Hans2M/plataforma-alquiler/commit/33bb10e> |
| Migración 04 | [`sql/04_mejoras_perfil_convivencia.sql`](../sql/04_mejoras_perfil_convivencia.sql) |
| Migración 05 | [`sql/05_ubigeo_y_catalogos.sql`](../sql/05_ubigeo_y_catalogos.sql) |
| Migración 06 | [`sql/06_migracion_textos_convivencia.sql`](../sql/06_migracion_textos_convivencia.sql) |

---

## 2. Resumen ejecutivo

Se trabajó **solo con migraciones aditivas e idempotentes**. No se eliminó ninguna tabla ni columna del diseño original, no se renombró nada y no se rompió ningún endpoint ni pantalla existente.

| Métrica | Antes | Después |
|---|---|---|
| Tablas en el esquema `alquiler` | 10 | **19** (+9) |
| Columnas nuevas en tablas existentes | — | **17** |
| Tablas puente M:N | 1 | **4** (+3) |
| Catálogos | 1 (`comodidades`) | **5** |
| Migraciones SQL | `01`–`03` | **`01`–`06`** |
| Endpoints de catálogos | — | **10** |
| Pruebas backend | — | **105 en verde** |

### Las tres migraciones

| Archivo | Qué hace | Idempotente |
|---|---|---|
| `sql/04_mejoras_perfil_convivencia.sql` | Catálogos de hábitos/preferencias, tablas puente y campos tipados del perfil | Sí (`IF NOT EXISTS`, `ON CONFLICT`) |
| `sql/05_ubigeo_y_catalogos.sql` | UBIGEO INEI 2026, tipos de alojamiento, estados editables, FKs, índices y relleno de datos | Sí (`IF NOT EXISTS`, `DO` blocks, `ON CONFLICT`) |
| `sql/06_migracion_textos_convivencia.sql` | Pasa frases reconocidas de `habitos`/`preferencias` a las tablas puente | Sí (`ON CONFLICT DO NOTHING`) |

> **Compatibilidad:** las columnas de texto heredadas `alojamientos.distrito`, `alojamientos.tipo`, `perfiles_companero.habitos` y `perfiles_companero.preferencias` **siguen existiendo** y siguen siendo la referencia para clientes antiguos. La información nueva vive en paralelo.

---

## 3. Diagrama de relaciones

Solo se muestran los atributos clave (PK/FK). El detalle completo está en las secciones 4 y 5.

```mermaid
erDiagram
    USUARIOS ||--|| BUSCADORES : "extiende"
    USUARIOS ||--|| ARRENDADORES : "extiende"
    ARRENDADORES ||--o{ ALOJAMIENTOS : "publica"
    ALOJAMIENTOS ||--o{ IMAGENES_ALOJAMIENTO : "tiene"
    ALOJAMIENTOS }o--o{ COMODIDADES : "alojamiento_comodidades"
    BUSCADORES ||--o| PERFILES_COMPANERO : "tiene"
    PERFILES_COMPANERO }o--o{ CATALOGO_HABITOS : "perfil_habitos"
    PERFILES_COMPANERO }o--o{ CATALOGO_PREFERENCIAS : "perfil_preferencias"
    USUARIOS ||--o{ VERIFICACIONES_IDENTIDAD : "solicita/revisa"
    USUARIOS ||--o{ REGISTROS_ACCESO : "genera"

    UBIGEO_DEPARTAMENTOS ||--o{ UBIGEO_PROVINCIAS : "contiene"
    UBIGEO_PROVINCIAS ||--o{ UBIGEO_DISTRITOS : "contiene"
    UBIGEO_DISTRITOS ||--o{ ALOJAMIENTOS : "ubica"
    UBIGEO_DISTRITOS ||--o{ PERFILES_COMPANERO : "ubica"
    TIPOS_ALOJAMIENTO ||--o{ ALOJAMIENTOS : "clasifica"
    CATALOGO_ESTADOS ||--o{ USUARIOS : "etiqueta estado"
    CATALOGO_ESTADOS ||--o{ ALOJAMIENTOS : "etiqueta estado"
    CATALOGO_ESTADOS ||--o{ PERFILES_COMPANERO : "etiqueta estado"
    CATALOGO_ESTADOS ||--o{ VERIFICACIONES_IDENTIDAD : "etiqueta estado"
    CATALOGO_ESTADOS ||--o{ REGISTROS_ACCESO : "etiqueta acción"

    USUARIOS {
        bigint usuario_id PK
        varchar correo UK
        varchar rol
        varchar estado_cuenta
        varchar dominio_estado
    }
    ALOJAMIENTOS {
        bigint alojamiento_id PK
        bigint arrendador_id FK
        varchar distrito "texto heredado"
        varchar tipo "texto heredado"
        integer distrito_id FK
        smallint tipo_id FK
        varchar estado
        varchar dominio_estado
    }
    PERFILES_COMPANERO {
        bigint perfil_id PK
        bigint buscador_id FK
        text habitos "texto heredado"
        text preferencias "texto heredado"
        integer distrito_id FK
        smallint edad
        varchar genero
        varchar genero_preferido
    }
    UBIGEO_DEPARTAMENTOS {
        smallint departamento_id PK
        char codigo UK
        varchar nombre UK
    }
    UBIGEO_PROVINCIAS {
        smallint provincia_id PK
        smallint departamento_id FK
        char codigo UK
        varchar nombre
    }
    UBIGEO_DISTRITOS {
        integer distrito_id PK
        smallint provincia_id FK
        char codigo UK
        varchar nombre
    }
    TIPOS_ALOJAMIENTO {
        smallint tipo_id PK
        varchar codigo UK
        varchar nombre UK
        smallint orden
        boolean activo
    }
    CATALOGO_ESTADOS {
        varchar dominio PK
        varchar codigo PK
        varchar nombre
        smallint orden
        boolean activo
    }
    CATALOGO_HABITOS {
        smallint habito_id PK
        varchar nombre UK
        varchar categoria
    }
    CATALOGO_PREFERENCIAS {
        smallint preferencia_id PK
        varchar nombre UK
        varchar categoria
    }
```

---

## 4. Tablas nuevas

### 4.1 `alquiler.ubigeo_departamentos`

Catálogo raíz de ubicación (25 departamentos del Perú, INEI 2026).

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `departamento_id` | `SMALLINT` | No | IDENTITY | PK |
| `codigo` | `CHAR(2)` | No | — | UNIQUE, `^[0-9]{2}$` |
| `nombre` | `VARCHAR(60)` | No | — | UNIQUE, no vacío |

- **PK:** `departamento_id`
- **Hijos:** `ubigeo_provincias` (1:N)

### 4.2 `alquiler.ubigeo_provincias`

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `provincia_id` | `SMALLINT` | No | IDENTITY | PK |
| `departamento_id` | `SMALLINT` | No | — | FK → `ubigeo_departamentos` |
| `codigo` | `CHAR(4)` | No | — | UNIQUE, `^[0-9]{4}$` |
| `nombre` | `VARCHAR(80)` | No | — | UNIQUE junto a `departamento_id` |

- **FK:** `fk_ubigeo_provincias_departamento` — `ON DELETE RESTRICT`
- **Índice:** `idx_ubigeo_provincias_departamento (departamento_id)`

### 4.3 `alquiler.ubigeo_distritos`

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `distrito_id` | `INTEGER` | No | IDENTITY | PK |
| `provincia_id` | `SMALLINT` | No | — | FK → `ubigeo_provincias` |
| `codigo` | `CHAR(6)` | No | — | UNIQUE, `^[0-9]{6}$` |
| `nombre` | `VARCHAR(100)` | No | — | UNIQUE junto a `provincia_id` |

- **FK:** `fk_ubigeo_distritos_provincia` — `ON DELETE RESTRICT`
- **Índice:** `idx_ubigeo_distritos_provincia (provincia_id)`
- **Referenciada por:** `alojamientos.distrito_id` y `perfiles_companero.distrito_id`
- **Datos:** 1 892 distritos. El código UBIGEO es la clave natural (`100601` = Rupa-Rupa).

### 4.4 `alquiler.tipos_alojamiento`

Catálogo administrable de tipos. El `codigo` lo fija la aplicación; el administrador edita nombre, descripción, orden y visibilidad.

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `tipo_id` | `SMALLINT` | No | IDENTITY | PK |
| `codigo` | `VARCHAR(40)` | No | — | UNIQUE, `^[a-z0-9_]{2,40}$` |
| `nombre` | `VARCHAR(60)` | No | — | UNIQUE, no vacío |
| `descripcion` | `VARCHAR(200)` | Sí | — | — |
| `orden` | `SMALLINT` | No | `0` | — |
| `activo` | `BOOLEAN` | No | `TRUE` | — |

- **Referenciada por:** `alojamientos.tipo_id` (`ON DELETE RESTRICT`)
- **Datos iniciales:** Habitación, Departamento, Casa, Compartido.

### 4.5 `alquiler.catalogo_estados`

Tabla genérica de etiquetas por dominio. Permite editar el texto mostrado sin tocar los códigos que usa la lógica.

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `dominio` | `VARCHAR(30)` | No | — | PK compuesta |
| `codigo` | `VARCHAR(20)` | No | — | PK compuesta |
| `nombre` | `VARCHAR(60)` | No | — | no vacío |
| `descripcion` | `VARCHAR(200)` | Sí | — | — |
| `orden` | `SMALLINT` | No | `0` | — |
| `activo` | `BOOLEAN` | No | `TRUE` | — |

- **PK:** `(dominio, codigo)`
- **Dominios permitidos:** `cuenta`, `alojamiento`, `verificacion`, `perfil`, `acceso`
- **Datos iniciales:** 15 filas (ver sección 9).
- **Importante:** el catálogo **no permite crear códigos nuevos** desde la interfaz; los códigos siguen validados por las restricciones `CHECK` originales de cada tabla.

### 4.6 `alquiler.catalogo_habitos`

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `habito_id` | `SMALLINT` | No | IDENTITY | PK |
| `nombre` | `VARCHAR(80)` | No | — | UNIQUE, no vacío |
| `categoria` | `VARCHAR(30)` | No | `'convivencia'` | `convivencia`/`rutina`/`ocio` |
| `orden` | `SMALLINT` | No | `0` | — |
| `activo` | `BOOLEAN` | No | `TRUE` | — |

- **Relación:** N:M con `perfiles_companero` mediante `perfil_habitos`.
- **Datos iniciales:** 19 hábitos.

### 4.7 `alquiler.catalogo_preferencias`

| Columna | Tipo | Nulo | Default | Restricción |
|---|---|---|---|---|
| `preferencia_id` | `SMALLINT` | No | IDENTITY | PK |
| `nombre` | `VARCHAR(100)` | No | — | UNIQUE, no vacío |
| `categoria` | `VARCHAR(30)` | No | `'convivencia'` | `convivencia`/`perfil` |
| `orden` | `SMALLINT` | No | `0` | — |
| `activo` | `BOOLEAN` | No | `TRUE` | — |

- **Relación:** N:M con `perfiles_companero` mediante `perfil_preferencias`.
- **Datos iniciales:** 10 preferencias.

### 4.8 `alquiler.perfil_habitos` (tabla puente)

| Columna | Tipo | Nulo | Restricción |
|---|---|---|---|
| `perfil_id` | `BIGINT` | No | PK, FK → `perfiles_companero` `ON DELETE CASCADE` |
| `habito_id` | `SMALLINT` | No | PK, FK → `catalogo_habitos` `ON DELETE RESTRICT` |

- **PK:** `pk_perfil_habitos (perfil_id, habito_id)`
- **Índice:** `idx_perfil_habitos_habito (habito_id)`

### 4.9 `alquiler.perfil_preferencias` (tabla puente)

| Columna | Tipo | Nulo | Restricción |
|---|---|---|---|
| `perfil_id` | `BIGINT` | No | PK, FK → `perfiles_companero` `ON DELETE CASCADE` |
| `preferencia_id` | `SMALLINT` | No | PK, FK → `catalogo_preferencias` `ON DELETE RESTRICT` |

- **PK:** `pk_perfil_preferencias (perfil_id, preferencia_id)`
- **Índice:** `idx_perfil_preferencias_preferencia (preferencia_id)`

---

## 5. Tablas existentes modificadas

Las 10 tablas originales se conservan. Solo cinco recibieron columnas nuevas; el resto quedó intacto.

### 5.1 `alquiler.usuarios`

| Columna nueva | Tipo | Nulo | Cálculo | Uso |
|---|---|---|---|---|
| `dominio_estado` | `VARCHAR(30)` | No | `GENERATED ALWAYS AS ('cuenta') STORED` | Dominio para la FK compuesta |

- **FK nueva:** `fk_usuarios_estado_cuenta (dominio_estado, estado_cuenta)` → `catalogo_estados(dominio, codigo)`
- **Columnas originales intactas**, incluido `CHECK estado_cuenta IN ('pendiente','verificada','suspendida')`.

### 5.2 `alquiler.alojamientos`

| Columna nueva | Tipo | Nulo | Default | Uso |
|---|---|---|---|---|
| `dominio_estado` | `VARCHAR(30)` | No | `GENERATED ALWAYS AS ('alojamiento') STORED` | Dominio de estado |
| `distrito_id` | `INTEGER` | Sí | — | FK → `ubigeo_distritos` |
| `tipo_id` | `SMALLINT` | Sí | — | FK → `tipos_alojamiento` |

- **FKs nuevas:**
  - `fk_alojamientos_distrito (distrito_id)` → `ubigeo_distritos` `ON DELETE RESTRICT`
  - `fk_alojamientos_tipo (tipo_id)` → `tipos_alojamiento` `ON DELETE RESTRICT`
  - `fk_alojamientos_estado (dominio_estado, estado)` → `catalogo_estados`
- **Índices nuevos:**
  - `idx_alojamientos_distrito_id (distrito_id)`
  - `idx_alojamientos_tipo_id (tipo_id)`
  - `idx_alojamientos_departamento (distrito_id, estado, precio)`
- **Textos heredados:** `distrito VARCHAR(100) NOT NULL` y `tipo VARCHAR(40) NOT NULL` se mantienen y se siguen llenando.
- **Relleno:** `tipo_id` se deduce de `tipo` cuando coincide con `codigo` o `nombre`; `distrito_id` se deduce del nombre de distrito **solo cuando es único** en todo el país.

### 5.3 `alquiler.perfiles_companero`

| Columna nueva | Tipo | Nulo | Default | Restricción / uso |
|---|---|---|---|---|
| `fuma` | `BOOLEAN` | Sí | — | — |
| `tiene_mascotas` | `BOOLEAN` | Sí | — | — |
| `horario` | `VARCHAR(15)` | Sí | — | `temprano`/`tarde`/`nocturno`/`flexible` |
| `nivel_orden` | `SMALLINT` | Sí | — | entre 1 y 5 |
| `ocupacion` | `VARCHAR(15)` | Sí | — | `estudiante`/`trabajador`/`ambos`/`otro` |
| `genero` | `VARCHAR(20)` | Sí | — | `femenino`/`masculino`/`otro`/`prefiero_no_decir` |
| `genero_preferido` | `VARCHAR(20)` | Sí | — | `femenino`/`masculino`/`mixto`/`indiferente` |
| `edad` | `SMALLINT` | Sí | — | entre 18 y 99 |
| `actualizado_en` | `TIMESTAMPTZ` | No | `CURRENT_TIMESTAMP` | se actualiza al guardar |
| `distrito_id` | `INTEGER` | Sí | — | FK → `ubigeo_distritos` |
| `dominio_estado` | `VARCHAR(30)` | No | `GENERATED ALWAYS AS ('perfil') STORED` | dominio de estado |

- **CHECK nuevos:** `ck_perfiles_horario`, `ck_perfiles_nivel_orden`, `ck_perfiles_ocupacion`, `ck_perfiles_genero`, `ck_perfiles_genero_preferido`, `ck_perfiles_edad`, `ck_perfiles_descripcion` (10–500 caracteres, `NOT VALID` para no fallar con datos antiguos).
- **FK nuevas:**
  - `fk_perfiles_distrito` → `ubigeo_distritos` `ON DELETE RESTRICT`
  - `fk_perfiles_estado (dominio_estado, estado)` → `catalogo_estados`
- **Índice nuevo:** `idx_perfiles_distrito (distrito_id)`
- **Textos heredados:** `habitos` y `preferencias` se conservan.

### 5.4 `alquiler.verificaciones_identidad`

| Columna nueva | Tipo | Nulo | Cálculo |
|---|---|---|---|
| `dominio_estado` | `VARCHAR(30)` | No | `GENERATED ALWAYS AS ('verificacion') STORED` |

- **FK nueva:** `fk_verificaciones_estado (dominio_estado, estado)` → `catalogo_estados`.

### 5.5 `alquiler.registros_acceso`

| Columna nueva | Tipo | Nulo | Cálculo |
|---|---|---|---|
| `dominio_accion` | `VARCHAR(30)` | No | `GENERATED ALWAYS AS ('acceso') STORED` |

- **FK nueva:** `fk_registros_accion (dominio_accion, accion)` → `catalogo_estados`.

### 5.6 Tablas sin cambios

`buscadores`, `arrendadores`, `comodidades`, `alojamiento_comodidades`, `imagenes_alojamiento`.

---

## 6. Matriz de relaciones

| Origen | Destino | Cardinalidad | FK | `ON DELETE` |
|---|---|---|---|---|
| `ubigeo_provincias` | `ubigeo_departamentos` | N:1 | `fk_ubigeo_provincias_departamento` | `RESTRICT` |
| `ubigeo_distritos` | `ubigeo_provincias` | N:1 | `fk_ubigeo_distritos_provincia` | `RESTRICT` |
| `alojamientos` | `ubigeo_distritos` | N:1 (opcional) | `fk_alojamientos_distrito` | `RESTRICT` |
| `perfiles_companero` | `ubigeo_distritos` | N:1 (opcional) | `fk_perfiles_distrito` | `RESTRICT` |
| `alojamientos` | `tipos_alojamiento` | N:1 (opcional) | `fk_alojamientos_tipo` | `RESTRICT` |
| `usuarios` | `catalogo_estados` | N:1 | `fk_usuarios_estado_cuenta` | `NO ACTION` |
| `alojamientos` | `catalogo_estados` | N:1 | `fk_alojamientos_estado` | `NO ACTION` |
| `perfiles_companero` | `catalogo_estados` | N:1 | `fk_perfiles_estado` | `NO ACTION` |
| `verificaciones_identidad` | `catalogo_estados` | N:1 | `fk_verificaciones_estado` | `NO ACTION` |
| `registros_acceso` | `catalogo_estados` | N:1 | `fk_registros_accion` | `NO ACTION` |
| `perfiles_companero` | `catalogo_habitos` | N:M | `fk_perfil_habitos_*` | `CASCADE` / `RESTRICT` |
| `perfiles_companero` | `catalogo_preferencias` | N:M | `fk_perfil_preferencias_*` | `CASCADE` / `RESTRICT` |

**Relaciones originales que no cambiaron:** usuarios→buscadores/arrendadores (1:1), arrendadores→alojamientos (1:N), alojamientos→imágenes (1:N), alojamientos↔comodidades (N:M), usuarios→verificaciones (1:N solicitante y revisor), usuarios→registros_acceso (1:N).

### Por qué columnas de dominio generadas

Una FK compuesta necesita dos columnas. En lugar de pedirle al cliente que envíe el dominio (y permitir inconsistencias), se usa una columna generada `STORED` que PostgreSQL calcula sola:

```sql
dominio_estado VARCHAR(30) GENERATED ALWAYS AS ('alojamiento'::VARCHAR(30)) STORED
```

Así la integridad referencial se refuerza en la base **sin** cambiar los `INSERT`/`UPDATE` de la aplicación.

---

## 7. Restricciones `CHECK` añadidas

| Nombre | Tabla | Regla |
|---|---|---|
| `ck_ubigeo_departamento_codigo` | `ubigeo_departamentos` | `^[0-9]{2}$` |
| `ck_ubigeo_departamento_nombre` | `ubigeo_departamentos` | nombre no vacío |
| `ck_ubigeo_provincia_codigo` | `ubigeo_provincias` | `^[0-9]{4}$` |
| `ck_ubigeo_distrito_codigo` | `ubigeo_distritos` | `^[0-9]{6}$` |
| `ck_tipos_alojamiento_codigo` | `tipos_alojamiento` | `^[a-z0-9_]{2,40}$` |
| `ck_tipos_alojamiento_nombre` | `tipos_alojamiento` | nombre no vacío |
| `ck_catalogo_estados_dominio` | `catalogo_estados` | dominio en la lista permitida |
| `ck_catalogo_estados_nombre` | `catalogo_estados` | nombre no vacío |
| `ck_catalogo_habitos_nombre` | `catalogo_habitos` | nombre no vacío |
| `ck_catalogo_habitos_categoria` | `catalogo_habitos` | `convivencia`/`rutina`/`ocio` |
| `ck_catalogo_preferencias_nombre` | `catalogo_preferencias` | nombre no vacío |
| `ck_catalogo_preferencias_categoria` | `catalogo_preferencias` | `convivencia`/`perfil` |
| `ck_perfiles_horario` | `perfiles_companero` | `temprano`/`tarde`/`nocturno`/`flexible` |
| `ck_perfiles_nivel_orden` | `perfiles_companero` | 1–5 |
| `ck_perfiles_ocupacion` | `perfiles_companero` | `estudiante`/`trabajador`/`ambos`/`otro` |
| `ck_perfiles_genero` | `perfiles_companero` | 4 valores permitidos |
| `ck_perfiles_genero_preferido` | `perfiles_companero` | 4 valores permitidos |
| `ck_perfiles_edad` | `perfiles_companero` | 18–99 |
| `ck_perfiles_descripcion` | `perfiles_companero` | 10–500 caracteres (`NOT VALID`) |

Los `CHECK` originales de `usuarios`, `alojamientos`, `perfiles_companero`, `verificaciones_identidad` y `registros_acceso` **se mantienen**, por lo que los códigos válidos siguen acotados.

---

## 8. Índices añadidos

| Índice | Tabla | Columnas | Motivo |
|---|---|---|---|
| `idx_ubigeo_provincias_departamento` | `ubigeo_provincias` | `departamento_id` | cascada de selects |
| `idx_ubigeo_distritos_provincia` | `ubigeo_distritos` | `provincia_id` | cascada de selects |
| `idx_alojamientos_distrito_id` | `alojamientos` | `distrito_id` | filtro por distrito |
| `idx_alojamientos_tipo_id` | `alojamientos` | `tipo_id` | filtro por tipo |
| `idx_alojamientos_departamento` | `alojamientos` | `distrito_id, estado, precio` | búsqueda combinada |
| `idx_perfiles_distrito` | `perfiles_companero` | `distrito_id` | coincidencias por distrito |
| `idx_perfil_habitos_habito` | `perfil_habitos` | `habito_id` | compatibilidad por hábito |
| `idx_perfil_preferencias_preferencia` | `perfil_preferencias` | `preferencia_id` | compatibilidad por preferencia |

Se conservan los 8 índices originales de `01_esquema_alquiler.sql` (incluido `idx_alojamientos_busqueda`).

---

## 9. Datos de catálogo cargados

### UBIGEO

| Nivel | Filas | Ejemplo |
|---|---|---|
| Departamentos | 25 | `10` = HUANUCO |
| Provincias | 196 | `1006` = LEONCIO PRADO |
| Distritos | 1 892 | `100601` = RUPA-RUPA |

En la base de demostración, Huánuco → Leoncio Prado → Rupa-Rupa corresponde a los ids internos `10`, `93` y `959`. **Los ids internos son `IDENTITY`**: para integraciones externas usa siempre el **código UBIGEO** (`100601`), no el id.

### Tipos de alojamiento

| `tipo_id` | `codigo` | `nombre` | `orden` |
|---|---|---|---|
| 1 | `habitacion` | Habitación | 10 |
| 2 | `departamento` | Departamento | 20 |
| 3 | `casa` | Casa | 30 |
| 4 | `compartido` | Compartido | 40 |

### Estados (`catalogo_estados`)

| Dominio | Código | Nombre | Orden |
|---|---|---|---|
| `cuenta` | `pendiente` | Pendiente | 10 |
| `cuenta` | `verificada` | Verificada | 20 |
| `cuenta` | `suspendida` | Suspendida | 30 |
| `alojamiento` | `activo` | Activo | 10 |
| `alojamiento` | `inactivo` | Inactivo | 20 |
| `alojamiento` | `alquilado` | Alquilado | 30 |
| `verificacion` | `pendiente` | Pendiente | 10 |
| `verificacion` | `aprobada` | Aprobada | 20 |
| `verificacion` | `rechazada` | Rechazada | 30 |
| `perfil` | `activo` | Activo | 10 |
| `perfil` | `inactivo` | Inactivo | 20 |
| `acceso` | `registro` | Registro | 10 |
| `acceso` | `inicio_sesion` | Inicio de sesión | 20 |
| `acceso` | `cierre_sesion` | Cierre de sesión | 30 |
| `acceso` | `eliminacion_cuenta` | Eliminación de cuenta | 40 |

### Hábitos (19)

No fumo · Fumo ocasionalmente · Tengo mascotas · No tengo mascotas · Soy ordenado/a · Prefiero el silencio · Soy sociable · Madrugo · Trabajo de día · Estudio de noche · Duermo temprano · Soy flexible con horarios · Hago deporte · Leo · Veo series o películas · Escucho música · Cocino · Juego videojuegos · Salgo con amigos

### Preferencias (10)

Ambiente tranquilo · Ambiente sociable · Respeto por el descanso · Buena comunicación · Limpieza compartida · No fumar en casa · Aceptar mascotas · No aceptar mascotas · Compañero estudiante · Compañero trabajador

---

## 10. Migración de textos heredados (`06`)

El script **no borra ni reescribe** `perfiles_companero.habitos` ni `.preferencias`. Solo lee esos textos y agrega filas a las tablas puente cuando reconoce una frase.

### Reglas de hábitos

| Patrón (ILIKE) | Hábito destino | Exclusión |
|---|---|---|
| `%no fum%` | No fumo | — |
| `%fum%` | Fumo ocasionalmente | `%no fum%` |
| `%no tengo mascota%` | No tengo mascotas | — |
| `%mascota%` | Tengo mascotas | `%no tengo mascota%` |
| `%ordenad%` | Soy ordenado/a | — |
| `%silencio%` | Prefiero el silencio | — |
| `%sociable%` | Soy sociable | — |
| `%madrug%` | Madrugo | — |
| `%trabajo de d%` | Trabajo de día | — |
| `%estudio de noche%` | Estudio de noche | — |
| `%deport%` | Hago deporte | — |
| `%cocin%` | Cocino | — |
| `%serie%` / `%pelicul%` | Veo series o películas | — |
| `%música%` / `%musica%` | Escucho música | — |
| `%videojuego%` | Juego videojuegos | — |
| `%salgo con amigos%` | Salgo con amigos | — |
| `%flexible%` | Soy flexible con horarios | — |
| `\m(leo\|leer\|leemos\|lectura\|lecturas\|libros?)\M` | Leo | — |

La última regla usa **palabra completa** para evitar falsos positivos como “lejos”.

### Reglas de preferencias

| Patrón (ILIKE) | Preferencia destino | Exclusión |
|---|---|---|
| `%tranquil%` | Ambiente tranquilo | — |
| `%sociable%` | Ambiente sociable | — |
| `%descanso%` | Respeto por el descanso | — |
| `%comunicaci%` | Buena comunicación | — |
| `%limp%` | Limpieza compartida | — |
| `%no fumar%` | No fumar en casa | — |
| `%no aceptar mascota%` | No aceptar mascotas | — |
| `%mascota%` | Aceptar mascotas | `%no aceptar mascota%` |
| `%estudiante%` | Compañero estudiante | — |
| `%trabajador%` | Compañero trabajador | — |

### Resultado en la base de demostración

- 4 perfiles obtuvieron hábitos/preferencias estructurados.
- Los textos no reconocidos (por ejemplo “Estudiar” o “Comer”) **se conservan intactos** y siguen visibles como respaldo.
- Volver a ejecutar el script no duplica filas (`ON CONFLICT DO NOTHING`).

---

## 11. Entidades del backend (SQLAlchemy)

| Entidad | Tabla | Archivo |
|---|---|---|
| `Usuario` | `usuarios` | `backend/modelos/usuario.py` |
| `Buscador` | `buscadores` | `backend/modelos/usuario.py` |
| `Arrendador` | `arrendadores` | `backend/modelos/usuario.py` |
| `Alojamiento` | `alojamientos` | `backend/modelos/alojamiento.py` |
| `Comodidad` | `comodidades` | `backend/modelos/alojamiento.py` |
| `AlojamientoComodidad` | `alojamiento_comodidades` | `backend/modelos/alojamiento.py` |
| `ImagenAlojamiento` | `imagenes_alojamiento` | `backend/modelos/alojamiento.py` |
| `PerfilCompanero` | `perfiles_companero` | `backend/modelos/perfil_companero.py` |
| `CatalogoHabito` | `catalogo_habitos` | `backend/modelos/perfil_companero.py` |
| `CatalogoPreferencia` | `catalogo_preferencias` | `backend/modelos/perfil_companero.py` |
| `PerfilHabito` | `perfil_habitos` | `backend/modelos/perfil_companero.py` |
| `PerfilPreferencia` | `perfil_preferencias` | `backend/modelos/perfil_companero.py` |
| `Departamento` | `ubigeo_departamentos` | `backend/modelos/ubigeo.py` |
| `Provincia` | `ubigeo_provincias` | `backend/modelos/ubigeo.py` |
| `Distrito` | `ubigeo_distritos` | `backend/modelos/ubigeo.py` |
| `TipoAlojamiento` | `tipos_alojamiento` | `backend/modelos/catalogos.py` |
| `CatalogoEstado` | `catalogo_estados` | `backend/modelos/catalogos.py` |

Propiedades calculadas relevantes:

- `Alojamiento.distrito_completo`, `.provincia_nombre`, `.departamento_nombre`, `.tipo_nombre` (con respaldo al texto heredado).
- `PerfilCompanero.habito_ids`, `.habito_nombres`, `.preferencia_ids`, `.preferencia_nombres`, `.distrito_completo`.
- `Distrito.distrito_completo` → `"Rupa-Rupa, Leoncio Prado, Huánuco"`.

---

## 12. Impacto en la API

### Endpoints nuevos

| Método y ruta | Acceso | Función |
|---|---|---|
| `GET /api/catalogos/alojamientos` | Público | Tipos activos + árbol UBIGEO completo |
| `GET /api/catalogos/estados?dominio=` | Público | Etiquetas activas por dominio |
| `GET /api/administracion/catalogos` | Administrador | Todos los catálogos, incluidos inactivos |
| `POST /api/administracion/catalogos/tipos` | Administrador | Crear tipo |
| `PATCH /api/administracion/catalogos/tipos/{tipo_id}` | Administrador | Editar tipo |
| `PATCH /api/administracion/catalogos/estados/{dominio}/{codigo}` | Administrador | Editar etiqueta, descripción, orden y visibilidad |
| `POST /api/administracion/catalogos/habitos` | Administrador | Crear hábito |
| `PATCH /api/administracion/catalogos/habitos/{habito_id}` | Administrador | Editar hábito |
| `POST /api/administracion/catalogos/preferencias` | Administrador | Crear preferencia |
| `PATCH /api/administracion/catalogos/preferencias/{preferencia_id}` | Administrador | Editar preferencia |

### Endpoints ampliados

| Endpoint | Parámetros/campos nuevos |
|---|---|
| `GET /api/alojamientos` | `distrito_id`, `provincia_id`, `departamento_id` |
| `POST/PATCH /api/alojamientos` | `distrito_id`, `tipo_id` (opcionales; si faltan se usan `distrito`/`tipo`) |
| `GET /api/alojamientos/{id}` | Devuelve `distrito_completo`, `provincia_nombre`, `departamento_nombre`, `tipo_nombre` |
| `PUT /api/companeros/mi-perfil` | `distrito_id`, campos tipados y `habito_ids`/`preferencia_ids` |
| `GET /api/companeros/coincidencias` | `edad_min`, `edad_max`, `genero`, `genero_preferido`, `mismo_distrito` |

### Compatibilidad de escritura

```jsonc
// Cliente nuevo
{ "distrito_id": 959, "tipo_id": 1, "titulo": "...", "precio": 450 }

// Cliente anterior (sigue funcionando)
{ "distrito": "Rupa-Rupa", "tipo": "habitacion", "titulo": "...", "precio": 450 }
```

Si llegan los ids, el backend **deriva** los textos heredados (`distrito`, `tipo`) desde el catálogo antes de guardar.

---

## 13. Impacto en el frontend

| Pantalla / archivo | Cambio |
|---|---|
| `frontend/servicios/catalogos.js` | Hook `useCatalogosAlojamiento`, helpers `buscarDistrito` y `nombreDistrito` |
| `frontend/componentes/ubigeo/SelectorUbigeo.jsx` | Selector en cascada departamento → provincia → distrito, variantes formulario y buscador |
| `frontend/paginas/buscador/Inicio.jsx` | Tipos desde el catálogo y filtros UBIGEO |
| `frontend/paginas/arrendador/MisAlojamientos.jsx` | Publicación con UBIGEO + tipo; envía `distrito_id`/`tipo_id`; muestra `distrito_completo` y `tipo_nombre` |
| `frontend/paginas/buscador/Companeros.jsx` | Distrito del perfil y filtros de coincidencia (edad, género, género preferido, mismo distrito) |
| `frontend/paginas/administrador/Catalogos.jsx` | Nueva página de gestión de catálogos con edición/alta en línea |
| `frontend/paginas/administrador/Administracion.jsx` | Enlace a la gestión de catálogos |
| `frontend/rutas/Rutas.jsx` | Ruta `/administracion/catalogos` protegida por rol `administrador` |
| `frontend/componentes/alojamientos/Tarjeta.jsx` | Prefiere `tipo_nombre` y `distrito_completo` |
| `frontend/paginas/buscador/DetalleAlojamiento.jsx` | Muestra la ubicación completa |
| `frontend/recursos/estilos.css` | Estilos de `.selectorUbigeo`, `.filtrosCoincidencias`, `.casillaFiltro`, `.catalogoFila`, `.catalogoSeccion`, `.catalogoNuevo` y responsive |

---

## 14. Cómo aplicar los cambios

### Base nueva (volumen vacío)

Los scripts `01`, `04`, `05` y `06` están montados en `docker-entrypoint-initdb.d` dentro de `compose.yaml`, por lo que se ejecutan automáticamente en orden al inicializar PostgreSQL.

```bash
docker compose up --build -d
```

### Base existente

```bash
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U alquiler_app -d alquiler_db < sql/04_mejoras_perfil_convivencia.sql
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U alquiler_app -d alquiler_db < sql/05_ubigeo_y_catalogos.sql
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U alquiler_app -d alquiler_db < sql/06_migracion_textos_convivencia.sql
```

> En WSL sin integración de Docker, usar `docker.exe compose ...`.

### Consultas de verificación

```sql
-- Conteos de catálogos
SELECT 'departamentos', COUNT(*) FROM alquiler.ubigeo_departamentos
UNION ALL SELECT 'provincias', COUNT(*) FROM alquiler.ubigeo_provincias
UNION ALL SELECT 'distritos',  COUNT(*) FROM alquiler.ubigeo_distritos
UNION ALL SELECT 'tipos',      COUNT(*) FROM alquiler.tipos_alojamiento
UNION ALL SELECT 'estados',    COUNT(*) FROM alquiler.catalogo_estados;

-- Ubicación de un alojamiento
SELECT a.alojamiento_id, a.distrito AS texto_heredado,
       d.nombre AS distrito, p.nombre AS provincia, dep.nombre AS departamento
FROM alquiler.alojamientos a
LEFT JOIN alquiler.ubigeo_distritos d       ON d.distrito_id = a.distrito_id
LEFT JOIN alquiler.ubigeo_provincias p      ON p.provincia_id = d.provincia_id
LEFT JOIN alquiler.ubigeo_departamentos dep ON dep.departamento_id = p.departamento_id;

-- Perfiles con catálogos estructurados
SELECT p.perfil_id, p.habitos AS texto_habitos,
       COUNT(DISTINCT ph.habito_id) AS habitos_estructurados
FROM alquiler.perfiles_companero p
LEFT JOIN alquiler.perfil_habitos ph ON ph.perfil_id = p.perfil_id
GROUP BY p.perfil_id, p.habitos ORDER BY p.perfil_id;
```

---

## 15. Verificación realizada

| Prueba | Resultado |
|---|---|
| Suite backend (`pytest -q pruebas`) | **105 passed** |
| Build frontend (`vite build`) | **OK**, 56 módulos |
| Catálogo público | 5 opciones de tipo, 26 departamentos en el selector |
| Filtro UBIGEO Amazonas | 0 resultados (correcto: sin publicaciones) |
| Filtro UBIGEO Huánuco/Rupa-Rupa | 4 resultados |
| Formulario de publicación | Distrito `959` → “RUPA-RUPA” |
| Perfil de convivencia | UBIGEO precargado `['10','93','959']` |
| Filtro “solo mi distrito” | 2 coincidencias |
| Filtro edad 25–30 | 1 coincidencia |
| Limpiar filtros | vuelve a 3 coincidencias |
| Panel de catálogos | 48 filas, edición y cancelación en línea |
| Consola del navegador | sin errores |

---

## 16. Decisiones de diseño y limitaciones

**Decisiones**

1. **Aditivo, nunca destructivo:** se conservan tablas, columnas y CHECK originales; ningún cliente antiguo deja de funcionar.
2. **Ids internos para el frontend, códigos UBIGEO para integraciones:** los selects envían `departamento_id`/`provincia_id`/`distrito_id`, pero el código (`100601`) es la clave estable entre entornos.
3. **Una sola tabla de estados por dominio:** evita cinco tablas casi idénticas y permite editar etiquetas desde un único panel.
4. **Códigos fijos, etiquetas editables:** la lógica compara contra `activo`, `pendiente`, etc.; el administrador cambia el texto visible, no el contrato del programa.
5. **Columnas generadas para FKs compuestas:** integridad en la base sin tocar el código de escritura.
6. **`RESTRICT` en ubicaciones y tipos:** no se puede borrar un distrito o tipo en uso; se desactiva en su lugar.
7. **`CASCADE` solo de perfil a tablas puente:** al borrar un perfil se limpian sus asociaciones, pero nunca se borran filas de catálogo.

**Limitaciones conocidas**

- No se usa Alembic: las migraciones son scripts SQL versionados y montados en Docker.
- Los textos heredados no reconocidos por `06` permanecen sin estructurar; se requiere depuración manual o nuevas reglas.
- El catálogo de estados **no permite crear códigos nuevos** desde la interfaz (por diseño, para no romper los CHECK y la lógica de la aplicación).
- Las columnas `dominio_estado` y `dominio_accion` son generadas y no se editan desde la API.
- Los ids internos de UBIGEO dependen del orden de carga; no deben usarse como identificadores externos.

---

## 17. Archivos tocados

```text
sql/04_mejoras_perfil_convivencia.sql          (nuevo)
sql/05_ubigeo_y_catalogos.sql                  (nuevo)
sql/06_migracion_textos_convivencia.sql        (nuevo)
sql/README.md                                  (actualizado)
compose.yaml                                   (monta 05 y 06)

backend/modelos/ubigeo.py                      (nuevo)
backend/modelos/catalogos.py                   (nuevo)
backend/modelos/alojamiento.py                 (modificado)
backend/modelos/perfil_companero.py            (modificado)
backend/modelos/__init__.py                    (modificado)

backend/repositorios/catalogos.py              (nuevo)
backend/repositorios/alojamientos.py           (modificado)
backend/repositorios/companeros.py             (modificado)

backend/servicios/catalogos.py                 (nuevo)
backend/servicios/alojamientos.py              (modificado)
backend/servicios/companeros.py                (modificado)

backend/api/catalogos/                         (nuevo)
backend/api/administracion/router.py           (modificado)
backend/api/alojamientos/router.py             (modificado)
backend/api/companeros/router.py               (modificado)
backend/api/dependencias.py                    (modificado)
backend/main.py                                (modificado)

backend/esquemas/datos.py                      (modificado)
backend/dominio/consultas.py                   (modificado)
backend/dominio/puertos.py                     (modificado)
backend/scripts/crear_demo.py                  (modificado)

frontend/servicios/catalogos.js                (nuevo)
frontend/componentes/ubigeo/SelectorUbigeo.jsx (nuevo)
frontend/paginas/administrador/Catalogos.jsx   (nuevo)
frontend/paginas/buscador/Inicio.jsx           (modificado)
frontend/paginas/buscador/Companeros.jsx       (modificado)
frontend/paginas/buscador/DetalleAlojamiento.jsx (modificado)
frontend/paginas/arrendador/MisAlojamientos.jsx (modificado)
frontend/paginas/administrador/Administracion.jsx (modificado)
frontend/componentes/alojamientos/Tarjeta.jsx  (modificado)
frontend/rutas/Rutas.jsx                       (modificado)
frontend/recursos/estilos.css                  (modificado)

README.md                                      (actualizado)
documentacion/ALCANCE_Y_MODULOS.md             (actualizado)
```

---

*Documento generado a partir de las migraciones aplicadas y del estado verificado del repositorio.*
