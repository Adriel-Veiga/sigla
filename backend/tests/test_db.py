import ssl

from app.db import _postgres_connect_args, build_engine


def test_build_engine_loads_the_postgres_dialect():
    engine = build_engine("postgresql+pg8000://user:pass@db.example.com:5432/sigla")

    assert engine.dialect.name == "postgresql"
    engine.dispose()


def test_build_engine_removes_query_params_pg8000_does_not_understand():
    engine = build_engine(
        "postgresql+pg8000://user:pass@db.example.com:5432/sigla"
        "?sslmode=require&pgbouncer=true&application_name=sigla"
    )

    assert engine.url.query == {}
    engine.dispose()


def test_build_engine_keeps_sqlite_working():
    engine = build_engine("sqlite://")

    assert engine.dialect.name == "sqlite"
    engine.dispose()


def test_postgres_ssl_encrypts_without_validating_supabase_private_ca():
    args = _postgres_connect_args(
        "postgresql+pg8000://postgres:pw@aws-0-us-west-2.pooler.supabase.com:5432/postgres"
    )

    context = args["ssl_context"]
    assert isinstance(context, ssl.SSLContext)
    assert context.check_hostname is False
    assert context.verify_mode == ssl.CERT_NONE


def test_postgres_local_connection_does_not_use_ssl():
    assert _postgres_connect_args("postgresql+pg8000://postgres:pw@localhost:5432/sigla") == {}
