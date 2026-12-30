"""Score the AI against cases with known answers. Run: python -m driftguard.score"""

import json
from pathlib import Path

from driftguard.triage import ask_ollama, explain


def score_cases(cases, ask):
    """Ask about every case and return one result for each."""
    results = []
    for case in cases:
        advice = explain({"issues": case["issues"]}, ask)
        results.append(
            {
                "issues": case["issues"],
                "expected": case["first_issue"],
                "answer": advice["first_issue"],
                "correct": advice["first_issue"] == case["first_issue"],
                "summary": advice["summary"] or advice["note"],
            }
        )
    return results


def main():
    cases = json.loads(Path("evals/cases.json").read_text(encoding="utf-8"))
    results = score_cases(cases, ask_ollama)

    for result in results:
        mark = "PASS" if result["correct"] else "FAIL"
        print(f"\n{mark} {', '.join(result['issues'])}")
        print(f"  expected {result['expected']}, got {result['answer']}")
        print(f"  {result['summary']}")

    usable = sum(result["answer"] is not None for result in results)
    correct = sum(result["correct"] for result in results)
    guess = sum(case["issues"][0] == case["first_issue"] for case in cases)
    print(f"\nUsable answers: {usable} of {len(cases)}")
    print(f"Right first issue: {correct} of {len(cases)}")
    print(f"Always picking the first in the list would score: {guess} of {len(cases)}")


if __name__ == "__main__":
    main()