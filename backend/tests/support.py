from fastapi.testclient import TestClient

TEST_USER = {
    "name": "Dono do SIGLA",
    "email": "dono@example.com",
    "password": "senha-segura",
}

REGISTER_USER = {
    "name": "Primeiro Usuário",
    "email": "primeiro@example.com",
    "password": "senha-forte",
}


def login(test_client: TestClient, email: str, password: str):
    return test_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
