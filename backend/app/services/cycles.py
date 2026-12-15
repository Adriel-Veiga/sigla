from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.competence import current_competence, default_due_date, next_competence
from app.domain.cycle_steps import STEP_LABELS, STEP_ORDER, StepKey, StepStatus
from app.models import Contract, Cycle, CycleStep
from app.schemas import CycleCreate, CycleOut, CycleStepOut, CycleStepUpdate, CycleUpdate
from app.services.access import scoped_contract_query
from app.services.errors import (
    ContractNotFoundError,
    CycleAlreadyExistsError,
    CycleStepNotFoundError,
)


def create_cycle(session: Session, contract: Contract, competence: str) -> Cycle:
    cycle = Cycle(
        contract_id=contract.id,
        competence=competence,
        due_date=default_due_date(competence),
    )
    cycle.steps = [
        CycleStep(key=key.value, position=position, status=StepStatus.PENDING.value)
        for position, key in enumerate(STEP_ORDER)
    ]
    session.add(cycle)
    return cycle


def resolve_next_competence(contract: Contract, today: date | None = None) -> str:
    if contract.cycles:
        latest = max(item.competence for item in contract.cycles)
        return next_competence(latest)
    return current_competence(today)


def create_contract_cycle(
    session: Session,
    contract_id: int,
    payload: CycleCreate,
    today: date | None = None,
    fiscal_id: int | None = None,
) -> Cycle:
    contract = session.scalar(scoped_contract_query(contract_id, fiscal_id))
    if contract is None:
        raise ContractNotFoundError(contract_id)

    competence = payload.competence or resolve_next_competence(contract, today)
    if any(item.competence == competence for item in contract.cycles):
        raise CycleAlreadyExistsError(competence)

    cycle = create_cycle(session, contract, competence)
    session.commit()
    session.refresh(cycle)
    return cycle


def _cycle_query(cycle_id: int, fiscal_id: int | None):
    query = select(Cycle).where(Cycle.id == cycle_id)
    if fiscal_id is not None:
        query = query.join(Contract, Cycle.contract_id == Contract.id).where(
            Contract.fiscal_id == fiscal_id
        )
    return query


def update_cycle(
    session: Session,
    cycle_id: int,
    payload: CycleUpdate,
    fiscal_id: int | None = None,
) -> Cycle | None:
    cycle = session.scalar(_cycle_query(cycle_id, fiscal_id))
    if cycle is None:
        return None

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(cycle, field, value)

    session.commit()
    session.refresh(cycle)
    return cycle


def update_cycle_step(
    session: Session,
    cycle_id: int,
    step_key: StepKey,
    payload: CycleStepUpdate,
    fiscal_id: int | None = None,
) -> Cycle | None:
    cycle = session.scalar(_cycle_query(cycle_id, fiscal_id))
    if cycle is None:
        return None

    step = next((item for item in cycle.steps if item.key == step_key.value), None)
    if step is None:
        raise CycleStepNotFoundError(step_key.value)

    step.status = payload.status.value
    if payload.status is StepStatus.DONE:
        step.completed_at = step.completed_at or datetime.now(UTC)
    else:
        step.completed_at = None

    if "note" in payload.model_fields_set:
        step.note = payload.note

    session.commit()
    session.refresh(cycle)
    return cycle


def to_cycle_out(cycle: Cycle) -> CycleOut:
    return CycleOut(
        id=cycle.id,
        competence=cycle.competence,
        due_date=cycle.due_date,
        nf_protocol_pending=cycle.nf_protocol_pending,
        performance_form_done=cycle.performance_form_done,
        sms_compliance_ok=cycle.sms_compliance_ok,
        steps=[
            CycleStepOut(
                key=step.key,
                label=STEP_LABELS[StepKey(step.key)],
                position=step.position,
                status=step.status,
                completed_at=step.completed_at,
                note=step.note,
            )
            for step in cycle.steps
        ],
    )
