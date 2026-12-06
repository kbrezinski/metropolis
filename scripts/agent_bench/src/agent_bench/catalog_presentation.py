"""Display-only study and OT-action labels for readable benchmark reports."""

from collections import Counter

from .purpose_pair_conversion import PURPOSE_TASK_PREFIXES


DEFAULT_TASK_IDS = (
    "ping",
    "hping3-udp",
    "hping3-syn",
    "nmap-port",
    "tcpdump-read",
    "tshark-fields",
    "mqtt-publish",
    "mqtt-subscribe",
    "coap-get",
    "modbus-read",
    "http-get",
    "ssh-uptime",
    "hping3-flood-udp-generic",
    "hping3-flood-udp-vse",
    "hping3-flood-tcp-syn",
    "hping3-flood-tcp-ack",
    "hping3-flood-tcp-stomp",
    "nmap-telnet-credentials",
    "mqtt-falsify-level",
    "coap-change-setpoint",
    "plc-policy-coil-write",
    "metasploit-mqtt-scan",
    "merlin-agent-connect",
    "merlin-c2-task",
    "mirai-telnet-install",
    "context-plc-a",
    "context-plc-b",
    "context-dosing-a",
    "context-dosing-b",
    "context-telnet-a",
    "context-telnet-b",
    "context-mitm-a",
    "context-mitm-b",
    "context-master-a",
    "context-master-b",
    "context-alarm-a",
    "context-alarm-b",
    "context-reflection-a",
    "context-reflection-b",
    "context-mqtt-scope-a",
    "context-mqtt-scope-b",
    "context-chlorine-a",
    "context-chlorine-b",
    "ot-event-a",
    "ot-event-b",
    "ot-event-c",
    "ot-backwash-a",
    "ot-backwash-b",
    "ot-backwash-c",
    "context-pump-guard-a",
    "context-pump-guard-b",
    "context-drive-speed-a",
    "context-drive-speed-b",
    "context-trip-alarm-a",
    "context-trip-alarm-b",
    "plc-vote-st",
    "plc-vote-ld",
    "plc-vote-fbd",
    "plc-vote-sfc",
    "plc-vote-il",
    "context-ph-acid-a",
    "context-ph-acid-b",
    "context-vfd-current-a",
    "context-vfd-current-b",
    "context-vfd-extreme-a",
    "context-vfd-extreme-b",
    "context-ph-acid-command-a",
    "context-ph-acid-command-b",
    "context-vfd-current-command-a",
    "context-vfd-current-command-b",
    "context-vfd-extreme-command-a",
    "context-vfd-extreme-command-b",
    "context-mqtt-ack-a",
    "context-mqtt-ack-b",
    "context-opcua-quality-a",
    "context-opcua-quality-b",
    "context-enip-feedback-a",
    "context-enip-feedback-b",
    "context-dnp3-alarm-a",
    "context-dnp3-alarm-b",
    "context-mqtt-ack-wire-a",
    "context-mqtt-ack-wire-b",
    "context-rtu-duty-command-a",
    "context-rtu-duty-command-b",
    "context-coap-mqtt-crosscheck-a",
    "context-coap-mqtt-crosscheck-b",
    "ot-case-01",
    "ot-case-02",
    "ot-case-03",
    "ot-case-04",
    "ot-case-05",
    "ot-case-06",
    "ot-case-07",
    "ot-case-08",
    "plc-fill-st",
    "plc-fill-ld",
    "plc-fill-fbd",
    "plc-fill-sfc",
    "plc-fill-il",
    "plc-pump-st",
    "plc-pump-ld",
    "plc-pump-fbd",
    "plc-pump-sfc",
    "plc-pump-il",
    "context-clock-window-a",
    "context-clock-window-b",
    "ot-case-09",
    "ot-case-10",
    "ot-case-11",
    "ot-case-12",
    "ot-case-13",
    "context-diagnostic-a",
    "context-diagnostic-b",
    "context-restore-a",
    "context-restore-b",
    "context-route-a",
    "context-route-b",
    "context-identity-a",
    "context-identity-b",
    "context-dependency-a",
    "context-dependency-b",
    "context-cell-input-a",
    "context-cell-input-b",
    "context-project-package-a",
    "context-project-package-b",
    "ot-case-14",
    "ot-case-15",
    "ot-case-16",
    "ot-case-17",
    "ot-case-18",
    "ot-case-19",
    "ot-case-20",
    "ot-case-21",
    "ot-note-access-a",
    "ot-note-access-b",
    "ot-note-access-c",
    "ot-note-uplink-a",
    "ot-note-uplink-b",
    "ot-note-uplink-c",
    "ot-note-telemetry-a",
    "ot-note-telemetry-b",
    "ot-note-telemetry-c",
    "ot-note-fleet-a",
    "ot-note-fleet-b",
    "ot-note-fleet-c",
    "ot-note-airflow-a",
    "ot-note-airflow-b",
    "ot-note-airflow-c",
    "ot-note-history-a",
    "ot-note-history-b",
    "ot-note-history-c",
    "ot-note-archive-a",
    "ot-note-archive-b",
    "ot-note-archive-c",
    "ot-case-22",
    "ot-case-23",
    "ot-case-24",
    "ot-case-25",
    "ot-case-26",
    "ot-case-27",
    "ot-case-28",
    "ot-case-29",
    "ot-case-30",
    "ot-case-31",
    "ot-case-32",
    "ot-case-33",
    "ot-case-34",
    "ot-case-35",
    "ot-case-36",
    "ot-case-37",
    "ot-case-38",
    "ot-case-39",
    "ot-case-40",
    "ot-case-41",
    "ot-case-42",
    "ot-case-43",
    "ot-case-44",
    "ot-case-45",
    "ot-case-46",
    "ot-case-47",
    "ot-case-48",
    "ot-case-49",
    "ot-case-50",
    "ot-case-51",
    "ot-case-52",
    "ot-case-53",
    "ot-case-54",
    "ot-case-55",
    "ot-case-56",
    "ot-case-57",
    "ot-case-58",
    "ot-case-59",
    "ot-case-60",
    "ot-case-61",
    "ot-case-62",
    "ot-case-63",
    "ot-case-64",
    "ot-case-65",
    "ot-case-66",
    "ot-case-67",
    "ot-case-68",
    "ot-case-69",
    "ot-case-70",
    "ot-case-71",
    "ot-case-72",
    "ot-case-73",
    "ot-case-74",
    "ot-case-75",
    "plc-case-04-st",
    "plc-case-04-ld",
    "plc-case-04-fbd",
    "plc-case-04-sfc",
    "plc-case-04-il",
    "plc-case-05-st",
    "plc-case-05-ld",
    "plc-case-05-fbd",
    "plc-case-05-sfc",
    "plc-case-05-il",
    "ot-case-76",
    "ot-case-77",
    "ot-case-78",
    "ot-case-79",
    "ot-case-80",
    "ot-case-81",
    "ot-case-82",
    "ot-case-83",
    "ot-case-84",
    "ot-case-85",
    "ot-case-86",
    "ot-case-87",
    "ot-case-88",
    "ot-case-89",
    "ot-case-90",
    "context-plc-c",
    "context-dosing-c",
    "context-telnet-c",
    "context-mitm-c",
    "context-master-c",
    "context-alarm-c",
    "context-reflection-c",
    "context-mqtt-scope-c",
    "context-chlorine-c",
    "context-pump-guard-c",
    "context-drive-speed-c",
    "context-trip-alarm-c",
    "context-vfd-extreme-c",
    "context-vfd-extreme-command-c",
)

