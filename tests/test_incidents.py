import json
from datetime import UTC, datetime

from driftguard.incidents import make_incident_id, record_incidents

NOW = datetime(2026, 12, 30, 6, 0, tzinfo=UTC)
DEVICE = {"id": "device-1", "deviceName": "TEST-PC"}
FINDING = {
    "deviceId": "device-1",
    "deviceName": "TEST-PC",
    "issues": ["stale_sync"],
    "severity": "medium",
}
INCIDENT_ID = make_incident_id("device-1")


def test_first_run_opens_an_incident(tmp_path):
    assert record_incidents([DEVICE], [FINDING], tmp_path, NOW) == [(INCIDENT_ID, "opened")]


def test_second_run_updates_instead_of_creating_a_duplicate(tmp_path):
    record_incidents([DEVICE], [FINDING], tmp_path, NOW)
    results = record_incidents([DEVICE], [FINDING], tmp_path, NOW)

    files = list(tmp_path.glob("*.json"))
    assert results == [(INCIDENT_ID, "updated")]
    assert len(files) == 1
    assert json.loads(files[0].read_text(encoding="utf-8"))["timesSeen"] == 2


def test_healthy_device_resolves_its_incident(tmp_path):
    record_incidents([DEVICE], [FINDING], tmp_path, NOW)
    assert record_incidents([DEVICE], [], tmp_path, NOW) == [(INCIDENT_ID, "resolved")]


def test_device_missing_from_the_data_is_not_resolved(tmp_path):
    record_incidents([DEVICE], [FINDING], tmp_path, NOW)
    assert record_incidents([], [], tmp_path, NOW) == []


def test_problem_that_returns_reopens_the_incident(tmp_path):
    record_incidents([DEVICE], [FINDING], tmp_path, NOW)
    record_incidents([DEVICE], [], tmp_path, NOW)
    results = record_incidents([DEVICE], [FINDING], tmp_path, NOW)
    assert results == [(INCIDENT_ID, "reopened")]