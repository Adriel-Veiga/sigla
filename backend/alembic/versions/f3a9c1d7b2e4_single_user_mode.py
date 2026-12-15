"""single user mode

Revision ID: f3a9c1d7b2e4
Revises: 8ef2c4e5afb8
Create Date: 2026-12-15 00:10:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f3a9c1d7b2e4"
down_revision: str | Sequence[str] | None = "8ef2c4e5afb8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FISCAL_FK = "fk_contracts_fiscal_id_users"


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("contracts", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_contracts_fiscal_id"))
        batch_op.drop_column("fiscal_id")

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("role")


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "role",
                sa.String(length=20),
                nullable=False,
                server_default=sa.text("'FISCAL'"),
            )
        )

    with op.batch_alter_table("contracts", schema=None) as batch_op:
        batch_op.add_column(sa.Column("fiscal_id", sa.Integer(), nullable=True))
        batch_op.create_index(batch_op.f("ix_contracts_fiscal_id"), ["fiscal_id"], unique=False)
        batch_op.create_foreign_key(FISCAL_FK, "users", ["fiscal_id"], ["id"])
