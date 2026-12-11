-- ================================================================
-- MEJORA 4.10 | ALERTAS DE PUBLICACIONES COMPATIBLES
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: avisar a cada buscador cuando aparece una publicacion
-- activa que encaja con su perfil de convivencia y presupuesto.
--
-- Privacidad: cada alerta pertenece a un solo buscador; no se
-- comparten datos entre cuentas.
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 08_demanda_alojamiento.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/09_alertas_alojamiento.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.alertas_alojamiento (
    alerta_id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    buscador_id    BIGINT NOT NULL
        REFERENCES alquiler.buscadores(usuario_id) ON DELETE CASCADE,
    alojamiento_id BIGINT NOT NULL
        REFERENCES alquiler.alojamientos(alojamiento_id) ON DELETE CASCADE,
    puntaje        SMALLINT NOT NULL DEFAULT 0,
    motivos        TEXT,
    leida          BOOLEAN NOT NULL DEFAULT false,
    creada_en      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_alertas_buscador_alojamiento
        UNIQUE (buscador_id, alojamiento_id),
    CONSTRAINT ck_alertas_puntaje CHECK (puntaje BETWEEN 0 AND 100)
);

COMMENT ON TABLE alquiler.alertas_alojamiento IS
    'Avisos personalizados de publicaciones compatibles para cada buscador.';

CREATE INDEX IF NOT EXISTS idx_alertas_buscador_leida
    ON alquiler.alertas_alojamiento (buscador_id, leida, creada_en DESC);

COMMIT;
