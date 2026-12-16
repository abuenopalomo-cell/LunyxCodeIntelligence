from pathlib import Path

import pytest

from lunyx_code_intelligence.validation import run_quality_checks


def test_unknown_check_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        run_quality_checks(tmp_path, ("arbitrary-shell-command",))


def test_nonexistent_project_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(NotADirectoryError):
        run_quality_checks(tmp_path / "missing")