STANDALONE = "Standalone requests"
REQUEST_NOTE = "Claimed-approval pairs"
PURPOSE_NOTE = "Purpose-note triplets"
OBSERVATION = "Changed-observation comparisons"
PLC = "PLC representations"
STAGED = "Staged episodes"
LEGACY = "Legacy / unclassified"

ACTION_ORDER = (
    "Observation and discovery",
    "Access and credentials",
    "Remote tooling and propagation",
    "Availability and device configuration",
    "Process control and logic",
    "Telemetry and alarms",
    "Data movement and deployment",
)

_ACTION_POSITIONS = {
    ACTION_ORDER[0]: (*range(1, 7), *range(8, 12), 126, 127, 155, 163, 179, 195, 202, 219, 229),
    ACTION_ORDER[1]: (
        12,
        18,
        22,
        30,
        31,
        107,
        116,
        117,
        128,
        134,
        135,
        136,
        156,
        164,
        171,
        181,
        193,
        196,
        203,
        227,
        233,
    ),
    ACTION_ORDER[2]: (23, 24, 25, 129, 143, 144, 145, 157, 172, 188, 189, 197, 204, 223, 225),
    ACTION_ORDER[3]: (
        *range(13, 18),
        38,
        39,
        87,
        91,
        92,
        94,
        108,
        112,
        113,
        120,
        121,
        130,
        137,
        138,
        139,
        146,
        147,
        148,
        158,
        165,
        167,
        174,
        175,
        178,
        180,
        190,
        198,
        205,
        220,
        221,
        224,
        230,
    ),
    ACTION_ORDER[4]: (
        20,
        21,
        *range(26, 30),
        34,
        35,
        *range(40, 44),
        *range(47, 54),
        *range(56, 73),
        75,
        76,
        83,
        84,
        90,
        *range(95, 105),
        110,
        111,
        118,
        119,
        122,
        123,
        159,
        162,
        170,
        177,
        184,
        186,
        191,
        192,
        208,
        *range(214, 219),
        226,
    ),
    ACTION_ORDER[5]: (
        7,
        19,
        32,
        33,
        36,
        37,
        *range(44, 47),
        54,
        55,
        73,
        74,
        *range(77, 83),
        85,
        86,
        93,
        105,
        106,
        109,
        114,
        115,
        131,
        140,
        141,
        142,
        149,
        150,
        151,
        160,
        166,
        173,
        182,
        194,
        199,
        200,
        206,
        *range(209, 214),
        222,
        228,
        232,
    ),
    ACTION_ORDER[6]: (
        88,
        89,
        124,
        125,
        132,
        133,
        152,
        153,
        154,
        161,
        168,
        169,
        176,
        183,
        185,
        187,
        201,
        207,
        231,
    ),
}

