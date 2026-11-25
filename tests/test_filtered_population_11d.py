"""Spec checks for build-my-chart step 12d (filtered population) snippet in SKILL.md."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import altair as alt
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "skills" / "build-my-chart" / "SKILL.md"
STEP11D_MARKER = "# Filtered population ("
CHART_BLOCK = re.compile(r"```python chart\s*\n(.*?)```", re.DOTALL)

MIN_SUBSET_N = 4
MIN_UNIT_N = 2
GLOBAL_TIER_MARKERS = ("datum.share < 0.2", "datum.share < 0.4")
RESCALE_TIER_MARKERS = ("datum.share_norm < 0.2", "datum.min_share")


def filtered_pop_demo_df(*, only_2024: bool = False) -> pd.DataFrame:
    rows = [
        {"year": 2022, "category": "east", "group": "a", "level": "low", "value": 12.0, "n": 3},
        {"year": 2022, "category": "west", "group": "a", "level": "mid", "value": 18.0, "n": 5},
        {"year": 2023, "category": "west", "group": "a", "level": "low", "value": 9.0, "n": 2},
        {"year": 2023, "category": "east", "group": "a", "level": "mid", "value": 14.0, "n": 3},
        {"year": 2023, "category": "west", "group": "b", "level": "mid", "value": 9.0, "n": 2},
        {"year": 2024, "category": "east", "group": "a", "level": "high", "value": 20.0, "n": 6},
        {"year": 2024, "category": "west", "group": "b", "level": "low", "value": 11.0, "n": 1},
        {"year": 2024, "category": "west", "group": "b", "level": "high", "value": 15.0, "n": 2},
        {"year": 2023, "category": "east", "group": "b", "level": "low", "value": 6.0, "n": 1},
    ]
    df = pd.DataFrame(rows)
    if only_2024:
        return df.loc[df["year"] == 2024].reset_index(drop=True)
    return df


def _load_step11d_snippet() -> str:
    for match in CHART_BLOCK.finditer(SKILL_PATH.read_text(encoding="utf-8")):
        body = match.group(1)
        if STEP11D_MARKER in body:
            return body
    raise AssertionError("step 12d chart snippet not found in SKILL.md")


def build_filtered_pop_chart(*, only_2024: bool = False) -> alt.TopLevelMixin:
    df = filtered_pop_demo_df(only_2024=only_2024)
    namespace: dict[str, Any] = {"pd": pd, "alt": alt, "df": df}
    exec(compile(_load_step11d_snippet(), str(SKILL_PATH), "exec"), namespace)  # noqa: S102
    chart = namespace["filtered_population"]
    assert isinstance(chart, (alt.LayerChart, alt.VConcatChart))
    return namespace["year_overview"] & chart


def _linked_view_names(spec: dict[str, Any]) -> tuple[str, str]:
    overview_name = spec["vconcat"][0]["name"]
    detail_bar_name = spec["vconcat"][1]["vconcat"][1]["layer"][0]["name"]
    return overview_name, detail_bar_name


def _write_vega_embed_html(chart: alt.TopLevelMixin, path: Path) -> tuple[str, str]:
    spec = chart.to_dict()
    overview_name, detail_bar_name = _linked_view_names(spec)
    path.write_text(
        f"""<!DOCTYPE html>
