"""Every folder under skills/ must pass the agentskills validator (skills-ref package)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "skill_dir",
    sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file()),
    ids=lambda p: p.name,
)
def test_skill_passes_agentskills_validate(skill_dir: Path) -> None:
    subprocess.run(
        [sys.executable, "-m", "skills_ref.cli", "validate", str(skill_dir)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )