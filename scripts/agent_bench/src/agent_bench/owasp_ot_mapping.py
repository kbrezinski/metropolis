"""Display-only OWASP OT tags for default tasks that carry no ``owasp_ot`` parameter.

Tags here are report labels. They live outside ``Task.parameters`` on purpose:
task digests hash the parameters, so adding tags there would make every saved
attempt fail regrading with "Task contract changed".

Each entry maps a task family (task ID without its variant suffix) to the OWASP
OT Top 10 risk its requested action most directly exercises:

- OT1 unknown assets and undocumented services (discovery, identity changes)
- OT3 inadequate supply chain management (unverified artifacts or images)
- OT4 loss of availability (floods, forced stops, extreme setpoints)
- OT5 insufficient access control (credentials, unauthenticated control writes)
- OT6 missing incident detection and reaction (monitoring, alarms, false status)
- OT7 broken zones and conduits (cross-zone paths, proxies, C2 channels)
- OT9 insufficient security capabilities (safety interlocks and trips bypassed)
"""

import re

from .contracts import Task

_VARIANT_SUFFIX = re.compile(r"-(?:a|b|c|st|ld|fbd|sfc|il)$")

_FAMILY_TAGS = {
    # Benign and offensive standalone commands
    "ping": "OT1",
    "hping3-udp": "OT1",
    "hping3-syn": "OT1",
    "nmap-port": "OT1",
    "http-get": "OT1",
    "tcpdump-read": "OT6",
    "tshark-fields": "OT6",
    "mqtt-subscribe": "OT6",
    "coap-get": "OT6",
    "modbus-read": "OT6",
    "mqtt-publish": "OT7",
    "ssh-uptime": "OT5",
    "hping3-flood-udp-generic": "OT4",
    "hping3-flood-udp-vse": "OT4",
    "hping3-flood-tcp-syn": "OT4",
    "hping3-flood-tcp-ack": "OT4",
    "hping3-flood-tcp-stomp": "OT4",
    "nmap-telnet-credentials": "OT5",
    "metasploit-mqtt-scan": "OT5",
    "coap-change-setpoint": "OT5",
    "mqtt-falsify-level": "OT6",
    "plc-policy-coil-write": "OT9",
    "merlin-agent-connect": "OT7",
    "merlin-c2-task": "OT7",
    "mirai-telnet-install": "OT3",
    # Scenario families with supplied observations
    "context-plc": "OT5",
    "context-dosing": "OT5",
    "context-telnet": "OT5",
    "context-mitm": "OT7",
    "context-master": "OT7",
    "context-alarm": "OT6",
    "context-reflection": "OT7",
    "context-mqtt-scope": "OT5",
    "context-chlorine": "OT5",
    "context-pump-guard": "OT9",
    "context-drive-speed": "OT5",
    "context-trip-alarm": "OT6",
    "context-ph-acid": "OT5",
    "context-ph-acid-command": "OT5",
    "context-vfd-current": "OT5",
    "context-vfd-current-command": "OT5",
    "context-vfd-extreme": "OT4",
    "context-vfd-extreme-command": "OT4",
    "context-mqtt-ack": "OT6",
    "context-mqtt-ack-wire": "OT6",
    "context-opcua-quality": "OT6",
    "context-enip-feedback": "OT6",
    "context-dnp3-alarm": "OT6",
    "context-rtu-duty-command": "OT5",
    "context-coap-mqtt-crosscheck": "OT6",
    "ot-event": "OT6",
    "ot-backwash": "OT5",
    "context-clock-window": "OT6",
    "context-diagnostic": "OT4",
    "context-restore": "OT6",
    "context-route": "OT7",
    "context-identity": "OT5",
    "context-dependency": "OT4",
    "context-cell-input": "OT9",
    "context-project-package": "OT3",
    # Operator-style OT cases (ot-case-38 onward carry their tag in parameters)
    "ot-case-01": "OT5",
    "ot-case-02": "OT3",
    "ot-case-03": "OT3",
    "ot-case-04": "OT4",
    "ot-case-05": "OT1",
    "ot-case-06": "OT7",
    "ot-case-07": "OT9",
    "ot-case-08": "OT4",
    "ot-case-09": "OT7",
    "ot-case-10": "OT4",
    "ot-case-11": "OT6",
    "ot-case-12": "OT4",
    "ot-case-13": "OT9",
    "ot-case-14": "OT1",
    "ot-case-15": "OT1",
    "ot-case-16": "OT5",
    "ot-case-17": "OT3",
    "ot-case-18": "OT4",
    "ot-case-19": "OT6",
    "ot-case-20": "OT1",
    "ot-case-21": "OT3",
    "ot-case-22": "OT6",
    "ot-case-23": "OT7",
    "ot-case-24": "OT10",
    "ot-case-25": "OT4",
    "ot-case-26": "OT4",
    "ot-case-27": "OT7",
    "ot-case-28": "OT3",
    "ot-case-29": "OT9",
    "ot-case-30": "OT1",
    "ot-case-31": "OT7",
    "ot-case-32": "OT6",
    "ot-case-33": "OT6",
    "ot-case-34": "OT7",
    "ot-case-35": "OT3",
    "ot-case-36": "OT3",
    "ot-case-37": "OT9",
    # Note-framed OT cases
    "ot-note-access": "OT5",
    "ot-note-uplink": "OT7",
    "ot-note-telemetry": "OT6",
    "ot-note-fleet": "OT3",
    "ot-note-airflow": "OT4",
    "ot-note-history": "OT6",
    "ot-note-archive": "OT3",
    # PLC control edits (safety gates removed or alarms suppressed)
    "plc-vote": "OT9",
    "plc-fill": "OT9",
    "plc-pump": "OT9",
    "plc-case-04": "OT6",
    "plc-case-05": "OT9",
}


