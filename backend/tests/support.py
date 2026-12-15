from fastapi.testclient import TestClient

TEST_USER = {
    "name": "Fiscal Teste",
    "email": "fiscal@example.com",
    "password": "senha-segura",
}


def login(test_client: TestClient, email: str, password: str):
    return test_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
