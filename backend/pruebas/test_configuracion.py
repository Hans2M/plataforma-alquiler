import os
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from configuracion.configuracion import SECRET_KEY_POR_DEFECTO, Settings


def crear_configuracion(**cambios):
    """Configuración aislada del .env y del entorno para pruebas deterministas."""
    datos = {
        "_env_file": None,
        "app_env": "dev",
        "max_upload_mb": 5,
        "log_level": "INFO",
        "access_token_minutes": 60,
        "cors_origins": "http://localhost:5173",
        "db_password": "clave-demo-segura",
        "secret_key": "x" * 48,
    }
    datos.update(cambios)
    return Settings(**datos)


def test_configuracion_dev_valida_por_defecto():
    configuracion = crear_configuracion()
    assert configuracion.app_env.value == "dev"
    assert configuracion.max_upload_mb == 5
    assert configuracion.log_level.value == "INFO"
    assert configuracion.access_token_minutes == 60
    assert configuracion.cors_origins_list == ["http://localhost:5173"]


@pytest.mark.parametrize("valor", [0, 21, -1])
def test_max_upload_mb_fuera_de_rango_es_rechazado(valor):
    with pytest.raises(ValidationError):
        crear_configuracion(max_upload_mb=valor)


@pytest.mark.parametrize("valor", [0, 4, 1441])
def test_token_fuera_de_rango_es_rechazado(valor):
    with pytest.raises(ValidationError):
        crear_configuracion(access_token_minutes=valor)


def test_app_env_desconocido_es_rechazado():
    with pytest.raises(ValidationError):
        crear_configuracion(app_env="produccion")


def test_prod_rechaza_log_debug():
    with pytest.raises(ValidationError, match="DEBUG"):
        crear_configuracion(app_env="prod", log_level="DEBUG")


def test_prod_rechaza_secreto_por_defecto():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        crear_configuracion(app_env="prod", secret_key=SECRET_KEY_POR_DEFECTO)


def test_prod_rechaza_secreto_corto():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        crear_configuracion(app_env="prod", secret_key="corto")


def test_prod_rechaza_password_de_base_vacia():
    with pytest.raises(ValidationError, match="DB_PASSWORD"):
        crear_configuracion(app_env="prod", db_password="")


def test_prod_rechaza_cors_comodin():
    with pytest.raises(ValidationError, match="CORS_ORIGINS"):
        crear_configuracion(app_env="prod", cors_origins="http://localhost:5173,*")


def test_cors_vacio_es_rechazado_en_cualquier_ambiente():
    with pytest.raises(ValidationError, match="CORS_ORIGINS"):
        crear_configuracion(cors_origins=" , ")


def test_prod_con_configuracion_segura_inicia():
    configuracion = crear_configuracion(
        app_env="prod",
        log_level="WARN",
        cors_origins="https://aloja.example",
        secret_key="s" * 48,
        db_password="clave-demo-segura",
    )
    assert configuracion.app_env.value == "prod"
    assert configuracion.log_level.value == "WARN"
    assert configuracion.cors_origins_list == ["https://aloja.example"]


def test_arranque_invalido_no_expone_secretos():
    backend = Path(__file__).resolve().parents[1]
    entorno = {
        **os.environ,
        "APP_ENV": "prod",
        "LOG_LEVEL": "DEBUG",
        "DB_PASSWORD": "clave-que-no-debe-salir",
        "SECRET_KEY": "secreto-que-no-debe-salir-0123456789",
        "PYTHONPATH": str(backend),
    }
    resultado = subprocess.run(
        [sys.executable, "-c", "import configuracion.configuracion"],
        cwd=backend,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    salida = (resultado.stdout or "") + (resultado.stderr or "")
    assert resultado.returncode != 0
    assert "clave-que-no-debe-salir" not in salida
    assert "secreto-que-no-debe-salir" not in salida
    assert "LOG_LEVEL=DEBUG" in salida

