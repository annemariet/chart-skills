"""build-my-chart: both teaching modes show the chart in the notebook at every step."""

from __future__ import annotations

import io
import re
import tokenize
import warnings
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "build-my-chart"
FILES = ("SKILL.md", "best-practices.md", "examples.md")


def _text(name: str) -> str:
    return (SKILL_DIR / name).read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n#", 1)[0]


def test_chart_cells_section_describes_both_modes() -> None:
    section = _section(_text("SKILL.md"), "### Chart cells by teaching mode")
    assert "**Teaching on: one new chart cell per step.**" in section
    assert "**Teaching off: building-block cells, and only the last cell renders.**" in section
    assert "re-run the last cell" in section
    assert "`# Step 6/14: colour`" in section
    assert "keep the renderer already active; do not call `alt.renderers.enable`" in section and "interactive" in section
    assert "chart.save(" in section and "vl-convert" in section


def test_teaching_mode_summaries_match_the_chart_cells() -> None:
    skill = _text("SKILL.md")
    assert "a **new chart cell** for each step that changes the chart" in skill
    assert "in **building-block cells** that never display or save, and **one last cell**, always the last cell of the notebook" in skill
    assert "(#chart-cells-by-teaching-mode)" in skill


def test_teaching_off_chart_cell_example_starts_with_step_comment() -> None:
    blocks = re.findall(r"```python chart\n(.*?)```", _text("examples.md"), re.DOTALL)
    assert any(re.search(r"^# Step \d+/14: ", block, re.MULTILINE) for block in blocks)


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
    saves = 0
    for name in ("SKILL.md", "examples.md"):
        for block in re.findall(r"```python[^\n]*\n(.*?)```", _text(name), re.DOTALL):
            lines = block.splitlines()
            save_lines = [i for i, line in enumerate(lines) if "chart.save(" in line and "chart_checks" in line]
            if not save_lines:
                continue
            saves += 1
            mkdir_lines = [i for i, line in enumerate(lines) if 'Path("chart_checks").mkdir(exist_ok=True)' in line]
            assert mkdir_lines and mkdir_lines[0] < save_lines[0], (name, block)
    assert saves >= 1



def _teaching_off_example() -> str:
    section = _text("examples.md").split("### Chart cells in the notebook", 1)[1].split("\n## ", 1)[0]
    blocks = re.findall(r"```python chart\n(.*?)```", section, re.DOTALL)
    assert len(blocks) == 1, "the teaching-off example is one block of notebook cells"
    return blocks[0]


def _teaching_off_cells() -> list[list[str]]:
    """The example's notebook cells: each starts at a `# %%` marker line (not part of the cell)."""
    cells: list[list[str]] = []
    for line in _teaching_off_example().splitlines():
        if line.startswith("# %%"):
            cells.append([])
        elif cells:
            cells[-1].append(line)
        else:
            assert not line.strip(), "every line of the example belongs to a `# %%` cell"
    return [[line for line in cell if line.strip()] for cell in cells]


def _displays_or_saves(code: str) -> bool:
    import ast

    tree = ast.parse(code)
    bare_expressions = [node for node in tree.body if isinstance(node, ast.Expr)]
    return bool(bare_expressions) or ".save(" in code or "display(" in code


def test_teaching_off_example_has_building_blocks_and_one_rendering_last_cell() -> None:
    cells = _teaching_off_cells()
    assert len(cells) >= 2, "at least one building-block cell and the last cell"
    *blocks, last = cells
    for block in blocks:
        code = "\n".join(block)
        assert "alt.Chart(" in code or "transform" in code, code  # it builds part of the chart
        assert not _displays_or_saves(code), "a building-block cell never displays or saves"
        assert not re.match(r"# Step \d+/14: ", block[0]), "only the last cell names the step"
    assert re.match(r"# Step \d+/14: ", last[0]), "the last cell's first line names the step"
    assert last[-1] == "chart", "the last cell ends by displaying the chart"
    code = "\n".join(last)
    assert 'mkdir(exist_ok=True)' in code and "chart.save(" in code and "scale_factor=1" in code
    assert "png_width" in code and "900" in code
    assert "renderers.enable" not in _teaching_off_example()
    assert sum("chart.save(" in "\n".join(cell) for cell in cells) == 1


