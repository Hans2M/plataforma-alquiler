-- ================================================================
-- MEJORA 5.1 | FAVORITOS DE ALOJAMIENTOS
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: que cada usuario guarde publicaciones de su interes y
-- pueda consultarlas despues desde "Mis favoritos".
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 09_alertas_alojamiento.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/10_favoritos.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.favoritos (
    usuario_id     BIGINT NOT NULL
        REFERENCES alquiler.usuarios(usuario_id) ON DELETE CASCADE,
    alojamiento_id BIGINT NOT NULL
        REFERENCES alquiler.alojamientos(alojamiento_id) ON DELETE CASCADE,
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (usuario_id, alojamiento_id)
);

COMMENT ON TABLE alquiler.favoritos IS
    'Publicaciones guardadas por cada usuario para revisarlas despues.';

CREATE INDEX IF NOT EXISTS idx_favoritos_alojamiento
    ON alquiler.favoritos (alojamiento_id);

COMMIT;
