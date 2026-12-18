from datetime import UTC, date, datetime

from sqlalchemy.orm import Session

from app.domain.competence import current_competence, default_due_date, next_competence
from app.domain.cycle_steps import (
    STEP_LABELS,
    STEP_ORDER,
    SUBSTEP_LABELS,
    SUBSTEP_ORDER,
    StepKey,
    StepStatus,
    SubstepKey,
    SubstepStatus,
)
from app.models import Contract, Cycle, CycleStep, CycleSubstep
from app.schemas import (
    CycleCreate,
    CycleOut,
    CycleStepOut,
    CycleStepUpdate,
    CycleSubstepOut,
    CycleSubstepUpdate,
    CycleUpdate,
)
from app.services.errors import (
    ContractNotFoundError,
    CycleAlreadyExistsError,
    CycleStepNotFoundError,
    CycleSubstepNotFoundError,
)


def _build_substeps() -> list[CycleSubstep]:
    return [
        CycleSubstep(
            step_key=step_key.value,
            key=substep_key.value,
            position=position,
            status=SubstepStatus.PENDING.value,
        )
        for step_key in STEP_ORDER
        for position, substep_key in enumerate(SUBSTEP_ORDER.get(step_key, ()))
    ]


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
    cycle.substeps = _build_substeps()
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
) -> Cycle:
    contract = session.get(Contract, contract_id)
    if contract is None:
        raise ContractNotFoundError(contract_id)

    competence = payload.competence or resolve_next_competence(contract, today)
    if any(item.competence == competence for item in contract.cycles):
        raise CycleAlreadyExistsError(competence)

    cycle = create_cycle(session, contract, competence)
    session.commit()
    session.refresh(cycle)
    return cycle


def update_cycle(
    session: Session,
    cycle_id: int,
    payload: CycleUpdate,
) -> Cycle | None:
    cycle = session.get(Cycle, cycle_id)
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
) -> Cycle | None:
    cycle = session.get(Cycle, cycle_id)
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


def update_cycle_substep(
    session: Session,
    cycle_id: int,
    substep_key: SubstepKey,
    payload: CycleSubstepUpdate,
) -> Cycle | None:
    cycle = session.get(Cycle, cycle_id)
    if cycle is None:
        return None

    substep = next((item for item in cycle.substeps if item.key == substep_key.value), None)
    if substep is None:
        raise CycleSubstepNotFoundError(substep_key.value)

    substep.status = payload.status.value
    if payload.status is SubstepStatus.DONE:
        substep.completed_at = substep.completed_at or datetime.now(UTC)
    else:
        substep.completed_at = None

    session.commit()
    session.refresh(cycle)
    return cycle


def to_cycle_out(cycle: Cycle) -> CycleOut:
    substeps_by_step: dict[str, list[tuple[SubstepKey, CycleSubstep]]] = {}
    for substep in sorted(cycle.substeps, key=lambda item: item.position):
        try:
            substep_key = SubstepKey(substep.key)
        except ValueError:
            # Subitens de versões antigas da esteira ficam fora da resposta.
            continue
        substeps_by_step.setdefault(substep.step_key, []).append((substep_key, substep))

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
                substeps=[
                    CycleSubstepOut(
                        key=substep_key,
                        label=SUBSTEP_LABELS[substep_key],
                        position=substep.position,
                        status=substep.status,
                        completed_at=substep.completed_at,
                    )
                    for substep_key, substep in substeps_by_step.get(step.key, [])
                ],
            )
            for step in cycle.steps
        ],
    )
