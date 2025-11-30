"""
Модели для мини-CRM распределения лидов.
Содержит Operator, Source, Lead, Contact и вспомогательную таблицу.
"""

from sqlalchemy import Table, Column, ForeignKey, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Базовый класс для всех моделей."""
    pass


source_operator_table = Table(
    "source_operator",
    Base.metadata,
    Column("source_id", ForeignKey("sources.id"), primary_key=True),
    Column("operator_id", ForeignKey("operators.id"), primary_key=True),
    Column("weight", Integer, nullable=False, default=1)
)


class Operator(Base):
    """Оператор, обслуживающий обращения лидов."""

    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    active: Mapped[bool] = mapped_column(default=True)
    max_load: Mapped[int] = mapped_column(default=5)

    sources: Mapped[list["Source"]] = relationship(
        "Source",
        secondary=source_operator_table,
        back_populates="operators"
    )

    contacts: Mapped[list["Contact"]] = relationship(
        "Contact", back_populates="operator"
    )


class Source(Base):
    """Источник (бот), через который приходят обращения."""

    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False, unique=True)

    operators: Mapped[list["Operator"]] = relationship(
        "Operator",
        secondary=source_operator_table,
        back_populates="sources"
    )

    contacts: Mapped[list["Contact"]] = relationship(
        "Contact", back_populates="source"
    )


class Lead(Base):
    """Лид — конечный клиент, может иметь несколько обращений."""

    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str] = mapped_column(nullable=False, unique=True)

    contacts: Mapped[list["Contact"]] = relationship(
        "Contact", back_populates="lead"
    )


class Contact(Base):
    """Конкретное обращение лида через источник к оператору."""

    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id"), nullable=False
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id"), nullable=False
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("operators.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(default="active")

    lead: Mapped["Lead"] = relationship("Lead", back_populates="contacts")
    source: Mapped["Source"] = relationship(
        "Source",
        back_populates="contacts"
    )
    operator: Mapped["Operator"] = relationship(
        "Operator",
        back_populates="contacts"
    )
