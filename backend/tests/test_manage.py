from datetime import date

from sqlalchemy import func, select

from app.models import Contract, Cycle, CycleStep, CycleSubstep, Employee
from app.schemas import ContractCreate
from app.services.contracts import clear_contracts, create_contract

PAYLOAD = ContractCreate(
    sap_number="SAP-CLEAR-1",
    object="Contrato de teste",
    global_value_cents=1_000,
    manager_name="Gestor",
)


def test_clear_contracts_removes_contracts_and_children(session):
    contract = create_contract(session, PAYLOAD, date(2026, 12, 15))
    session.add(Employee(contract_id=contract.id, name="Ana"))
    session.commit()

    assert clear_contracts(session) == 1

    for model in (Contract, Cycle, CycleStep, CycleSubstep, Employee):
        assert session.scalar(select(func.count()).select_from(model)) == 0


def test_clear_contracts_is_safe_on_an_empty_database(session):
    assert clear_contracts(session) == 0
