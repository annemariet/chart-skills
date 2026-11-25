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
    assert "keep the renderer already active; do not call `alt.renderers.enable`" in section and "interactive" in section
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
        "default renderer",
        "default altair renderer",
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


def test_png_checks_cover_scale_direction_and_clipping() -> None:
    section = _section(_text("SKILL.md"), "#### PNG checks")
    assert "must not be the palest" in section
    assert "clipped" in section.lower() and "autosize" in section
    assert "(#png-checks)" in _text("SKILL.md")


def test_strength_wordings_are_placeholders_with_a_filled_example() -> None:
    text = _text("best-practices.md")
    strength_rows = [line for line in text.splitlines() if line.startswith(("| Well supported |", "| Single source |"))]
    assert len(strength_rows) == 2
    for row in strength_rows:
        assert "<" in row and "…\"" not in row, row
    assert "Filled example (Single source" in text


def test_setup_cell_never_walks_above_the_working_directory() -> None:
    skill = _text("SKILL.md")
    setup = skill.split("**Setup cell (once, after step 1):**", 1)[1].split("```", 2)[1]
    assert "Path.cwd()" in setup
    assert ".parents" not in setup and "_repo_root" not in skill
    assert "Never look for files" in skill


def test_skill_never_tells_the_agent_to_enable_a_renderer() -> None:
    skill = _text("SKILL.md")
    assert skill.count("do not call `alt.renderers.enable`") == 2
    for name in FILES:
        for line in _text(name).splitlines():
            if "renderers.enable" in line:
                assert "do not call `alt.renderers.enable`" in line, (name, line)


def test_png_examples_create_the_folder_first() -> None:
    for name in ("SKILL.md", "examples.md"):
        text = _text(name)
        if 'chart_checks' in text:
            assert 'Path("chart_checks").mkdir(exist_ok=True)' in text, name
