from logging.config import fileConfig

from alembic import context

import app.models
from app.config import get_settings
from app.db import Base, build_engine, normalize_database_url

config = context.config
database_url = normalize_database_url(get_settings().database_url)
# A URL vai direto para o engine. Gravá-la no ConfigParser quebraria senhas
# URL-encoded, porque o configparser interpreta "%" como interpolação.

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = build_engine(database_url)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
