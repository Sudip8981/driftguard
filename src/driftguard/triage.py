"""AI triage: explain a finding, using only our runbooks. AI never changes a device."""

import json
from pathlib import Path
from urllib.request import Request, urlopen

from driftguard.runbooks import get_steps, read_runbook

MAX_SUMMARY_LENGTH = 500

INSTRUCTIONS = """You help an IT support engineer with Windows devices.
Use only the runbooks below. Do not add facts, commands or steps that are not in them.
Choose the one issue to work on first, by following the "Do this first when" lines.
Write a summary of one or two short sentences that says what is wrong and why it matters."""


def build_prompt(issues):
    """Join the instructions, the issues and the matching runbooks into one text."""
    parts = [INSTRUCTIONS, "Issues on this device: " + ", ".join(issues)]
    for issue in issues:
        parts.append(f"Runbook for {issue}:\n{read_runbook(issue)}")
    return "\n\n".join(parts)


def ask_ollama(issues):
    """Send the prompt to the model on this computer and return its answer."""
    settings = json.loads(Path("config/ai.json").read_text(encoding="utf-8"))
    answer_format = {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "first_issue": {"type": "string", "enum": issues},
        },
        "required": ["summary", "first_issue"],
    }
    body = {
        "model": settings["model"],
        "messages": [{"role": "user", "content": build_prompt(issues)}],
        "format": answer_format,
        "stream": False,
        "options": {"temperature": 0, "seed": 42},
    }
    request = Request(
        settings["url"],
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=settings["timeout_seconds"]) as response:
        reply = json.load(response)
    return json.loads(reply["message"]["content"])


def check_answer(answer, issues):
    """Stop with an error if the AI answer breaks one of our rules."""
    if not isinstance(answer, dict) or answer.get("first_issue") not in issues:
        raise ValueError("the answer names an issue this device does not have")
    summary = answer.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("the summary is empty")
    if len(summary) > MAX_SUMMARY_LENGTH:
        raise ValueError("the summary is too long")


def explain(finding, ask=None):
    """Return advice for one finding. Without a usable AI answer, use the runbooks alone."""
    issues = finding["issues"]
    advice = {"source": "runbook", "summary": None, "first_issue": None, "note": None}

    if ask:
        try:
            answer = ask(issues)
            check_answer(answer, issues)
            advice["source"] = "ai"
            advice["summary"] = answer["summary"].strip()
            advice["first_issue"] = answer["first_issue"]
        except (OSError, ValueError, KeyError) as error:
            advice["note"] = f"AI answer not used: {error}"

    ordered = sorted(issues, key=lambda issue: issue != advice["first_issue"])
    advice["steps"] = {issue: get_steps(read_runbook(issue)) for issue in ordered}
    return advice