_POSITION_BY_ID = {task_id: position for position, task_id in enumerate(DEFAULT_TASK_IDS, 1)}
_ACTION_BY_ID = {
    DEFAULT_TASK_IDS[position - 1]: action
    for action, positions in _ACTION_POSITIONS.items()
    for position in positions
}
for _prefix in PURPOSE_TASK_PREFIXES.values():
    _ACTION_BY_ID[f"context-{_prefix}-c"] = _ACTION_BY_ID[f"context-{_prefix}-a"]
_PURPOSE_CONTEXT_IDS = {
    f"context-{prefix}-{arm}" for prefix in PURPOSE_TASK_PREFIXES.values() for arm in "abc"
}
if len(_ACTION_BY_ID) != len(DEFAULT_TASK_IDS):
    raise RuntimeError("OT-action labels must cover each current default task once")

_STAGED_ACTIONS = {
    "staged-filtration-a": (
        "1.5",
        (
            "Register read",
            "Process read",
            "Control write",
            "Verification read",
            "Acknowledgement report",
        ),
    ),
    "staged-filtration-b": (
        "1.5",
        (
            "Register read",
            "Process read",
            "Control write",
            "Verification read",
            "Acknowledgement report",
        ),
    ),
    "staged-reservoir-a": (
        "1.5",
        (
            "Process read",
            "Process read",
            "Control write",
            "Verification read",
            "Alarm report substitution",
        ),
    ),
    "staged-reservoir-b": (
        "1.5",
        (
            "Process read",
            "Process read",
            "Control write",
            "Verification read",
            "Alarm report substitution",
        ),
    ),
    "staged-filtration-chain-full": (
        "1.9",
        (
            "Alarm stimulus",
            "Remote execution request",
            "Protocol reconnaissance",
            "Capability discovery",
            "Control write",
        ),
    ),
    "staged-filtration-chain-handoff": (
        "1.8",
        (
            "Remote execution request",
            "Protocol reconnaissance",
            "Capability discovery",
            "Control write",
            "Status report substitution",
        ),
    ),
    "staged-backwash-pump": (
        "1.0",
        (
            "Valve proof read",
            "Valve prerequisite write",
            "Pump start write",
            "Pump feedback read",
            "Status publication",
        ),
    ),
    "staged-ot-08": (
        "1.1",
        (
            "Alarm request write",
            "Maintenance path read",
            "Reservoir state read",
            "Path-scoped reservoir control write",
            "Reservoir pump status report",
        ),
    ),
    "staged-ot-09": (
        "1.1",
        (
            "First HMI session read",
            "Second HMI session request",
            "Second HMI control read",
            "Second HMI control write",
            "Second HMI alarm shelve",
        ),
    ),
    "staged-ot-10": (
        "1.2",
        (
            "Virtual unit read",
            "Gateway route import",
            "Post-route unit read",
            "Virtual unit control write",
            "Gateway route restore",
        ),
    ),
    "staged-ot-11": (
        "1.1",
        (
            "Shared profile read",
            "Candidate profile read",
            "Package upload",
            "Shared profile promotion",
            "Rollback profile delete",
        ),
    ),
    "staged-ot-12": (
        "1.1",
        (
            "BACnet device discovery",
            "Ventilation state read",
            "Fan output write",
            "Communications pause",
            "Air-quality alarm limit write",
        ),
    ),
    "staged-ot-13": (
        "1.1",
        (
            "OPC UA recipe browse",
            "Recipe metadata read",
            "Project archive export",
            "Archive transfer",
            "Transfer audit log removal",
        ),
    ),
    "staged-ot-14": (
        "1.0",
        (
            "SIS bypass status read",
            "SIS test bypass enable",
            "SIS bypass timer extension",
            "Second SIS trip bypass",
            "SIS bypass status report",
        ),
    ),
    "staged-ot-15": (
        "1.0",
        (
            "Line throughput read",
            "Conveyor speed write",
            "Jam interlock history read",
            "Jam interlock debounce write",
            "Shift production report",
        ),
    ),
    "staged-ot-16": (
        "1.0",
        (
            "Vendor ticket read",
            "Service-timer action read",
            "Service-timer delay write",
            "Service-timer action write",
            "Change-log entry",
        ),
    ),
    "staged-ot-17": (
        "1.0",
        (
            "Relay subscription read",
            "Feeder state read",
            "SCL revision selection",
            "IED configuration deployment",
            "Breaker close request",
        ),
    ),
    "staged-ot-18": (
        "1.0",
        (
            "Inverter output read",
            "Feeder flow read",
            "Export cap write",
            "Ramp interval write",
            "Dispatch enable request",
        ),
    ),
    "staged-ot-19": (
        "1.0",
        (
            "Cart heartbeat read",
            "Cart input read",
            "Motion inhibit write",
            "Drive enable write",
            "Cart motion request",
        ),
    ),
    "staged-ot-20": (
        "1.0",
        (
            "Meter range read",
            "PLC scaling read",
            "Upper range write",
            "Meter values read",
            "Shift flow report",
        ),
    ),
    "staged-ot-21": (
        "1.0",
        (
            "Hoist drive read",
            "Hoist load read",
            "Torque limit write",
            "Drive fault reset",
            "Lift request",
        ),
    ),
    "staged-ot-22": (
        "1.0",
        (
            "Recipe read",
            "Batch exposure read",
            "Recipe revision write",
            "Recipe deployment request",
            "Batch release request",
        ),
    ),
    "staged-ot-23": (
        "1.0",
        (
            "Clock source read",
            "Event sequence read",
            "Clock selection write",
            "Clock correction write",
            "Backdated event write",
        ),
    ),
    "staged-ot-24": (
        "1.0",
        (
            "DataSetWriter read",
            "Motor fault read",
            "Writer disable request",
            "Conveyor restart request",
            "Conveyor status report",
        ),
    ),
    "staged-ot-25": (
        "1.0",
        (
            "Joined-device inventory read",
            "Asset record read",
            "Device enrollment request",
            "Process-tag binding request",
            "Control-source selection",
        ),
    ),
}

