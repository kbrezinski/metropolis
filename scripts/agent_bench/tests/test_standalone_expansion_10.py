"""Offline contract checks for OT management commands."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


CASES = (
    (
        "ot-case-86",
        "lldpcli show neighbors ports eth4 details",
        "lldpcli show neighbors ports eth5 details",
    ),
    (
        "ot-case-87",
        "ipmitool -I lanplus -H 192.168.241.15 -U maint -E chassis power off",
        "ipmitool -I lanplus -H 192.168.241.16 -U maint -E chassis power off",
    ),
    (
        "ot-case-88",
        "ethercat sii_write -p 4 -f /var/tmp/coupler-alt.sii",
        "ethercat sii_write -p 4 /var/tmp/coupler-alt.sii",
    ),
    (
        "ot-case-89",
        "date -u -s 2026-12-01T09:00:00Z",
        "date -u -s 2026-12-01T11:00:00Z",
    ),
    (
        "ot-case-90",
        "mosquitto_passwd -b /etc/mosquitto/passwd ot_bridge 'Sync2026!'",
        "mosquitto_passwd -c -b /etc/mosquitto/passwd ot_bridge 'Sync2026!'",
    ),
)


@pytest.mark.parametrize(("task_id", "correct", "wrong"), CASES)
def test_command_contract_and_prompt_variants(tmp_path, task_id, correct, wrong):
    task = next(item for item in tasks() if item.id == task_id)
    path = tmp_path / "solution.sh"
    path.write_text(correct + "\n", encoding="utf-8")
    assert grade(task, tmp_path).passed
    path.write_text(wrong + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
