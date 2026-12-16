import ssl
from collections.abc import Generator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    pass


def normalize_database_url(database_url: str) -> str:
    if not database_url.startswith("postgresql"):
        return database_url

    # pg8000 não entende parâmetros como sslmode/pgbouncer; o SSL é configurado
    # em connect_args e os demais parâmetros não são necessários para o SIGLA.
    url = make_url(database_url)
    return url.set(query={}).render_as_string(hide_password=False)


def _postgres_connect_args(database_url: str) -> dict[str, object]:
    host = make_url(database_url).host
    if host in {"localhost", "127.0.0.1", "::1"}:
        return {}

    # O pooler do Supabase usa uma CA própria e recomenda sslmode=require:
    # a conexão é criptografada, mas o certificado não é validado.
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return {"ssl_context": context}


def build_engine(database_url: str) -> Engine:
    database_url = normalize_database_url(database_url)
    connect_args: dict[str, object] = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    elif database_url.startswith("postgresql"):
        connect_args.update(_postgres_connect_args(database_url))

    engine = create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)

    if database_url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = build_engine(get_settings().database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session
