-- ================================================================
-- MEJORA 4.9 | DEMANDA DE LAS PUBLICACIONES
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: registrar actividad real y agregada sobre cada
-- publicacion (vistas y contactos) para que el arrendador pueda
-- orientar su precio y sus caracteristicas con datos propios.
--
-- Privacidad: el panel solo expone conteos; no revela que usuario
-- realizo cada vista o contacto.
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 07_politicas_alojamiento.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/08_demanda_alojamiento.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.eventos_alojamiento (
    evento_id      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    alojamiento_id BIGINT NOT NULL
        REFERENCES alquiler.alojamientos(alojamiento_id) ON DELETE CASCADE,
    usuario_id     BIGINT
        REFERENCES alquiler.usuarios(usuario_id) ON DELETE SET NULL,
    tipo           VARCHAR(20) NOT NULL,
    fecha_hora     TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_eventos_alojamiento_tipo
        CHECK (tipo IN ('vista', 'contacto'))
);

COMMENT ON TABLE alquiler.eventos_alojamiento IS
    'Actividad agregada por publicacion: vistas de detalle e intenciones de contacto.';

CREATE INDEX IF NOT EXISTS idx_eventos_alojamiento_resumen
    ON alquiler.eventos_alojamiento (alojamiento_id, tipo, fecha_hora DESC);

COMMIT;
