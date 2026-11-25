"""build-my-chart: the best-practices table holds best practices only, and steps run 1 to 14."""

from __future__ import annotations

import re
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "build-my-chart"
BEST_PRACTICES = SKILL_DIR / "best-practices.md"
SKILL = SKILL_DIR / "SKILL.md"
STRENGTHS = ("Classic", "Well supported", "Single source", "Taste")


def _table_rows() -> list[list[str]]:
    rows = []
    for line in BEST_PRACTICES.read_text(encoding="utf-8").splitlines():
        if re.match(r"\| (\d+[a-e]?\.|Notebook) ", line):
            rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def test_every_table_row_has_a_real_strength() -> None:
    rows = _table_rows()
    assert rows
    for row in rows:
        assert row[3].startswith(STRENGTHS), row[0]
        assert "not a best practice" not in row[3].lower(), row[0]


def test_arithmetic_and_library_rules_are_correctness_rules() -> None:
    text = BEST_PRACTICES.read_text(encoding="utf-8")
    assert "## Correctness rules (not best practices)" in text
    correctness = text.split("## Correctness rules (not best practices)", 1)[1]
    assert "recompute the measure for the selection" in correctness
    assert not any("recompute the measure for the selection" in row[1] for row in _table_rows())


def test_card_templates_never_pair_best_practice_with_not_a_best_practice() -> None:
    for path in (SKILL, SKILL_DIR / "examples.md"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"\s*(\*\*)?Best practice:", line):
                assert "not a best practice" not in line.lower(), (path.name, line)


def test_step_table_numbers_run_from_1_to_14() -> None:
    numbers = {int(re.match(r"(\d+)", row[0]).group(1)) for row in _table_rows() if row[0][0].isdigit()}
    assert min(numbers) == 1
    assert max(numbers) == 14
    assert "## Step 0" not in SKILL.read_text(encoding="utf-8")
