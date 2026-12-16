from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import get_settings
from app.db import get_session
from app.domain.competence import current_competence, is_valid_competence
from app.domain.cycle_steps import StepKey, SubstepKey
from app.models import User
from app.schemas import (
    ContractCreate,
    ContractDetailOut,
    ContractOut,
    ContractUpdate,
    CycleCreate,
    CycleOut,
    CycleStepUpdate,
    CycleSubstepUpdate,
    CycleUpdate,
    EmployeeCreate,
    EmployeeOut,
    EmployeeUpdate,
    LoginRequest,
    RegisterRequest,
    SetupStatusOut,
    UserOut,
)
from app.services.auth import (
    SESSION_COOKIE,
    SESSION_DAYS,
    EmailAlreadyUsedError,
    SetupAlreadyCompletedError,
    authenticate,
    create_session,
    has_users,
    register_first_user,
    revoke_session,
)
from app.services.contracts import (
    create_contract,
    get_contract_detail,
    get_contract_out,
    list_contracts,
    update_contract,
)
from app.services.cycles import (
    create_contract_cycle,
    to_cycle_out,
    update_cycle,
    update_cycle_step,
    update_cycle_substep,
)
from app.services.employees import (
    create_employee,
    delete_employee,
    to_employee_out,
    update_employee,
)
from app.services.errors import (
    ContractNotFoundError,
    CycleAlreadyExistsError,
    CycleStepNotFoundError,
    CycleSubstepNotFoundError,
    DuplicateSapNumberError,
)

public_router = APIRouter(prefix="/api/v1")
router = APIRouter(prefix="/api/v1", dependencies=[Depends(get_current_user)])

CONTRACT_NOT_FOUND = "Contrato não encontrado."
EMPLOYEE_NOT_FOUND = "Colaborador não encontrado."
CYCLE_NOT_FOUND = "Ciclo de medição não encontrado."
DUPLICATE_SAP = "Já existe um contrato com este número SAP."
INVALID_CREDENTIALS = "E-mail ou senha inválidos."
SETUP_ALREADY_DONE = "A conta do SIGLA já foi criada. Faça login."
EMAIL_ALREADY_USED = "Já existe uma conta com este e-mail."


def _resolve_competence(competence: str | None) -> str:
    resolved = competence or current_competence()
    if not is_valid_competence(resolved):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Competência inválida. Use o formato AAAA-MM.",
        )
    return resolved


def _detail_or_404(
    session: Session,
    contract_id: int,
    competence: str,
) -> ContractDetailOut:
    detail = get_contract_detail(session, contract_id, competence)
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CONTRACT_NOT_FOUND)
    return detail


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=SESSION_DAYS * 24 * 60 * 60,
        httponly=True,
        samesite="lax",
        secure=get_settings().session_cookie_secure,
        path="/",
    )


@public_router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@public_router.get("/auth/setup", response_model=SetupStatusOut)
def setup_status_route(session: Session = Depends(get_session)) -> SetupStatusOut:
    return SetupStatusOut(needs_setup=not has_users(session))


@public_router.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_route(
    payload: RegisterRequest,
    response: Response,
    session: Session = Depends(get_session),
) -> UserOut:
    try:
        user = register_first_user(
            session,
            name=payload.name,
            email=payload.email,
            password=payload.password,
        )
    except SetupAlreadyCompletedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=SETUP_ALREADY_DONE,
        ) from exc
    except EmailAlreadyUsedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=EMAIL_ALREADY_USED,
        ) from exc

    _set_session_cookie(response, create_session(session, user))
    return UserOut.model_validate(user)


@public_router.post("/auth/login", response_model=UserOut)
def login_route(
    payload: LoginRequest,
    response: Response,
    session: Session = Depends(get_session),
) -> UserOut:
    user = authenticate(session, payload.email, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=INVALID_CREDENTIALS,
        )

    _set_session_cookie(response, create_session(session, user))
    return UserOut.model_validate(user)


@public_router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_route(
    request: Request,
    response: Response,
    session: Session = Depends(get_session),
) -> None:
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        revoke_session(session, token)
    response.delete_cookie(SESSION_COOKIE, path="/")


@router.get("/auth/me", response_model=UserOut)
def me_route(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)


@router.get("/contracts", response_model=list[ContractOut])
def list_contracts_route(
    competence: str | None = Query(default=None),
    session: Session = Depends(get_session),
) -> list[ContractOut]:
    return list_contracts(session, _resolve_competence(competence))


