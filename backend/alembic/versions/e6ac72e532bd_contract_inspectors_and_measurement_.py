"""contract inspectors and measurement substeps

Revision ID: e6ac72e532bd
Revises: 7d6b900213ce
Create Date: 2026-12-15 22:51:39.220344

"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e6ac72e532bd"
down_revision: str | Sequence[str] | None = "7d6b900213ce"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

STEP_POSITIONS = {
    "RO": 0,
    "REPORT": 1,
    "MEASUREMENT": 2,
    "POST_MEASUREMENT": 3,
}

OLD_STEP_POSITIONS = {
    "RO": 0,
    "REPORT": 1,
    "APPROVAL": 2,
    "MEASUREMENT": 3,
    "FRS": 4,
    "RM": 5,
    "ANL": 6,
}

SUBSTEPS = {
    "MEASUREMENT": ("PEDIDO", "FRS", "RM", "NL"),
    "POST_MEASUREMENT": ("NL_APPROVAL", "PAYMENT_RELEASE", "SUPPLIER_DOCUMENTS"),
}

# A medição antiga (Medição & SAP) corresponde ao Pedido; FRS/RM/NL já existiam
# como etapas próprias e viram subitens da medição.
SOURCE_STEP_FOR_SUBSTEP = {
    "PEDIDO": "MEASUREMENT",
    "FRS": "FRS",
    "RM": "RM",
    "NL": "ANL",
}


def _contracts() -> sa.TableClause:
    return sa.table(
        "contracts",
        sa.column("id", sa.Integer),
        sa.column("technical_inspector", sa.String),
        sa.column("technical_inspectors", sa.JSON),
    )


def _cycles() -> sa.TableClause:
    return sa.table("cycles", sa.column("id", sa.Integer))


def _steps() -> sa.TableClause:
    return sa.table(
        "cycle_steps",
        sa.column("id", sa.Integer),
        sa.column("cycle_id", sa.Integer),
        sa.column("key", sa.String),
        sa.column("position", sa.Integer),
        sa.column("status", sa.String),
        sa.column("completed_at", sa.DateTime(timezone=True)),
    )


def _substeps() -> sa.TableClause:
    return sa.table(
        "cycle_substeps",
        sa.column("id", sa.Integer),
        sa.column("cycle_id", sa.Integer),
        sa.column("step_key", sa.String),
        sa.column("key", sa.String),
        sa.column("position", sa.Integer),
        sa.column("status", sa.String),
        sa.column("completed_at", sa.DateTime(timezone=True)),
    )


def _upgrade_contracts(conn: sa.Connection) -> None:
    contracts = _contracts()
    for contract_id, inspector in conn.execute(
        sa.select(contracts.c.id, contracts.c.technical_inspector).where(
            contracts.c.technical_inspector.is_not(None)
        )
    ):
        conn.execute(
            contracts.update()
            .where(contracts.c.id == contract_id)
            .values(technical_inspectors=[inspector])
        )


def _upgrade_cycles(conn: sa.Connection) -> None:
    steps = _steps()
    substeps = _substeps()

    for (cycle_id,) in conn.execute(sa.select(_cycles().c.id)):
        existing = {
            row.key: row
            for row in conn.execute(
                sa.select(
                    steps.c.key,
                    steps.c.status,
                    steps.c.completed_at,
                ).where(steps.c.cycle_id == cycle_id)
            )
        }

        conn.execute(
            steps.delete().where(
                steps.c.cycle_id == cycle_id,
                steps.c.key.in_(("APPROVAL", "FRS", "RM", "ANL")),
            )
        )

        for key, position in STEP_POSITIONS.items():
            if key in existing:
                conn.execute(
                    steps.update()
                    .where(steps.c.cycle_id == cycle_id, steps.c.key == key)
                    .values(position=position)
                )
            else:
                conn.execute(
                    steps.insert().values(
                        cycle_id=cycle_id,
                        key=key,
                        position=position,
                        status="PENDING",
                        completed_at=None,
                    )
                )

        for step_key, keys in SUBSTEPS.items():
            for position, key in enumerate(keys):
                source = existing.get(SOURCE_STEP_FOR_SUBSTEP.get(key, ""))
                status = source.status if source is not None else "PENDING"
                completed_at = source.completed_at if source is not None else None
                conn.execute(
                    substeps.insert().values(
                        cycle_id=cycle_id,
                        step_key=step_key,
                        key=key,
                        position=position,
                        status=status,
                        completed_at=completed_at,
                    )
                )


def _downgrade_cycles(conn: sa.Connection) -> None:
    steps = _steps()
    substeps = _substeps()

    for (cycle_id,) in conn.execute(sa.select(_cycles().c.id)):
        existing_steps = {
            row.key: row
            for row in conn.execute(
                sa.select(steps.c.key).where(steps.c.cycle_id == cycle_id)
            )
        }
        substep_status = {
            row.key: (row.status, row.completed_at)
            for row in conn.execute(
                sa.select(substeps.c.key, substeps.c.status, substeps.c.completed_at).where(
                    substeps.c.cycle_id == cycle_id
                )
            )
        }

        conn.execute(
            steps.delete().where(
                steps.c.cycle_id == cycle_id,
                steps.c.key == "POST_MEASUREMENT",
            )
        )

        for key, position in OLD_STEP_POSITIONS.items():
            if key in existing_steps:
                conn.execute(
                    steps.update()
                    .where(steps.c.cycle_id == cycle_id, steps.c.key == key)
                    .values(position=position)
                )
                continue

            status, completed_at = "PENDING", None
            if key in ("FRS", "RM", "ANL"):
                status, completed_at = substep_status.get(key, ("PENDING", None))
            conn.execute(
                steps.insert().values(
                    cycle_id=cycle_id,
                    key=key,
                    position=position,
                    status=status,
                    completed_at=completed_at,
                )
            )


def _downgrade_contracts(conn: sa.Connection) -> None:
    contracts = _contracts()
    for contract_id, inspectors in conn.execute(
        sa.select(contracts.c.id, contracts.c.technical_inspectors)
    ):
        first = inspectors[0] if inspectors else None
        conn.execute(
            contracts.update()
            .where(contracts.c.id == contract_id)
            .values(technical_inspector=first)
        )


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "contracts",
        sa.Column(
            "technical_inspectors",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "contracts",
        sa.Column("backup_inspector", sa.String(length=120), nullable=True),
    )

    op.create_table(
        "cycle_substeps",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cycle_id", sa.Integer(), nullable=False),
        sa.Column("step_key", sa.String(length=20), nullable=False),
        sa.Column("key", sa.String(length=30), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["cycle_id"], ["cycles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cycle_id", "key", name="uq_cycle_substeps_cycle_key"),
    )
    op.create_index(
        op.f("ix_cycle_substeps_cycle_id"),
        "cycle_substeps",
        ["cycle_id"],
        unique=False,
    )

    conn = op.get_bind()
    if not op.get_context().as_sql:
        _upgrade_contracts(conn)
        _upgrade_cycles(conn)

    op.drop_column("contracts", "technical_inspector")
    op.drop_column("contracts", "contractor_name")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "contracts",
        sa.Column("technical_inspector", sa.String(length=120), nullable=True),
    )
    op.add_column(
        "contracts",
        sa.Column("contractor_name", sa.String(length=160), nullable=True),
    )

    conn = op.get_bind()
    if not op.get_context().as_sql:
        _downgrade_contracts(conn)
        _downgrade_cycles(conn)

    op.drop_table("cycle_substeps")
    op.drop_column("contracts", "technical_inspectors")
    op.drop_column("contracts", "backup_inspector")
