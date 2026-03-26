import pytest
import tempfile
import os
import time

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from fhir2sql.database import Base, init_db, reset_db, get_table_counts


@pytest.fixture
def db_engine():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{path}", poolclass=None)
    Base.metadata.create_all(engine)
    yield engine, path
    engine.dispose()
    for _ in range(3):
        try:
            os.unlink(path)
            break
        except PermissionError:
            time.sleep(0.1)


@pytest.fixture
def session(db_engine):
    engine, _ = db_engine
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def test_init_db(db_engine):
    engine, path = db_engine
    init_db(path)
    new_engine = create_engine(f"sqlite:///{path}")
    inspector = inspect(new_engine)
    tables = inspector.get_table_names()
    assert "patients" in tables
    assert "encounters" in tables
    assert "conditions" in tables
    assert "observations" in tables
    assert "medication_requests" in tables
    assert "allergy_intolerances" in tables
    assert "procedures" in tables
    new_engine.dispose()


def test_reset_db(db_engine):
    engine, path = db_engine
    init_db(path)
    reset_db(path)
    new_engine = create_engine(f"sqlite:///{path}")
    inspector = inspect(new_engine)
    tables = inspector.get_table_names()
    assert len(tables) > 0
    new_engine.dispose()


def test_get_table_counts(session):
    counts = get_table_counts(session)
    assert counts["patients"] == 0
    assert counts["encounters"] == 0
    assert counts["conditions"] == 0
