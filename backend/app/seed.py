from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.domain.competence import add_months, current_competence
from app.domain.roles import UserRole
from app.models import Contract, Cycle, Employee, User
from app.schemas import ContractCreate
from app.services.auth import create_user
from app.services.contracts import create_contract
from app.services.cycles import create_cycle

# Duas competências anteriores fechadas em dia, para o histórico ter o que
# comparar já na primeira execução.
HISTORY_MONTHS = (2, 1)

# Credenciais de demonstração; troque-as antes de publicar o site.
SEED_USERS: tuple[tuple[str, str, str, UserRole], ...] = (
    ("Administrador", "admin@sigla.local", "sigla-admin", UserRole.ADMIN),
    ("Ana Paula Ribeiro", "fiscal@sigla.local", "sigla-fiscal", UserRole.FISCAL),
)


@dataclass(frozen=True)
class ContractFixture:
    sap_number: str
    object: str
    global_value_cents: int
    manager_name: str
    expected_headcount: int
    allocated_headcount: int
    done_steps: int
    due_in_days: int = 20
    sms_required: bool = False
    sms_compliance_ok: bool | None = None
    nf_protocol_pending: bool = False
    performance_form_done: bool = True
    pending_documents: int = 0


FIXTURES: tuple[ContractFixture, ...] = (
    ContractFixture(
        sap_number="4500123456",
        object="Manutenção predial preventiva e corretiva",
        global_value_cents=125_000_000,
        manager_name="Ana Paula Ribeiro",
        expected_headcount=12,
        allocated_headcount=12,
        done_steps=7,
    ),
    ContractFixture(
        sap_number="4500123987",
        object="Fornecimento de mão de obra portuária",
        global_value_cents=348_000_000,
        manager_name="Carlos Eduardo Lima",
        expected_headcount=24,
        allocated_headcount=20,
        done_steps=5,
        sms_required=True,
        sms_compliance_ok=True,
        pending_documents=2,
    ),
    ContractFixture(
        sap_number="4500130110",
        object="Serviço de limpeza industrial",
        global_value_cents=89_000_000,
        manager_name="Mariana Costa",
        expected_headcount=8,
        allocated_headcount=8,
        done_steps=6,
        performance_form_done=False,
    ),
    ContractFixture(
        sap_number="4500130221",
        object="Locação de equipamentos de içamento",
        global_value_cents=210_000_000,
        manager_name="Rafael Menezes",
        expected_headcount=6,
        allocated_headcount=5,
        done_steps=4,
        nf_protocol_pending=True,
        pending_documents=1,
    ),
    ContractFixture(
        sap_number="4500131450",
        object="Consultoria em eficiência energética",
        global_value_cents=46_000_000,
        manager_name="Juliana Prado",
        expected_headcount=3,
        allocated_headcount=3,
        done_steps=7,
        due_in_days=-2,
    ),
    ContractFixture(
        sap_number="4500132760",
        object="Transporte de insumos entre unidades",
        global_value_cents=174_000_000,
        manager_name="Fernando Alves",
        expected_headcount=15,
        allocated_headcount=12,
        done_steps=3,
        due_in_days=-3,
        pending_documents=3,
    ),
    ContractFixture(
        sap_number="4500133080",
        object="Manutenção de sistemas de combate a incêndio",
        global_value_cents=62_000_000,
        manager_name="Patrícia Nunes",
        expected_headcount=5,
        allocated_headcount=5,
        done_steps=7,
        sms_required=True,
        sms_compliance_ok=None,
    ),
    ContractFixture(
        sap_number="4500134190",
        object="Serviços de vigilância patrimonial",
        global_value_cents=295_000_000,
        manager_name="Bruno Tavares",
        expected_headcount=30,
        allocated_headcount=28,
        done_steps=6,
    ),
)


def apply_fixture(
    session: Session,
    contract: Contract,
    fixture: ContractFixture,
    today: date,
) -> None:
    cycle = contract.cycles[0]
    cycle.due_date = today + timedelta(days=fixture.due_in_days)
    cycle.nf_protocol_pending = fixture.nf_protocol_pending
    cycle.performance_form_done = fixture.performance_form_done
    cycle.sms_compliance_ok = fixture.sms_compliance_ok

    for position, step in enumerate(cycle.steps):
        if position < fixture.done_steps:
            step.status = "DONE"
            step.completed_at = datetime.now(UTC)
        elif position == fixture.done_steps:
            step.status = "IN_PROGRESS"

    for index in range(fixture.allocated_headcount):
        documents_ok = index >= fixture.pending_documents
        session.add(
            Employee(
                contract_id=contract.id,
                name=f"Colaborador {index + 1:02d}",
                role="Operador",
                integration_done=documents_ok,
                aso_done=documents_ok,
                badge_issued=documents_ok,
            )
        )


def add_history(session: Session, contract: Contract, today: date) -> None:
    current = current_competence(today)
    existing = set(
        session.scalars(select(Cycle.competence).where(Cycle.contract_id == contract.id)).all()
    )

    for months_ago in HISTORY_MONTHS:
        competence = add_months(current, -months_ago)
        if competence in existing:
            continue

        cycle = create_cycle(session, contract, competence)
        cycle.performance_form_done = True
        if contract.sms_required:
            cycle.sms_compliance_ok = True
        for step in cycle.steps:
            step.status = "DONE"
            step.completed_at = datetime.now(UTC)


def ensure_users(session: Session) -> dict[str, User]:
    users: dict[str, User] = {}
    for name, email, password, role in SEED_USERS:
        user = session.scalar(select(User).where(User.email == email))
        if user is None:
            user = create_user(session, name=name, email=email, password=password, role=role)
        users[role.value] = user
    return users


def run(session: Session, today: date | None = None) -> int:
    reference_day = today or date.today()
    users = ensure_users(session)
    fiscal = users[UserRole.FISCAL.value]

    existing = {
        contract.sap_number: contract for contract in session.scalars(select(Contract)).all()
    }
    for contract in existing.values():
        if contract.fiscal_id is None:
            contract.fiscal_id = fiscal.id

    created = 0
    for fixture in FIXTURES:
        contract = existing.get(fixture.sap_number)
        if contract is None:
            payload = ContractCreate(
                sap_number=fixture.sap_number,
                object=fixture.object,
                global_value_cents=fixture.global_value_cents,
                manager_name=fixture.manager_name,
                sms_required=fixture.sms_required,
                expected_headcount=fixture.expected_headcount,
            )
            contract = create_contract(session, payload, reference_day, fiscal_id=fiscal.id)
            apply_fixture(session, contract, fixture, reference_day)
            created += 1

        add_history(session, contract, reference_day)

    session.commit()
    competence = current_competence(reference_day)
    if created == 0:
        print(f"Contratos já existentes; histórico conferido para {competence}.")
        return 0

    print(f"{created} contratos criados para a competência {competence}.")
    return created


def main() -> None:
    with SessionLocal() as session:
        run(session)


if __name__ == "__main__":
    main()
