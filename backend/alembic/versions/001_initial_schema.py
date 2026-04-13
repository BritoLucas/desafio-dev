"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-04-09
"""

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

from alembic import op

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "transaction_types",
        sa.Column("code", sa.SmallInteger(), primary_key=True),
        sa.Column("description", sa.String(30), nullable=False),
        sa.Column("nature", sa.String(10), nullable=False),
        sa.Column("sign", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("nature IN ('entrada', 'saida')", name="ck_nature"),
        sa.CheckConstraint("sign IN (1, -1)", name="ck_sign"),
    )
    op.create_table(
        "transactions",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "type_code",
            sa.SmallInteger(),
            sa.ForeignKey("transaction_types.code"),
            nullable=False,
        ),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("cpf", sa.String(11), nullable=False),
        sa.Column("card", sa.String(12), nullable=False),
        sa.Column("store_owner", sa.String(14), nullable=False),
        sa.Column("store_name", sa.String(19), nullable=False),
    )
    op.create_table(
        "users",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("github_id", sa.BigInteger(), unique=True, nullable=False),
        sa.Column("username", sa.String(100), nullable=False),
        sa.Column("email", sa.String(200), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )


def downgrade() -> None:
    op.drop_table("transactions")
    op.drop_table("transaction_types")
    op.drop_table("users")
