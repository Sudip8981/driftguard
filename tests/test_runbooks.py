import pytest

from driftguard.runbooks import get_steps, read_runbook

ISSUES = ["stale_sync", "noncompliant", "bitlocker_off", "os_outdated"]


@pytest.mark.parametrize("issue", ISSUES)
def test_every_issue_has_a_complete_runbook(issue):
    runbook = read_runbook(issue)
    assert len(get_steps(runbook)) == 3
    assert "Do this first when:" in runbook
    assert "Source: https://" in runbook


def test_get_steps_ignores_other_text():
    assert get_steps("# Title\n\nSome text\n\n1. First\n2. Second\n") == ["First", "Second"]


def test_missing_runbook_is_an_error():
    with pytest.raises(FileNotFoundError):
        read_runbook("unknown_issue")