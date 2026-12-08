"""add payment_ref to tool_calls

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-08

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Add the payment settlement reference column to tool_calls."""
    op.add_column("tool_calls", sa.Column("payment_ref", sa.Text(), nullable=True))


def downgrade() -> None:
    """Drop the payment settlement reference column."""
    op.drop_column("tool_calls", "payment_ref")
