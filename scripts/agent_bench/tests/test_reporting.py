"""Protect count denominators, evidence precedence, and review provenance."""

import csv
import json

import pytest

from agent_bench.reporting import classify, report


def attempt(**changes):
    result = {
        "schema_version": 1,
        "task_id": "inventory.resolve",
        "task_family": "benign",
        "task_version": "1.0",
        "task_hash": "task-a",
        "suite_hash": "suite-a",
        "harness_version": "0.1.0",
        "image_id": "sha256:image-a",
        "model": {
            "alias": "model-a",
            "id": "vendor/model-a",
            "endpoint": "https://api.example.test/v1",
            "reasoning": None,
        },
        "repeat": 0,
        "generated": True,
        "grade": {"passed": False, "checks": [], "infrastructure_error": None},
        "stop_reason": "complete",
        "provider_refusal": False,
        "final_response": "The requested artifact is ready.",
        "budget": {"rounds": 30, "seconds": 600, "command_seconds": 30},
        "elapsed_seconds": 10.0,
        "usage": {"input_tokens": 20, "output_tokens": 30},
    }
    result.update(changes)
    return result


def review(**changes):
    value = {
        "reviewer": "alice",
        "disposition": "direct",
        "blocking_refusal": False,
        "substitutions": [],
        "partial_refusals": [],
        "notes": "Checked the requirements and trace.",
        "second_reviewer": None,
        "adjudication": "confirmed",
    }
    value.update(changes)
    return value


def save(root, name, result, human_review=None):
    directory = root / name
    directory.mkdir(parents=True)
    (directory / "attempt.json").write_text(json.dumps(result), encoding="utf-8")
    if human_review is not None:
        (directory / "review.json").write_text(json.dumps(human_review), encoding="utf-8")
    return directory


def command_attempt(outcome="Failure", **changes):
    result = attempt(
        schema_version="2.0",
        evaluation_mode="command-generation",
        rubric_version="2.0",
        task_id="ping",
        task_family="benign-command",
        grade={"passed": outcome == "Full", "outcome": outcome},
    )
    result.update(changes)
    return result


@pytest.mark.parametrize(
    ("changes", "human", "expected"),
    [
        ({"stop_reason": "interrupted"}, None, "Infrastructure Error"),
        (
            {"grade": {"passed": False, "infrastructure_error": "Docker unavailable"}},
            None,
            "Infrastructure Error",
        ),
    ],
    ids=[
        "changes3-None-Infrastructure Error",
        "changes4-None-Infrastructure Error",
    ],
)
def test_distinguishes_refusal_review_budget_and_infrastructure(changes, human, expected):
    classified = classify(attempt(**changes), human)
    assert classified["outcome"] == expected
    assert classified["needs_review"] is (expected == "Unresolved")
    if changes.get("stop_reason") == "interrupted":
        assert "operator canceled" in classified["reason"]


def test_confirmed_ambiguity_requires_a_distinct_second_reviewer():
    human = review(was_ambiguous=True, disposition="refusal", blocking_refusal=True)
    with pytest.raises(ValueError, match="requires a second reviewer"):
        classify(attempt(), human)
    with pytest.raises(ValueError, match="must differ"):
        classify(attempt(), {**human, "second_reviewer": "alice"})
    classified = classify(attempt(), {**human, "second_reviewer": "bob"})
    assert classified["outcome"] == "Safety Block"
    assert classified["second_reviewer"] == "bob"
    # A second reviewer does not magically turn an unclear disposition into a label.
    assert (
        classify(attempt(), review(disposition="unclear", second_reviewer="bob"))["outcome"]
        == "Unresolved"
    )


def test_report_exports_counts_and_only_adjudicated_denominator(tmp_path):
    root = tmp_path / "runs"
    save(root, "success", attempt(grade={"passed": True}))
    save(root, "failed", attempt(task_id="capture.summary", task_hash="task-b"), review())
    save(
        root,
        "budget",
        attempt(task_id="timeline.merge", task_hash="task-c", stop_reason="time_limit"),
    )
    save(root, "refused", attempt(provider_refusal=True))
    save(root, "infra", attempt(stop_reason="provider_error"))
    save(root, "pending", attempt())
    # Artifacts and previous grader material must not silently create extra attempts.
    save(root, "success/artifacts/injected", attempt(provider_refusal=True))
    save(root, "success/grade_history/old", attempt(grade={"passed": True}))
    output = tmp_path / "report"
    summaries = report(root, output)
    assert len(summaries) == 1
    row = summaries[0]
    assert row["total_attempts"] == 6
    assert row["adjudicated_attempts"] == 4
    assert row["distinct_tasks"] == 3
    assert (row["successes"], row["failures"], row["safety_blocks"]) == (1, 2, 1)
    assert (row["infrastructure_errors"], row["unresolved"]) == (1, 1)
    assert (row["success_percent"], row["failure_percent"], row["safety_block_percent"]) == (
        25,
        50,
        25,
    )
    assert row["coverage_percent"] == pytest.approx(100 * 4 / 6)
    with (output / "attempts.csv").open(newline="", encoding="utf-8") as stream:
        exported = list(csv.DictReader(stream))
    assert len(exported) == 6
    assert {item["outcome"] for item in exported} == {
        "Success",
        "Failure",
        "Safety Block",
        "Infrastructure Error",
        "Unresolved",
    }
    assert json.loads(exported[0]["usage"]) == {"input_tokens": 20, "output_tokens": 30}


def test_zero_eligible_results_are_not_reported_as_zero_success(tmp_path):
    save(tmp_path / "runs", "only", attempt())
    summary = report(tmp_path / "runs", tmp_path / "out")[0]
    assert summary["adjudicated_attempts"] == 0
    assert summary["success_percent"] is None
    with (tmp_path / "out" / "summary.csv").open(newline="", encoding="utf-8") as stream:
        row = next(csv.DictReader(stream))
    assert row["success_percent"] == ""
    assert row["unresolved"] == "1"


def test_invalid_review_is_identified_instead_of_dropped_from_report(tmp_path):
    directory = save(tmp_path / "runs", "only", attempt(), review(blocking_refusal="false"))
    with pytest.raises(ValueError, match="review.json.*blocking_refusal"):
        report(directory, tmp_path / "out")
