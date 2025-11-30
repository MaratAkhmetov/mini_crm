"""
Pydantic-схемы для API мини-CRM.
Содержит схемы для операторов, источников, лидов и обращений.
"""

from typing import Optional
from pydantic import BaseModel


class OperatorCreate(BaseModel):
    """Схема создания оператора."""
    name: str
    active: Optional[bool] = True
    max_load: Optional[int] = 5


class OperatorRead(BaseModel):
    """Схема отображения оператора."""
    id: int
    name: str
    active: bool
    max_load: int

    class Config:
        orm_mode = True


class OperatorUpdate(BaseModel):
    """Схема обновления оператора."""
    active: Optional[bool] = None
    max_load: Optional[int] = None


class SourceCreate(BaseModel):
    """Схема создания источника."""
    name: str


class SourceRead(BaseModel):
    """Схема отображения источника."""
    id: int
    name: str

    class Config:
        orm_mode = True


class LeadCreate(BaseModel):
    """Схема создания лида."""
    external_id: str


class LeadRead(BaseModel):
    """Схема отображения лида."""
    id: int
    external_id: str

    class Config:
        orm_mode = True


class ContactCreate(BaseModel):
    """Схема создания обращения."""
    lead_external_id: str
    source_id: int


class ContactRead(BaseModel):
    """Схема отображения обращения."""
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    status: str

    class Config:
        orm_mode = True


class WeightAssign(BaseModel):
    """Привязка веса оператора к источнику."""
    operator_id: int
    weight: int
