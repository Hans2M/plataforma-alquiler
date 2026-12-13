-- ================================================================
-- MEJORA 6.1 | AUDITORIA DE ACCIONES ADMINISTRATIVAS
-- Plataforma Web de Alquiler de Alojamientos
--
-- Objetivo: dejar trazabilidad de los cambios que realiza un
-- administrador sobre cuentas y publicaciones (quien, que, cuando y
-- por que), sin alterar las tablas existentes.
--
-- Compatibilidad: tabla nueva, aditiva. No modifica datos previos.
-- Idempotente: puede ejecutarse sobre una base ya creada.
-- Aplicar despues de 10_favoritos.sql:
--   docker compose exec -T db psql -v ON_ERROR_STOP=1 \
--     -U alquiler_app -d alquiler_db < sql/11_auditoria_admin.sql
-- ================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alquiler.auditoria_admin (
    auditoria_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    admin_id      BIGINT NOT NULL
        REFERENCES alquiler.usuarios(usuario_id) ON DELETE RESTRICT,
    accion        VARCHAR(40) NOT NULL,
    entidad       VARCHAR(30) NOT NULL,
    entidad_id    BIGINT,
    detalle       TEXT,
    motivo        TEXT,
    ip            VARCHAR(64),
    fecha_hora    TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE alquiler.auditoria_admin IS
    'Historial de acciones realizadas por administradores de la plataforma.';

CREATE INDEX IF NOT EXISTS idx_auditoria_admin_fecha
    ON alquiler.auditoria_admin (fecha_hora DESC);

CREATE INDEX IF NOT EXISTS idx_auditoria_admin_entidad
    ON alquiler.auditoria_admin (entidad, entidad_id);

CREATE INDEX IF NOT EXISTS idx_auditoria_admin_admin
    ON alquiler.auditoria_admin (admin_id, fecha_hora DESC);

COMMIT;
