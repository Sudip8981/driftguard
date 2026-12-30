"""Drift rules: compare each device with the standard and list what is wrong."""

from datetime import datetime, timedelta


def parse_time(text):
    """Turn Graph's text date, such as 2026-12-30T06:00:00Z, into a real date."""
    return datetime.fromisoformat(text)


def parse_version(text):
    """Turn "10.0.26100.1000" into (10, 0, 26100, 1000) so versions compare as numbers."""
    return tuple(int(part) for part in text.split("."))


def find_issues(device, rules, now):
    """Return the list of issues for one device. An empty list means healthy."""
    issues = []

    last_sync = device.get("lastSyncDateTime")
    oldest_allowed = now - timedelta(days=rules["stale_after_days"])
    if not last_sync or parse_time(last_sync) < oldest_allowed:
        issues.append("stale_sync")

    if device.get("complianceState") in rules["failed_compliance_states"]:
        issues.append("noncompliant")

    if device.get("isEncrypted") is False:
        issues.append("bitlocker_off")

    is_windows = device.get("operatingSystem") == "Windows"
    version = device.get("osVersion")
    minimum = parse_version(rules["minimum_windows_version"])
    if is_windows and version and parse_version(version) < minimum:
        issues.append("os_outdated")

    return issues


def get_severity(issues, rules):
    """Return "high" for a serious issue or for many issues together."""
    has_serious_issue = any(issue in rules["high_severity_issues"] for issue in issues)
    if has_serious_issue or len(issues) >= rules["high_severity_issue_count"]:
        return "high"
    return "medium"


def find_drift(devices, rules, now):
    """Check every device and return one finding for each device with an issue."""
    findings = []
    for device in devices:
        issues = find_issues(device, rules, now)
        if issues:
            findings.append(
                {
                    "deviceId": device["id"],
                    "deviceName": device["deviceName"],
                    "issues": issues,
                    "severity": get_severity(issues, rules),
                }
            )
    return findings