@router.post("/contracts", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
def create_contract_route(
    payload: ContractCreate,
    session: Session = Depends(get_session),
) -> ContractOut:
    today = date.today()
    try:
        contract = create_contract(session, payload, today)
    except DuplicateSapNumberError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=DUPLICATE_SAP,
        ) from exc

    result = get_contract_out(session, contract.id, current_competence(today), today)
    if result is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return result


@router.get("/contracts/{contract_id}", response_model=ContractDetailOut)
def get_contract_route(
    contract_id: int,
    competence: str | None = Query(default=None),
    session: Session = Depends(get_session),
) -> ContractDetailOut:
    return _detail_or_404(session, contract_id, _resolve_competence(competence))


@router.patch("/contracts/{contract_id}", response_model=ContractDetailOut)
def update_contract_route(
    contract_id: int,
    payload: ContractUpdate,
    competence: str | None = Query(default=None),
    session: Session = Depends(get_session),
) -> ContractDetailOut:
    resolved_competence = _resolve_competence(competence)
    try:
        contract = update_contract(session, contract_id, payload)
    except DuplicateSapNumberError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=DUPLICATE_SAP,
        ) from exc

    if contract is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CONTRACT_NOT_FOUND)
    return _detail_or_404(session, contract.id, resolved_competence)


@router.post(
    "/contracts/{contract_id}/employees",
    response_model=EmployeeOut,
    status_code=status.HTTP_201_CREATED,
)
def create_employee_route(
    contract_id: int,
    payload: EmployeeCreate,
    session: Session = Depends(get_session),
) -> EmployeeOut:
    try:
        employee = create_employee(session, contract_id, payload)
    except ContractNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CONTRACT_NOT_FOUND,
        ) from exc
    return to_employee_out(employee)


@router.patch("/employees/{employee_id}", response_model=EmployeeOut)
def update_employee_route(
    employee_id: int,
    payload: EmployeeUpdate,
    session: Session = Depends(get_session),
) -> EmployeeOut:
    employee = update_employee(session, employee_id, payload)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=EMPLOYEE_NOT_FOUND)
    return to_employee_out(employee)


@router.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee_route(
    employee_id: int,
    session: Session = Depends(get_session),
) -> Response:
    if not delete_employee(session, employee_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=EMPLOYEE_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/contracts/{contract_id}/cycles",
    response_model=CycleOut,
    status_code=status.HTTP_201_CREATED,
)
def create_cycle_route(
    contract_id: int,
    payload: CycleCreate,
    session: Session = Depends(get_session),
) -> CycleOut:
    try:
        cycle = create_contract_cycle(session, contract_id, payload)
    except ContractNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CONTRACT_NOT_FOUND,
        ) from exc
    except CycleAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe um ciclo aberto para a competência {exc.competence}.",
        ) from exc
    return to_cycle_out(cycle)


@router.patch("/cycles/{cycle_id}", response_model=CycleOut)
def update_cycle_route(
    cycle_id: int,
    payload: CycleUpdate,
    session: Session = Depends(get_session),
) -> CycleOut:
    cycle = update_cycle(session, cycle_id, payload)
    if cycle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CYCLE_NOT_FOUND)
    return to_cycle_out(cycle)


@router.patch("/cycles/{cycle_id}/steps/{step_key}", response_model=CycleOut)
def update_cycle_step_route(
    cycle_id: int,
    step_key: StepKey,
    payload: CycleStepUpdate,
    session: Session = Depends(get_session),
) -> CycleOut:
    try:
        cycle = update_cycle_step(session, cycle_id, step_key, payload)
    except CycleStepNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Etapa {exc.key} não encontrada.",
        ) from exc

    if cycle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CYCLE_NOT_FOUND)
    return to_cycle_out(cycle)


@router.patch("/cycles/{cycle_id}/substeps/{substep_key}", response_model=CycleOut)
def update_cycle_substep_route(
    cycle_id: int,
    substep_key: SubstepKey,
    payload: CycleSubstepUpdate,
    session: Session = Depends(get_session),
) -> CycleOut:
    try:
        cycle = update_cycle_substep(session, cycle_id, substep_key, payload)
    except CycleSubstepNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subitem {exc.key} não encontrado.",
        ) from exc

    if cycle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CYCLE_NOT_FOUND)
    return to_cycle_out(cycle)
