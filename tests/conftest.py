import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from db.models import Base, SessionLocal
import db.models as models_module
import db.queries as queries_module


@pytest.fixture(autouse=True)
def in_memory_db(monkeypatch):
    """
    Replace the real DB engine with a fresh in-memory SQLite for every test.
    autouse=True means every test gets this automatically.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)

    monkeypatch.setattr(models_module, "engine", engine)
    monkeypatch.setattr(queries_module, "SessionLocal", TestSession)

    yield

    Base.metadata.drop_all(engine)