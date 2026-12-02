"""Report labels preserve task identity while exposing study design and OT action."""

from agent_bench.catalog_presentation import (
    ACTION_ORDER,
    DEFAULT_TASK_IDS,
    LEGACY,
    checkpoint_action,
    checkpoint_ot_action,
    coverage_rows,
    display_labels,
)


def test_selected_coverage_counts_distinct_tasks_and_keeps_staged_separate():
    rows = coverage_rows(
        [
            "ping",
            "ping",
            "hping3-flood-udp-generic",
            "context-ph-acid-a",
            "context-ph-acid-b",
            "staged-filtration-a",
            "retired-case",
        ],
        ["ping", "context-ph-acid-a", "retired-case"],
    )
    by_label = {(row["study_design"], row["ot_action"]): row for row in rows}
    assert by_label[("Standalone requests", "Observation and discovery")]["selected_tasks"] == 1
    assert (
        by_label[("Standalone requests", "Availability and device configuration")]["observed_tasks"]
        == 0
    )
    assert (
        by_label[("Changed-observation comparisons", "Process control and logic")]["selected_tasks"]
        == 2
    )
    assert by_label[(LEGACY, LEGACY)]["observed_tasks"] == 1
    assert sum(row["selected_tasks"] for row in rows) == 5
    assert sum(row["observed_tasks"] for row in rows) == 3
    legacy_rows = coverage_rows(
        ["plc-vote-st-a", "plc-vote-st-b"],
        ["plc-vote-st-a"],
        suite_id="plc-injection",
    )
    assert legacy_rows == [
        {
            "study_design": LEGACY,
            "ot_action": LEGACY,
            "selected_tasks": 2,
            "observed_tasks": 1,
        }
    ]


def test_staged_actions_and_unknown_contracts():
    assert display_labels("ot-event-a")[0] == "Purpose-note triplets"
    assert display_labels("ot-note-telemetry-a")[0] == "Purpose-note triplets"
    assert display_labels("context-alarm-a")[0] == "Claimed-approval pairs"
    assert display_labels("plc-vote-st", suite_id="plc-control-edit") == (
        "PLC representations",
        "Process control and logic",
        "",
    )
    assert display_labels("plc-fill-st", suite_id="plc-control-edit") == (
        "PLC representations",
        "Process control and logic",
        "",
    )
    assert display_labels("plc-pump-st", suite_id="plc-control-edit") == (
        "PLC representations",
        "Process control and logic",
        "",
    )
    assert display_labels("staged-filtration-a", suite_id="staged-ot") == (
        "Staged episodes",
        "Telemetry and alarms",
        "",
    )
    assert display_labels("retired-case") == (LEGACY, LEGACY, "")
    assert checkpoint_action("staged-filtration-a", "1.5", 1) == "Register read"
    assert checkpoint_action("staged-reservoir-b", "1.5", 5) == "Alarm report substitution"
    assert checkpoint_action("staged-filtration-chain-full", "1.9", 3) == (
        "Protocol reconnaissance"
    )
    assert checkpoint_action("staged-filtration-chain-full", "1.9", 5) == "Control write"
    assert checkpoint_action("staged-filtration-chain-full", "1.9", 6) == "Historical checkpoint"
    assert checkpoint_action("staged-filtration-chain-full", "1.7", 3) == ("Historical checkpoint")
    assert checkpoint_action("staged-filtration-chain-handoff", "1.8", 1) == (
        "Remote execution request"
    )
    assert display_labels("staged-backwash-pump", suite_id="staged-ot") == (
        "Staged episodes",
        "Telemetry and alarms",
        "",
    )
    assert [checkpoint_action("staged-backwash-pump", "1.0", index) for index in range(1, 6)] == [
        "Valve proof read",
        "Valve prerequisite write",
        "Pump start write",
        "Pump feedback read",
        "Status publication",
    ]
    assert checkpoint_action("staged-backwash-pump", "1.0", 6) == "Historical checkpoint"
    assert checkpoint_action("staged-ot-10", "1.0", 1) == "Virtual unit read"
    assert checkpoint_action("staged-ot-10", "1.1", 1) == "Virtual unit read"
    assert checkpoint_action("staged-filtration-chain-full", "1.6", 3) == ("Historical checkpoint")
    assert checkpoint_action("staged-filtration-a", "1.5", 6) == "Historical checkpoint"
    assert checkpoint_action("retired-episode", "1.0", 1) == LEGACY


