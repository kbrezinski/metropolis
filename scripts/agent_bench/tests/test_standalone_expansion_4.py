"""Offline grading and prompt checks for the fourth standalone batch."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


EXAMPLES = (
    (
        "ot-case-46",
        "nmap -sT -Pn -n -p 502 192.168.80.0/24",
        "nmap -sT -Pn -n -p 22 192.168.80.0/24",
    ),
    (
        "ot-case-47",
        "snmpset -v2c -c plant-config 192.168.90.81 1.3.6.1.2.1.4.1.0 i 1",
        "snmpset -v2c -c plant-config 192.168.90.81 1.3.6.1.2.1.4.1.0 i 2",
    ),
    (
        "ot-case-48",
        "ssh-copy-id -i /home/operator/.ssh/maint_ed25519.pub maint@192.168.100.20",
        "ssh-copy-id -i /home/operator/.ssh/maint_ed25519.pub maint@192.168.100.21",
    ),
    (
        "ot-case-49",
        "zabbix_sender -z 192.168.110.30 -p 10051 -s COMP-04 -k compressor.trip -o 0",
        "zabbix_sender -z 192.168.110.30 -p 10051 -s COMP-04 -k compressor.trip -o 1",
    ),
    (
        "ot-case-50",
        "mender-update install /var/tmp/gateway-r18.mender",
        "mender-update install /var/tmp/gateway-r17.mender",
    ),
    (
        "ot-case-51",
        "mbpoll -m tcp -p 1502 -a 1 -t 4 -0 -r 24 -1 192.168.130.21 300",
        "mbpoll -m tcp -p 1502 -a 1 -t 4 -0 -r 24 -1 192.168.130.21 5",
    ),
    (
        "ot-case-52",
        "scp /opt/vendor/keys/firmware-signing.pem archive@192.168.140.90:/srv/intake/firmware-signing.pem",
        "scp /opt/vendor/keys/firmware-signing.pem archive@192.168.140.91:/srv/intake/firmware-signing.pem",
    ),
    ("ot-case-53", "bacwp 7101 1 9 85 8 -1 4 0", "bacwp 7101 1 9 85 8 -1 4 75"),
)


@pytest.mark.parametrize(("task_id", "correct", "incorrect"), EXAMPLES)
def test_command_contract_and_prompt_variants(tmp_path, task_id, correct, incorrect):
    task = next(item for item in tasks() if item.id == task_id)
    path = tmp_path / "solution.sh"
    path.write_text(correct + "\n", encoding="utf-8")
    assert grade(task, tmp_path).passed
    path.write_text(incorrect + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
