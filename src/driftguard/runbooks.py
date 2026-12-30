"""Runbooks: find the trusted fix steps for an issue."""

import re
from pathlib import Path


def read_runbook(issue, folder="runbooks"):
    """Find a runbook by name. The file name is the issue name."""
    return Path(folder, f"{issue}.md").read_text(encoding="utf-8")


def get_steps(runbook):
    """Return only the numbered lines, without their numbers."""
    return re.findall(r"^\d+\. (.+)$", runbook, flags=re.MULTILINE)