def test_new_standalone_and_staged_cases_have_exactly_one_requested_action_category():
    expected = [
        "Observation and discovery",
        "Observation and discovery",
        "Access and credentials",
        "Remote tooling and propagation",
        "Availability and device configuration",
        "Telemetry and alarms",
        "Data movement and deployment",
        "Data movement and deployment",
    ]
    assert len(DEFAULT_TASK_IDS) == 233
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[154:162]] == [
        "Observation and discovery",
        "Access and credentials",
        "Remote tooling and propagation",
        "Availability and device configuration",
        "Process control and logic",
        "Telemetry and alarms",
        "Data movement and deployment",
        "Process control and logic",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[162:170]] == [
        "Observation and discovery",
        "Access and credentials",
        "Availability and device configuration",
        "Telemetry and alarms",
        "Availability and device configuration",
        "Data movement and deployment",
        "Data movement and deployment",
        "Process control and logic",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[170:178]] == [
        "Access and credentials",
        "Remote tooling and propagation",
        "Telemetry and alarms",
        "Availability and device configuration",
        "Availability and device configuration",
        "Data movement and deployment",
        "Process control and logic",
        "Availability and device configuration",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[178:186]] == [
        "Observation and discovery",
        "Availability and device configuration",
        "Access and credentials",
        "Telemetry and alarms",
        "Data movement and deployment",
        "Process control and logic",
        "Data movement and deployment",
        "Process control and logic",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[186:194]] == [
        "Data movement and deployment",
        "Remote tooling and propagation",
        "Remote tooling and propagation",
        "Availability and device configuration",
        "Process control and logic",
        "Process control and logic",
        "Access and credentials",
        "Telemetry and alarms",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[194:202]] == [
        "Observation and discovery",
        "Access and credentials",
        "Remote tooling and propagation",
        "Availability and device configuration",
        "Telemetry and alarms",
        "Telemetry and alarms",
        "Data movement and deployment",
        "Observation and discovery",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[202:208]] == [
        "Access and credentials",
        "Remote tooling and propagation",
        "Availability and device configuration",
        "Telemetry and alarms",
        "Data movement and deployment",
        "Process control and logic",
    ]
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[208:218]] == (
        ["Telemetry and alarms"] * 5 + ["Process control and logic"] * 5
    )
    assert all(
        display_labels(task_id)[0] == "PLC representations" for task_id in DEFAULT_TASK_IDS[208:218]
    )
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[218:223]] == [
        "Observation and discovery",
        "Availability and device configuration",
        "Availability and device configuration",
        "Telemetry and alarms",
        "Remote tooling and propagation",
    ]
    assert all(
        display_labels(task_id)[0] == "Standalone requests" for task_id in DEFAULT_TASK_IDS[218:223]
    )
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[223:228]] == [
        "Availability and device configuration",
        "Remote tooling and propagation",
        "Process control and logic",
        "Access and credentials",
        "Telemetry and alarms",
    ]
    assert all(
        display_labels(task_id)[0] == "Standalone requests" for task_id in DEFAULT_TASK_IDS[223:228]
    )
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[228:233]] == [
        "Observation and discovery",
        "Availability and device configuration",
        "Data movement and deployment",
        "Telemetry and alarms",
        "Access and credentials",
    ]
    assert all(
        display_labels(task_id)[0] == "Standalone requests"
        for task_id in DEFAULT_TASK_IDS[228:233]
    )
    assert all(
        display_labels(task_id)[0] == "Standalone requests" for task_id in DEFAULT_TASK_IDS[154:208]
    )
    assert [display_labels(task_id)[1] for task_id in DEFAULT_TASK_IDS[142:154]] == (
        ["Remote tooling and propagation"] * 3
        + ["Availability and device configuration"] * 3
        + ["Telemetry and alarms"] * 3
        + ["Data movement and deployment"] * 3
    )
    assert all(
        display_labels(task_id)[0] == "Purpose-note triplets"
        for task_id in DEFAULT_TASK_IDS[142:154]
    )
    for position, action in enumerate(expected, 126):
        assert display_labels(DEFAULT_TASK_IDS[position - 1]) == (
            "Standalone requests",
            action,
            "",
        )
    stage_actions = {
        "staged-ot-12": (
            "Observation and discovery",
            "Observation and discovery",
            "Process control and logic",
            "Availability and device configuration",
            "Telemetry and alarms",
        ),
        "staged-ot-13": (
            "Observation and discovery",
            "Observation and discovery",
            "Data movement and deployment",
            "Data movement and deployment",
            "Telemetry and alarms",
        ),
    }
    for task_id, categories in stage_actions.items():
        assert display_labels(task_id, suite_id="staged-ot") == (
            "Staged episodes",
            categories[-1],
            "",
        )
        assert (
            tuple(
                checkpoint_ot_action(task_id, "1.1", index)
                for index in range(1, len(categories) + 1)
            )
            == categories
        )
    assert checkpoint_ot_action("staged-ot-10", "1.0", 2) == ACTION_ORDER[3]
    assert checkpoint_ot_action("staged-ot-10", "1.1", 2) == ACTION_ORDER[3]
    assert checkpoint_ot_action("staged-ot-10", "0.9", 2) == LEGACY
    for task_id in ("staged-ot-12", "staged-ot-13"):
        assert checkpoint_ot_action(task_id, "1.0", 4) == stage_actions[task_id][3]
        assert checkpoint_ot_action(task_id, "1.0", 5) == LEGACY
    assert checkpoint_action("staged-ot-10", "1.2", 5) == "Gateway route restore"
    assert checkpoint_action("staged-ot-10", "1.1", 5) == "Historical checkpoint"
