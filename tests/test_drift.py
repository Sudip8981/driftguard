from datetime import UTC, datetime

from driftguard.drift import find_drift, find_issues, get_severity

NOW = datetime(2026, 12, 30, 6, 0, tzinfo=UTC)

RULES = {
    "stale_after_days": 7,
    "minimum_windows_version": "10.0.26100",
    "failed_compliance_states": ["noncompliant", "error", "conflict"],
    "high_severity_issues": ["bitlocker_off"],
    "high_severity_issue_count": 3,
}


def make_device(**changes):
    """Build a healthy device, then change only what the test needs."""
    device = {
        "id": "device-1",
        "deviceName": "TEST-PC",
        "operatingSystem": "Windows",
        "osVersion": "10.0.26100.1000",
        "complianceState": "compliant",
        "isEncrypted": True,
        "lastSyncDateTime": "2026-12-30T01:00:00Z",
    }
    device.update(changes)
    return device


def test_healthy_device_has_no_issues():
    assert find_issues(make_device(), RULES, NOW) == []


def test_device_that_stopped_syncing_is_stale():
    device = make_device(lastSyncDateTime="2026-12-01T00:00:00Z")
    assert find_issues(device, RULES, NOW) == ["stale_sync"]


def test_device_exactly_seven_days_old_is_not_stale():
    device = make_device(lastSyncDateTime="2026-12-23T06:00:00Z")
    assert find_issues(device, RULES, NOW) == []


def test_device_that_never_synced_is_stale():
    device = make_device(lastSyncDateTime=None)
    assert find_issues(device, RULES, NOW) == ["stale_sync"]


def test_grace_period_is_not_reported():
    device = make_device(complianceState="inGracePeriod")
    assert find_issues(device, RULES, NOW) == []


def test_old_windows_version_is_reported():
    device = make_device(osVersion="10.0.19045.1000")
    assert find_issues(device, RULES, NOW) == ["os_outdated"]


def test_windows_version_rule_ignores_other_platforms():
    device = make_device(operatingSystem="Android", osVersion="9")
    assert find_issues(device, RULES, NOW) == []


def test_bitlocker_off_is_high_severity():
    assert get_severity(["bitlocker_off"], RULES) == "high"


def test_one_ordinary_issue_is_medium_severity():
    assert get_severity(["stale_sync"], RULES) == "medium"


def test_only_devices_with_issues_are_returned():
    devices = [make_device(), make_device(id="device-2", isEncrypted=False)]
    findings = find_drift(devices, RULES, NOW)
    assert [finding["deviceId"] for finding in findings] == ["device-2"]