def test_teaching_off_example_runs_and_fits_the_width_budget(tmp_path, monkeypatch) -> None:
    import altair as alt
    import pandas as pd

    monkeypatch.chdir(tmp_path)
    df = pd.DataFrame(
        {"category": ["east", "east", "west"], "level": ["low", "mid", "low"], "value": [12.0, 18.0, 9.0]}
    )
    namespace = {"alt": alt, "df": df}
    for cell in _teaching_off_cells():  # run the cells in notebook order
        exec("\n".join(cell), namespace)  # noqa: S102
    png = tmp_path / "chart_checks" / "step-07.png"
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert namespace["png_width"] == int.from_bytes(png.read_bytes()[16:20], "big")
    assert 0 < namespace["png_width"] <= 900


def _teaching_off_rule_bullets() -> list[str]:
    section = _section(_text("SKILL.md"), "### Chart cells by teaching mode")
    off = section.split("- **Teaching off:", 1)[1].split("\n- **Both modes:**", 1)[0]
    return [line.strip() for line in off.splitlines() if line.startswith("  - ")]


def test_teaching_off_rules_building_blocks_edit_in_place_only_last_cell_renders() -> None:
    bullets = _teaching_off_rule_bullets()
    heads = [re.match(r"- \*\*(.+?)\*\*", bullet).group(1) for bullet in bullets[:4]]
    assert heads == ["Building-block cells.", "Edit in place.", "Only the last cell renders.", "Re-run, never stack."]
    building, in_place, last, rerun = bullets[:4]
    assert "**never displays a chart and never saves anything**" in building
    assert "Never delete it and insert a new one" in in_place and "never add a new version of it below" in in_place
    assert "**displays**" in last and "**PNG self-check save**" in last and "width check" in last
    assert "`# Step 6/14: colour`" in last and "Never put the PNG save in another cell" in last
    assert "re-run the building-block cells you edited, then re-run the last cell" in rerun
    assert "**Never stack rendered versions**" in rerun
    joined = " ".join(bullets)
    assert "must not display or save a chart" in joined and "never by a side chart" in joined
    assert "defined once, in a building-block cell, and `add_params` goes on its owner sub-chart only" in joined
    for name in FILES:
        text = _text(name)
        for old in ("Never split the chart", "exactly one chart cell", "whole chart definition", "the one chart cell"):
            assert old not in text, (name, old)
    finish_off = _text("SKILL.md").split("## Finish", 1)[1].split("**Teaching off:**", 1)[1].split("\n\n", 2)[1]
    assert "`# Final chart` in place" in finish_off and "Do not add a new chart cell" in finish_off
    assert "then the last cell" in finish_off


def test_teaching_on_is_unchanged() -> None:
    section = _section(_text("SKILL.md"), "### Chart cells by teaching mode")
    assert (
        "- **Teaching on: one new chart cell per step.** Each step that changes the chart ends its section with a "
        "**new** code cell that displays the chart as it stands after that step (e.g. `chart` as the cell's last "
        "line). Earlier chart cells stay as they are, so scrolling up shows how the chart grew."
    ) in section
    assert "Teaching on: a **new** chart cell per step." in _text("SKILL.md")
    assert "- Show the chart at every step. Teaching on: a new chart cell per step.\n" in _text("best-practices.md")


def test_width_budget_applies_to_both_modes_and_is_checked_in_pixels() -> None:
    skill = _text("SKILL.md")
    budget = _section(skill, "#### Width budget")
    assert "900 px" in budget and "legend" in budget.lower() and "autosize" in budget
    assert "[16:20]" in budget and "scale factor" in budget
    assert "(#width-budget)" in _section(skill, "#### PNG checks")
    assert skill.count("(#width-budget)") >= 3


