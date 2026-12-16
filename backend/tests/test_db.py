from app.db import build_engine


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
