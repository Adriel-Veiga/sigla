from sqlalchemy.orm import Session

from app.models import Contract, Employee
from app.schemas import EmployeeCreate, EmployeeOut, EmployeeUpdate
from app.services.errors import ContractNotFoundError


def create_employee(
    session: Session,
    contract_id: int,
    payload: EmployeeCreate,
) -> Employee:
    contract = session.get(Contract, contract_id)
    if contract is None:
        raise ContractNotFoundError(contract_id)

    employee = Employee(contract_id=contract_id, **payload.model_dump())
    session.add(employee)
    session.commit()
    session.refresh(employee)
    return employee


def update_employee(
    session: Session,
    employee_id: int,
    payload: EmployeeUpdate,
) -> Employee | None:
    employee = session.get(Employee, employee_id)
    if employee is None:
        return None

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(employee, field, value)

    session.commit()
    session.refresh(employee)
    return employee


def delete_employee(session: Session, employee_id: int) -> bool:
    employee = session.get(Employee, employee_id)
    if employee is None:
        return False

    session.delete(employee)
    session.commit()
    return True


def to_employee_out(employee: Employee) -> EmployeeOut:
    return EmployeeOut(
        id=employee.id,
        name=employee.name,
        role=employee.role,
        integration_done=employee.integration_done,
        aso_done=employee.aso_done,
        badge_issued=employee.badge_issued,
        is_active=employee.is_active,
        documents_complete=(
            employee.integration_done and employee.aso_done and employee.badge_issued
        ),
    )
