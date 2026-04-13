"""seed transaction types

Revision ID: 002
Revises: 001
Create Date: 2026-04-09
"""

import sqlalchemy as sa

from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None

TRANSACTION_TYPES = [
    {"code": 1, "description": "Débito",                  "nature": "entrada", "sign": 1},
    {"code": 2, "description": "Boleto",                  "nature": "saida",   "sign": -1},
    {"code": 3, "description": "Financiamento",           "nature": "saida",   "sign": -1},
    {"code": 4, "description": "Crédito",                 "nature": "entrada", "sign": 1},
    {"code": 5, "description": "Recebimento Empréstimo",  "nature": "entrada", "sign": 1},
    {"code": 6, "description": "Vendas",                  "nature": "entrada", "sign": 1},
    {"code": 7, "description": "Recebimento TED",         "nature": "entrada", "sign": 1},
    {"code": 8, "description": "Recebimento DOC",         "nature": "entrada", "sign": 1},
    {"code": 9, "description": "Aluguel",                 "nature": "saida",   "sign": -1},
]


def upgrade() -> None:
    op.bulk_insert(
        sa.table(
            "transaction_types",
            sa.column("code", sa.SmallInteger()),
            sa.column("description", sa.String()),
            sa.column("nature", sa.String()),
            sa.column("sign", sa.SmallInteger()),
        ),
        TRANSACTION_TYPES,
    )


def downgrade() -> None:
    op.execute("DELETE FROM transaction_types")
