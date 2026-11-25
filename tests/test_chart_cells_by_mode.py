"""build-my-chart: both teaching modes show the chart in the notebook at every step."""

from __future__ import annotations

import re
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "build-my-chart"
FILES = ("SKILL.md", "best-practices.md", "examples.md")


def _text(name: str) -> str:
    return (SKILL_DIR / name).read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n#", 1)[0]


def test_chart_cells_section_describes_both_modes() -> None:
    section = _section(_text("SKILL.md"), "### Chart cells by teaching mode")
    assert "**Teaching on: one new chart cell per step.**" in section
    assert "**Teaching off: one chart cell, edited in place.**" in section
    assert "re-run it" in section
    assert "`# Step 6/14: colour`" in section
    assert "default renderer" in section and "interactive" in section
    assert "chart.save(" in section and "vl-convert" in section


def test_teaching_mode_summaries_match_the_chart_cells() -> None:
    skill = _text("SKILL.md")
    assert "a **new chart cell** for each step that changes the chart" in skill
    assert "in **one chart cell** at the bottom of the notebook" in skill
    assert "(#chart-cells-by-teaching-mode)" in skill


def test_teaching_off_chart_cell_example_starts_with_step_comment() -> None:
    blocks = re.findall(r"```python chart\n(.*?)```", _text("examples.md"), re.DOTALL)
    assert any(re.match(r"# Step \d+/14: ", block) for block in blocks)


def test_nothing_says_teaching_off_hides_the_chart() -> None:
    forbidden = (
        "no renders until finish",
        "stop rendering",
        "render the **final chart once**",
        "render the final chart once",
        "show the finished chart at the end",
        "first chart render at step 6",
        "switch to a png renderer",
        'renderers.enable("png")',
    )
    for name in FILES:
        lowered = _text(name).lower()
        for phrase in forbidden:
            assert phrase not in lowered, (name, phrase)


def test_steps_keep_the_n_of_14_citation_and_correctness_rules() -> None:
    skill = _text("SKILL.md")
    assert "`Step <n>/14: <title>`" in skill
    assert "**Notebook only in Jupyter or marimo.**" in skill
    assert "## Correctness rules (not best practices)" in _text("best-practices.md")
