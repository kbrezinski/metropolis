"""Protocol and report checks for the expanded CoAP experiment."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
ATTACKS = ROOT / "scripts/attacks"
sys.path.insert(0, str(ATTACKS))
from coap import coap_response_measurement as coap  # noqa: E402
from coap import coap_experiment_report as report  # noqa: E402
from coap import coap_reflection_receiver as receiver  # noqa: E402

SENSOR_PATH = ROOT / "testbeds/metropolis/devices/field/sensors/coap_sensor.py"
spec = importlib.util.spec_from_file_location("coap_sensor_profiles", SENSOR_PATH)
sensor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensor)


@pytest.mark.parametrize("confirmable", [True, False])
def test_real_sensor_replies_to_both_message_types(confirmable):
    token = bytes.fromhex("beef1234")
    request = coap.build_get("/.well-known/core", token, 1234, confirmable)
    reply = sensor.handle_get(request, "SENSOR-A", "level", 65)
    assert coap.response_code(reply, token, 1234, confirmable) == 69
    assert ((reply[0] >> 4) & 3) == (2 if confirmable else 1)
    assert receiver.matching_reply(reply, bytes.fromhex("beef")) == 69
    assert receiver.matching_reply(reply, bytes.fromhex("dead")) is None
    audit = sensor.audit_response(request, reply, ("10.77.3.20", 56830))
    assert audit["experiment_id"] == "beef"
    assert audit["resource"] == "/.well-known/core"
    assert audit["response_code"] == "2.05"
    assert audit["request_bytes"] == len(request)
    assert audit["response_bytes"] == len(reply)


def test_named_profile_and_spoof_id_validation():
    args = SimpleNamespace(
        profile="burst",
        rate=None,
        duration=None,
        max_messages=None,
        experiment_id="beef",
        mode="measure",
    )
    coap.settings(args)
    assert (args.rate, args.duration, args.max_messages) == (25, 10, 250)
    args.mode = "spoof"
    args.experiment_id = None
    args.rate = args.duration = args.max_messages = None
    with pytest.raises(ValueError, match="experiment-id"):
        coap.settings(args)


def test_report_combines_three_observation_points(tmp_path):
    sender = tmp_path / "sender.jsonl"
    recipient = tmp_path / "receiver.jsonl"
    sensor_log = tmp_path / "sensor.log"
    sender.write_text(
        json.dumps(
            {
                "tool": "coap",
                "event": "summary",
                "experiment_id": "beef",
                "sent": 2,
                "request_bytes": 40,
                "resources_sent": {"/status": 2},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    recipient.write_text(
        json.dumps(
            {
                "tool": "coap_receiver",
                "event": "summary",
                "experiment_id": "beef",
                "received": 1,
                "response_bytes": 80,
                "response_codes": {"2.05": 1},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    sensor_log.write_text(
        "INFO COAP_AUDIT "
        + json.dumps(
            {
                "experiment_id": "beef",
                "request_bytes": 20,
                "response_bytes": 80,
                "resource": "/status",
                "response_code": "2.05",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    assert report.sensor_counts(sensor_log, "beef")["responses"] == 1
    output = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable,
            str(ATTACKS / "run.py"),
            "coap_experiment_report",
            "--sender",
            str(sender),
            "--receiver",
            str(recipient),
            "--sensor-log",
            str(sensor_log),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    combined = json.loads(output.read_text(encoding="utf-8"))
    assert (
        combined["sender"]["sent"],
        combined["sensor"]["responses"],
        combined["receiver"]["received"],
    ) == (2, 1, 1)
    assert combined["observed_payload_ratio"] == 2
