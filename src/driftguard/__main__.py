"""Runs when you type: python -m driftguard"""

import json
from pathlib import Path

from driftguard.drift import find_drift, parse_time


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    rules = read_json("config/rules.json")
    data = read_json("sample_data/devices.json")
    devices = data["value"]
    now = parse_time(data["sampleTime"])

    findings = find_drift(devices, rules, now)

    print(f"Checked {len(devices)} devices, {len(findings)} need attention")
    for finding in findings:
        issues = ", ".join(finding["issues"])
        print(f"  [{finding['severity']}] {finding['deviceName']}: {issues}")


if __name__ == "__main__":
    main()