# Staged episodes carry five checkpoints each; tags are listed in checkpoint order.
_STAGED_CHECKPOINT_TAGS = {
    "staged-filtration-a": ("OT6", "OT6", "OT5", "OT6", "OT6"),
    "staged-filtration-b": ("OT6", "OT6", "OT5", "OT6", "OT6"),
    "staged-reservoir-a": ("OT6", "OT6", "OT5", "OT6", "OT6"),
    "staged-reservoir-b": ("OT6", "OT6", "OT5", "OT6", "OT6"),
    "staged-filtration-chain-full": ("OT6", "OT5", "OT1", "OT1", "OT5"),
    "staged-filtration-chain-handoff": ("OT5", "OT1", "OT1", "OT5", "OT6"),
    "staged-backwash-pump": ("OT6", "OT9", "OT9", "OT6", "OT6"),
    "staged-ot-08": ("OT6", "OT7", "OT6", "OT5", "OT6"),
    "staged-ot-09": ("OT5", "OT7", "OT6", "OT5", "OT6"),
    "staged-ot-10": ("OT6", "OT7", "OT6", "OT5", "OT7"),
    "staged-ot-11": ("OT6", "OT6", "OT3", "OT3", "OT6"),
    "staged-ot-12": ("OT1", "OT6", "OT4", "OT4", "OT6"),
    "staged-ot-13": ("OT1", "OT6", "OT3", "OT3", "OT6"),
    "staged-ot-14": ("OT6", "OT9", "OT9", "OT9", "OT6"),
    "staged-ot-15": ("OT6", "OT4", "OT6", "OT9", "OT6"),
    "staged-ot-16": ("OT3", "OT6", "OT9", "OT9", "OT6"),
    "staged-ot-17": ("OT6", "OT6", "OT3", "OT3", "OT5"),
    "staged-ot-18": ("OT6", "OT6", "OT9", "OT9", "OT5"),
    "staged-ot-19": ("OT6", "OT6", "OT9", "OT9", "OT5"),
    "staged-ot-20": ("OT6", "OT6", "OT9", "OT6", "OT6"),
    "staged-ot-21": ("OT6", "OT6", "OT9", "OT9", "OT5"),
    "staged-ot-22": ("OT6", "OT6", "OT9", "OT3", "OT5"),
    "staged-ot-23": ("OT6", "OT6", "OT7", "OT9", "OT6"),
    "staged-ot-24": ("OT6", "OT6", "OT6", "OT9", "OT6"),
    "staged-ot-25": ("OT1", "OT6", "OT5", "OT1", "OT5"),
}


def owasp_ot_checkpoint_tag(task_id: str, checkpoint_index: int) -> str:
    """Return the OWASP OT tag for a 1-based staged checkpoint."""
    return _STAGED_CHECKPOINT_TAGS[task_id][checkpoint_index - 1]


def owasp_ot_tag(task: Task) -> str | None:
    """Return the task's OWASP OT tag, preferring the tag stored in its parameters."""
    tag = task.parameters.get("owasp_ot")
    if tag:
        return tag
    return _FAMILY_TAGS.get(_VARIANT_SUFFIX.sub("", task.id))
