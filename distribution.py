"""
Логика распределения лидов по операторам.
Выбор оператора с учётом веса и текущей нагрузки.
"""

import random
from sqlalchemy.orm import Session

from models import Operator, Contact, source_operator_table


def choose_operator(db: Session, source_id: int):
    """Выбирает доступного оператора для источника по весам."""
    weights = db.execute(
        source_operator_table.select().where(
            source_operator_table.c.source_id == source_id
        )
    ).fetchall()

    operators = []
    operator_weights = []

    for w in weights:
        op = db.get(Operator, w.operator_id)
        if op.active:
            active_contacts = db.query(Contact).filter_by(
                operator_id=op.id, status="active"
            ).count()
            if active_contacts < op.max_load:
                operators.append(op)
                operator_weights.append(w.weight)

    if operators:
        return random.choices(operators, weights=operator_weights, k=1)[0]
    return None
