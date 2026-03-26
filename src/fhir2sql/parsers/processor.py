from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from fhir2sql.parsers.bundle_parser import load_bundle, parse_bundle, get_resource_by_type, get_resource_by_id
from fhir2sql.parsers.extractors import (
    extract_patient,
    extract_encounter,
    extract_condition,
    extract_observation,
    extract_medication_request,
    extract_allergy_intolerance,
    extract_procedure,
)


def process_bundle(session: Session, bundle_path: Path) -> dict[str, int]:
    counts = {
        "patients": 0,
        "encounters": 0,
        "conditions": 0,
        "observations": 0,
        "medication_requests": 0,
        "allergy_intolerances": 0,
        "procedures": 0,
    }

    bundle = load_bundle(bundle_path)
    if not bundle:
        return counts

    resources = parse_bundle(bundle)
    if not resources:
        return counts

    patients = get_resource_by_type(resources, "Patient")
    patient_id_map = {}

    for patient_res in patients:
        patient = extract_patient(patient_res)
        if patient:
            existing = session.get(type(patient), patient.id)
            if existing:
                for attr in ["identifier", "family_name", "given_name", "birth_date", "gender", "address_json"]:
                    setattr(existing, attr, getattr(patient, attr))
            else:
                session.add(patient)
            patient_id_map[patient.id] = patient.id
            counts["patients"] += 1

    encounters = get_resource_by_type(resources, "Encounter")
    encounter_id_map = {}

    for enc_res in encounters:
        subject_ref = enc_res.get("subject", {}).get("reference", "")
        patient_id = ""
        if subject_ref:
            if subject_ref.startswith("urn:uuid:"):
                patient_id = subject_ref[9:]
            elif "/" in subject_ref:
                patient_id = subject_ref.split("/")[1]
            else:
                patient_id = subject_ref

        if patient_id and patient_id not in patient_id_map:
            patient_id_map[patient_id] = patient_id

        encounter = extract_encounter(enc_res, patient_id or "")
        if encounter:
            existing = session.get(type(encounter), encounter.id)
            if existing:
                for attr in ["identifier", "status", "class_code", "class_display", "period_start", "period_end"]:
                    setattr(existing, attr, getattr(encounter, attr))
            else:
                session.add(encounter)
            encounter_id_map[encounter.id] = encounter.id
            counts["encounters"] += 1

    def resolve_patient_id(resource: dict) -> str:
        subject_ref = resource.get("subject", {}).get("reference", "")
        if not subject_ref:
            patient_ref = resource.get("patient", {}).get("reference", "")
            subject_ref = patient_ref
        if not subject_ref:
            return ""
        if subject_ref.startswith("urn:uuid:"):
            return subject_ref[9:]
        if "/" in subject_ref:
            return subject_ref.split("/")[1]
        return subject_ref

    def resolve_encounter_id(resource: dict) -> str | None:
        enc_ref = resource.get("encounter", {}).get("reference", "")
        if not enc_ref:
            return None
        if enc_ref.startswith("urn:uuid:"):
            return enc_ref[9:]
        if "/" in enc_ref:
            return enc_ref.split("/")[1]
        return enc_ref

    for cond_res in get_resource_by_type(resources, "Condition"):
        patient_id = resolve_patient_id(cond_res)
        encounter_id = resolve_encounter_id(cond_res)
        condition = extract_condition(cond_res, patient_id, encounter_id)
        if condition:
            existing = session.get(type(condition), condition.id)
            if existing:
                for attr in ["code", "display", "onset_date", "status"]:
                    setattr(existing, attr, getattr(condition, attr))
            else:
                session.add(condition)
            counts["conditions"] += 1

    for obs_res in get_resource_by_type(resources, "Observation"):
        patient_id = resolve_patient_id(obs_res)
        encounter_id = resolve_encounter_id(obs_res)
        observation = extract_observation(obs_res, patient_id, encounter_id)
        if observation:
            existing = session.get(type(observation), observation.id)
            if existing:
                for attr in ["code", "display", "value_quantity", "value_unit", "value_string", "effective_date", "status"]:
                    setattr(existing, attr, getattr(observation, attr))
            else:
                session.add(observation)
            counts["observations"] += 1

    for med_res in get_resource_by_type(resources, "MedicationRequest"):
        patient_id = resolve_patient_id(med_res)
        encounter_id = resolve_encounter_id(med_res)
        med_req = extract_medication_request(med_res, patient_id, encounter_id)
        if med_req:
            existing = session.get(type(med_req), med_req.id)
            if existing:
                for attr in ["medication_code", "medication_display", "status", "authored_on", "intent"]:
                    setattr(existing, attr, getattr(med_req, attr))
            else:
                session.add(med_req)
            counts["medication_requests"] += 1

    for all_res in get_resource_by_type(resources, "AllergyIntolerance"):
        patient_id = resolve_patient_id(all_res)
        allergy = extract_allergy_intolerance(all_res, patient_id)
        if allergy:
            existing = session.get(type(allergy), allergy.id)
            if existing:
                for attr in ["code", "display", "type", "category", "criticality", "onset", "status"]:
                    setattr(existing, attr, getattr(allergy, attr))
            else:
                session.add(allergy)
            counts["allergy_intolerances"] += 1

    for proc_res in get_resource_by_type(resources, "Procedure"):
        patient_id = resolve_patient_id(proc_res)
        encounter_id = resolve_encounter_id(proc_res)
        procedure = extract_procedure(proc_res, patient_id, encounter_id)
        if procedure:
            existing = session.get(type(procedure), procedure.id)
            if existing:
                for attr in ["code", "display", "performed_date", "status"]:
                    setattr(existing, attr, getattr(procedure, attr))
            else:
                session.add(procedure)
            counts["procedures"] += 1

    session.commit()
    return counts
