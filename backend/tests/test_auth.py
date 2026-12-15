import pytest
from support import REGISTER_USER, TEST_USER, login

from app.domain.security import hash_password, verify_password
from app.services.auth import reset_account

CONTRACTS_URL = "/api/v1/contracts"
SETUP_URL = "/api/v1/auth/setup"
REGISTER_URL = "/api/v1/auth/register"

NEW_CONTRACT = {
    "sapNumber": "SAP-AUTH-1",
    "object": "Contrato do dono da conta",
    "globalValueCents": 10_000,
    "managerName": "Gerente",
}


def test_setup_status_reports_first_access(setup_client):
    before = setup_client.get(SETUP_URL)

    assert before.status_code == 200
    assert before.json() == {"needsSetup": True}


def test_register_creates_the_single_account_and_logs_in(setup_client):
    response = setup_client.post(REGISTER_URL, json=REGISTER_USER)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == REGISTER_USER["name"]
    assert body["email"] == REGISTER_USER["email"]
    assert "role" not in body
    assert "sigla_session" in response.cookies

    me = setup_client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == REGISTER_USER["email"]

    assert setup_client.get(SETUP_URL).json() == {"needsSetup": False}
    assert setup_client.get(CONTRACTS_URL).status_code == 200


def test_register_is_rejected_when_an_account_exists(anonymous_client):
    response = anonymous_client.post(REGISTER_URL, json=REGISTER_USER)

    assert response.status_code == 409
    assert response.json()["detail"] == "A conta do SIGLA já foi criada. Faça login."


@pytest.mark.parametrize(
    "payload",
    [
        {**REGISTER_USER, "name": ""},
        {**REGISTER_USER, "email": "invalido"},
        {**REGISTER_USER, "password": "curta"},
    ],
)
def test_register_validates_the_payload(setup_client, payload):
    assert setup_client.post(REGISTER_URL, json=payload).status_code == 422


def test_reset_account_allows_a_new_registration(setup_client, session):
    assert setup_client.post(REGISTER_URL, json=REGISTER_USER).status_code == 201

    reset_account(session)

    assert setup_client.get(SETUP_URL).json() == {"needsSetup": True}
    assert setup_client.get("/api/v1/auth/me").status_code == 401


def test_login_returns_the_user_and_sets_the_session_cookie(anonymous_client):
    response = login(anonymous_client, TEST_USER["email"], TEST_USER["password"])

    assert response.status_code == 200
    assert response.json()["email"] == TEST_USER["email"]
    assert "role" not in response.json()
    assert "sigla_session" in response.cookies

    me = anonymous_client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["name"] == TEST_USER["name"]


def test_login_rejects_wrong_password_and_unknown_email(anonymous_client):
    wrong_password = login(anonymous_client, TEST_USER["email"], "outra-senha")
    unknown = login(anonymous_client, "ninguem@example.com", "senha-segura")

    assert wrong_password.status_code == 401
    assert unknown.status_code == 401
    assert wrong_password.json()["detail"] == "E-mail ou senha inválidos."


def test_login_validates_the_payload(anonymous_client):
    response = anonymous_client.post("/api/v1/auth/login", json={"email": "invalido"})

    assert response.status_code == 422


def test_protected_routes_require_a_session(setup_client):
    assert setup_client.get("/api/v1/auth/me").status_code == 401
    assert setup_client.get(CONTRACTS_URL).status_code == 401
    assert setup_client.post(CONTRACTS_URL, json=NEW_CONTRACT).status_code == 401
    assert setup_client.get("/api/v1/health").status_code == 200
    assert setup_client.get(SETUP_URL).status_code == 200


def test_logout_revokes_the_session(anonymous_client):
    login(anonymous_client, TEST_USER["email"], TEST_USER["password"])

    response = anonymous_client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401


def test_password_hash_roundtrip():
    stored = hash_password("segredo")

    assert stored.startswith("scrypt$")
    assert "segredo" not in stored
    assert verify_password("segredo", stored) is True
    assert verify_password("errado", stored) is False


@pytest.mark.parametrize("stored", ["", "md5$abc", "scrypt$2$x$1$zz$zz", "scrypt$2$8$1$00$00"])
def test_verify_password_rejects_malformed_hashes(stored):
    assert verify_password("segredo", stored) is False
