"""Safe quality-check runner: fixed tools only, never model-generated shell commands."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

ALLOWED_CHECKS: dict[str, tuple[str, ...]] = {
    "ruff": ("ruff", "check", "."),
    "mypy": ("mypy", "src"),
    "pytest": ("pytest", "-q"),
}


@dataclass(frozen=True)
class CheckResult:
    name: str
    available: bool
    returncode: int | None
    output: str


def run_quality_checks(
    project_dir: Path,
    checks: tuple[str, ...] = ("ruff", "pytest"),
) -> list[CheckResult]:
    """Run selected allowlisted tools in project_dir without invoking a shell."""
    root = project_dir.expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)

    results: list[CheckResult] = []
    for name in checks:
        if name not in ALLOWED_CHECKS:
            raise ValueError(f"Check is not allowlisted: {name}")
        command = ALLOWED_CHECKS[name]
        if shutil.which(command[0]) is None:
            results.append(CheckResult(name, False, None, f"{command[0]} is not installed"))
            continue
        completed = subprocess.run(
            command,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        output = (completed.stdout + completed.stderr).strip()
        results.append(CheckResult(name, True, completed.returncode, output))
    return results
