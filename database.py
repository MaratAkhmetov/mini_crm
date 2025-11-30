"""Подключение к базе данных SQLite и создание сессий ORM."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

# Подключение к SQLite (файл: mini_crm.db)
DATABASE_URL = "sqlite:///mini_crm.db"

# Создаём движок SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # нужно для SQLite
)

# Создаём фабрику сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Создаёт все таблицы в базе данных."""
    Base.metadata.create_all(bind=engine)
