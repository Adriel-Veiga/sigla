from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_session
from app.domain.competence import current_competence, is_valid_competence
from app.schemas import ContractCreate, ContractOut
from app.services.contracts import (
    DuplicateSapNumberError,
    create_contract,
    get_contract_out,
    list_contracts,
)

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/contracts", response_model=list[ContractOut])
def list_contracts_route(
    competence: str | None = Query(default=None),
    session: Session = Depends(get_session),
) -> list[ContractOut]:
    resolved_competence = competence or current_competence()
    if not is_valid_competence(resolved_competence):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Competência inválida. Use o formato AAAA-MM.",
        )
    return list_contracts(session, resolved_competence)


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
            detail="Já existe um contrato com este número SAP.",
        ) from exc

    result = get_contract_out(session, contract.id, current_competence(today), today)
    if result is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return result
