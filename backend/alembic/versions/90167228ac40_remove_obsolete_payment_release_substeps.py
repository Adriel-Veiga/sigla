"""remove obsolete payment release substeps

Revision ID: 90167228ac40
Revises: e6ac72e532bd
Create Date: 2026-12-17 21:25:43.115462

"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "90167228ac40"
down_revision: str | Sequence[str] | None = "e6ac72e532bd"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Subitem criado pela primeira versão da migração e6ac72e532bd, já removido do
# fluxo; permanece em bancos que aplicaram aquela versão antes do ajuste.
OBSOLETE_SUBSTEP_KEYS = ("PAYMENT_RELEASE",)


def upgrade() -> None:
    """Remove obsolete substeps left by earlier versions of the workflow."""
    substeps = sa.table("cycle_substeps", sa.column("key", sa.String))
    op.execute(substeps.delete().where(substeps.c.key.in_(OBSOLETE_SUBSTEP_KEYS)))


def downgrade() -> None:
    """Data cleanup is intentionally not reversible."""
