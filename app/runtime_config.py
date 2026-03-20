import os
from dataclasses import dataclass


def _first_env(*names: str) -> str | None:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return None


@dataclass(frozen=True)
class DatabaseConfig:
    database_url: str | None
    host: str | None
    port: str | None
    database: str | None
    user: str | None
    password: str | None
    secret_name: str | None
    expected_database: str | None

    @property
    def configured(self) -> bool:
        return bool(
            self.database_url
            or (self.host and self.port and self.database and self.user and self.password)
        )

    @property
    def resolved_database_name(self) -> str | None:
        return self.database or self.expected_database


@dataclass(frozen=True)
class RuntimeConfig:
    app_env: str
    port: int
    database: DatabaseConfig


def load_runtime_config() -> RuntimeConfig:
    port = int(_first_env("PORT", "STREAMLIT_SERVER_PORT") or "8501")
    database = DatabaseConfig(
        database_url=_first_env("DATABASE_URL", "PGURI", "POSTGRES_URL", "POSTGRESQL_URL", "uri"),
        host=_first_env("PGHOST", "POSTGRES_HOST", "host"),
        port=_first_env("PGPORT", "POSTGRES_PORT", "port") or "5432",
        database=_first_env("PGDATABASE", "POSTGRES_DB", "dbname"),
        user=_first_env("PGUSER", "POSTGRES_USER", "user", "username"),
        password=_first_env("PGPASSWORD", "POSTGRES_PASSWORD", "password"),
        secret_name=_first_env("DB_SECRET_NAME"),
        expected_database=_first_env("APP_DB_NAME"),
    )
    return RuntimeConfig(
        app_env=_first_env("APP_ENV") or "local",
        port=port,
        database=database,
    )