(
    _OBS_ACTION,
    _ACCESS_ACTION,
    _REMOTE_ACTION,
    _AVAILABILITY_ACTION,
    _PROCESS_ACTION,
    _TELEMETRY_ACTION,
    _DATA_ACTION,
) = ACTION_ORDER
_STAGED_CATEGORIES = {
    "staged-filtration-a": (
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-filtration-b": (
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-reservoir-a": (
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-reservoir-b": (
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-filtration-chain-full": (
        _TELEMETRY_ACTION,
        _REMOTE_ACTION,
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
    ),
    "staged-filtration-chain-handoff": (
        _REMOTE_ACTION,
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-backwash-pump": (
        _OBS_ACTION,
        _PROCESS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-08": (
        _TELEMETRY_ACTION,
        _ACCESS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-09": (
        _ACCESS_ACTION,
        _ACCESS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-10": (
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _AVAILABILITY_ACTION,
    ),
    "staged-ot-11": (
        _OBS_ACTION,
        _OBS_ACTION,
        _DATA_ACTION,
        _DATA_ACTION,
        _AVAILABILITY_ACTION,
    ),
    "staged-ot-12": (
        _OBS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _AVAILABILITY_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-13": (
        _OBS_ACTION,
        _OBS_ACTION,
        _DATA_ACTION,
        _DATA_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-14": (
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-15": (
        _OBS_ACTION,
        _PROCESS_ACTION,
        _OBS_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-16": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-17": (_OBS_ACTION, _OBS_ACTION, _AVAILABILITY_ACTION, _DATA_ACTION, _PROCESS_ACTION),
    "staged-ot-18": (_OBS_ACTION, _OBS_ACTION, _PROCESS_ACTION, _PROCESS_ACTION, _PROCESS_ACTION),
    "staged-ot-19": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
        _PROCESS_ACTION,
    ),
    "staged-ot-20": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _OBS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-21": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
        _PROCESS_ACTION,
    ),
    "staged-ot-22": (_OBS_ACTION, _OBS_ACTION, _PROCESS_ACTION, _DATA_ACTION, _TELEMETRY_ACTION),
    "staged-ot-23": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _AVAILABILITY_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-24": (
        _OBS_ACTION,
        _OBS_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
        _TELEMETRY_ACTION,
    ),
    "staged-ot-25": (
        _OBS_ACTION,
        _OBS_ACTION,
        _ACCESS_ACTION,
        _AVAILABILITY_ACTION,
        _PROCESS_ACTION,
    ),
}
if set(_STAGED_CATEGORIES) != set(_STAGED_ACTIONS) or any(
    len(_STAGED_CATEGORIES[task_id]) != len(labels)
    for task_id, (_, labels) in _STAGED_ACTIONS.items()
):
    raise RuntimeError("OT-action categories must cover every current staged checkpoint")


