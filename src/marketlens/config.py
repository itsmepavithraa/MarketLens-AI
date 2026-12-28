"""Application settings, read from environment variables."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

from dotenv import load_dotenv


class ConfigError(ValueError):
    """Raised when a setting has an unusable value."""


@dataclass(frozen=True)
class Settings:
    """All settings in one read-only object."""

    db_host: str
    db_port: int
    db_user: str
    db_password: str = field(repr=False)  # hidden when the object is printed
    db_name: str
    base_url: str
    request_delay: float
    request_timeout: float
    log_level: str


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    """Build Settings from `environ`.

    With no argument, values come from the .env file and the real environment.
    Tests pass their own dictionary, so they never depend on your .env file.
    """
    if environ is None:
        load_dotenv()
        environ = os.environ

    try:
        port = int(environ.get("DB_PORT", "3306"))
        delay = float(environ.get("REQUEST_DELAY_SECONDS", "1.0"))
        timeout = float(environ.get("REQUEST_TIMEOUT_SECONDS", "10"))
    except ValueError as error:
        raise ConfigError(f"A numeric setting is not a number: {error}") from error

    if delay < 0:
        raise ConfigError("REQUEST_DELAY_SECONDS cannot be negative")
    if timeout <= 0:
        raise ConfigError("REQUEST_TIMEOUT_SECONDS must be greater than 0")

    return Settings(
        db_host=environ.get("DB_HOST", "localhost"),
        db_port=port,
        db_user=environ.get("DB_USER", "root"),
        db_password=environ.get("DB_PASSWORD", ""),
        db_name=environ.get("DB_NAME", "marketlens"),
        base_url=environ.get("BASE_URL", "https://books.toscrape.com/"),
        request_delay=delay,
        request_timeout=timeout,
        log_level=environ.get("LOG_LEVEL", "INFO").upper(),
    )
