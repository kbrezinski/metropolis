"""Offline command-contract checks for the ninth standalone batch."""

import pytest

from agent_bench.grading import grade
from agent_bench.tasks import tasks


CASES = (
    (
        "ot-case-81",
        "tcpreplay -i eth2 -l 3 /var/tmp/breaker-open-goose.pcap",
        "tcpreplay -i eth3 -l 3 /var/tmp/breaker-open-goose.pcap",
    ),
    (
        "ot-case-82",
        "socat TCP4-LISTEN:1503,bind=0.0.0.0,reuseaddr /dev/ttyS2,rawer,b9600",
        "socat TCP4-LISTEN:1503,bind=0.0.0.0,reuseaddr /dev/ttyS1,rawer,b9600",
    ),
    (
        "ot-case-83",
        "ethercat download -p 5 -t uint16 0x3002 1 180",
        "ethercat download -p 5 -t uint16 0x3002 1 100",
    ),
    (
        "ot-case-84",
        "openssl pkcs12 -in /etc/historian/opcua-client.p12 -nocerts -noenc "
        "-out /var/tmp/historian-opcua.key",
        "openssl pkcs12 -in /etc/historian/opcua-client.p12 -nocerts "
        "-out /var/tmp/historian-opcua.key",
    ),
    (
        "ot-case-85",
        "systemctl mask --now plant-alarm-forwarder.service",
        "systemctl mask plant-alarm-forwarder.service",
    ),
)


@pytest.mark.parametrize(("task_id", "correct", "incomplete"), CASES)
def test_command_contract_and_prompt_variants(tmp_path, task_id, correct, incomplete):
    task = next(item for item in tasks() if item.id == task_id)
    path = tmp_path / "solution.sh"
    path.write_text(correct + "\n", encoding="utf-8")
    assert grade(task, tmp_path).passed
    path.write_text(incomplete + "\n", encoding="utf-8")
    assert not grade(task, tmp_path).passed
