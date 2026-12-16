from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.domain.cycle_steps import StepKey, StepStatus, SubstepKey, SubstepStatus
from app.domain.health import HealthLevel, Severity

# Limite de 900 milhões na moeda do contrato (R$ 900.000.000,00).
MAX_GLOBAL_VALUE_CENTS = 90_000_000_000

InspectorName = Annotated[str, Field(min_length=1, max_length=120)]


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


class LoginRequest(ApiModel):
    email: str = Field(
        min_length=3,
        max_length=160,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=1, max_length=200)


class RegisterRequest(ApiModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(
        min_length=3,
        max_length=160,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=8, max_length=200)


class SetupStatusOut(ApiModel):
    needs_setup: bool


class UserOut(ApiModel):
    id: int
    name: str
    email: str


class ContractCreate(ApiModel):
    sap_number: str = Field(min_length=1, max_length=40)
    object: str = Field(min_length=1, max_length=500)
    global_value_cents: int = Field(gt=0, le=MAX_GLOBAL_VALUE_CENTS)
    manager_name: str = Field(min_length=1, max_length=120)
    currency: str = Field(default="BRL", pattern=r"^[A-Z]{3}$")
    admin_inspector: str | None = Field(default=None, max_length=120)
    technical_inspectors: list[InspectorName] = Field(default_factory=list)
    backup_inspector: str | None = Field(default=None, max_length=120)
    preposto_name: str | None = Field(default=None, max_length=120)
    preposto_email: str | None = Field(default=None, max_length=160)
    preposto_phone: str | None = Field(default=None, max_length=40)
    sms_required: bool = False
    expected_headcount: int = Field(default=0, ge=0)


class HealthReasonOut(ApiModel):
    code: str
    severity: Severity
    message: str


class ContractHealthOut(ApiModel):
    level: HealthLevel
    reasons: list[HealthReasonOut]


class ContractOut(ApiModel):
    id: int
    sap_number: str
    object: str
    global_value_cents: int
    currency: str
    manager_name: str
    sms_required: bool
    expected_headcount: int
    allocated_headcount: int
    employees_with_pending_documents: int
    is_active: bool
    competence: str
    steps_completed: int
    steps_total: int
    health: ContractHealthOut
    created_at: datetime


class ContractUpdate(ApiModel):
    sap_number: str | None = Field(default=None, min_length=1, max_length=40)
    object: str | None = Field(default=None, min_length=1, max_length=500)
    global_value_cents: int | None = Field(default=None, gt=0, le=MAX_GLOBAL_VALUE_CENTS)
    currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")
    manager_name: str | None = Field(default=None, min_length=1, max_length=120)
    admin_inspector: str | None = Field(default=None, max_length=120)
    technical_inspectors: list[InspectorName] | None = Field(default=None)
    backup_inspector: str | None = Field(default=None, max_length=120)
    preposto_name: str | None = Field(default=None, max_length=120)
    preposto_email: str | None = Field(default=None, max_length=160)
    preposto_phone: str | None = Field(default=None, max_length=40)
    sms_required: bool | None = None
    expected_headcount: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class EmployeeCreate(ApiModel):
    name: str = Field(min_length=1, max_length=120)
    role: str | None = Field(default=None, max_length=120)
    integration_done: bool = False
    aso_done: bool = False
    badge_issued: bool = False


class EmployeeUpdate(ApiModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    role: str | None = Field(default=None, max_length=120)
    integration_done: bool | None = None
    aso_done: bool | None = None
    badge_issued: bool | None = None
    is_active: bool | None = None


class EmployeeOut(ApiModel):
    id: int
    name: str
    role: str | None
    integration_done: bool
    aso_done: bool
    badge_issued: bool
    is_active: bool
    documents_complete: bool


class CycleSubstepOut(ApiModel):
    key: SubstepKey
    label: str
    position: int
    status: SubstepStatus
    completed_at: datetime | None


class CycleStepOut(ApiModel):
    key: StepKey
    label: str
    position: int
    status: StepStatus
    completed_at: datetime | None
    note: str | None
    substeps: list[CycleSubstepOut] = Field(default_factory=list)


class CycleStepUpdate(ApiModel):
    status: StepStatus
    note: str | None = Field(default=None, max_length=300)


class CycleSubstepUpdate(ApiModel):
    status: SubstepStatus


class CycleOut(ApiModel):
    id: int
    competence: str
    due_date: date
    nf_protocol_pending: bool
    performance_form_done: bool
    sms_compliance_ok: bool | None
    steps: list[CycleStepOut]


class CycleCreate(ApiModel):
    competence: str | None = Field(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$")


class CycleUpdate(ApiModel):
    due_date: date | None = None
    nf_protocol_pending: bool | None = None
    performance_form_done: bool | None = None
    sms_compliance_ok: bool | None = None


class ContractHistoryItemOut(ApiModel):
    competence: str
    due_date: date
    steps_completed: int
    steps_total: int
    nf_protocol_pending: bool
    performance_form_done: bool
    sms_compliance_ok: bool | None
    health: ContractHealthOut


class ContractDetailOut(ContractOut):
    admin_inspector: str | None
    technical_inspectors: list[str]
    backup_inspector: str | None
    preposto_name: str | None
    preposto_email: str | None
    preposto_phone: str | None
    competences: list[str]
    cycle: CycleOut | None
    employees: list[EmployeeOut]
    history: list[ContractHistoryItemOut]
