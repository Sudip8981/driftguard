"""Runs when you type: python -m driftguard"""

import argparse
import json
from pathlib import Path

from driftguard.drift import find_drift, parse_time
from driftguard.incidents import record_incidents
from driftguard.triage import ask_ollama, explain


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def print_finding(finding):
    advice = finding["advice"]
    issues = ", ".join(finding["issues"])
    print(f"\n[{finding['severity']}] {finding['deviceName']}: {issues}")
    print(f"  Advice from: {advice['source']}")
    if advice["note"]:
        print(f"  {advice['note']}")
    if advice["summary"]:
        print(f"  Summary: {advice['summary']}")
    for issue, steps in advice["steps"].items():
        print(f"  Steps for {issue}:")
        for number, step in enumerate(steps, start=1):
            print(f"    {number}. {step}")


def main():
    parser = argparse.ArgumentParser(prog="driftguard")
    parser.add_argument("--ai", action="store_true", help="explain findings with the local AI")
    options = parser.parse_args()

    ask = ask_ollama if options.ai else None

    rules = read_json("config/rules.json")
    data = read_json("sample_data/devices.json")
    devices = data["value"]
    now = parse_time(data["sampleTime"])

    findings = find_drift(devices, rules, now)

    print(f"Checked {len(devices)} devices, {len(findings)} need attention")
    for finding in findings:
        finding["advice"] = explain(finding, ask)
        print_finding(finding)

    print("\nIncidents:")
    for incident_id, action in record_incidents(devices, findings, "incidents", now):
        print(f"  {incident_id} {action}")


if __name__ == "__main__":
    main()