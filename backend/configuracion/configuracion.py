import logging
from enum import Enum
from pathlib import Path

from pydantic import Field, ValidationError, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

SECRET_KEY_POR_DEFECTO = "CAMBIAR-solo-para-pruebas-no-usar-en-produccion"


class AppEnv(str, Enum):
    dev = "dev"
    test = "test"
    prod = "prod"


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"


class Settings(BaseSettings):
    # SQLAlchemy URL.create codifica correctamente contraseñas especiales.
    app_env: AppEnv = AppEnv.dev
    database_url: str | None = None
    db_host: str = "localhost"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_user: str = "alquiler_app"
    db_password: str = ""
    db_name: str = "alquiler_db"
    secret_key: str = SECRET_KEY_POR_DEFECTO
    access_token_minutes: int = Field(default=60, ge=5, le=1440)
    cors_origins: str = "http://localhost:5173"
    max_upload_mb: int = Field(default=5, ge=1, le=20)
    log_level: LogLevel = LogLevel.INFO
    archivos_dir: Path = Path("/data/archivos")
    # Consulta de identidad (RENIEC a través de Factiliza). Vacío = deshabilitada.
    factiliza_token: str = ""
    factiliza_base_url: str = "https://api.factiliza.com/v1"
    factiliza_timeout: float = Field(default=45, ge=5, le=60)
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        """Orígenes normalizados; evita repetir el split en cada consumidor."""
        return [origen.strip() for origen in self.cors_origins.split(",") if origen.strip()]

    @model_validator(mode="after")
    def validar_politicas(self):
        if not self.cors_origins_list:
            raise ValueError("CORS_ORIGINS debe contener al menos un origen")

        if self.app_env is AppEnv.prod:
            if self.log_level is LogLevel.DEBUG:
                raise ValueError("LOG_LEVEL=DEBUG no está permitido en PROD")
            if self.secret_key == SECRET_KEY_POR_DEFECTO or len(self.secret_key.strip()) < 32:
                raise ValueError("SECRET_KEY debe configurarse con al menos 32 caracteres en PROD")
            if not self.db_password.strip():
                raise ValueError("DB_PASSWORD es obligatorio en PROD")
            if any(origen == "*" for origen in self.cors_origins_list):
                raise ValueError("CORS_ORIGINS no puede usar el comodín * en PROD")
        return self


def _cargar_configuracion() -> Settings:
    """Falla al iniciar con un mensaje seguro, sin volcar el entorno."""
    try:
        return Settings()
    except ValidationError as exc:
        detalles = "; ".join(
            f"{'.'.join(str(parte) for parte in error['loc']) or 'config'}: {error['msg']}"
            for error in exc.errors()
        )
        raise SystemExit(f"Configuración inválida: {detalles}") from None


settings = _cargar_configuracion()


def configurar_logging() -> None:
    """Aplica el nivel configurado sin exponer valores sensibles."""
    logging.basicConfig(
        level=settings.log_level.value,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
