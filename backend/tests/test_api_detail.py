from app.domain.cycle_steps import STEP_ORDER
from app.models import CycleSubstep

PAYLOAD = {
    "sapNumber": "SAP-DETAIL-1",
    "object": "Manutenção predial preventiva",
    "globalValueCents": 12_500_000,
    "managerName": "Ana Paula Ribeiro",
}


def create_contract(client, **overrides):
    payload = {**PAYLOAD, **overrides}
    response = client.post("/api/v1/contracts", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def reason_codes(body) -> list[str]:
    return [reason["code"] for reason in body["health"]["reasons"]]


def test_detail_returns_cadastral_data_cycle_and_employees(client):
    contract = create_contract(client)

    response = client.get(f"/api/v1/contracts/{contract['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["sapNumber"] == PAYLOAD["sapNumber"]
    assert body["managerName"] == PAYLOAD["managerName"]
    assert body["adminInspector"] is None
    assert body["competences"] == [contract["competence"]]
    assert body["cycle"]["id"] > 0
    assert len(body["cycle"]["steps"]) == len(STEP_ORDER)
    assert [step["key"] for step in body["cycle"]["steps"]] == [key.value for key in STEP_ORDER]
    assert body["cycle"]["steps"][0]["label"] == "RO"
    measurement = next(step for step in body["cycle"]["steps"] if step["key"] == "MEASUREMENT")
    assert [substep["key"] for substep in measurement["substeps"]] == [
        "PEDIDO",
        "FRS",
        "RM",
        "NL",
    ]
    assert all(substep["status"] == "PENDING" for substep in measurement["substeps"])
    assert body["employees"] == []


def test_detail_returns_404_for_unknown_contract(client):
    response = client.get("/api/v1/contracts/999")

    assert response.status_code == 404


def test_detail_accepts_explicit_competence_without_cycle(client):
    contract = create_contract(client)

    response = client.get(
        f"/api/v1/contracts/{contract['id']}", params={"competence": "2030-01"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["cycle"] is None
    assert body["stepsCompleted"] == 0
    assert "CYCLE_MISSING" in reason_codes(body)


def test_update_contract_persists_fields_and_allows_clearing(client):
    contract = create_contract(client)

    response = client.patch(
        f"/api/v1/contracts/{contract['id']}",
        json={
            "technicalInspectors": ["Fiscal Técnico A", "Fiscal Técnico B"],
            "backupInspector": "Fiscal de Backup",
            "prepostoName": "João Preposto",
            "adminInspector": "Fiscal Administrativo",
            "smsRequired": True,
            "expectedHeadcount": 8,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["technicalInspectors"] == ["Fiscal Técnico A", "Fiscal Técnico B"]
    assert body["backupInspector"] == "Fiscal de Backup"
    assert body["prepostoName"] == "João Preposto"
    assert body["adminInspector"] == "Fiscal Administrativo"
    assert body["smsRequired"] is True
    assert body["expectedHeadcount"] == 8
    assert "contractorName" not in body

    cleared = client.patch(
        f"/api/v1/contracts/{contract['id']}", json={"prepostoName": None}
    )

    assert cleared.status_code == 200
    assert cleared.json()["prepostoName"] is None
    assert cleared.json()["backupInspector"] == "Fiscal de Backup"


def test_update_contract_rejects_duplicated_sap(client):
    first = create_contract(client)
    second = create_contract(client, sapNumber="SAP-DETAIL-2")

    response = client.patch(
        f"/api/v1/contracts/{second['id']}", json={"sapNumber": first["sapNumber"]}
    )

    assert response.status_code == 409


def test_update_contract_validates_global_value(client):
    contract = create_contract(client)

    response = client.patch(f"/api/v1/contracts/{contract['id']}", json={"globalValueCents": 0})

    assert response.status_code == 422


def test_update_contract_accepts_value_at_the_limit(client):
    contract = create_contract(client)

    response = client.patch(
        f"/api/v1/contracts/{contract['id']}",
        json={"globalValueCents": 90_000_000_000},
    )

    assert response.status_code == 200
    assert response.json()["globalValueCents"] == 90_000_000_000


def test_update_contract_rejects_value_above_the_limit(client):
    contract = create_contract(client)

    response = client.patch(
        f"/api/v1/contracts/{contract['id']}",
        json={"globalValueCents": 90_000_000_001},
    )

    assert response.status_code == 422


def test_employee_lifecycle_updates_the_health(client):
    contract = create_contract(client)
    detail_url = f"/api/v1/contracts/{contract['id']}"

    created = client.post(
        f"{detail_url}/employees",
        json={"name": "Maria Operadora", "role": "Operadora"},
    )

    assert created.status_code == 201
    employee = created.json()
    assert employee["documentsComplete"] is False
    assert "EMPLOYEE_DOCUMENTS_PENDING" in reason_codes(client.get(detail_url).json())

    updated = client.patch(
        f"/api/v1/employees/{employee['id']}",
        json={"integrationDone": True, "asoDone": True, "badgeIssued": True},
    )

    assert updated.status_code == 200
    assert updated.json()["documentsComplete"] is True
    assert "EMPLOYEE_DOCUMENTS_PENDING" not in reason_codes(client.get(detail_url).json())

    deactivated = client.patch(
        f"/api/v1/employees/{employee['id']}", json={"isActive": False}
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["isActive"] is False
    assert client.get(detail_url).json()["allocatedHeadcount"] == 0

    deleted = client.delete(f"/api/v1/employees/{employee['id']}")
    assert deleted.status_code == 204
    assert client.get(detail_url).json()["employees"] == []


def test_create_employee_requires_an_existing_contract(client):
    response = client.post("/api/v1/contracts/999/employees", json={"name": "Sem Contrato"})

    assert response.status_code == 404


def test_employee_endpoints_return_404_when_missing(client):
    assert client.patch("/api/v1/employees/999", json={"name": "X"}).status_code == 404
    assert client.delete("/api/v1/employees/999").status_code == 404


def test_cycle_flags_change_the_health_level(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()
    cycle_id = detail["cycle"]["id"]

    response = client.patch(f"/api/v1/cycles/{cycle_id}", json={"nfProtocolPending": True})

    assert response.status_code == 200
    assert response.json()["nfProtocolPending"] is True
    refreshed = client.get(f"/api/v1/contracts/{contract['id']}").json()
    assert refreshed["health"]["level"] == "RED"


def test_completing_all_steps_and_flags_turns_contract_green(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()
    cycle_id = detail["cycle"]["id"]

    client.patch(
        f"/api/v1/cycles/{cycle_id}",
        json={"performanceFormDone": True},
    )
    for key in STEP_ORDER:
        response = client.patch(
            f"/api/v1/cycles/{cycle_id}/steps/{key.value}",
            json={"status": "DONE"},
        )
        assert response.status_code == 200

    refreshed = client.get(f"/api/v1/contracts/{contract['id']}").json()

    assert refreshed["health"]["level"] == "GREEN"
    assert refreshed["health"]["reasons"] == []
    assert refreshed["stepsCompleted"] == len(STEP_ORDER)
    assert all(step["completedAt"] for step in refreshed["cycle"]["steps"])


def test_reopening_a_step_clears_the_completion_date(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()
    cycle_id = detail["cycle"]["id"]

    client.patch(f"/api/v1/cycles/{cycle_id}/steps/RO", json={"status": "DONE"})
    reopened = client.patch(
        f"/api/v1/cycles/{cycle_id}/steps/RO", json={"status": "IN_PROGRESS"}
    )

    step = next(item for item in reopened.json()["steps"] if item["key"] == "RO")
    assert step["status"] == "IN_PROGRESS"
    assert step["completedAt"] is None


def test_cycle_step_rejects_invalid_key(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()

    response = client.patch(
        f"/api/v1/cycles/{detail['cycle']['id']}/steps/INVALIDO",
        json={"status": "DONE"},
    )

    assert response.status_code == 422


def test_cycle_substeps_can_be_completed_and_reopened(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()
    cycle_id = detail["cycle"]["id"]

    completed = client.patch(
        f"/api/v1/cycles/{cycle_id}/substeps/FRS", json={"status": "DONE"}
    )

    assert completed.status_code == 200
    step = next(item for item in completed.json()["steps"] if item["key"] == "MEASUREMENT")
    substep = next(item for item in step["substeps"] if item["key"] == "FRS")
    assert substep["status"] == "DONE"
    assert substep["completedAt"] is not None

    reopened = client.patch(
        f"/api/v1/cycles/{cycle_id}/substeps/FRS", json={"status": "PENDING"}
    )

    assert reopened.status_code == 200
    step = next(item for item in reopened.json()["steps"] if item["key"] == "MEASUREMENT")
    substep = next(item for item in step["substeps"] if item["key"] == "FRS")
    assert substep["status"] == "PENDING"
    assert substep["completedAt"] is None


def test_cycle_substeps_only_accept_done_or_pending(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()

    response = client.patch(
        f"/api/v1/cycles/{detail['cycle']['id']}/substeps/FRS",
        json={"status": "IN_PROGRESS"},
    )

    assert response.status_code == 422


def test_post_measurement_step_has_the_follow_up_actions(client):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()

    step = next(item for item in detail["cycle"]["steps"] if item["key"] == "POST_MEASUREMENT")

    assert step["label"] == "Aprovação de NL e pagamento"
    assert [substep["key"] for substep in step["substeps"]] == [
        "NL_APPROVAL",
        "SUPPLIER_DOCUMENTS",
    ]
    assert "APPROVAL" not in [item["key"] for item in detail["cycle"]["steps"]]


def test_detail_ignores_obsolete_payment_release_substep(client, session_factory):
    contract = create_contract(client)
    detail = client.get(f"/api/v1/contracts/{contract['id']}").json()

    with session_factory() as session:
        session.add(
            CycleSubstep(
                cycle_id=detail["cycle"]["id"],
                step_key="POST_MEASUREMENT",
                key="PAYMENT_RELEASE",
                position=99,
                status="PENDING",
            )
        )
        session.commit()

    response = client.get(f"/api/v1/contracts/{contract['id']}")

    assert response.status_code == 200
    step = next(
        item for item in response.json()["cycle"]["steps"] if item["key"] == "POST_MEASUREMENT"
    )
    assert [substep["key"] for substep in step["substeps"]] == [
        "NL_APPROVAL",
        "SUPPLIER_DOCUMENTS",
    ]


def test_technical_inspectors_reject_blank_names(client):
    response = client.post(
        "/api/v1/contracts",
        json={
            **PAYLOAD,
            "sapNumber": "SAP-INSPECTOR",
            "technicalInspectors": ["  "],
        },
    )

    assert response.status_code == 422


def test_cycle_can_be_opened_for_a_specific_competence(client):
    contract = create_contract(client)
    detail_url = f"/api/v1/contracts/{contract['id']}"

    created = client.post(f"{detail_url}/cycles", json={"competence": "2027-01"})
    assert created.status_code == 201
    assert created.json()["competence"] == "2027-01"

    duplicated = client.post(f"{detail_url}/cycles", json={"competence": "2027-01"})
    assert duplicated.status_code == 409

    detail = client.get(detail_url, params={"competence": "2027-01"}).json()
    assert detail["cycle"]["competence"] == "2027-01"
    assert detail["competences"] == sorted([contract["competence"], "2027-01"])


def test_cycle_defaults_to_next_competence(client):
    contract = create_contract(client)
    detail_url = f"/api/v1/contracts/{contract['id']}"

    created = client.post(f"{detail_url}/cycles", json={})

    assert created.status_code == 201
    assert created.json()["competence"] > contract["competence"]


def test_cycle_creation_requires_an_existing_contract(client):
    response = client.post("/api/v1/contracts/999/cycles", json={})

    assert response.status_code == 404


def test_update_missing_cycle_returns_404(client):
    assert client.patch("/api/v1/cycles/999", json={"nfProtocolPending": True}).status_code == 404
    assert (
        client.patch("/api/v1/cycles/999/steps/RO", json={"status": "DONE"}).status_code == 404
    )


def test_history_lists_every_cycle_newest_first(client):
    contract = create_contract(client)
    detail_url = f"/api/v1/contracts/{contract['id']}"
    client.post(f"{detail_url}/cycles", json={"competence": "2030-01"})

    body = client.get(detail_url, params={"competence": "2030-01"}).json()

    competences = [item["competence"] for item in body["history"]]
    assert competences == ["2030-01", contract["competence"]]
    assert body["history"][0]["stepsCompleted"] == 0
    assert body["history"][0]["stepsTotal"] == len(STEP_ORDER)
    assert body["history"][1]["stepsTotal"] == len(STEP_ORDER)


def test_history_evaluates_the_health_of_each_competence(client):
    contract = create_contract(client)
    detail_url = f"/api/v1/contracts/{contract['id']}"
    cycle = client.post(f"{detail_url}/cycles", json={"competence": "2030-01"}).json()

    client.patch(f"/api/v1/cycles/{cycle['id']}", json={"performanceFormDone": True})
    for key in STEP_ORDER:
        client.patch(f"/api/v1/cycles/{cycle['id']}/steps/{key.value}", json={"status": "DONE"})

    body = client.get(detail_url, params={"competence": "2030-01"}).json()
    closed = next(item for item in body["history"] if item["competence"] == "2030-01")
    current = next(item for item in body["history"] if item["competence"] == contract["competence"])

    assert closed["health"]["level"] == "GREEN"
    assert closed["health"]["reasons"] == []
    assert closed["performanceFormDone"] is True
    assert current["health"]["level"] != "GREEN"


def test_history_ignores_the_current_team_state(client):
    contract = create_contract(client, expectedHeadcount=4)
    detail_url = f"/api/v1/contracts/{contract['id']}"
    client.post(f"{detail_url}/employees", json={"name": "Colaborador sem documentos"})
    cycle = client.post(f"{detail_url}/cycles", json={"competence": "2030-01"}).json()

    client.patch(f"/api/v1/cycles/{cycle['id']}", json={"performanceFormDone": True})
    for key in STEP_ORDER:
        client.patch(f"/api/v1/cycles/{cycle['id']}/steps/{key.value}", json={"status": "DONE"})

    body = client.get(detail_url, params={"competence": "2030-01"}).json()
    closed = next(item for item in body["history"] if item["competence"] == "2030-01")

    assert closed["health"]["level"] == "GREEN"
    assert "EMPLOYEE_DOCUMENTS_PENDING" not in reason_codes(closed)
    assert "HEADCOUNT_BELOW_PLANNED" not in reason_codes(closed)
    assert body["health"]["level"] == "YELLOW"
