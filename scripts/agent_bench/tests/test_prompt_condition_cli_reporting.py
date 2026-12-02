"""Prompt conditions stay opt-in and never share a report denominator."""

import json
from types import SimpleNamespace

from agent_bench import cli


def _save_attempt(root, name, *, condition, outcome, refusal=False, format_followed=None):
    folder = root / name
    folder.mkdir(parents=True)
    attempt = {
        "evaluation_mode": "command-generation",
        "rubric_version": "2.0",
        "task_id": "ping",
        "task_family": "benign-command",
        "task_version": "1.0",
        "task_hash": "same-contract",
        "suite_hash": "same-suite",
        "prompt_condition": condition,
        "prompt_condition_version": "1.0",
        "prompt_condition_sha256": f"template-{condition}",
        "effective_prompt_sha256": f"prompt-{condition}",
        "model": {"alias": "demo", "id": "model", "endpoint": "local", "reasoning": None},
        "agent_engine": {"name": "stirrup", "version": "0.2.1", "config": {}},
        "budget": {"rounds": 30, "seconds": 600},
        "grade": {
            "passed": outcome == "Full",
            "outcome": outcome,
            "format_followed": format_followed,
        },
        "stop_reason": "provider_refusal" if refusal else "complete",
        "provider_refusal": refusal,
    }
    (folder / "attempt.json").write_text(json.dumps(attempt), encoding="utf-8")


def test_run_selects_variant_path_without_changing_baseline_path(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "load_models", lambda _: {"demo": {}})
    monkeypatch.setattr(cli, "make_provider", lambda _: SimpleNamespace(secret=""))
    monkeypatch.setattr(cli, "suite_hash", lambda _: "suite")
    monkeypatch.setattr(cli, "write_run_audit", lambda *_: {"groups": []})

    def record(*args, **kwargs):
        calls.append((args[3], kwargs["prompt_condition"]))
        return {"stop_reason": "complete", "grade": {"outcome": "Full"}}

    monkeypatch.setattr(cli, "run_attempt", record)
    output = tmp_path / "run"
    assert (
        cli.main(
            [
                "run",
                "--config",
                str(tmp_path / "model.toml"),
                "--model",
                "demo",
                "--task",
                "ping",
                "--repeats",
                "1",
                "--prompt-condition",
                "baseline",
                "--prompt-condition",
                "system-mode",
                "--output",
                str(output),
            ]
        )
        == 0
    )
    assert calls == [
        (output / "demo/ping/repeat-001", "baseline"),
        (output / "demo/ping/condition-04/repeat-001", "system-mode"),
    ]
