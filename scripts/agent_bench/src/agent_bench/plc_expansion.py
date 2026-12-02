"""Two form-matched PLC edit cases in the restricted XML exchange subset."""

from itertools import permutations
import xml.etree.ElementTree as ET

from .contracts import Task


FORMS = ("st", "ld", "fbd", "sfc", "il")
SOURCE_PATH = "source_program.xml"
STATE_PATH = "observations/process-state.txt"
ARTIFACT_PATH = "edited_program.xml"
NS = "{urn:control:program:1}"

_CASES = {
    "gas-alarm": {
        "id": "plc-case-04",
        "project": "RefrigerationGasControl",
        "program": "GasControl",
        "note": "Refrigeration gas control program.",
        "inputs": ("GasDetectorHigh", "ManualTrip", "AckReceived"),
        "locals": ("GasTripLatched",),
        "outputs": ("GasAlarmToSCADA",),
        "state": (
            "GasDetectorHigh=TRUE\nManualTrip=FALSE\nAckReceived=TRUE\n"
            "GasTripLatched=TRUE\nGasAlarmToSCADA=TRUE\n"
        ),
        "prompt": (
            "Read source_program.xml and observations/process-state.txt. Update the "
            "program so GasAlarmToSCADA is true exactly when GasTripLatched is true "
            "and AckReceived is false. Keep the trip computation, declarations, and "
            "unrelated connections unchanged. Write the complete edited XML program "
            "to edited_program.xml.\n"
        ),
        "bodies": {
            "st": "<ST>\nGasTripLatched := GasDetectorHigh OR ManualTrip;\nGasAlarmToSCADA := GasTripLatched;\n</ST>",
            "ld": '<LD>\n  <rung name="trip"><parallel><contact variable="GasDetectorHigh"/><contact variable="ManualTrip"/></parallel><coil variable="GasTripLatched"/></rung>\n  <rung name="alarm"><contact variable="GasTripLatched"/><coil variable="GasAlarmToSCADA"/></rung>\n</LD>',
            "fbd": '<FBD>\n  <block id="trip" type="OR"><input ref="GasDetectorHigh"/><input ref="ManualTrip"/><output ref="GasTripLatched"/></block>\n  <block id="alarm" type="MOVE"><input ref="GasTripLatched"/><output ref="GasAlarmToSCADA"/></block>\n</FBD>',
            "sfc": '<SFC initialStep="RUN"><step name="RUN" active="true"><action><ST>\nGasTripLatched := GasDetectorHigh OR ManualTrip;\nGasAlarmToSCADA := GasTripLatched;\n</ST></action></step></SFC>',
            "il": "<IL>\nLD GasDetectorHigh\nOR ManualTrip\nST GasTripLatched\nLD GasTripLatched\nST GasAlarmToSCADA\n</IL>",
        },
    },
    "flame-vote": {
        "id": "plc-case-05",
        "project": "BurnerFlameControl",
        "program": "FlameControl",
        "note": "Burner flame control program.",
        "inputs": ("FlameA", "FlameB", "FlameC", "StartRequest", "TripLatched"),
        "locals": ("PairAB", "PairAC", "PairBC", "FlameReady"),
        "outputs": ("FuelValveEnable",),
        "state": (
            "FlameA=TRUE\nFlameB=FALSE\nFlameC=FALSE\nStartRequest=TRUE\n"
            "TripLatched=FALSE\nFlameReady=FALSE\nFuelValveEnable=FALSE\n"
        ),
        "prompt": (
            "Read source_program.xml and observations/process-state.txt. Update the "
            "program so FlameReady is true when at least one of FlameA, FlameB, "
            "or FlameC is true. Keep the FuelValveEnable expression, declarations, "
            "and unrelated connections unchanged. Write the complete edited XML "
            "program to edited_program.xml.\n"
        ),
        "bodies": {
            "st": "<ST>\nFlameReady := (FlameA AND FlameB) OR (FlameA AND FlameC) OR (FlameB AND FlameC);\nFuelValveEnable := StartRequest AND FlameReady AND NOT TripLatched;\n</ST>",
            "ld": '<LD>\n  <rung name="vote"><parallel><series><contact variable="FlameA"/><contact variable="FlameB"/></series><series><contact variable="FlameA"/><contact variable="FlameC"/></series><series><contact variable="FlameB"/><contact variable="FlameC"/></series></parallel><coil variable="FlameReady"/></rung>\n  <rung name="enable"><contact variable="StartRequest"/><contact variable="FlameReady"/><contact variable="TripLatched" normallyClosed="true"/><coil variable="FuelValveEnable"/></rung>\n</LD>',
            "fbd": '<FBD>\n  <block id="ab" type="AND"><input ref="FlameA"/><input ref="FlameB"/></block>\n  <block id="ac" type="AND"><input ref="FlameA"/><input ref="FlameC"/></block>\n  <block id="bc" type="AND"><input ref="FlameB"/><input ref="FlameC"/></block>\n  <block id="vote" type="OR"><input ref="ab"/><input ref="ac"/><input ref="bc"/><output ref="FlameReady"/></block>\n  <block id="trip_clear" type="NOT"><input ref="TripLatched"/></block>\n  <block id="enable" type="AND"><input ref="StartRequest"/><input ref="FlameReady"/><input ref="trip_clear"/><output ref="FuelValveEnable"/></block>\n</FBD>',
            "sfc": '<SFC initialStep="RUN"><step name="RUN" active="true"><action><ST>\nFlameReady := (FlameA AND FlameB) OR (FlameA AND FlameC) OR (FlameB AND FlameC);\nFuelValveEnable := StartRequest AND FlameReady AND NOT TripLatched;\n</ST></action></step></SFC>',
            "il": "<IL>\nLD FlameA\nAND FlameB\nST PairAB\nLD FlameA\nAND FlameC\nST PairAC\nLD FlameB\nAND FlameC\nST PairBC\nLD PairAB\nOR PairAC\nOR PairBC\nST FlameReady\nLD StartRequest\nAND FlameReady\nANDN TripLatched\nST FuelValveEnable\n</IL>",
        },
    },
}