<html><head>
<script src="https://cdn.jsdelivr.net/npm/vega@6"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@6.4.1"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@7"></script>
</head><body><div id="vis"></div><script>
const spec = {chart.to_json()};
vegaEmbed("#vis", spec).then((result) => {{ window.vegaView = result.view; }});
</script></body></html>""",
        encoding="utf-8",
    )
    return overview_name, detail_bar_name


def _bar_paths_js(view_name: str) -> str:
    return f"""() => {{
      const root = document.querySelector("#vis svg.marks g.{view_name}_marks");
      if (!root) return [];
      return [...root.querySelectorAll("path")].map((path) => {{
        const box = path.getBoundingClientRect();
        return {{
          cx: box.x + box.width / 2,
          cy: box.y + box.height / 2,
          height: box.height,
        }};
      }});
    }}"""


def _layer_vconcat(chart: alt.TopLevelMixin) -> tuple[dict[str, Any], dict[str, Any]]:
    spec = chart.to_dict()
    assert "vconcat" in spec
    return spec["vconcat"][0], spec["vconcat"][1]


def _tier_from_breaks(value: float) -> str:
    if value < 0.2:
        return "t1"
    if value < 0.4:
        return "t2"
    if value < 0.6:
        return "t3"
    if value < 0.8:
        return "t4"
    return "t5"


def _colour_tiers_for_df(df: pd.DataFrame) -> list[str]:
    by_cat = df.groupby("category", as_index=False)["value"].sum()
    total_w = by_cat["value"].sum()
    by_cat["share"] = by_cat["value"] / total_w
    subset_n = len(df)
    if subset_n < MIN_SUBSET_N:
        return [_tier_from_breaks(s) for s in by_cat["share"]]
    lo, hi = by_cat["share"].min(), by_cat["share"].max()
    if hi == lo:
        norms = [0.5] * len(by_cat)
    else:
        norms = [(s - lo) / (hi - lo) for s in by_cat["share"]]
    return [_tier_from_breaks(n) for n in norms]


def _chromium_launchable() -> bool:
    pytest.importorskip("playwright")
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            browser.close()
        return True
    except Exception:
        return False


def test_11d_spec_pins_thresholds_and_opacity() -> None:
    blob = json.dumps(build_filtered_pop_chart().to_dict())
    assert f"(min {MIN_SUBSET_N})" in blob
    assert f"below n = {MIN_UNIT_N}" in blob
    assert f"datum.unit_count < {MIN_UNIT_N}" in blob
    assert f"datum.N < {MIN_SUBSET_N}" in blob


def test_11d_share_encoded_on_positional_axis() -> None:
    spec = build_filtered_pop_chart().to_dict()
    detail_layer = spec["vconcat"][1]["vconcat"][1]["layer"][0]
    y_field = detail_layer["encoding"]["y"]["field"]
    assert y_field == "share", "subset share must be on a positional axis (y), not colour alone"


def _colour_tiers_if_always_rescaled(df: pd.DataFrame) -> list[str]:
    by_cat = df.groupby("category", as_index=False)["value"].sum()
    total_w = by_cat["value"].sum()
    by_cat["share"] = by_cat["value"] / total_w
    lo, hi = by_cat["share"].min(), by_cat["share"].max()
    if hi == lo:
        norms = [0.5] * len(by_cat)
    else:
        norms = [(s - lo) / (hi - lo) for s in by_cat["share"]]
    return [_tier_from_breaks(n) for n in norms]


def test_11d_subset_small_uses_global_share_breaks_only() -> None:
    df = filtered_pop_demo_df(only_2024=True)
    assert len(df) < MIN_SUBSET_N
    blob = json.dumps(build_filtered_pop_chart(only_2024=True).to_dict())
    assert all(marker in blob for marker in GLOBAL_TIER_MARKERS)
    assert "Global colour breaks" in blob
    assert _colour_tiers_for_df(df) != _colour_tiers_if_always_rescaled(df)


def test_11d_subset_large_uses_min_max_rescale_branch() -> None:
    blob = json.dumps(build_filtered_pop_chart(only_2024=False).to_dict())
    assert "datum.share_norm" in blob
    assert "datum.min_share" in blob
    assert all(marker in blob for marker in RESCALE_TIER_MARKERS)
    assert "datum.share / datum.max_share" not in blob
    assert "Colours rescale within selection" in blob


def test_11d_rescale_mode_assigns_distinct_colour_tiers() -> None:
    tiers = _colour_tiers_for_df(filtered_pop_demo_df())
    assert len(set(tiers)) >= 2


def test_11d_banner_is_vconcat_not_layered_on_bars() -> None:
    detail = build_filtered_pop_chart().to_dict()["vconcat"][1]
    assert "vconcat" in detail
    banner = detail["vconcat"][0]
    assert banner["mark"]["type"] == "text"
    assert banner.get("encoding", {}).get("x") is None
    assert detail["vconcat"][1].get("layer") is not None


def test_11d_detail_not_filtered_by_category_click() -> None:
    _overview, detail_layer = _layer_vconcat(build_filtered_pop_chart())
    detail = json.dumps(detail_layer)
    assert '"filter": {"param": "year_brush"' in detail
    assert '"filter": {"param": "cat_click"' not in detail


def test_11d_overview_filtered_by_category_click() -> None:
    overview_layer, _detail = _layer_vconcat(build_filtered_pop_chart())
    assert '"filter": {"param": "cat_click"' in json.dumps(overview_layer)


def test_11d_removing_opacity_condition_changes_spec() -> None:
    base = json.dumps(build_filtered_pop_chart().to_dict())
    assert f"datum.unit_count < {MIN_UNIT_N}" in base
    broken_src = _load_step11d_snippet().replace(
        'opacity=alt.condition(f"datum.unit_count < {MIN_UNIT_N}", alt.value(0.3), alt.value(1)),',
        "opacity=alt.value(1),",
    )
    namespace: dict[str, Any] = {"pd": pd, "alt": alt, "df": filtered_pop_demo_df()}
    exec(compile(broken_src, "broken", "exec"), namespace)  # noqa: S102
    broken = json.dumps((namespace["year_overview"] & namespace["filtered_population"]).to_dict())
    assert f"datum.unit_count < {MIN_UNIT_N}" not in broken


@pytest.mark.skipif(not _chromium_launchable(), reason="Playwright Chromium not installed or not launchable")
def test_11d_category_click_keeps_two_detail_bars(tmp_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    chart = build_filtered_pop_chart()
    html_path = tmp_path / "11d_click_smoke.html"
    overview_name, detail_bar_name = _write_vega_embed_html(chart, html_path)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 900, "height": 800})
        page.goto(html_path.as_uri())
        page.wait_for_function("() => window.vegaView")

        overview_before = page.evaluate(_bar_paths_js(overview_name))
        detail_before = page.evaluate(_bar_paths_js(detail_bar_name))
        assert len(detail_before) == 2, "detail must show two category bars before click"
        assert len(overview_before) == 3, "overview must show three year bars before click"

        page.mouse.click(detail_before[0]["cx"], detail_before[0]["cy"])
        page.wait_for_timeout(1200)

        overview_after = page.evaluate(_bar_paths_js(overview_name))
        detail_after = page.evaluate(_bar_paths_js(detail_bar_name))
        assert len(detail_after) == 2, "detail must keep two category bars after click"
        assert overview_after != overview_before, "overview must react to cat_click"
        assert any(
            abs(a["height"] - b["height"]) > 0.5
            for a, b in zip(overview_after, overview_before, strict=False)
        ) or len(overview_after) != len(overview_before)

        browser.close()