import pytest
from support import TEST_USER, login

from app.domain.roles import UserRole
from app.domain.security import hash_password, verify_password
from app.services.auth import create_user

CONTRACTS_URL = "/api/v1/contracts"

NEW_CONTRACT = {
    "sapNumber": "SAP-AUTH-1",
    "object": "Contrato do fiscal logado",
    "globalValueCents": 10_000,
    "managerName": "Gerente",
}


def create_other_user(session_factory, email: str, password: str, role: UserRole):
    with session_factory() as db_session:
        return create_user(
            db_session,
            name=f"Usuário {email}",
            email=email,
            password=password,
            role=role,
        )


def test_login_returns_the_user_and_sets_the_session_cookie(anonymous_client):
    response = login(anonymous_client, TEST_USER["email"], TEST_USER["password"])

    assert response.status_code == 200
    assert response.json()["email"] == TEST_USER["email"]
    assert response.json()["role"] == "FISCAL"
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


def test_protected_routes_require_a_session(anonymous_client):
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401
    assert anonymous_client.get(CONTRACTS_URL).status_code == 401
    assert anonymous_client.post(CONTRACTS_URL, json=NEW_CONTRACT).status_code == 401
    assert anonymous_client.get("/api/v1/health").status_code == 200


def test_logout_revokes_the_session(anonymous_client):
    login(anonymous_client, TEST_USER["email"], TEST_USER["password"])

    response = anonymous_client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401


def test_contracts_are_scoped_to_the_fiscal(client, session_factory):
    created = client.post(CONTRACTS_URL, json=NEW_CONTRACT)
    assert created.status_code == 201

    create_other_user(session_factory, "outro@example.com", "senha-outro", UserRole.FISCAL)
    client.post("/api/v1/auth/logout")
    assert login(client, "outro@example.com", "senha-outro").status_code == 200

    assert client.get(CONTRACTS_URL).json() == []
    assert client.get(f"{CONTRACTS_URL}/{created.json()['id']}").status_code == 404
    assert (
        client.patch(
            f"{CONTRACTS_URL}/{created.json()['id']}", json={"managerName": "Outro"}
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"{CONTRACTS_URL}/{created.json()['id']}/employees", json={"name": "X"}
        ).status_code
        == 404
    )


def test_admin_sees_and_edits_every_contract(client, session_factory):
    created = client.post(CONTRACTS_URL, json=NEW_CONTRACT).json()

    create_other_user(session_factory, "admin@example.com", "senha-admin", UserRole.ADMIN)
    client.post("/api/v1/auth/logout")
    assert login(client, "admin@example.com", "senha-admin").status_code == 200

    listed = client.get(CONTRACTS_URL).json()
    assert [item["id"] for item in listed] == [created["id"]]
    assert client.get(f"{CONTRACTS_URL}/{created['id']}").status_code == 200
    assert (
        client.patch(
            f"{CONTRACTS_URL}/{created['id']}", json={"managerName": "Gestor"}
        ).status_code
        == 200
    )


def test_fiscal_cannot_create_employee_on_a_foreign_contract(client, session_factory):
    created = client.post(CONTRACTS_URL, json=NEW_CONTRACT).json()
    employee = client.post(
        f"{CONTRACTS_URL}/{created['id']}/employees", json={"name": "Colaborador"}
    ).json()

    create_other_user(session_factory, "intruso@example.com", "senha-intruso", UserRole.FISCAL)
    client.post("/api/v1/auth/logout")
    assert login(client, "intruso@example.com", "senha-intruso").status_code == 200

    assert (
        client.patch(f"/api/v1/employees/{employee['id']}", json={"name": "Hack"}).status_code
        == 404
    )
    assert client.delete(f"/api/v1/employees/{employee['id']}").status_code == 404


def test_password_hash_roundtrip():
    stored = hash_password("segredo")

    assert stored.startswith("scrypt$")
    assert "segredo" not in stored
    assert verify_password("segredo", stored) is True
    assert verify_password("errado", stored) is False


@pytest.mark.parametrize("stored", ["", "md5$abc", "scrypt$2$x$1$zz$zz", "scrypt$2$8$1$00$00"])
def test_verify_password_rejects_malformed_hashes(stored):
    assert verify_password("segredo", stored) is False
