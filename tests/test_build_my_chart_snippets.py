"""Every tagged ```python chart/setup block in skills/build-my-chart/*.md must run on pinned Altair."""
from __future__ import annotations

import re
import warnings
from pathlib import Path
from typing import Any, Literal

import altair as alt
import pandas as pd
import pytest
from altair.utils.schemapi import Undefined
from altair.vegalite.v6.api import Chart, TopLevelMixin

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "build-my-chart"
PYTHON_BLOCK = re.compile(
    r"```python(?:\s+(setup|chart))?\s*\n(.*?)```",
    re.DOTALL,
)
LEVEL_ORDER = ["low", "mid", "high"]

DEPRECATED_ALTair_PATTERNS = (
    re.compile(r"\.add_selection\s*\("),
    re.compile(r"\bselection_single\b"),
    re.compile(r"\bselection_multi\b"),
)


def _synthetic_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "year": [2022, 2022, 2023, 2023, 2023, 2024, 2024, 2024, 2023],
            "category": ["east", "east", "west", "east", "west", "east", "west", "west", "east"],
            "group": ["a", "a", "a", "a", "b", "a", "b", "b", "b"],
            "level": ["low", "mid", "low", "mid", "mid", "high", "low", "high", "low"],
            "value": [12.0, 18.0, 9.0, 14.0, 9.0, 20.0, 11.0, 15.0, 6.0],
            "n": [3, 5, 2, 3, 2, 6, 1, 2, 1],
        }
    )


def _fixture_namespace(df: pd.DataFrame, path: str) -> dict[str, Any]:
    feature_collection = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]],
                },
                "properties": {"value": 1},
            }
        ],
    }
    shapes = {"values": feature_collection}
    return {
        "df": df,
        "path": path,
        "url": "https://example.com/synthetic.csv",
        "LEVEL_ORDER": LEVEL_ORDER,
        "shapes": shapes,
        "sea_shapes": shapes,
        "pd": pd,
        "alt": alt,
    }


def _chart_objects(namespace: dict[str, Any]) -> list[TopLevelMixin]:
    return [v for v in namespace.values() if isinstance(v, TopLevelMixin)]


def _spec_ready(chart: TopLevelMixin) -> bool:
    if isinstance(chart, Chart) and chart.mark is Undefined:
        return False
    return True


def _iter_snippets() -> list[tuple[str, int, Literal["setup", "chart"] | None, str]]:
    out: list[tuple[str, int, Literal["setup", "chart"] | None, str]] = []
    for md_path in sorted(SKILL_DIR.glob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        for idx, match in enumerate(PYTHON_BLOCK.finditer(text)):
            tag = match.group(1)
            kind: Literal["setup", "chart"] | None
            if tag == "setup":
                kind = "setup"
            elif tag == "chart":
                kind = "chart"
            else:
                kind = None
            out.append((md_path.name, idx, kind, match.group(2)))
    return out


def collect_deprecated_api_violations(markdown: str, *, label: str) -> list[str]:
    hits: list[str] = []
    for pat in DEPRECATED_ALTair_PATTERNS:
        for m in pat.finditer(markdown):
            hits.append(f"{label}: deprecated pattern {pat.pattern!r} at offset {m.start()}")
    return hits


def test_skill_markdown_has_no_deprecated_selection_api() -> None:
    violations: list[str] = []
    for md_path in sorted(SKILL_DIR.glob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        for idx, match in enumerate(PYTHON_BLOCK.finditer(text)):
            block = match.group(2)
            label = f"{md_path.name}:{idx}"
            violations.extend(collect_deprecated_api_violations(block, label=label))
    assert not violations, "\n".join(violations)


def test_deprecated_collector_flags_temp_broken_snippet(tmp_path: Path) -> None:
    bad = tmp_path / "broken.md"
    bad.write_text(
        "```python chart\n"
        "chart = alt.Chart(df).mark_point().add_selection(alt.selection_point())\n"
        "```\n",
        encoding="utf-8",
    )
    text = bad.read_text(encoding="utf-8")
    assert collect_deprecated_api_violations(text, label=bad.name)


@pytest.mark.parametrize(
    "source_file,index,kind,snippet",
    _iter_snippets(),
    ids=[f"{name}:{idx}" for name, idx, _, _ in _iter_snippets()],
)
def test_skill_snippet_executes(
    source_file: str,
    index: int,
    kind: Literal["setup", "chart"] | None,
    snippet: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert kind is not None, f"{source_file}:{index} missing `setup` or `chart` fence tag"
    monkeypatch.chdir(tmp_path)  # snippets that save a PNG write under tmp_path, not the repo
    df = _synthetic_df()
    csv_path = tmp_path / "snippet.csv"
    df.to_csv(csv_path, index=False)
    namespace = _fixture_namespace(df, str(csv_path))
    with warnings.catch_warnings():
        warnings.simplefilter("error", category=Warning)
        exec(compile(snippet, f"{source_file}:{index}", "exec"), namespace)  # noqa: S102
    if kind == "setup":
        return
    charts = [c for c in _chart_objects(namespace) if _spec_ready(c)]
    assert charts, f"{source_file}:{index} chart snippet must define at least one chart with a mark"
    for chart in charts:
        with warnings.catch_warnings():
            warnings.simplefilter("error", category=Warning)
            chart.to_dict()


def test_column_value_profile_flags_placeholders_in_skill_setup() -> None:
    skill_md = (ROOT / "skills" / "build-my-chart" / "SKILL.md").read_text(encoding="utf-8")
    match = next(
        m
        for m in PYTHON_BLOCK.finditer(skill_md)
        if m.group(1) == "setup" and "column_value_profile" in m.group(2)
    )
    snippet = match.group(2)
    namespace: dict[str, Any] = {"pd": pd}
    exec(compile(snippet, "SKILL.md:data-prep-setup", "exec"), namespace)  # noqa: S102
    value_rows = namespace["value_rows"]
    profile = value_rows[0]
    assert profile["is_placeholder"].any(), "value profile must flag at least one placeholder"
    flagged = profile.loc[profile["is_placeholder"]]
    assert not flagged.empty
    assert flagged["value"].str.lower().isin({"unknown", ""}).any()