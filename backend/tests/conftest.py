from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from support import TEST_USER, login

import app.models  # noqa: F401  (registra as tabelas no metadata do Base)
from app.db import Base, get_session
from app.main import app
from app.services.auth import create_user


@pytest.fixture()
def session_factory(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield factory
    engine.dispose()


@pytest.fixture()
def session(session_factory) -> Session:
    with session_factory() as db_session:
        yield db_session


@pytest.fixture()
def test_user(session_factory):
    with session_factory() as db_session:
        return create_user(db_session, **TEST_USER)


def _install_override(session_factory) -> None:
    def override_get_session():
        with session_factory() as db_session:
            yield db_session

    app.dependency_overrides[get_session] = override_get_session


@pytest.fixture()
def client(session_factory, test_user) -> TestClient:
    _install_override(session_factory)
    with TestClient(app) as test_client:
        response = login(test_client, TEST_USER["email"], TEST_USER["password"])
        assert response.status_code == 200, response.text
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def anonymous_client(session_factory, test_user) -> TestClient:
    _install_override(session_factory)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def setup_client(session_factory) -> TestClient:
    _install_override(session_factory)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def today() -> date:
    return date.today()
