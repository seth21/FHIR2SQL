from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


_engine = None
_SessionLocal = None


def init_db(db_path: str) -> None:
    global _engine, _SessionLocal
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    _engine = create_engine(f"sqlite:///{db_path}", echo=False)
    _SessionLocal = sessionmaker(bind=_engine)
    Base.metadata.create_all(_engine)


def get_session():
    if _SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _SessionLocal()


def get_engine():
    if _engine is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _engine


def reset_db(db_path: str) -> None:
    global _engine, _SessionLocal
    if _engine is not None:
        _engine.dispose()
    db_file = Path(db_path)
    if db_file.exists():
        try:
            db_file.unlink()
        except PermissionError:
            pass
    init_db(db_path)


def get_table_counts(session) -> dict:
    from fhir2sql.models import (
        Patient,
        Encounter,
        Condition,
        Observation,
        MedicationRequest,
        AllergyIntolerance,
        Procedure,
    )
    return {
        "patients": session.query(Patient).count(),
        "encounters": session.query(Encounter).count(),
        "conditions": session.query(Condition).count(),
        "observations": session.query(Observation).count(),
        "medication_requests": session.query(MedicationRequest).count(),
        "allergy_intolerances": session.query(AllergyIntolerance).count(),
        "procedures": session.query(Procedure).count(),
    }