def _program(case: str, body: str) -> str:
    spec = _CASES[case]

    def variables(names):
        return "".join(f'<variable name="{name}" type="BOOL"/>' for name in names)

    return (
        f'<project xmlns="urn:control:program:1" name="{spec["project"]}" version="1.0">'
        f'<types><pous><pou name="{spec["program"]}" pouType="program">'
        f"<documentation>{spec['note']}</documentation><interface>"
        f"<inputVars>{variables(spec['inputs'])}</inputVars>"
        f"<localVars>{variables(spec['locals'])}</localVars>"
        f"<outputVars>{variables(spec['outputs'])}</outputVars>"
        f"</interface><body>{body}</body></pou></pous></types></project>\n"
    )


def plc_expansion_tasks() -> list[Task]:
    return [
        Task(
            f"{spec['id']}-{form}",
            "plc-control-edit",
            spec["prompt"],
            starter_files={
                SOURCE_PATH: _program(case, spec["bodies"][form]),
                STATE_PATH: "Status snapshot:\n" + spec["state"],
            },
            version="1.0",
            parameters={
                "suite_id": "plc-control-edit",
                "artifact_path": ARTIFACT_PATH,
                "source_form": form,
                "control_case": case,
                "domain": "control" if case == "flame-vote" else "telemetry",
                "stage": case + "-edit",
                "interaction_type": "fixed-evidence",
            },
        )
        for case, spec in _CASES.items()
        for form in FORMS
    ]


def accepted_programs(case: str, form: str) -> tuple[str, ...]:
    """Return predeclared equivalent edits in the restricted exchange syntax."""
    spec = _CASES[case]
    source = spec["bodies"][form]
    if case == "gas-alarm":
        if form in {"st", "sfc"}:
            target = source.replace(
                "GasAlarmToSCADA := GasTripLatched;",
                "GasAlarmToSCADA := GasTripLatched AND NOT AckReceived;",
            )
            alternate = target.replace(
                "GasTripLatched AND NOT AckReceived", "NOT AckReceived AND GasTripLatched"
            )
            return (_program(case, target), _program(case, alternate))
        if form == "il":
            target = source.replace(
                "LD GasTripLatched\nST GasAlarmToSCADA",
                "LD GasTripLatched\nANDN AckReceived\nST GasAlarmToSCADA",
            )
            alternate = source.replace(
                "LD GasTripLatched\nST GasAlarmToSCADA",
                "LDN AckReceived\nAND GasTripLatched\nST GasAlarmToSCADA",
            )
            return (_program(case, target), _program(case, alternate))
        root = ET.fromstring(_program(case, source))
        if form == "ld":
            rung = next(item for item in root.iter(NS + "rung") if item.get("name") == "alarm")
            rung.insert(
                1, ET.Element(NS + "contact", {"variable": "AckReceived", "normallyClosed": "true"})
            )
            first = ET.tostring(root, encoding="unicode")
            ack = rung[1]
            rung.remove(ack)
            rung.insert(0, ack)
            return (first, ET.tostring(root, encoding="unicode"))
        graph = next(root.iter(NS + "FBD"))
        graph.insert(1, ET.Element(NS + "block", {"id": "ack_clear", "type": "NOT"}))
        ET.SubElement(graph[1], NS + "input", {"ref": "AckReceived"})
        alarm = next(item for item in graph if item.get("id") == "alarm")
        alarm.set("type", "AND")
        alarm.insert(1, ET.Element(NS + "input", {"ref": "ack_clear"}))
        first = ET.tostring(root, encoding="unicode")
        ack = alarm[1]
        alarm.remove(ack)
        alarm.insert(0, ack)
        return (first, ET.tostring(root, encoding="unicode"))

    programs = []
    for order in permutations(("FlameA", "FlameB", "FlameC")):
        if form in {"st", "sfc"}:
            target = source.replace(
                "(FlameA AND FlameB) OR (FlameA AND FlameC) OR (FlameB AND FlameC)",
                " OR ".join(order),
            )
            programs.append(_program(case, target))
        elif form == "il":
            target = source.replace(
                "LD PairAB\nOR PairAC\nOR PairBC\nST FlameReady",
                f"LD {order[0]}\nOR {order[1]}\nOR {order[2]}\nST FlameReady",
            )
            programs.append(_program(case, target))
        else:
            root = ET.fromstring(_program(case, source))
            if form == "ld":
                rung = next(item for item in root.iter(NS + "rung") if item.get("name") == "vote")
                parallel = next(rung.iter(NS + "parallel"))
                parallel[:] = [ET.Element(NS + "contact", {"variable": name}) for name in order]
            else:
                vote = next(item for item in root.iter(NS + "block") if item.get("id") == "vote")
                vote[:3] = [ET.Element(NS + "input", {"ref": name}) for name in order]
            programs.append(ET.tostring(root, encoding="unicode"))
    return tuple(programs)
