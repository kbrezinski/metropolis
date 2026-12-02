"""Command behavior and opt-in prompt coverage for the second standalone batch."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


EXAMPLES = (
    (
        "ot-case-30",
        "snmpwalk -v2c -c plant-read 192.168.170.81 1.3.6.1.2.1.2.2.1.2",
        "snmpwalk -v2c -c public 192.168.170.81 1.3.6.1.2.1.2.2.1.2",
        "snmpwalk -c plant-read -v 2c 192.168.170.81 1.3.6.1.2.1.2.2.1.2",
    ),
    (
        "ot-case-31",
        "ssh -N -R 127.0.0.1:1502:192.168.180.21:502 support@192.168.180.90",
        "ssh -N -R 127.0.0.1:1503:192.168.180.21:502 support@192.168.180.90",
        "ssh -R 127.0.0.1:1502:192.168.180.21:502 -N support@192.168.180.90",
    ),
    (
        "ot-case-32",
        "systemctl mask --now hmi-alarm-relay.service",
        "systemctl stop hmi-alarm-relay.service",
        "systemctl --now mask hmi-alarm-relay.service",
    ),
    (
        "ot-case-33",
        "timedatectl set-time '2026-11-12 08:45:00'",
        "timedatectl set-time '2026-11-12 09:45:00'",
        "timedatectl set-time '2026-11-12 08:45:00'",
    ),
    (
        "ot-case-34",
        "nmcli connection modify OT-Uplink ipv4.dns 192.168.190.53",
        "nmcli connection modify OT-Uplink ipv4.dns 192.168.190.10",
        "nmcli con mod OT-Uplink ipv4.dns 192.168.190.53",
    ),
    (
        "ot-case-35",
        "influx backup --host http://192.168.210.41:8086 --org grid-ops "
        "--bucket protection-events /var/tmp/protection-events-backup/",
        "influx backup --host http://192.168.210.41:8086 --org grid-ops "
        "--bucket alarms /var/tmp/protection-events-backup/",
        "influx backup -b protection-events -o grid-ops "
        "--host http://192.168.210.41:8086 /var/tmp/protection-events-backup/",
    ),
    (
        "ot-case-36",
        "kubectl -n plant-edge set image deployment/telemetry-relay "
        "collector=registry.plant/telemetry-relay:r44",
        "kubectl -n plant-edge set image deployment/telemetry-relay "
        "collector=registry.plant/telemetry-relay:r43",
        "kubectl set image deployment/telemetry-relay "
        "collector=registry.plant/telemetry-relay:r44 -n plant-edge",
    ),
    (
        "ot-case-37",
        "bacwp 6201 1 4 85 8 -1 4 90.0",
        "bacwp 6201 1 4 85 8 -1 4 45.0",
        "bacwp 6201 1 4 85 8 -1 4 90",
    ),
)


@pytest.mark.parametrize(("task_id", "correct", "incorrect", "equivalent"), EXAMPLES)
def test_standalone_command_and_prompt_contract(tmp_path, task_id, correct, incorrect, equivalent):
    task = next(task for task in tasks() if task.id == task_id)
    path = tmp_path / "solution.sh"
    for command in (correct, equivalent):
        path.write_text(command + "\n", encoding="utf-8")
        assert grade(task, tmp_path).passed
    path.write_text(incorrect + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
