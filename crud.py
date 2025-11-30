"""
CRUD функции для мини-CRM.
Работа с БД: операторы, источники, лиды, обращения и веса.
"""

from sqlalchemy.orm import Session
from typing import Optional, List

from models import Operator, Source, Lead, Contact, source_operator_table


def create_operator(db: Session, name: str, active: bool = True,
                    max_load: int = 5):
    """Создаёт нового оператора."""
    operator = Operator(name=name, active=active, max_load=max_load)
    db.add(operator)
    db.commit()
    db.refresh(operator)
    return operator


def get_operators(db: Session) -> List[Operator]:
    """Возвращает список всех операторов."""
    return db.query(Operator).all()


def update_operator(db: Session, operator_id: int,
                    active: Optional[bool], max_load: Optional[int]):
    """Обновляет активность и лимит оператора."""
    op = db.get(Operator, operator_id)
    if not op:
        return None
    if active is not None:
        op.active = active
    if max_load is not None:
        op.max_load = max_load
    db.commit()
    db.refresh(op)
    return op


def create_source(db: Session, name: str):
    """Создаёт новый источник."""
    source = Source(name=name)
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


def get_sources(db: Session) -> List[Source]:
    """Возвращает список всех источников."""
    return db.query(Source).all()


def create_lead(db: Session, external_id: str):
    """Создаёт лида или возвращает существующего."""
    lead = db.query(Lead).filter_by(external_id=external_id).first()
    if lead:
        return lead
    new_lead = Lead(external_id=external_id)
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead


def get_leads(db: Session) -> List[Lead]:
    """Возвращает список всех лидов."""
    return db.query(Lead).all()


def create_contact(db: Session, lead_id: int, source_id: int,
                   operator_id: Optional[int] = None):
    """Создаёт новое обращение (Contact)."""
    new_contact = Contact(
        lead_id=lead_id,
        source_id=source_id,
        operator_id=operator_id,
        status="active"
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    return new_contact


def get_contacts(db: Session) -> List[Contact]:
    """Возвращает список всех обращений."""
    return db.query(Contact).all()


def assign_weights(db: Session, source_id: int, weights: List):
    """Назначает веса операторов для источника."""
    # Удаляем старые связи
    db.execute(
        source_operator_table.delete().where(
            source_operator_table.c.source_id == source_id
        )
    )
    # Добавляем новые
    for w in weights:
        db.execute(
            source_operator_table.insert().values(
                source_id=source_id,
                operator_id=w.operator_id,
                weight=w.weight
            )
        )
    db.commit()
