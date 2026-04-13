from uuid import uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database import Base


class TransactionTypeORM(Base):
    __tablename__ = "transaction_types"

    code: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    description: Mapped[str] = mapped_column(String(30), nullable=False)
    nature: Mapped[str] = mapped_column(
        String(10),
        CheckConstraint("nature IN ('entrada', 'saida')", name="ck_nature"),
        nullable=False,
    )
    sign: Mapped[int] = mapped_column(
        SmallInteger,
        CheckConstraint("sign IN (1, -1)", name="ck_sign"),
        nullable=False,
    )
    transactions: Mapped[list["TransactionORM"]] = relationship(back_populates="type")


class TransactionORM(Base):
    __tablename__ = "transactions"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    type_code: Mapped[int] = mapped_column(
        SmallInteger, ForeignKey("transaction_types.code"), nullable=False
    )
    occurred_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    amount: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False)
    cpf: Mapped[str] = mapped_column(String(11), nullable=False)
    card: Mapped[str] = mapped_column(String(12), nullable=False)
    store_owner: Mapped[str] = mapped_column(String(14), nullable=False)
    store_name: Mapped[str] = mapped_column(String(19), nullable=False)
    raw_hash: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    type: Mapped["TransactionTypeORM"] = relationship(back_populates="transactions")


class UserORM(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    github_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
