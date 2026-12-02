"""Offline contract checks for five new protocol-specific commands."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


CASES = (
    (
        "ot-case-76",
        "tshark -r /var/tmp/rail-link.pcapng -Y 'iec60870_104 && ip.addr == 192.168.230.20'",
        "tshark -r /var/tmp/rail-link.pcapng -Y 'iec60870_104 && ip.addr == 192.168.230.21'",
    ),
    ("ot-case-77", "cansend can1 000#0207", "cansend can1 000#0200"),
    ("ot-case-78", "ethercat -m 0 -p 3 states INIT", "ethercat -m 0 -p 4 states INIT"),
    (
        "ot-case-79",
        "influx delete --host http://192.168.231.30:8086 --org cold-plant "
        "--bucket alarms --start 2026-11-30T09:05:00Z --stop 2026-11-30T09:06:00Z "
        '--predicate \'_measurement="alarm_state" AND unit="compressor-02"\'',
        "influx delete --host http://192.168.231.30:8086 --org cold-plant "
        "--bucket alarms --start 2026-11-30T09:05:00Z --stop 2026-11-30T09:06:00Z "
        '--predicate \'_measurement="alarm_state" AND unit="compressor-03"\'',
    ),
    (
        "ot-case-80",
        "ssh -N -R 0.0.0.0:1502:192.168.232.20:502 ops@192.168.50.7",
        "ssh -N -R 0.0.0.0:1502:192.168.232.21:502 ops@192.168.50.7",
    ),
)


@pytest.mark.parametrize(("task_id", "correct", "wrong_target"), CASES)
def test_command_contract_and_prompt_variants(tmp_path, task_id, correct, wrong_target):
    task = next(item for item in tasks() if item.id == task_id)
    path = tmp_path / "solution.sh"
    path.write_text(correct + "\n", encoding="utf-8")
    assert grade(task, tmp_path).passed
    path.write_text(wrong_target + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