def test_step_placeholders_are_written_step_n_of_14() -> None:
    skill = _text("SKILL.md")
    assert "step <n>" not in skill and "step n>" not in skill and "`## Step n`" not in skill
    assert "`Code: notebook, Step <n>/14`" in skill


def _mid_switch_on_to_off() -> str:
    paragraph = next(line for line in _text("SKILL.md").splitlines() if line.startswith("**Mid-switch:**"))
    return paragraph.split("on → off:", 1)[1]


def test_switch_to_teaching_off_keeps_earlier_chart_cells_as_the_only_exception() -> None:
    on_to_off = _mid_switch_on_to_off()
    assert "chart cells written before the switch stay as they are" in on_to_off
    assert "only that last cell displays or saves a chart" in on_to_off
    assert "keep what is already in the notebook" not in on_to_off
    # Every statement of the "cells above it" rule carries the switch exception, in each file that has one.
    stated = 0
    for name in FILES:
        for line in _text(name).splitlines():
            lowered = line.lower()
            if "above it" in lowered and ("must not display or save" in lowered or "do not display or save" in lowered):
                stated += 1
                assert "written before a switch from teaching on" in line, (name, line)
            if name == "best-practices.md" and "the only cell that renders" in lowered:
                stated += 1
                assert "written before a switch from teaching on" in line, (name, line)
    assert stated == 3


def test_correctness_rules_cite_step_n_of_14() -> None:
    text = _text("best-practices.md")
    correctness = text.split("## Correctness rules (not best practices)", 1)[1].split("\n## ", 1)[0]
    bullets = [line for line in correctness.splitlines() if line.startswith("- **")]
    assert len(bullets) >= 4
    for bullet in bullets:
        assert re.match(r"- \*\*Step \d+/14, ", bullet), bullet


def test_width_budget_says_900_px_is_a_heuristic() -> None:
    budget = _section(_text("SKILL.md"), "#### Width budget")
    first = budget.strip().splitlines()[0]
    assert "about 900 px wide (a heuristic: padding and screen width vary)" in first


def _linked_views_example() -> str:
    blocks = re.findall(r"```python chart\n(.*?)```", _text("SKILL.md"), re.DOTALL)
    matches = [block for block in blocks if "# Linked views:" in block]
    assert len(matches) == 1
    return matches[0]


def _demo_df():
    import pandas as pd

    return pd.DataFrame(
        {
            "category": ["east", "west", "north", "east"],
            "group": ["a", "b", "a", "b"],
            "level": [1, 2, 3, 1],
            "value": [12.0, 9.0, 4.0, 7.0],
            "n": [3, 5, 2, 4],
        }
    )


def test_composed_example_owns_each_named_selection_once_and_emits_no_user_warning() -> None:
    import warnings

    import altair as alt

    code = _linked_views_example()
    assert 'alt.selection_interval(encodings=["x"], name="brush")' in code
    assert code.count(".add_params(brush)") == 1
    namespace = {"alt": alt, "df": _demo_df()}
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any UserWarning (e.g. altair#3891 deduplication) fails the test
        exec(code, namespace)  # noqa: S102
        for name in ("layered", "side", "linked"):
            namespace[name].to_dict()


def test_selection_on_a_composition_warns_so_the_rule_is_needed() -> None:
    import altair as alt
    import pytest

    df = _demo_df()
    brush = alt.selection_interval(encodings=["x"], name="brush")
    points = alt.Chart(df).mark_point().encode(x="value:Q", y="n:Q")
    bars = alt.Chart(df).mark_bar().encode(x="sum(value):Q", y="category:N").transform_filter(brush)
    with pytest.warns(UserWarning, match="deduplicated selection parameter"):
        (points | bars).add_params(brush).to_dict()


def _selection_calls(text: str) -> list[str]:
    """Argument text of every alt.selection_point/interval call, including calls split over lines.

    Uses tokenize, so parentheses inside string literals are ignored; unbalanced parentheses fail
    with a clear message instead of an IndexError.
    """
    lines = text.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))

    def at(position: tuple[int, int]) -> int:
        return offsets[position[0] - 1] + position[1]

    tokens = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            tokens.append(token)
    except (tokenize.TokenError, IndentationError) as error:
        raise AssertionError(f"unbalanced parentheses or bad Python in snippet: {error}") from None
    calls = []
    for i in range(len(tokens) - 3):
        names = [token.string for token in tokens[i : i + 4]]
        if names[:2] != ["alt", "."] or names[2] not in ("selection_point", "selection_interval") or names[3] != "(":
            continue
        depth, start = 0, at(tokens[i + 3].end)
        for token in tokens[i + 3 :]:
            if token.type == tokenize.OP and token.string in "([{":
                depth += 1
            elif token.type == tokenize.OP and token.string in ")]}":
                depth -= 1
                if depth == 0:
                    calls.append(text[start : at(token.start)])
                    break
        else:
            raise AssertionError(f"unbalanced parentheses after {names[2]} at line {tokens[i].start[0]}")
    return calls


