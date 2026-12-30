import pytest

from driftguard.score import score_cases
from driftguard.triage import build_prompt, explain

FINDING = {"deviceName": "TEST-PC", "issues": ["noncompliant", "bitlocker_off"]}
GOOD_ANSWER = {"summary": "The drive is not encrypted.", "first_issue": "bitlocker_off"}


def test_good_answer_is_used_and_its_steps_come_first():
    advice = explain(FINDING, lambda issues: GOOD_ANSWER)
    assert advice["source"] == "ai"
    assert list(advice["steps"]) == ["bitlocker_off", "noncompliant"]


@pytest.mark.parametrize(
    "bad_answer",
    [
        {"summary": "Fine.", "first_issue": "os_outdated"},
        {"summary": "  ", "first_issue": "bitlocker_off"},
        {"summary": "x" * 501, "first_issue": "bitlocker_off"},
        {"first_issue": "bitlocker_off"},
        ["not", "an", "object"],
    ],
)
def test_bad_answer_is_rejected_but_steps_remain(bad_answer):
    advice = explain(FINDING, lambda issues: bad_answer)
    assert advice["source"] == "runbook"
    assert advice["summary"] is None
    assert "AI answer not used" in advice["note"]
    assert len(advice["steps"]) == 2


def test_ai_that_is_switched_off_does_not_stop_the_check():
    def broken(issues):
        raise ConnectionRefusedError("connection refused")

    advice = explain(FINDING, broken)
    assert advice["source"] == "runbook"
    assert advice["steps"]["bitlocker_off"]


def test_prompt_contains_only_the_matching_runbooks():
    prompt = build_prompt(["bitlocker_off"])
    assert "Drive is not encrypted" in prompt
    assert "Windows version is too old" not in prompt


def test_ai_never_receives_the_device_name():
    received = []

    def spy(issues):
        received.append(build_prompt(issues))
        return GOOD_ANSWER

    explain(FINDING, spy)
    assert "TEST-PC" not in received[0]


def test_score_counts_a_wrong_first_issue():
    cases = [
        {"issues": ["noncompliant", "bitlocker_off"], "first_issue": "bitlocker_off"},
        {"issues": ["stale_sync", "bitlocker_off"], "first_issue": "stale_sync"},
    ]
    results = score_cases(cases, lambda issues: GOOD_ANSWER)
    assert [result["correct"] for result in results] == [True, False]