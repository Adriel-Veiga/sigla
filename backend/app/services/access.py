from sqlalchemy import Select, select

from app.models import Contract, Employee


def scoped_contract_query(contract_id: int, fiscal_id: int | None) -> Select[tuple[Contract]]:
    query = select(Contract).where(Contract.id == contract_id)
    if fiscal_id is not None:
        query = query.where(Contract.fiscal_id == fiscal_id)
    return query


def scoped_employee_query(employee_id: int, fiscal_id: int | None) -> Select[tuple[Employee]]:
    query = select(Employee).where(Employee.id == employee_id)
    if fiscal_id is not None:
        query = query.join(Contract, Employee.contract_id == Contract.id).where(
            Contract.fiscal_id == fiscal_id
        )
    return query