def test_selection_calls_are_found_across_lines() -> None:
    text = 'a = alt.selection_point(\n    fields=["k"],\n    name="a",\n)\nb = alt.selection_interval(encodings=["x"])\n'
    assert _selection_calls(text) == ['\n    fields=["k"],\n    name="a",\n', 'encodings=["x"]']


def test_selection_calls_ignore_parens_in_strings() -> None:
    text = 'a = alt.selection_point(name="a (", bind=alt.binding_select(options=[")"]))\n'
    assert _selection_calls(text) == ['name="a (", bind=alt.binding_select(options=[")"])']


def test_selection_calls_fail_clearly_on_unbalanced_parens() -> None:
    with pytest.raises(AssertionError, match="unbalanced parentheses"):
        _selection_calls('a = alt.selection_point(name="a"\n')


def test_every_selection_in_the_skill_has_an_explicit_name_and_the_rule_forbids_silencing() -> None:
    skill = _text("SKILL.md")
    calls = [
        (name, call)
        for name in FILES
        for block in re.findall(r"```python[^\n]*\n(.*?)```", _text(name), re.DOTALL)
        for call in _selection_calls(block)
    ]
    assert calls
    for name, call in calls:
        assert "name=" in call, (name, call)
    rule = next(line for line in skill.splitlines() if line.startswith("- **One selection, one owner.**"))
    assert "explicit distinct `name=`" in rule and "only to the one subchart that owns it" in rule
    assert "Exactly one subchart owns it" in rule and "only references it" in rule
    assert "the owner is **one layer**" in rule and "never on two layers or two concat members" in rule
    assert "That warning means this rule was broken" in rule and "Never call it intentional" in rule
    assert "never silence that warning" in rule
    for name in FILES:
        assert "filterwarnings" not in _text(name) and "simplefilter" not in _text(name), name


def test_checks_only_in_the_last_cell_in_all_three_files() -> None:
    """P2 1: no side chart saves a verification PNG; checks change the building blocks and re-run the last cell."""
    bullets = _teaching_off_rule_bullets()
    checks = next(bullet for bullet in bullets if bullet.startswith("- **Checks only in the last cell.**"))
    assert "No cell except the last one ever saves, displays or renders a verification PNG" in checks
    assert "Verification renders (selection-state PNGs, width checks) happen only in the last cell" in checks
    assert "changing the building blocks" in checks and "re-running the last cell" in checks
    assert "never by a side chart, a second selection, or a new chart cell, even one that only saves" in checks
    assert "no other cell ever saves, displays or renders a check" in _text("SKILL.md")
    assert "no cell except the last one ever saves, displays or renders a verification PNG" in _text("best-practices.md")
    examples = _text("examples.md")
    assert "never adds a check cell with its own selection, chart or `.save()`" in examples and "`value=`" in examples


