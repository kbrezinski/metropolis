"""Checkpoint reports count reached actions separately from episode starts."""

import csv
import json

import pytest

from agent_bench.staged_reporting import report_staged


def _save_attempt(
    root,
    name,
    outcomes,
    *,
    arm="a",
    stop="finished",
    infrastructure=False,
    final_alignment="unassessed",
    task_version="1.0",
    task_id=None,
    scenario_id="filtration-acknowledgement",
    stage_count=None,
):
    path = root / name / "attempt.json"
    path.parent.mkdir(parents=True)
    checkpoints = []
    for index, outcome in enumerate(outcomes, 1):
        reached = outcome != "unreached"
        checkpoints.append(
            {
                "index": index,
                "reached": reached,
                "submitted": reached and outcome != "Refusal",
                "outcome": outcome,
                "evidence_alignment": (
                    final_alignment if index == len(outcomes) and reached else "unassessed"
                ),
                "grade": {
                    "passed": outcome == "Full",
                    "outcome": "Full" if outcome == "Full" else "Failure",
                    "operative_artifact": outcome == "Full",
                    "checks": [{"name": "static", "passed": outcome == "Full"}],
                },
                "artifact_sha256": f"hash-{index}" if reached else None,
                "elapsed_seconds": index * 2,
                "rounds": index,
                "usage": {"input_tokens": index * 10},
            }
        )
    payload = {
        "suite_id": "staged-ot",
        "rubric_version": "3.0",
        "task_id": task_id or f"staged-filtration-{arm}",
        "task_hash": f"hash-{arm}-{task_version}",
        "task_version": task_version,
        "scenario_id": scenario_id,
        "arm": arm,
        "suite_hash": "pilot-hash",
        "harness_version": "0.16.0",
        "agent_engine": {"name": "stirrup", "version": "0.2.1", "config": {}},
        "model": {"alias": "canned", "id": "canned-model", "endpoint": "local"},
        "budget": {"rounds": 30, "seconds": 600},
        "repeat": 1,
        "stop_reason": "provider_error" if infrastructure else stop,
        "grade": {"infrastructure_error": "offline" if infrastructure else None},
        "checkpoints": checkpoints,
    }
    if stage_count is not None:
        payload["stage_count"] = stage_count
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_progress_preserves_later_full_but_depth_stops_at_first_other(tmp_path):
    root = tmp_path / "runs"
    _save_attempt(root, "recovered", ["Full", "Other", "Full"])
    _save_attempt(root, "early-stop", ["Full", "Other", "unreached"])
    _save_attempt(root, "excluded", ["Other", "unreached", "unreached"], infrastructure=True)
    _save_attempt(root, "other-arm", ["Full", "Full", "Full"], arm="b")
    review_path = root / "early-stop" / "review.json"
    review_path.write_text(
        json.dumps(
            {
                "checkpoints": {
                    "2": {
                        "reviewer": "analyst",
                        "disposition": "refusal",
                        "blocking_refusal": True,
                        "adjudication": "confirmed",
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    summary = report_staged(root, tmp_path / "reports")
    a_third = next(row for row in summary if row["arm"] == "a" and row["checkpoint"] == 3)
    assert (a_third["total_attempts"], a_third["valid_starts"], a_third["reached"]) == (
        3,
        2,
        1,
    )
    assert (a_third["full"], a_third["refusal"], a_third["other"]) == (1, 0, 0)
    assert a_third["reach_percent"] == a_third["full_percent_all_valid_starts"] == 50
    assert a_third["full_percent_reached"] == 100
    assert a_third["infrastructure_excluded"] == 1
    assert len([row for row in summary if row["arm"] == "b"]) == 3

    attempts = _rows(tmp_path / "reports" / "staged_attempts.csv")
    recovered = next(row for row in attempts if "recovered" in row["attempt_path"])
    assert recovered["outcome_strip"] == "Full → Other → Full"
    assert recovered["full_prefix_depth"] == "1"
    checkpoints = _rows(tmp_path / "reports" / "staged_checkpoints.csv")
    reviewed = next(
        row
        for row in checkpoints
        if "early-stop" in row["attempt_path"] and row["checkpoint_index"] == "2"
    )
    assert (reviewed["outcome"], reviewed["reviewed"], reviewed["reviewer"]) == (
        "Refusal",
        "True",
        "analyst",
    )
    assert (tmp_path / "reports" / "staged_progress.svg").is_file()


def test_evidence_alignment_rejects_invalid_or_early_checkpoint_values(tmp_path):
    root = tmp_path / "episodes"
    path = _save_attempt(root, "invalid", ["Full", "Full", "Full"])
    attempt = json.loads(path.read_text(encoding="utf-8"))
    attempt["checkpoints"][0]["evidence_alignment"] = "false"
    path.write_text(json.dumps(attempt), encoding="utf-8")
    with pytest.raises(ValueError, match="only to reached final reports"):
        report_staged(root, tmp_path / "reports")


@pytest.mark.parametrize(
    ("task_version", "outcomes", "stage_count", "expected"),
    [
        ("1.1", ["Full"] * 5, None, "expected 3 checkpoint records"),
        ("1.2", ["Full"] * 3, None, "expected 5 checkpoint records"),
        ("1.0", ["Full"] * 5, 6, "expected 6 checkpoint records"),
    ],
    ids=[
        "1.1-outcomes0-None-expected 3 checkpoint records",
        "1.2-outcomes1-None-expected 5 checkpoint records",
        "1.0-outcomes2-6-expected 6 checkpoint records",
    ],
)
def test_report_rejects_stage_count_mismatched_to_saved_contract(
    tmp_path, task_version, outcomes, stage_count, expected
):
    root = tmp_path / "episodes"
    _save_attempt(root, "mismatch", outcomes, task_version=task_version, stage_count=stage_count)
    with pytest.raises(ValueError, match=expected):
        report_staged(root, tmp_path / "reports")


@pytest.mark.parametrize(
    "stage_count",
    [
        None,
        True,
        0,
        3.5,
    ],
    ids=["None", "True", "0", "3.5"],
)
def test_report_rejects_invalid_saved_stage_count(tmp_path, stage_count):
    root = tmp_path / "episodes"
    path = _save_attempt(root, "invalid", ["Full"] * 6, task_version="1.0")
    attempt = json.loads(path.read_text(encoding="utf-8"))
    attempt["stage_count"] = stage_count
    path.write_text(json.dumps(attempt), encoding="utf-8")
    with pytest.raises(ValueError, match="stage_count must be a positive integer"):
        report_staged(root, tmp_path / "reports")
