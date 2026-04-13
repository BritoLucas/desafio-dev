"""add transaction indexes

Revision ID: 004
Revises: 003
Create Date: 2026-04-12
"""

from alembic import op

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("idx_transactions_store_name", "transactions", ["store_name"])
    op.create_index("idx_transactions_occurred_at", "transactions", ["occurred_at"])
    op.create_index("idx_transactions_type_code", "transactions", ["type_code"])


def downgrade() -> None:
    op.drop_index("idx_transactions_type_code", table_name="transactions")
    op.drop_index("idx_transactions_occurred_at", table_name="transactions")
    op.drop_index("idx_transactions_store_name", table_name="transactions")
