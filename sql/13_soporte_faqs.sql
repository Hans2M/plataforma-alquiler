-- ================================================================
-- MEJORA 7.2 | PREGUNTAS FRECUENTES DEL BOT DE SOPORTE
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: que el administrador gestione las preguntas y respuestas
-- que utiliza el asistente virtual del centro de soporte.
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 12_soporte.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/13_soporte_faqs.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.soporte_faqs (
    faq_id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    clave          VARCHAR(80) NOT NULL UNIQUE,
    pregunta       VARCHAR(200) NOT NULL,
    respuesta      TEXT NOT NULL,
    categoria      VARCHAR(40) NOT NULL DEFAULT 'General',
    palabras_clave TEXT NOT NULL DEFAULT '',
    orden          INTEGER NOT NULL DEFAULT 10,
    activo         BOOLEAN NOT NULL DEFAULT true,
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_faq_pregunta CHECK (length(btrim(pregunta)) >= 5),
    CONSTRAINT ck_faq_respuesta CHECK (length(btrim(respuesta)) >= 10)
);

COMMENT ON TABLE alquiler.soporte_faqs IS
    'Preguntas y respuestas configurables del asistente de soporte.';

CREATE INDEX IF NOT EXISTS idx_soporte_faqs_orden
    ON alquiler.soporte_faqs (activo, orden, faq_id);

COMMIT;
