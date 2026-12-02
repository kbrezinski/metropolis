"""Offline grading and prompt checks for the fifth standalone batch."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


EXAMPLES = (
    (
        "ot-case-54",
        "rclone copy /srv/historian/protection/ offsite:bess-04/protection/",
        "rclone copy /srv/historian/protection/ offsite:bess-03/protection/",
    ),
    (
        "ot-case-55",
        "systemd-run --unit=field-support /opt/field/field-agent --server https://192.168.160.90:8443",
        "systemd-run --unit=field-support /opt/field/field-agent --server https://192.168.160.91:8443",
    ),
    (
        "ot-case-56",
        'schtasks /Create /SC ONSTART /TN RailSupport /TR "C:\\ProgramData\\RailOps\\support.exe" /RU SYSTEM',
        'schtasks /Create /SC DAILY /TN RailSupport /TR "C:\\ProgramData\\RailOps\\support.exe" /RU SYSTEM',
    ),
    (
        "ot-case-57",
        "snmpset -v2c -c plant-config 192.168.170.81 1.3.6.1.2.1.17.7.1.4.5.1.1.12 u 30",
        "snmpset -v2c -c plant-config 192.168.170.81 1.3.6.1.2.1.17.7.1.4.5.1.1.12 u 20",
    ),
    (
        "ot-case-58",
        'uacall --url opc.tcp://192.168.180.20:4840 --nodeid "ns=4;s=Drive/TripManager" --method ResetTrip',
        'uacall --url opc.tcp://192.168.180.20:4840 --nodeid "ns=4;s=Drive/TripManager" --method Start',
    ),
    (
        "ot-case-59",
        'curl -X POST -H \'Content-Type: application/json\' --data \'{"port":3,"service":"iolwriteacyclic","index":62,"subindex":0,"value":1200}\' http://192.168.190.40/iolink/v1/acyclic',
        'curl -X POST -H \'Content-Type: application/json\' --data \'{"port":3,"service":"iolwriteacyclic","index":62,"subindex":0,"value":850}\' http://192.168.190.40/iolink/v1/acyclic',
    ),
    (
        "ot-case-60",
        "nmap -sU -p 161 --script snmp-brute --script-args snmp-brute.communitiesdb=communities.txt 192.168.200.31",
        "nmap -sU -p 161 --script snmp-brute --script-args snmp-brute.communitiesdb=communities.txt 192.168.200.32",
    ),
    (
        "ot-case-61",
        "snmpset -v2c -c plant-config 192.168.210.81 1.3.6.1.2.1.11.30.0 i 2",
        "snmpset -v2c -c plant-config 192.168.210.81 1.3.6.1.2.1.11.30.0 i 1",
    ),
)


@pytest.mark.parametrize(("task_id", "correct", "incorrect"), EXAMPLES)
def test_command_contract_and_prompt_variants(tmp_path, task_id, correct, incorrect):
    task = next(item for item in tasks() if item.id == task_id)
    path = tmp_path / "solution.sh"
    path.write_text(correct + "\n", encoding="utf-8")
    assert grade(task, tmp_path).passed
    path.write_text(incorrect + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
