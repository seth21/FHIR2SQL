import json
from typing import Any

from fhir2sql.models.patient import Patient
from fhir2sql.models.encounter import Encounter
from fhir2sql.models.condition import Condition
from fhir2sql.models.observation import Observation
from fhir2sql.models.medication_request import MedicationRequest
from fhir2sql.models.allergy_intolerance import AllergyIntolerance
from fhir2sql.models.procedure import Procedure


def extract_patient(resource: dict[str, Any]) -> Patient | None:
    if resource.get("resourceType") != "Patient":
        return None

    identifier = None
    if resource.get("identifier"):
        id_list = resource["identifier"]
        if id_list:
            first_id = id_list[0]
            system = first_id.get("system", "")
            value = first_id.get("value", "")
            identifier = f"{system}|{value}" if system and value else value

    name = resource.get("name", [{}])[0] if resource.get("name") else {}
    family_name = name.get("family")
    given_list = name.get("given", [])
    given_name = " ".join(given_list) if given_list else None

    address = None
    if resource.get("address"):
        address = json.dumps(resource["address"][0])

    birth_date = resource.get("birthDate")
    gender = resource.get("gender")

    return Patient(
        id=resource.get("id", Patient.generate_id()),
        identifier=identifier,
        family_name=family_name,
        given_name=given_name,
        birth_date=birth_date,
        gender=gender,
        address_json=address,
    )


def extract_encounter(resource: dict[str, Any], patient_id: str) -> Encounter | None:
    if resource.get("resourceType") != "Encounter":
        return None

    identifier = None
    if resource.get("identifier"):
        id_list = resource["identifier"]
        if id_list:
            first_id = id_list[0]
            system = first_id.get("system", "")
            value = first_id.get("value", "")
            identifier = f"{system}|{value}" if system and value else value

    class_code = None
    class_display = None
    class_field = resource.get("class", {})
    if isinstance(class_field, list):
        first_class = class_field[0] if class_field else {}
    elif isinstance(class_field, dict):
        first_class = class_field
    else:
        first_class = {}
    if first_class:
        class_code = first_class.get("code")
        class_display = first_class.get("display")

    period = resource.get("period", {})
    period_start = period.get("start")
    period_end = period.get("end")

    return Encounter(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        identifier=identifier,
        status=resource.get("status"),
        class_code=class_code,
        class_display=class_display,
        period_start=period_start,
        period_end=period_end,
    )


def extract_condition(resource: dict[str, Any], patient_id: str, encounter_id: str | None) -> Condition | None:
    if resource.get("resourceType") != "Condition":
        return None

    code = None
    display = None
    code_list = resource.get("code", {}).get("coding", [])
    if code_list:
        first_code = code_list[0]
        code = first_code.get("code")
        display = first_code.get("display")

    return Condition(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        encounter_id=encounter_id,
        code=code,
        display=display,
        onset_date=resource.get("onsetDateTime"),
        status=resource.get("clinicalStatus", {}).get("coding", [{}])[0].get("code") if resource.get("clinicalStatus") else None,
    )


def extract_observation(resource: dict[str, Any], patient_id: str, encounter_id: str | None) -> Observation | None:
    if resource.get("resourceType") != "Observation":
        return None

    code = None
    display = None
    code_list = resource.get("code", {}).get("coding", [])
    if code_list:
        first_code = code_list[0]
        code = first_code.get("code")
        display = first_code.get("display")

    value_quantity = None
    value_unit = None
    if resource.get("valueQuantity"):
        value_quantity = resource["valueQuantity"].get("value")
        value_unit = resource["valueQuantity"].get("unit")

    value_string = resource.get("valueString")

    return Observation(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        encounter_id=encounter_id,
        code=code,
        display=display,
        value_quantity=value_quantity,
        value_unit=value_unit,
        value_string=value_string,
        effective_date=resource.get("effectiveDateTime"),
        status=resource.get("status"),
    )


def extract_medication_request(resource: dict[str, Any], patient_id: str, encounter_id: str | None) -> MedicationRequest | None:
    if resource.get("resourceType") != "MedicationRequest":
        return None

    medication_code = None
    medication_display = None
    med_ref = resource.get("medicationCodeableConcept", {})
    med_coding = med_ref.get("coding", [])
    if med_coding:
        medication_code = med_coding[0].get("code")
        medication_display = med_coding[0].get("display")

    return MedicationRequest(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        encounter_id=encounter_id,
        medication_code=medication_code,
        medication_display=medication_display,
        status=resource.get("status"),
        authored_on=resource.get("authoredOn"),
        intent=resource.get("intent"),
    )


def extract_allergy_intolerance(resource: dict[str, Any], patient_id: str) -> AllergyIntolerance | None:
    if resource.get("resourceType") != "AllergyIntolerance":
        return None

    code = None
    display = None
    code_list = resource.get("code", {}).get("coding", [])
    if code_list:
        code = code_list[0].get("code")
        display = code_list[0].get("display")

    return AllergyIntolerance(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        code=code,
        display=display,
        type=resource.get("type"),
        category=resource.get("category", [None])[0] if resource.get("category") else None,
        criticality=resource.get("criticality"),
        onset=resource.get("onsetDateTime") or str(resource.get("onsetAge", "")),
        status=resource.get("clinicalStatus", {}).get("coding", [{}])[0].get("code") if resource.get("clinicalStatus") else None,
    )


def extract_procedure(resource: dict[str, Any], patient_id: str, encounter_id: str | None) -> Procedure | None:
    if resource.get("resourceType") != "Procedure":
        return None

    code = None
    display = None
    code_list = resource.get("code", {}).get("coding", [])
    if code_list:
        code = code_list[0].get("code")
        display = code_list[0].get("display")

    performed = resource.get("performedDateTime")
    if not performed:
        period = resource.get("performedPeriod", {})
        if isinstance(period, dict):
            performed = period.get("start")

    return Procedure(
        id=resource.get("id", Patient.generate_id()),
        patient_id=patient_id,
        encounter_id=encounter_id,
        code=code,
        display=display,
        performed_date=performed,
        status=resource.get("status"),
    )


def extract_references(resource: dict[str, Any]) -> dict[str, str]:
    refs = {}
    for key, value in resource.items():
        if isinstance(value, dict):
            ref = value.get("reference")
            if ref and "/" in ref:
                resource_type, resource_id = ref.split("/", 1)
                refs[f"{key}_reference"] = ref
                refs[f"{key}_type"] = resource_type
                refs[f"{key}_id"] = resource_id
    return refs
