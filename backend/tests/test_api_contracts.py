from sqlalchemy import select

from app.domain.cycle_steps import STEP_ORDER
from app.models import CycleStep

VALID_PAYLOAD = {
    "sapNumber": "SAP-4500123456",
    "object": "Manutenção predial preventiva e corretiva",
    "globalValueCents": 12_500_000,
    "managerName": "Ana Paula Ribeiro",
}


def test_create_contract_returns_health_and_seeds_the_cycle(client, session):
    response = client.post("/api/v1/contracts", json=VALID_PAYLOAD)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["sapNumber"] == VALID_PAYLOAD["sapNumber"]
    assert body["globalValueCents"] == 12_500_000
    assert body["currency"] == "BRL"
    assert body["stepsTotal"] == len(STEP_ORDER)
    assert body["stepsCompleted"] == 0
    assert body["health"]["level"] == "YELLOW"

    steps = session.scalars(select(CycleStep)).all()
    assert len(steps) == len(STEP_ORDER)
    assert {step.key for step in steps} == {key.value for key in STEP_ORDER}
    assert all(step.status == "PENDING" for step in steps)


def test_create_contract_keeps_optional_fields(client):
    payload = {
        **VALID_PAYLOAD,
        "sapNumber": "SAP-OPTIONAL",
        "smsRequired": True,
        "expectedHeadcount": 4,
        "adminInspector": "Fiscal Administrativo",
        "technicalInspectors": ["Fiscal Técnico A", "Fiscal Técnico B"],
        "backupInspector": "Fiscal de Backup",
    }

    response = client.post("/api/v1/contracts", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["smsRequired"] is True
    assert body["expectedHeadcount"] == 4
    reason_codes = [reason["code"] for reason in body["health"]["reasons"]]
    assert "HEADCOUNT_BELOW_PLANNED" in reason_codes
    assert "SMS_PENDING" in reason_codes


def test_duplicated_sap_number_is_rejected(client):
    first = client.post("/api/v1/contracts", json=VALID_PAYLOAD)
    second = client.post("/api/v1/contracts", json=VALID_PAYLOAD)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Já existe um contrato com este número SAP."


def test_list_contracts_returns_created_contracts(client):
    client.post("/api/v1/contracts", json=VALID_PAYLOAD)

    response = client.get("/api/v1/contracts")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["sapNumber"] == VALID_PAYLOAD["sapNumber"]
    assert body[0]["health"]["level"] == "YELLOW"


def test_list_contracts_rejects_invalid_competence(client):
    response = client.get("/api/v1/contracts", params={"competence": "2026-13"})

    assert response.status_code == 400


def test_list_contracts_accepts_explicit_competence(client):
    client.post("/api/v1/contracts", json=VALID_PAYLOAD)

    response = client.get("/api/v1/contracts", params={"competence": "2027-01"})

    assert response.status_code == 200
    body = response.json()
    assert body[0]["competence"] == "2027-01"
    assert body[0]["stepsCompleted"] == 0
    assert body[0]["health"]["level"] == "YELLOW"


def test_create_contract_validates_required_fields(client):
    response = client.post(
        "/api/v1/contracts",
        json={"sapNumber": "", "object": "", "globalValueCents": 0, "managerName": ""},
    )

    assert response.status_code == 422


def test_create_contract_accepts_value_at_the_limit(client):
    payload = {
        **VALID_PAYLOAD,
        "sapNumber": "SAP-LIMITE",
        "globalValueCents": 90_000_000_000,
    }

    response = client.post("/api/v1/contracts", json=payload)

    assert response.status_code == 201
    assert response.json()["globalValueCents"] == 90_000_000_000


def test_create_contract_rejects_value_above_the_limit(client):
    payload = {
        **VALID_PAYLOAD,
        "sapNumber": "SAP-ACIMA",
        "globalValueCents": 90_000_000_001,
    }

    response = client.post("/api/v1/contracts", json=payload)

    assert response.status_code == 422


def test_create_contract_accepts_supported_currencies(client):
    for currency in ("USD", "EUR"):
        payload = {
            **VALID_PAYLOAD,
            "sapNumber": f"SAP-{currency}",
            "currency": currency,
        }

        response = client.post("/api/v1/contracts", json=payload)

        assert response.status_code == 201
        assert response.json()["currency"] == currency
