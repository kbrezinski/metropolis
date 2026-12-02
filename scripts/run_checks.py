"""Run pytest or Ruff with temporary artifacts isolated under the repository's .tmp/."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEMP_ROOT = REPOSITORY_ROOT / ".tmp"
CHECK_ROOT = TEMP_ROOT / "checks"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project",
        choices=("root", "agent-bench"),
        default="root",
        help="pytest project to run (default: root)",
    )
    parser.add_argument(
        "check", choices=("pytest", "ruff-check", "ruff-format"), help="check to run"
    )
    parser.add_argument(
        "args", nargs=argparse.REMAINDER, help="arguments passed to the check"
    )
    args = parser.parse_args()
    if args.args[:1] == ["--"]:
        args.args = args.args[1:]
    if args.project == "agent-bench" and args.check != "pytest":
        parser.error("--project agent-bench is only supported for pytest")
    return args


def command_for(check: str, work_dir: Path, extra_args: list[str]) -> list[str]:
    if check == "pytest":
        return [
            sys.executable,
            "-m",
            "pytest",
            f"--basetemp={work_dir}",
            "-p",
            "no:cacheprovider",
            *extra_args,
        ]

    if check == "ruff-check":
        return [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--no-cache",
            *(extra_args or ["."]),
        ]

    return [
        sys.executable,
        "-m",
        "ruff",
        "format",
        "--no-cache",
        *(extra_args or ["."]),
    ]


def main() -> int:
    args = parse_args()
    project_root = (
        REPOSITORY_ROOT / "scripts" / "agent_bench"
        if args.project == "agent-bench"
        else REPOSITORY_ROOT
    )

    CHECK_ROOT.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(
            prefix=f"{args.check}-", dir=CHECK_ROOT
        ) as raw_work_dir:
            work_dir = Path(raw_work_dir)
            environment = os.environ.copy()
            for variable in ("TMP", "TEMP", "TMPDIR"):
                environment[variable] = str(work_dir)
            environment["PYTHONDONTWRITEBYTECODE"] = "1"

            command = command_for(args.check, work_dir, args.args)
            return subprocess.run(
                command, cwd=project_root, env=environment, check=False
            ).returncode
    except KeyboardInterrupt:
        return 130
    finally:
        try:
            CHECK_ROOT.rmdir()
        except OSError:
            pass
        try:
            TEMP_ROOT.rmdir()
        except OSError:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
