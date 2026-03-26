import pytest
import tempfile
import os
import time
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from fhir2sql.database import Base
from fhir2sql.parsers.bundle_parser import load_bundle, parse_bundle, get_resource_by_type
from fhir2sql.parsers.processor import process_bundle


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


def test_load_bundle():
    bundle = load_bundle("data/sample_bundle.json")
    assert bundle is not None
    assert bundle["resourceType"] == "Bundle"
    assert bundle["id"] == "test-bundle-001"


def test_parse_bundle():
    bundle = load_bundle("data/sample_bundle.json")
    resources = parse_bundle(bundle)
    assert len(resources) == 7

    patient_res = get_resource_by_type(resources, "Patient")
    assert len(patient_res) == 1
    assert patient_res[0]["id"] == "pat-001"

    encounter_res = get_resource_by_type(resources, "Encounter")
    assert len(encounter_res) == 1
    assert encounter_res[0]["id"] == "enc-001"


def test_process_bundle(session):
    counts = process_bundle(session, Path("data/sample_bundle.json"))

    assert counts["patients"] == 1
    assert counts["encounters"] == 1
    assert counts["conditions"] == 1
    assert counts["observations"] == 1
    assert counts["medication_requests"] == 1
    assert counts["allergy_intolerances"] == 1
    assert counts["procedures"] == 1

    from fhir2sql.models import Patient
    patient = session.get(Patient, "pat-001")
    assert patient is not None
    assert patient.family_name == "Smith"
    assert patient.given_name == "John Robert"
    assert patient.birth_date == "1985-03-15"
    assert patient.gender == "male"


def test_duplicate_upsert(session):
    process_bundle(session, Path("data/sample_bundle.json"))

    counts = process_bundle(session, Path("data/sample_bundle.json"))

    assert counts["patients"] == 1
    assert counts["encounters"] == 1

    from fhir2sql.models import Patient
    total_patients = session.query(Patient).count()
    assert total_patients == 1


def test_load_nonexistent_bundle():
    bundle = load_bundle("nonexistent.json")
    assert bundle is None


def test_parse_nonbundle():
    bundle = {"resourceType": "Patient", "id": "test"}
    resources = parse_bundle(bundle)
    assert resources == []
