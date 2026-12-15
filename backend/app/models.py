from __future__ import annotations

from datetime import UTC, date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="FISCAL")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    contracts: Mapped[list[Contract]] = relationship(back_populates="fiscal")
    sessions: Mapped[list[AuthSession]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    user: Mapped[User] = relationship(back_populates="sessions")


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(primary_key=True)
    sap_number: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    object: Mapped[str] = mapped_column(String(500))
    global_value_cents: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="BRL")
    manager_name: Mapped[str] = mapped_column(String(120))
    admin_inspector: Mapped[str | None] = mapped_column(String(120))
    technical_inspector: Mapped[str | None] = mapped_column(String(120))
    contractor_name: Mapped[str | None] = mapped_column(String(160))
    preposto_name: Mapped[str | None] = mapped_column(String(120))
    preposto_email: Mapped[str | None] = mapped_column(String(160))
    preposto_phone: Mapped[str | None] = mapped_column(String(40))
    sms_required: Mapped[bool] = mapped_column(Boolean, default=False)
    expected_headcount: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    fiscal_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    fiscal: Mapped[User | None] = relationship(back_populates="contracts")
    employees: Mapped[list[Employee]] = relationship(
        back_populates="contract", cascade="all, delete-orphan"
    )
    cycles: Mapped[list[Cycle]] = relationship(
        back_populates="contract", cascade="all, delete-orphan", order_by="Cycle.competence"
    )


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("contracts.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str | None] = mapped_column(String(120))
    integration_done: Mapped[bool] = mapped_column(Boolean, default=False)
    aso_done: Mapped[bool] = mapped_column(Boolean, default=False)
    badge_issued: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    contract: Mapped[Contract] = relationship(back_populates="employees")


class Cycle(Base):
    __tablename__ = "cycles"
    __table_args__ = (
        UniqueConstraint("contract_id", "competence", name="uq_cycles_contract_competence"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("contracts.id", ondelete="CASCADE"), index=True
    )
    competence: Mapped[str] = mapped_column(String(7))
    due_date: Mapped[date] = mapped_column(Date)
    nf_protocol_pending: Mapped[bool] = mapped_column(Boolean, default=False)
    performance_form_done: Mapped[bool] = mapped_column(Boolean, default=False)
    sms_compliance_ok: Mapped[bool | None] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    contract: Mapped[Contract] = relationship(back_populates="cycles")
    steps: Mapped[list[CycleStep]] = relationship(
        back_populates="cycle", cascade="all, delete-orphan", order_by="CycleStep.position"
    )


class CycleStep(Base):
    __tablename__ = "cycle_steps"
    __table_args__ = (UniqueConstraint("cycle_id", "key", name="uq_cycle_steps_cycle_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    cycle_id: Mapped[int] = mapped_column(
        ForeignKey("cycles.id", ondelete="CASCADE"), index=True
    )
    key: Mapped[str] = mapped_column(String(20))
    position: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(String(300))

    cycle: Mapped[Cycle] = relationship(back_populates="steps")
