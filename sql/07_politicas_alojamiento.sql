-- ================================================================
-- MEJORA 4.8 | POLITICAS DE ADMISION Y CONDICIONES DEL ALOJAMIENTO
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: que cada publicacion pueda declarar a quien acepta
-- (genero, publico objetivo, edades), cuantas personas admite, si
-- acepta parejas o mascotas y que normas propias tiene, ademas de
-- conservar las comodidades reales del inmueble.
--
-- Compatibilidad: todas las columnas son opcionales o tienen un valor
-- por defecto permisivo; las publicaciones anteriores siguen siendo
-- visibles y editables sin cambios.
--
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 06_migracion_textos_convivencia.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/07_politicas_alojamiento.sql
-- ================================================================

BEGIN;

-- 1. Columnas de politica de admision y capacidad.
ALTER TABLE alquiler.alojamientos
    ADD COLUMN IF NOT EXISTS genero_aceptado  VARCHAR(20) NOT NULL DEFAULT 'indiferente',
    ADD COLUMN IF NOT EXISTS publico_objetivo VARCHAR(20) NOT NULL DEFAULT 'todos',
    ADD COLUMN IF NOT EXISTS edad_min         SMALLINT,
    ADD COLUMN IF NOT EXISTS edad_max         SMALLINT,
    ADD COLUMN IF NOT EXISTS capacidad_max    SMALLINT,
    ADD COLUMN IF NOT EXISTS acepta_parejas   BOOLEAN,
    ADD COLUMN IF NOT EXISTS acepta_mascotas  BOOLEAN,
    ADD COLUMN IF NOT EXISTS normas           TEXT;

-- 2. Restricciones de dominio (idempotentes).
DO $restricciones$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'ck_alojamientos_genero_aceptado'
    ) THEN
        ALTER TABLE alquiler.alojamientos
            ADD CONSTRAINT ck_alojamientos_genero_aceptado
            CHECK (genero_aceptado IN ('femenino', 'masculino', 'mixto', 'indiferente'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'ck_alojamientos_publico_objetivo'
    ) THEN
        ALTER TABLE alquiler.alojamientos
            ADD CONSTRAINT ck_alojamientos_publico_objetivo
            CHECK (publico_objetivo IN ('estudiantes', 'trabajadores', 'familias', 'todos'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'ck_alojamientos_edades'
    ) THEN
        ALTER TABLE alquiler.alojamientos
            ADD CONSTRAINT ck_alojamientos_edades
            CHECK (
                (edad_min IS NULL OR edad_min BETWEEN 18 AND 99)
                AND (edad_max IS NULL OR edad_max BETWEEN 18 AND 99)
                AND (edad_min IS NULL OR edad_max IS NULL OR edad_min <= edad_max)
            );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'ck_alojamientos_capacidad'
    ) THEN
        ALTER TABLE alquiler.alojamientos
            ADD CONSTRAINT ck_alojamientos_capacidad
            CHECK (capacidad_max IS NULL OR capacidad_max BETWEEN 1 AND 20);
    END IF;

    -- NOT VALID: protege escrituras nuevas sin fallar si alguna fila
    -- anterior tuviera un texto fuera del rango.
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'ck_alojamientos_normas'
    ) THEN
        ALTER TABLE alquiler.alojamientos
            ADD CONSTRAINT ck_alojamientos_normas
            CHECK (
                normas IS NULL
                OR LENGTH(BTRIM(normas)) BETWEEN 1 AND 500
            ) NOT VALID;
    END IF;
END
$restricciones$;

-- 3. Indices para los filtros opcionales del buscador.
CREATE INDEX IF NOT EXISTS idx_alojamientos_politicas
    ON alquiler.alojamientos (estado, genero_aceptado, publico_objetivo);
CREATE INDEX IF NOT EXISTS idx_alojamientos_capacidad
    ON alquiler.alojamientos (estado, capacidad_max);

COMMIT;
