import os
from urllib.parse import quote

import psycopg2
from sqlalchemy import create_engine, text

from src.config.config import settings
from src.utils.logger import logger


def get_engine(database: str | None = None):
    """
    Create PostgreSQL connection.

    Args:
        database: Database name. Defaults to POSTGRES_DATABASE from .env.
    """

    if database is None:
        database = settings.POSTGRES_DATABASE

    host = settings.POSTGRES_HOST
    port = settings.POSTGRES_PORT
    user = settings.POSTGRES_USER
    password = settings.POSTGRES_PASSWORD

    encoded_user = quote(str(user or ""), safe="")
    encoded_password = quote(str(password or ""), safe="")

    connection_string = (
        f"postgresql+psycopg2://"
        f"{encoded_user}:{encoded_password}@{host}:{port}/{database}"
    )

    return create_engine(connection_string)


def create_database() -> None:
    """
    Create the target database if it does not exist.

    Uses psycopg2 directly with autocommit to bypass SQLAlchemy transaction wrapping.
    """

    target_db = settings.POSTGRES_DATABASE
    host = settings.POSTGRES_HOST
    port = settings.POSTGRES_PORT
    user = settings.POSTGRES_USER
    password = settings.POSTGRES_PASSWORD

    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            database="postgres",
            user=user,
            password=password,
            sslmode=settings.POSTGRES_SSLMODE,
        )

        conn.autocommit = True

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))

            if not cursor.fetchone():
                logger.info(f"Database '{target_db}' does not exists. Creating...")

                cursor.execute(f"CREATE DATABASE {target_db}")

                logger.info(f"Database '{target_db}' already exists.")

            else:
                logger.info(f"DATABASE '{target_db}' already exists.")

        finally:
            cursor.close()
            conn.close()

    except Exception as exc:
        logger.info(f"Failed to create database : {exc}")
        raise
