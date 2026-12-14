from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.domain.health import HealthLevel, Severity


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


class ContractCreate(ApiModel):
    sap_number: str = Field(min_length=1, max_length=40)
    object: str = Field(min_length=1, max_length=500)
    global_value_cents: int = Field(gt=0)
    manager_name: str = Field(min_length=1, max_length=120)
    currency: str = Field(default="BRL", pattern=r"^[A-Z]{3}$")
    admin_inspector: str | None = Field(default=None, max_length=120)
    technical_inspector: str | None = Field(default=None, max_length=120)
    contractor_name: str | None = Field(default=None, max_length=160)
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
