import json
from pathlib import Path
from typing import Any


def load_bundle(file_path: str | Path) -> dict[str, Any] | None:
    path = Path(file_path)
    if not path.exists():
        return None
    if path.suffix.lower() not in (".json",):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_bundle(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    if bundle.get("resourceType") != "Bundle":
        return []
    entries = bundle.get("entry", [])
    resources = []
    for entry in entries:
        resource = entry.get("resource")
        if resource:
            resources.append(resource)
    return resources


def get_resource_by_type(resources: list[dict], resource_type: str) -> list[dict]:
    return [r for r in resources if r.get("resourceType") == resource_type]


def get_resource_by_id(resources: list[dict], resource_id: str) -> dict | None:
    for r in resources:
        if r.get("id") == resource_id:
            return r
    return None
