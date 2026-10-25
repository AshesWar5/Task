import asyncio
import os
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context

import Services.DataBase.Models  # noqa: F401 - registers all models in the metadata
from Infractructure.Config import get_env
from Infractructure.ServerServiceModeType import ServerServiceModeType
from Services.DataBase.DatabaseConfig import DatabaseConfig
from Services.DataBase.DatabaseModel import DatabaseModel
from Services.DataBase.UtcDateTime import UtcDateTime

config = context.config
target_metadata = DatabaseModel.metadata

# Set by DatabaseController when the bot applies migrations at startup.
startup_connection: Connection | None = config.attributes.get('connection')

# The bot configures logging itself, fileConfig would disable its loggers.
if startup_connection is None and config.config_file_name is not None:
    fileConfig(config.config_file_name)


def get_database_url() -> str:
    """For the alembic CLI: the database of the mode from SERVER_SERVICE_MODE (TEST_LOCAL by default)."""
    server_service_mode = ServerServiceModeType[os.environ.get('SERVER_SERVICE_MODE', 'TEST_LOCAL')]
    return DatabaseConfig(server_service_mode, env=get_env()).url


def render_item(type_: str, item, autogen_context) -> str | bool:
    # Migrations do not import project types: UtcDateTime is DateTime(timezone=True) in the schema.
    if type_ == 'type' and isinstance(item, UtcDateTime):
        return 'sa.DateTime(timezone=True)'
    return False


def configure_context(**kwargs) -> None:
    # render_as_batch: SQLite cannot ALTER most of a table, batch mode recreates the table.
    context.configure(target_metadata=target_metadata, render_as_batch=True,
                      compare_type=True, render_item=render_item, **kwargs)


def run_migrations_offline() -> None:
    configure_context(url=get_database_url(), literal_binds=True,
                      dialect_opts={"paramstyle": "named"})

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    configure_context(connection=connection)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = create_async_engine(get_database_url(), poolclass=pool.NullPool)

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    if startup_connection is not None:
        do_run_migrations(startup_connection)
    else:
        asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