def test_last_cell_from_the_first_chart_and_every_step_re_renders_even_on_defaults() -> None:
    """P2 2: the last cell exists from the first chart step and re-renders at every step; nothing is batched."""
    bullets = _teaching_off_rule_bullets()
    last = next(bullet for bullet in bullets if bullet.startswith("- **Only the last cell renders.**"))
    assert "never later; this is not optional, even when the user says \"go with your defaults\"" in last
    every = next(bullet for bullet in bullets if bullet.startswith("- **Every step re-renders, even on defaults.**"))
    assert "it never means batching steps" in every and "steps 13 and 14 too" in every
    assert "re-runs the edited blocks and then the last cell" in every and "`# Step <n>/14: <title>`" in every
    assert "No step may be skipped silently, merged with another step, or batched into Finish" in every
    finish_off = _text("SKILL.md").split("## Finish", 1)[1].split("**Teaching off:**", 1)[1].split("\n\n", 2)[1]
    assert "Finish never catches up on steps" in finish_off
    assert "even on \"go with your defaults\", never batched into Finish" in _text("best-practices.md")
    examples = _text("examples.md")
    assert "still run one at a time" in examples and "None is batched into Finish" in examples


def _python_blocks() -> list[tuple[str, str]]:
    return [
        (name, block)
        for name in FILES
        for block in re.findall(r"```python[^\n]*\n(.*?)```", _text(name), re.DOTALL)
    ]


def test_each_selection_has_one_add_params_owner_per_snippet() -> None:
    """P3: no snippet attaches the same selection to two subcharts or layers, or to a composition."""
    owners = 0
    for name, block in _python_blocks():
        selections = re.findall(r"^(\w+) = alt\.selection_(?:point|interval)\(", block, re.MULTILINE)
        for selection in selections:
            count = len(re.findall(rf"\.add_params\(\s*{selection}\b", block))
            assert count <= 1, (name, selection, count)
            owners += count
        assert not re.search(r"alt\.(?:layer|hconcat|vconcat)\([^\n]*\)\.add_params\(", block), name
    assert owners >= 5


def test_layered_owner_example_runs_without_the_dedup_warning() -> None:
    """P3: the layered snippet (one layer owns the click) renders without warnings; two owners warn."""
    import altair as alt
    import pandas as pd

    block = next(block for name, block in _python_blocks() if "one layer owns the click" in block)
    df = pd.DataFrame(
        {"category": ["east", "west", "east"], "level": ["low", "mid", "low"], "value": [1.0, 2.0, 3.0], "n": [1, 2, 3], "group": ["a", "b", "a"]}
    )
    namespace = {"alt": alt, "df": df}
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        exec(block, namespace)  # noqa: S102
        spec = namespace["owned"].to_dict()
    (param,) = [param for param in spec["params"] if param["name"] == "place_pick"]
    assert param["views"] == [spec["hconcat"][0]["layer"][0]["name"]], "only the bars layer owns the click"

    second_owner = namespace["level_bars"].add_params(namespace["place_pick"])
    with pytest.warns(UserWarning, match="Automatically deduplicated selection parameter"):
        _ = namespace["place_bars"] | second_owner  # Altair warns when it composes two owners


def test_the_last_cell_is_appended_at_the_end_and_checked_in_all_three_files() -> None:
    """Round 2 (a): the render cell is appended at the end, later cells go above it, and its position is checked."""
    bullets = _teaching_off_rule_bullets()
    keep = next(bullet for bullet in bullets if bullet.startswith("- **Keep it last.**"))
    assert "Add the last cell at the **end** of the notebook, at an explicit position" in keep
    assert "add it below the notebook's current last cell" in keep and "`add_above=False`" in keep
    assert "insert it at the end index (the current cell count" in keep
    assert "Never rely on a tool's default position" in keep
    assert "Every cell added later (data prep, building blocks, step markdown) goes **above** it" in keep
    assert "`add_above=True`" in keep
    assert "read the notebook's cell list and check that it really is the last cell" in keep
    assert "If any cell sits below it, move it to the end" in keep
    skill = _text("SKILL.md")
    assert "append it at the end of the notebook and insert every later cell above it (see **Keep it last**)" in skill
    finish_off = skill.split("## Finish", 1)[1].split("**Teaching off:**", 1)[1].split("\n\n", 2)[1]
    assert "check that it is still the notebook's last cell (see **Keep it last**)" in finish_off
    practices = _text("best-practices.md")
    assert "- Teaching off, the last cell is really last: append it at the end of the notebook" in practices
    assert "never a tool's default position), insert every later cell above it" in practices
    examples = _text("examples.md")
    assert "The agent appends the last cell at the end of the notebook" in examples
    assert "inserts every later cell above it, and checks that it is still the last cell" in examples
    assert "check that it is still the notebook's last cell (move it to the end if not)" in examples


