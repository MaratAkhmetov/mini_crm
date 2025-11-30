"""
FastAPI-приложение мини-CRM.
Маршруты для операторов, источников, лидов и обращений.
Логика работы с БД вынесена в crud.py и distribution.py.
"""

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import SessionLocal, init_db
from models import Source, Lead, Contact
from schemas import (
    OperatorCreate, OperatorRead, OperatorUpdate,
    SourceCreate, SourceRead, LeadCreate, LeadRead,
    ContactCreate, ContactRead, WeightAssign
)
import crud
import distribution

init_db()

app = FastAPI(title="Mini CRM")


def get_db():
    """Возвращает сессию базы данных."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/operators/", response_model=OperatorRead)
def create_operator(op: OperatorCreate, db: Session = Depends(get_db)):
    """Создаёт нового оператора."""
    return crud.create_operator(
        db=db,
        name=op.name,
        active=op.active,
        max_load=op.max_load
    )


@app.get("/operators/", response_model=List[OperatorRead])
def list_operators(db: Session = Depends(get_db)):
    """Возвращает список всех операторов."""
    return crud.get_operators(db=db)


@app.patch("/operators/{operator_id}/", response_model=OperatorRead)
def update_operator(operator_id: int, data: OperatorUpdate,
                    db: Session = Depends(get_db)):
    """Обновляет активность и лимит оператора."""
    operator = crud.update_operator(
        db=db,
        operator_id=operator_id,
        active=data.active,
        max_load=data.max_load
    )
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    return operator


@app.post("/sources/", response_model=SourceRead)
def create_source(src: SourceCreate, db: Session = Depends(get_db)):
    """Создаёт новый источник (бот)."""
    return crud.create_source(db=db, name=src.name)


@app.get("/sources/", response_model=List[SourceRead])
def list_sources(db: Session = Depends(get_db)):
    """Возвращает список всех источников."""
    return crud.get_sources(db=db)


@app.post("/sources/{source_id}/assign_weights/")
def assign_weights(source_id: int, weights: List[WeightAssign],
                   db: Session = Depends(get_db)):
    """Назначает веса операторов для источника."""
    source = db.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    crud.assign_weights(db=db, source_id=source_id, weights=weights)
    return {"status": "ok"}


@app.post("/leads/", response_model=LeadRead)
def create_lead(lead: LeadCreate, db: Session = Depends(get_db)):
    """Создаёт лида или возвращает существующего."""
    return crud.create_lead(db=db, external_id=lead.external_id)


@app.get("/leads/", response_model=List[LeadRead])
def list_leads(db: Session = Depends(get_db)):
    """Возвращает список всех лидов."""
    return crud.get_leads(db=db)


@app.post("/contacts/", response_model=ContactRead)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    """Создаёт обращение и распределяет операторов по весам."""
    # Найти или создать лида
    lead = crud.create_lead(db=db, external_id=contact.lead_external_id)

    # Доступные операторы для источника
    source = db.get(Source, contact.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")

    assigned_operator = distribution.choose_operator(db=db,
                                                     source_id=source.id)

    new_contact = crud.create_contact(
        db=db,
        lead_id=lead.id,
        source_id=source.id,
        operator_id=assigned_operator.id if assigned_operator else None
    )
    return new_contact


@app.get("/contacts/", response_model=List[ContactRead])
def list_contacts(db: Session = Depends(get_db)):
    """Возвращает список всех обращений."""
    return crud.get_contacts(db=db)


@app.get("/leads/{lead_id}/contacts/", response_model=List[ContactRead])
def get_lead_contacts(lead_id: int, db: Session = Depends(get_db)):
    """Возврат всех обращений лида."""
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Лид не найден")
    return lead.contacts


@app.get("/stats/operators/")
def operator_stats(db: Session = Depends(get_db)):
    """Статистика обращений по операторам."""
    operators = db.query(crud.Operator).all()
    result = {}
    for op in operators:
        count = db.query(Contact).filter_by(operator_id=op.id).count()
        result[op.name] = count
    return result


@app.get("/stats/sources/")
def source_stats(db: Session = Depends(get_db)):
    """Статистика обращений по источникам."""
    sources = db.query(Source).all()
    result = {}
    for src in sources:
        count = db.query(Contact).filter_by(source_id=src.id).count()
        result[src.name] = count
    return result
