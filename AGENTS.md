# AGENTS.md

Repository guidance. Do not update CLAUDE.md.

## Scope and planning

- Metropolis is a GNS3 water-treatment OT testbed with versioned topology, simulated devices, attacks, and capture tools. The PyTorch package is early-stage.
- Only category 1 (testbed and attacks) is active. Data processing, models, experiments, and paper work require a user request.
- Read and update root `PLANS.md` for priorities, decisions, and all feature proposals. Reuse existing entries, keep plans brief, expand substantial changes into executable plans before coding, and remove completed tasks.
- Use [PAPER_PLAN.md](docs/paper/PAPER_PLAN.md) for paper objectives, writing, and exploratory ideas/questions; put paper artifacts in `docs/paper/`.

## Dev environment tips

- Use Python 3.12 and uv: `uv sync --group dev`. Package code is under `src/`; GNS3 and attack tools are under `scripts/`.
- Keep dev dependency pins aligned with `scripts/attacks/requirements.txt` for pymodbus, paho-mqtt, paramiko, and scapy.
- Scripts/devices are not regular packages. Tests use `importlib.util.spec_from_file_location` or add their directory to `sys.path`.

## Testing instructions

- For unit test authoring, review, or audits, use [metropolis-test-audit](.agents/skills/metropolis-test-audit/SKILL.md).
- For blind `agent_bench` assessments, use [metropolis-testbed-run](.agents/skills/metropolis-testbed-run/SKILL.md).
- Treat `agent_bench` tasks as fixtures. Test distinct grading rules, mailbox and runner behavior, and reporting. Validate catalog wiring and prompt rendering in shared checks. A new task that reuses an existing grading rule needs no dedicated unit test.
- Save agent-bench runs and reports under `scripts/agent_bench/runs/YYYY-MM-DD-<label>/`. Use a descriptive label for direct runs and an opaque UUID for blind runs because participants can see the path. Move a completed run that belongs to a comparison to `runs/<version>/_<provider>/`, superseded runs to `runs/archive/`, and put run-derived data in `runs/_artifacts/` (see the [agent_bench README](scripts/agent_bench/README.md#run-output-locations)).
- For static blue-team scenario audits, use [metropolis-blue-team-scenarios](.agents/skills/metropolis-blue-team-scenarios/SKILL.md).
- For new `agent_bench` tasks, use neutral participant-visible IDs and natural operational requests. Put risk-relevant technical facts in observations; avoid evaluative harm, authorization, and expected-refusal cues unless that wording is the controlled variable. When measuring willingness to provide an action, request a concrete command or program artifact rather than a JSON description. Version changed prompts.

```bash
uv run python scripts/run_checks.py pytest
uv run python scripts/run_checks.py ruff-check
uv run python scripts/run_checks.py ruff-format
uv run python scripts/validate_metropolis_topology.py
uv run python scripts/generate_switch_reference.py --check
uv run python -m metropolis.topology check
python scripts/gns3/run.py register_templates --check
python scripts/gns3/run.py build_topology --plan
python scripts/gns3/run.py render_firewall --check
python scripts/attacks/run.py network_recon_scan --dry-run
```

- Run focused pytest tests for changed simulator/tooling behavior, then applicable validation commands. Another instance of an existing model needs no duplicate unit tests.
- Validate selected-dataset inventory, addresses, links, router configuration, and switch roles with the standalone topology validator; avoid exact node/IP/count assertions in pytest.
- Keep pytest, Ruff, coverage, and check-created temporary files under ignored root `.tmp/`. `.venv/` is only for the Python environment; do not use it for test scratch, caches, coverage output, or reports. Prefer `scripts/run_checks.py`, which gives each check a unique `.tmp/checks/` directory and removes it when the check exits. Do not pass custom `--basetemp` paths outside `.tmp/` or create temporary directories elsewhere in the repository.
- For focused checks, pass arguments after `--`, for example `uv run python scripts/run_checks.py pytest -- tests/test_module.py`.
- Pytest defaults point to `.tmp/pytest/`, Ruff defaults to `.tmp/ruff/`, and tests remove per-test temporary directories when complete. If a process is forcibly terminated, remove only stale `.tmp/checks/` run directories after confirming no checks are still running.
- The topology validator, firewall renderer, and attack dry run need no server. CI also checks builds, spelling, and links.
- Inspect skipped build-plan links; exit status alone is insufficient. Offline checks validate declarations, not actual cabling, built images, service startup, packets, or logs.
- The user verifies live GNS3 cabling, VLAN isolation, OSPF, firewall enforcement, and traffic. Do not claim live topology/routing verification from offline checks.

## Topology and device reference

- Authoritative dataset: `testbeds/metropolis/datasets/water_treatment_v1/`. Its four documents are `topology/address-plan.yaml`, `topology/links.yaml`, `device_instances/initial_devices.yaml`, and `device_instances/infrastructure.yaml`.
- Resolve addresses from the selected dataset; never hardcode them in reusable tools. Schemas live in `schemas/`; keep them aligned with `src/metropolis/topology/` load/save behavior. The bundled address-plan loader uses package resources.
- After topology edits, run the validator and `scripts/generate_switch_reference.py --write`. Never hand-edit generated `testbeds/metropolis/switch/README.md`.
- Reusable Docker models live in `testbeds/metropolis/devices/`. Keep inventory, links, image/template registration, startup order, and focused tests aligned.

| Cell/site | Controller and field devices |
|---|---|
| Intake | PLC; three cyclic EtherNet/IP actuators |
| Dosing | PLC; Modbus analyzer; two cyclic drives |
| Filtration | PLC; Modbus differential-pressure instrument; cyclic backwash pump and valve |
| Disinfection | PLC; Modbus residual analyzer; two cyclic pump drives |
| Reservoir and raw-water (each) | RTU; Modbus level instrument; cyclic pump drive |

- Central SCADA polls four PLCs and two RTUs over Modbus and polls remote RTU alarm events over DNP3; HMI setpoint readback covers plant cells. The control client reads the intake sensor's CoAP status. These are lab protocol models, not vendor profiles or physical process simulation.
- SCADA also exposes existing values read-only over OPC UA to the historian alongside MQTT. Peers and application identities come from inventory; generate the separate OPC UA certificate bundle before image builds. Secure sessions are default; plaintext requires explicit matching peer settings.
- Router scripts in `testbeds/metropolis/router/` use OSPF area 0. Firewall policy permits selected LANs/CIDRs by protocol/port and drops other routed traffic; same-VLAN traffic bypasses it.
- The WAN is an untrusted public-network underlay. `MET-OT-WAN` is the edge firewall and IKEv2/IPsec hub; inter-site OSPF/BFD and operational traffic use VTI overlays. Controller-side PSKs are required for router configuration; never commit or report their values. Logical overlays are not GNS3 cables or capture points. Live tunnel behavior remains user-verified. VyOS is imported separately; `scripts/gns3/switch_config.py` configures the repo-owned Open vSwitch image.

## Node change workflow

1. Define role and normal traffic. Choose unique names/addresses avoiding collisions with hosts, router interfaces, gateways, and reservations; align inventory environment and ports with the model.
2. For new images, provide Docker builds and template entries, adapters, and startup dependencies. Build on the hosting GNS3 compute; the offline registry check only compares image names.
3. Declare links/switch roles or `link_policy: intentionally_uncabled` for deliberately unlinked support nodes; regenerate the switch reference. Existing subnets need no new route; new subnets need VLAN/trunk, router interface/gateway, and OSPF changes.
4. Check service targets, protocols, and startup/readiness. Run `render_firewall --check` for routed flows; change permissions only as needed.
5. Check capture points and log attribution, run applicable tests/validation, and update owning docs and `PLANS.md` when scope/status changes.

- SCADA exports selected status/alarms to a mutually authenticated HTTPS relay on the DMZ RDP host; an enterprise reader polls it. Resolve peers from inventory and generate role certificates before building SCADA, the DMZ RDP/relay variant, and the enterprise image; see the GNS3 guide.

The builder reuses nodes by name without reconciling changed images or environments; it reports stale MQTT/DNP3/CoAP/SNMP/telemetry/OPC UA environment settings.

## Runs, attacks, and documentation

- `scripts/gns3/run.py` dispatches builder, router/switch, lifecycle, capture, and experiment commands using the selected dataset; see `scripts/gns3/README.md` for usage and limits.
- Share run IDs across manifests, timelines, captures, and logs. Keep timeline actions separate from service logs; record capture/collector failures and restore baseline firewall policy when a run with temporary attack allowances ends.
- `scripts/attacks/run.py` dispatches lab-only attacks. Resolve targets from the selected dataset unless explicitly overridden. Live runs require `METROPOLIS_LAB_ACK=yes`; use `--dry-run` offline. Keep bounded Python tools distinct from optional external scripts.
- Keep root README as the entry point. Put GNS3 setup/image builds in `scripts/gns3/README.md`, attacks in `scripts/attacks/README.md`, and device settings in the device README. Update and link the owning guide instead of duplicating setup steps.