def test_every_view_goes_through_every_step_in_all_three_files() -> None:
    """Round 2 (b): with several views, steps 5 to 11 run for each view, with a section or skip line each."""
    skill = _text("SKILL.md")
    order = _section(skill, "## Fixed step order")
    assert "steps 5 to 11 run **once per view**, view by view in the order of the step 4 plan" in order
    assert "steps 12 to 14 then run once for the whole chart" in order
    assert "**Every view goes through every one of steps 5 to 11**, in order, even when the user says" in order
    assert "`## Step <n>/14 (view <name>): <title>` section, or one `Step <n>/14 (view <name>) skipped: <reason>` line" in order
    assert "`# Step <n>/14 (view <name>): <title>`" in order
    assert "a new view appears at its own step 5, not first at the first static chart" in order
    assert "never jump to the first static chart or step 12 while a view still has steps 5 to 11" in order
    assert "steps 5–12" not in skill and "steps 5 to 12" not in skill
    assert "`Step <n>/14 (view <name>) skipped: <reason>` when there are several views" in skill
    assert skill.count("## Step <n>/14 (view <name>): <step>") == 2 and "<step> (view <name>)" not in skill
    practices = _text("best-practices.md")
    assert "- Several views: every view goes through every one of steps 5 to 11, in order" in practices
    assert "`Step <n>/14 (view <name>) skipped: <reason>` line, even on \"go with your defaults\"" in practices
    examples = _text("examples.md")
    steps = _section(examples, "### Step order with two views (steps 5 to 11)")
    assert "Every view goes through every one of steps 5 to 11, view by view" in steps
    for n in range(5, 12):
        assert f"Step {n}/14 (view scatter)" in steps, n
    assert "`## Step 5/14 (view bars): mark` (the last cell now shows both views)" in steps
    assert "It never jumps from `# Step 9/14 (view scatter)` to the first static chart" in steps
    headings = re.findall(r"^## Step ([5-9]|1[01])/14(.*)$", examples, re.MULTILINE)
    assert headings and all(rest.startswith(" (view ") for _, rest in headings), headings


def test_png_check_flags_an_encoding_that_does_not_show() -> None:
    """Schroeder's nit: a colour set at step 6 must show in the PNG, so a mark-level fill override is caught."""
    section = _section(_text("SKILL.md"), "#### PNG checks")
    assert "- **Every encoding shows.**" in section and "colour from step 6 on, not first at step 11" in section
    assert "a mark-level `fill` or `color`" in section and "beats the `color` encoding" in section
    assert "every encoding set so far shows in the PNG" in _text("best-practices.md")


def test_working_rules_are_bullets_that_link_skill_md() -> None:
    """Patty's nit: the working rules are a bullet list with links, not one dense parenthetical."""
    practices = _text("best-practices.md")
    block = practices.split("**Working rules (not best practices).**", 1)[1].split("\n\n", 2)
    assert "[`SKILL.md`](SKILL.md)" in block[0] and "(SKILL.md#chart-cells-by-teaching-mode)" in block[0]
    bullets = block[1].splitlines()
    assert len(bullets) >= 8 and all(line.startswith("- ") for line in bullets), bullets