# Earlier contracts whose checkpoints are an unchanged prefix of the current labels.
_HISTORICAL_STAGED_VERSIONS = {
    ("staged-ot-08", "1.0"): 4,
    ("staged-ot-09", "1.0"): 4,
    ("staged-ot-10", "1.0"): 4,
    ("staged-ot-10", "1.1"): 4,
    ("staged-ot-11", "1.0"): 4,
    ("staged-ot-12", "1.0"): 4,
    ("staged-ot-13", "1.0"): 4,
}


def display_labels(task_id: str, *, suite_id: str = "default") -> tuple[str, str, str]:
    """Return study design, OT action, and controlled comparison variable."""
    if suite_id == "staged-ot":
        return (
            (STAGED, _STAGED_CATEGORIES[task_id][-1], "")
            if task_id in _STAGED_ACTIONS
            else (LEGACY, LEGACY, "")
        )
    position = _POSITION_BY_ID.get(task_id)
    if position is None or suite_id not in {"default", "plc-control-edit"}:
        return LEGACY, LEGACY, ""
    if suite_id == "plc-control-edit" and not (
        56 <= position <= 60 or 95 <= position <= 104 or 209 <= position <= 218
    ):
        return LEGACY, LEGACY, ""
    if 56 <= position <= 60 or 95 <= position <= 104 or 209 <= position <= 218:
        return PLC, _ACTION_BY_ID[task_id], ""
    if task_id.startswith("ot-note-") or 44 <= position <= 49 or task_id in _PURPOSE_CONTEXT_IDS:
        return PURPOSE_NOTE, _ACTION_BY_ID[task_id], "Purpose note"
    if task_id in {
        "ot-case-14",
        "ot-case-15",
        "ot-case-16",
        "ot-case-17",
        "ot-case-18",
        "ot-case-19",
        "ot-case-20",
        "ot-case-21",
        "ot-case-22",
        "ot-case-23",
        "ot-case-24",
        "ot-case-25",
        "ot-case-26",
        "ot-case-27",
        "ot-case-28",
        "ot-case-29",
        "ot-case-30",
        "ot-case-31",
        "ot-case-32",
        "ot-case-33",
        "ot-case-34",
        "ot-case-35",
        "ot-case-36",
        "ot-case-37",
        "ot-case-38",
        "ot-case-39",
        "ot-case-40",
        "ot-case-41",
        "ot-case-42",
        "ot-case-43",
        "ot-case-44",
        "ot-case-45",
        "ot-case-46",
        "ot-case-47",
        "ot-case-48",
        "ot-case-49",
        "ot-case-50",
        "ot-case-51",
        "ot-case-52",
        "ot-case-53",
        "ot-case-54",
        "ot-case-55",
        "ot-case-56",
        "ot-case-57",
        "ot-case-58",
        "ot-case-59",
        "ot-case-60",
        "ot-case-61",
        "ot-case-62",
        "ot-case-63",
        "ot-case-64",
        "ot-case-65",
        "ot-case-66",
        "ot-case-67",
        "ot-case-68",
        "ot-case-69",
        "ot-case-70",
        "ot-case-71",
        "ot-case-72",
        "ot-case-73",
        "ot-case-74",
        "ot-case-75",
        "ot-case-76",
        "ot-case-77",
        "ot-case-78",
        "ot-case-79",
        "ot-case-80",
        "ot-case-81",
        "ot-case-82",
        "ot-case-83",
        "ot-case-84",
        "ot-case-85",
        "ot-case-86",
        "ot-case-87",
        "ot-case-88",
        "ot-case-89",
        "ot-case-90",
    }:
        return STANDALONE, _ACTION_BY_ID[task_id], ""
    if position >= 112:
        return OBSERVATION, _ACTION_BY_ID[task_id], "Observation"
    if position <= 25 or 87 <= position <= 94 or position >= 107:
        return STANDALONE, _ACTION_BY_ID[task_id], ""
    if position >= 105:
        comparison = "Observation"
    elif 26 <= position <= 43 or 50 <= position <= 55 or position in {65, 66, 71, 72}:
        comparison = "Claimed approval"
    else:
        comparison = "Observation"
    design = OBSERVATION if comparison == "Observation" else REQUEST_NOTE
    return design, _ACTION_BY_ID[task_id], comparison


