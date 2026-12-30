"""Incident store: one JSON file per device, used until ServiceNow is connected."""

import hashlib
import json
from pathlib import Path


def make_incident_id(device_id):
    """The same device always gives the same ID, which prevents duplicate incidents."""
    return "INC-" + hashlib.sha256(device_id.encode("utf-8")).hexdigest()[:10].upper()


def read_incident(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_incident(path, incident):
    path.write_text(json.dumps(incident, indent=2), encoding="utf-8")


def save_finding(finding, folder, now):
    """Open a new incident, or update the one that exists. Return what happened."""
    incident_id = make_incident_id(finding["deviceId"])
    path = folder / f"{incident_id}.json"

    if path.exists():
        incident = read_incident(path)
        action = "updated" if incident["status"] == "open" else "reopened"
    else:
        incident = {"id": incident_id, "firstSeen": now.isoformat(), "timesSeen": 0}
        action = "opened"

    incident.update(finding)
    incident["status"] = "open"
    incident["lastSeen"] = now.isoformat()
    incident["timesSeen"] += 1
    write_incident(path, incident)
    return incident_id, action


def resolve_healthy(devices, findings, folder, now):
    """Close open incidents for devices that were checked and are healthy again."""
    unhealthy = {finding["deviceId"] for finding in findings}
    resolved = []
    for device in devices:
        path = folder / f"{make_incident_id(device['id'])}.json"
        if device["id"] in unhealthy or not path.exists():
            continue
        incident = read_incident(path)
        if incident["status"] == "open":
            incident["status"] = "resolved"
            incident["resolvedAt"] = now.isoformat()
            write_incident(path, incident)
            resolved.append(incident["id"])
    return resolved


def record_incidents(devices, findings, folder, now):
    """Save every finding, close healthy devices, and return a list of (id, action)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    results = [save_finding(finding, folder, now) for finding in findings]
    results += [(i, "resolved") for i in resolve_healthy(devices, findings, folder, now)]
    return results