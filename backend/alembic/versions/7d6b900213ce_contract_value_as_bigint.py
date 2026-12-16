"""contract value as bigint

Revision ID: 7d6b900213ce
Revises: f3a9c1d7b2e4
Create Date: 2026-12-15 22:17:33.890018

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7d6b900213ce"
down_revision: str | Sequence[str] | None = "f3a9c1d7b2e4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _alter_value_type(existing_type: sa.types.TypeEngine, new_type: sa.types.TypeEngine) -> None:
    # No SQLite o INTEGER já é 64 bits. Recriar a tabela via batch apagaria os
    # ciclos e colaboradores por causa do ON DELETE CASCADE das chaves estrangeiras.
    if op.get_bind().dialect.name != "postgresql":
        return

    op.alter_column(
        "contracts",
        "global_value_cents",
        existing_type=existing_type,
        type_=new_type,
        existing_nullable=False,
    )


def upgrade() -> None:
    """Upgrade schema."""
    _alter_value_type(sa.Integer(), sa.BigInteger())


def downgrade() -> None:
    """Downgrade schema."""
    _alter_value_type(sa.BigInteger(), sa.Integer())
