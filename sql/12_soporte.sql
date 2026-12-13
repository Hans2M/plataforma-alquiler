-- ================================================================
-- MEJORA 7.1 | MENSAJES DE SOPORTE
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: recibir consultas del formulario de soporte, vincularlas
-- al usuario cuando tenga sesión y permitir su seguimiento desde el
-- panel administrativo.
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 11_auditoria_admin.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/12_soporte.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.soporte_mensajes (
    mensaje_id     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id     BIGINT
        REFERENCES alquiler.usuarios(usuario_id) ON DELETE SET NULL,
    nombre         VARCHAR(150) NOT NULL,
    correo         VARCHAR(180) NOT NULL,
    categoria      VARCHAR(40) NOT NULL,
    asunto         VARCHAR(150) NOT NULL,
    mensaje        TEXT NOT NULL,
    estado         VARCHAR(20) NOT NULL DEFAULT 'nuevo',
    respuesta      TEXT,
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_soporte_estado
        CHECK (estado IN ('nuevo', 'en_revision', 'atendido', 'cerrado')),
    CONSTRAINT ck_soporte_nombre CHECK (length(btrim(nombre)) >= 2),
    CONSTRAINT ck_soporte_asunto CHECK (length(btrim(asunto)) >= 3),
    CONSTRAINT ck_soporte_mensaje CHECK (length(btrim(mensaje)) >= 10)
);

COMMENT ON TABLE alquiler.soporte_mensajes IS
    'Consultas enviadas desde el centro de soporte de AlojaRed.';

CREATE INDEX IF NOT EXISTS idx_soporte_estado
    ON alquiler.soporte_mensajes (estado, creado_en DESC);

CREATE INDEX IF NOT EXISTS idx_soporte_usuario
    ON alquiler.soporte_mensajes (usuario_id, creado_en DESC);

COMMIT;
