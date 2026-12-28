"""Open MySQL connections."""

import re

import mysql.connector

from marketlens.config import ConfigError, Settings


def connect(settings: Settings):
    """Connect to the project database, creating it on first use."""
    # A database name cannot be a query parameter, so check it strictly.
    if not re.fullmatch(r"\w+", settings.db_name):
        raise ConfigError("DB_NAME may contain only letters, digits and underscores")

    connection = mysql.connector.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        connection_timeout=5,
    )
    cursor = connection.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.db_name}` CHARACTER SET utf8mb4")
    cursor.close()
    connection.database = settings.db_name
    return connection
