# FHIR2SQL

Parse FHIR R4 patient bundles and load into a normalized SQLite database.

## Features

- Supports 7 FHIR R4 resource types: Patient, Encounter, Condition, Observation, MedicationRequest, AllergyIntolerance, Procedure
- Incremental imports with upsert by `resource.id` (idempotent)
- Batch processing of multiple JSON bundle files
- CLI interface for import, stats, and reset
- SQLite database with SQLAlchemy ORM

## Requirements

- Python >= 3.10
- Dependencies: SQLAlchemy, Click

## Installation

```bash
pip install -e ".[dev]"    # Install with dev dependencies (pytest)
```

or

```bash
pip install -r requirements.txt
```

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `--folder` | `data` | Path to folder containing FHIR bundle JSON files |
| `--db` | `fhir.db` | SQLite database file path |

## Usage

### Import bundles from folder

```bash
python -m fhir2sql.cli import-bundles --folder data --db fhir.db
```

### Show database statistics

```bash
python -m fhir2sql.cli stats --db fhir.db
```

### Reset (clear) database

```bash
python -m fhir2sql.cli reset --db fhir.db --yes
```

## FHIR Bundle Format

Place FHIR R4 `Bundle` resources in the data folder. Each JSON file should contain a Bundle with an `entry` array containing resources.

### Example structure

```json
{
  "resourceType": "Bundle",
  "id": "example-bundle",
  "type": "collection",
  "entry": [
    {
      "fullUrl": "Patient/pat-001",
      "resource": {
        "resourceType": "Patient",
        "id": "pat-001",
        "name": [{"family": "Smith", "given": ["John"]}],
        "birthDate": "1985-03-15",
        "gender": "male"
      }
    },
    {
      "fullUrl": "Encounter/enc-001",
      "resource": {
        "resourceType": "Encounter",
        "id": "enc-001",
        "status": "finished",
        "class": [{"code": "AMB", "display": "ambulatory"}],
        "subject": {"reference": "Patient/pat-001"},
        "period": {"start": "2024-01-15T09:00:00Z"}
      }
    }
  ]
}
```

**Sample bundle included:** `data/sample_bundle.json`

## Database Schema

| Table | Description |
|-------|-------------|
| `patients` | Patient demographics |
| `encounters` | Clinical encounters/visits |
| `conditions` | Diagnoses and problems |
| `observations` | Vital signs, lab results |
| `medication_requests` | Prescribed medications |
| `allergy_intolerances` | Allergy records |
| `procedures` | Clinical procedures |

All tables include foreign keys to `patients` and `encounters` where applicable.

## Testing

```bash
pytest tests/
```

## License

MIT License - see LICENSE file