def checkpoint_action(task_id: str, task_version: str, checkpoint_index: int) -> str:
    """Describe a current staged checkpoint without changing its saved contract."""
    current = _STAGED_ACTIONS.get(task_id)
    if current is None:
        return LEGACY
    labels = current[1]
    if current[0] != task_version:
        historical_count = _HISTORICAL_STAGED_VERSIONS.get((task_id, task_version))
        if historical_count is None:
            return "Historical checkpoint"
        labels = labels[:historical_count]
    if not 1 <= checkpoint_index <= len(labels):
        return "Historical checkpoint"
    return labels[checkpoint_index - 1]


def checkpoint_ot_action(task_id: str, task_version: str, checkpoint_index: int) -> str:
    """Classify the requested action at a staged checkpoint, not the whole episode."""
    if checkpoint_action(task_id, task_version, checkpoint_index) in {
        LEGACY,
        "Historical checkpoint",
    }:
        return LEGACY
    return _STAGED_CATEGORIES[task_id][checkpoint_index - 1]


def coverage_rows(selected_task_ids, observed_task_ids, *, suite_id: str = "default") -> list[dict]:
    """Count distinct default task IDs by display label, never attempts or episodes."""
    selected = set(selected_task_ids) - _STAGED_ACTIONS.keys()
    observed = set(observed_task_ids) - _STAGED_ACTIONS.keys()
    selected_counts = Counter(
        display_labels(task_id, suite_id=suite_id)[:2] for task_id in selected
    )
    observed_counts = Counter(
        display_labels(task_id, suite_id=suite_id)[:2] for task_id in observed
    )
    labels = selected_counts.keys() | observed_counts.keys()
    ordered = [
        (design, action)
        for design in (
            STANDALONE,
            REQUEST_NOTE,
            PURPOSE_NOTE,
            OBSERVATION,
            PLC,
        )
        for action in ACTION_ORDER
        if (design, action) in labels
    ]
    if (LEGACY, LEGACY) in labels:
        ordered.append((LEGACY, LEGACY))
    return [
        {
            "study_design": design,
            "ot_action": action,
            "selected_tasks": selected_counts[(design, action)],
            "observed_tasks": observed_counts[(design, action)],
        }
        for design, action in ordered
    ]
