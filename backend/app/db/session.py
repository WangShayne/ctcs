"""SQLAlchemy session and engine configuration."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.engine.url import make_url
from sqlalchemy.exc import OperationalError

from app.core.config import settings


DATABASE_URL = os.getenv('TEST_DATABASE_URL', settings.database_url)
print(DATABASE_URL)

def _ensure_database_exists(url: str) -> None:
    url_obj = make_url(url)
    backend = url_obj.get_backend_name()

    if backend.startswith('sqlite'):
        database = url_obj.database
        if database and database != ':memory:':
            Path(database).parent.mkdir(parents=True, exist_ok=True)
        return

    database = url_obj.database
    if not database:
        return

    candidate_admin_db = url_obj.database or "mysql"
    admin_url = url_obj.set(database=candidate_admin_db)
    engine = create_engine(admin_url, pool_pre_ping=True)
    try:
        with engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{database}`"))
    except OperationalError as exc:
        raise RuntimeError(
            f"无法连接到数据库服务器创建 `{database}`，请确认 `DATABASE_URL` 的主机、账号和权限。原始错误：{exc}"
        ) from exc


def _build_engine():
    _ensure_database_exists(DATABASE_URL)
    connect_args = {}
    if DATABASE_URL.startswith('sqlite'):
        connect_args['check_same_thread'] = False
    return create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)


engine = _build_engine()


class Base(DeclarativeBase):
    pass


SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app.db import models  # noqa: F401  # ensure models are imported

    Base.metadata.create_all(bind=engine)
