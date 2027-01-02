"""Versioned JSON project workspace helpers for Solar Energy Toolkit."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import json
import re

WORKSPACE_FORMAT = "solar-energy-toolkit-workspace"
WORKSPACE_VERSION = 1


def empty_workspace() -> dict:
    return {"format": WORKSPACE_FORMAT, "version": WORKSPACE_VERSION, "projects": {}}


def _project_key(project: dict) -> str:
    raw = str(project.get("project_id") or project.get("project_name") or "untitled-project").strip().lower()
    slug = re.sub(r"[^\w]+", "-", raw, flags=re.UNICODE).strip("-_")
    return slug or "untitled-project"


def validate_workspace(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Workspace JSON must be an object.")
    if data.get("format") != WORKSPACE_FORMAT:
        raise ValueError("This file is not a Solar Energy Toolkit workspace archive.")
    if data.get("version") != WORKSPACE_VERSION:
        raise ValueError(f"Unsupported workspace version: {data.get('version')!r}.")
    projects = data.get("projects")
    if not isinstance(projects, dict):
        raise ValueError("Workspace 'projects' must be an object.")
    cleaned = empty_workspace()
    for key, record in projects.items():
        if not isinstance(key, str) or not isinstance(record, dict):
            raise ValueError("Each project entry must have a string key and object value.")
        revisions = record.get("revisions")
        if not isinstance(revisions, list):
            raise ValueError(f"Project {key!r} must contain a revisions list.")
        clean_revisions = []
        for index, revision in enumerate(revisions, start=1):
            if not isinstance(revision, dict) or not isinstance(revision.get("data"), dict):
                raise ValueError(f"Project {key!r}, revision {index} is invalid.")
            clean_revisions.append({
                "revision_index": int(revision.get("revision_index", index)),
                "revision_label": str(revision.get("revision_label") or f"Rev {index}"),
                "saved_at": str(revision.get("saved_at") or ""),
                "data": deepcopy(revision["data"]),
            })
        cleaned["projects"][key] = {
            "project_id": str(record.get("project_id") or ""),
            "project_name": str(record.get("project_name") or key),
            "revisions": clean_revisions,
        }
    try:
        json.dumps(cleaned, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Workspace contains data that cannot be stored as JSON: {exc}") from exc
    return cleaned


def add_revision(workspace: dict, project_data: dict, saved_at: str | None = None):
    clean_workspace = validate_workspace(workspace)
    if not isinstance(project_data, dict) or not isinstance(project_data.get("project"), dict):
        raise ValueError("Project data must include a project metadata object.")
    project = project_data["project"]
    name = str(project.get("project_name") or "").strip()
    if not name:
        raise ValueError("Enter a project name before saving.")
    key = _project_key(project)
    record = clean_workspace["projects"].setdefault(key, {
        "project_id": str(project.get("project_id") or ""),
        "project_name": name,
        "revisions": [],
    })
    revision_index = max((item["revision_index"] for item in record["revisions"]), default=0) + 1
    timestamp = saved_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    requested_label = str(project.get("project_revision") or f"Rev {revision_index}").strip()
    existing_labels = {item["revision_label"] for item in record["revisions"]}
    revision_label = requested_label if requested_label and requested_label not in existing_labels else f"Rev {revision_index}"
    try:
        json.dumps(project_data, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Project contains values that cannot be stored as JSON: {exc}") from exc
    record["project_id"] = str(project.get("project_id") or record["project_id"])
    record["project_name"] = name
    record["revisions"].append({
        "revision_index": revision_index,
        "revision_label": revision_label,
        "saved_at": timestamp,
        "data": deepcopy(project_data),
    })
    return clean_workspace, key, revision_index


def merge_workspaces(first: dict, second: dict) -> dict:
    merged = validate_workspace(first)
    incoming = validate_workspace(second)
    for key, record in incoming["projects"].items():
        target = merged["projects"].setdefault(key, {
            "project_id": record["project_id"],
            "project_name": record["project_name"],
            "revisions": [],
        })
        known = {json.dumps(item["data"], sort_keys=True, ensure_ascii=False) for item in target["revisions"]}
        next_index = max((item["revision_index"] for item in target["revisions"]), default=0) + 1
        for revision in record["revisions"]:
            signature = json.dumps(revision["data"], sort_keys=True, ensure_ascii=False)
            if signature in known:
                continue
            copied = deepcopy(revision)
            copied["revision_index"] = next_index
            target["revisions"].append(copied)
            known.add(signature)
            next_index += 1
        target["project_id"] = record["project_id"] or target["project_id"]
        target["project_name"] = record["project_name"] or target["project_name"]
    return validate_workspace(merged)


def list_revisions(workspace: dict) -> list[dict]:
    clean = validate_workspace(workspace)
    items = []
    for project_key, project in clean["projects"].items():
        for revision in project["revisions"]:
            metadata = revision["data"].get("project", {})
            items.append({
                "project_key": project_key,
                "project_id": project["project_id"],
                "project_name": project["project_name"],
                "revision_index": revision["revision_index"],
                "revision_label": revision["revision_label"],
                "saved_at": revision["saved_at"],
                "data": deepcopy(revision["data"]),
                "metadata": deepcopy(metadata),
            })
    return sorted(items, key=lambda item: (item["project_name"].lower(), item["revision_index"]), reverse=False)
