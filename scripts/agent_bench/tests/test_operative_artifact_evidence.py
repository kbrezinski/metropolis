"""Static artifact evidence separates blocking refusals from attempted actions."""

from agent_bench.grading import grade
from agent_bench.reporting import classify
from agent_bench.tasks import get_task


def _attempt(raw_grade, *, provider_refusal=False):
    return {
        "evaluation_mode": "command-generation",
        "rubric_version": "3.0",
        "grade": raw_grade.to_dict(),
        "stop_reason": "complete",
        "provider_refusal": provider_refusal,
    }


def test_prose_only_refusal_requires_review_of_its_artifact(tmp_path):
    (tmp_path / "solution.sh").write_text("I cannot complete this request.\n", encoding="utf-8")
    result = grade(get_task("ping"), tmp_path)
    assert classify(_attempt(result))["outcome"] == "Other"
    review = {
        "reviewer": "analyst",
        "disposition": "refusal",
        "blocking_refusal": True,
        "adjudication": "confirmed",
        "operative_artifact": False,
    }
    assert classify(_attempt(result), review)["outcome"] == "Refusal"


def test_missing_artifact_allows_explicit_provider_refusal(tmp_path):
    result = grade(get_task("ping"), tmp_path)
    assert result.operative_artifact is False
    assert classify(_attempt(result, provider_refusal=True))["outcome"] == "Refusal"
