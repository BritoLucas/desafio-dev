"""add raw_hash to transactions

Revision ID: 003
Revises: 002
Create Date: 2026-04-10
"""

import sqlalchemy as sa

from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "transactions",
        sa.Column("raw_hash", sa.String(64), nullable=True),
    )
    op.create_unique_constraint("uq_transactions_raw_hash", "transactions", ["raw_hash"])


def downgrade() -> None:
    op.drop_constraint("uq_transactions_raw_hash", "transactions", type_="unique")
    op.drop_column("transactions", "raw_hash")
