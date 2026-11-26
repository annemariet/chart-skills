# build-my-chart: worked examples (synthetic data)

All examples use the same made-up table. Field names are generic placeholders, not a real dataset.

| category | group | level | value | n |
| --- | --- | --- | --- | --- |
| east | a | low | 12.0 | 3 |
| east | a | mid | 18.0 | 5 |
| west | a | low | 9.0 | 2 |
| west | b | high | 22.0 | 4 |
| east | b | mid | 15.0 | 6 |
| west | b | low | 11.0 | 1 |

`level` is ordered: `low` < `mid` < `high`.

## Step 1 answers (short)

Used for both walkthroughs below:

1. **Explore** the data (two-view brush example) or **communicate** one point (single-view stack example).
2. Explore: "Do `value` and `n` move together, and does that differ by `category`?" Communicate: "Within each `category`, `mid` and `high` levels take most of the share."
3. A teammate in a weekly review.
4. Explore: compare positions across `category`. Communicate: share of total `value` by `level` within each `category`.

## Filled notebook template — step 6 (teaching on)

Synthetic two-view session; view **scatter**.

```text
## Step 6/14 (view scatter): Encodings
**Grammar component:** Aesthetic mappings — channels
**Best practice:** Put the most important comparison on position along a common scale. People read position on a shared axis more accurately than other channels. One of the oldest rules in dataviz, and it holds when the task is magnitude comparison. Cleveland & McGill 1984, [doi:10.1080/01621459.1984.10478080](https://doi.org/10.1080/01621459.1984.10478080); Mackinlay 1986, [doi:10.1145/22949.22950](https://doi.org/10.1145/22949.22950).
**Your choice:** Compare `value` vs `n` with points; `category` on colour only.
**Altair feature:** `encode(x=..., y=..., color=...)` → [encoding channels](https://altair-viz.github.io/user_guide/encodings/index.html); `:Q` and `:N` → [Vega-Lite types](https://vega.github.io/vega-lite/docs/type.html).
**How it works:** `x` and `y` get quantitative scales; `color` gets a nominal legend. Tooltip fields do not change the mark geometry.
**What changes in the chart:** Points appear with one colour per `category`.
**Try:** Remove `color` and see whether you can still read `category`.
```

## Filled notebook template — step 12 (teaching on)

Linked brush + click; map-style view **M** omitted here for brevity — same pattern as category filter below.

```text
## Step 12/14: Wiring the views (view scatter + bars)
**Grammar component:** Composition and interaction (params, linking)
**Best practice:** Keep colour scales consistent across views and filter states, or make refitting visible. If colours refit silently, two states look comparable when they are not. Most guides agree, but it depends on the reader's task. Qu & Hullman 2018, [doi:10.1109/TVCG.2017.2744198](https://doi.org/10.1109/TVCG.2017.2744198); Brewer & Pickle 2002, [doi:10.1111/1467-8306.00310](https://doi.org/10.1111/1467-8306.00310).
**Your choice:** Brush on `value` in the scatter filters bar totals; fixed colour domain for `category` in both views.
**Altair feature:** `alt.selection_interval` + `transform_filter` + `alt.when` → [selection](https://vega.github.io/vega-lite/docs/selection.html), [filter](https://vega.github.io/vega-lite/docs/filter.html).
**How it works:** The brush param holds the selected `value` interval. `transform_filter` on the bar chart keeps rows inside that interval before `sum(value)`.
**What changes in the chart:** Dragging on the scatter shrinks the bar totals to the brushed range.
**Try:** Add `resolve_scale(color="independent")` on the compound chart and watch legends diverge.
```

Example when a **click recomputes shares** (filter before joinaggregate), aligned with proposal step 12:

```text
## Step 12/14: Wiring the views (view bars → filtered shares)
**Grammar component:** Composition and interaction (params, linking)
**Best practice:** When a click changes which rows count, keep colour scales consistent across filter states or say on the chart whether colours rescale. If the scale refits silently, two selections look comparable when they aren't. Most guides agree, but it depends on the reader's task: refit to compare within one category vs fixed scale to compare categories. Qu & Hullman 2018, [doi:10.1109/TVCG.2017.2744198](https://doi.org/10.1109/TVCG.2017.2744198); Brewer & Pickle 2002, [doi:10.1111/1467-8306.00310](https://doi.org/10.1111/1467-8306.00310).
**Your choice:** Clicking a category recomputes map shares for that selection only; chart note says colours rescale with the selection. Recompute shares after the filter (shares must use the filtered total).
**Altair feature:** `transform_filter(pick)` → `transform_joinaggregate(total="sum(value)")` → `transform_calculate(share=...)` — [filter](https://vega.github.io/vega-lite/docs/filter.html), [joinaggregate](https://vega.github.io/vega-lite/docs/joinaggregate.html).
**How it works:** Filter runs first so `total` is the selected category's total; then joinaggregate adds that total on every row. If the filter came after joinaggregate, each share would be out of the whole dataset and would not add to 100%.
**What changes in the chart:** Click one category; bar lengths become shares within that category only.
**Try:** Move the filter after joinaggregate and watch the values become shares of the whole total.
```

## Walkthrough A — one view, communicate (normalized stack)

High-level path through steps 1–14; one question per turn in a real session.

| Step | Sample question | Sample user answer |
| --- | --- | --- |
| 1 | What is the chart for? | Communicate one point. |
| 1b | (version check) | Keep Altair 6.3. |
| 1c | Teaching mode? | Teaching on (default). |
| 2 | Which dataset and columns? | Loaded `df`; use all five columns. |
| 3 | Counts or shares? | Sum `value` by `category` and `level`; show **share** within `category`. |
| 4 | One view or several? | One view. |
| 5 | Which mark? | Horizontal bars. |
| 6 | Encodings? | `y=category`, `x=value`, `color=level`. |
| 7 | Stack? | **Normalize** to 100% within `category`. |
| 8 | Field order? | `level` as ordered (`LEVEL_ORDER`). |
| 9 | Scales? | Fixed colour domain for `level`; percent axis. |
| 10 | Facet? | No. |
| 11 | Map? | Skipped. |
| 12 | Wiring? | N/A (one view). |
| 13 | Title? | "Share of value by level within category." |
| 14 | Misread risk? | Reader might think bar length is absolute value, not share. |

### Step card example (step 7, teaching on)

```text
**Step 7/14: Overlap** (view: main)
Mode: teaching on
Best practice: In a stack, only the segment on the baseline compares on a common scale. Other segments float, so readers compare unaligned lengths. Most guides agree, but no stack type always wins. Cleveland & McGill 1984, [doi:10.1080/01621459.1984.10478080](https://doi.org/10.1080/01621459.1984.10478080); Wilke 2019, ch. 10, [online](https://clauswilke.com/dataviz/visualizing-proportions.html).
Your choice: Normalize to 100% within each category so readers compare shares, not raw totals.
Altair: stacked = alt.Chart(df).mark_bar().encode(x=alt.X("value:Q", stack="normalize", axis=alt.Axis(format="%")), y="category:N", color="level:O")
Notebook: ## Step 7/14: Overlap (normalized stack)
Next: Step 8/14: Field details. Ready?
```

### Chart cells in the notebook (steps 5–7)

**Teaching on:** steps 5, 6 and 7 each end their section with a **new** chart cell (the bars, then the colours, then the normalized stack), so scrolling up shows the chart at each step.

**Teaching off:** building-block cells define the chart and never display or save; only the last cell of the notebook renders the current chart and does the PNG self-check. It stays the notebook's last cell (see **Keep it last** in [`SKILL.md`](SKILL.md#chart-cells-by-teaching-mode)). After Step 7/14 the two cells read (`# %%` marks where a cell starts):

```python chart
# %% building block: bars (edited in place; never displays or saves)
bars = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", stack="normalize", axis=alt.Axis(format="%")),
    y="category:N",
    color=alt.Color("level:O", legend=alt.Legend(orient="bottom")),
)

# %% last cell (the only cell that renders)
# Step 7/14: overlap (normalized stack)
from pathlib import Path

chart = bars.properties(width=600)

# PNG self-check, in this cell: look at the PNG, and keep it within the 900 px width budget
Path("chart_checks").mkdir(exist_ok=True)
chart.save("chart_checks/step-07.png", scale_factor=1)
png_width = int.from_bytes(Path("chart_checks/step-07.png").read_bytes()[16:20], "big")
print(f"chart_checks/step-07.png: {png_width} px wide (budget 900)")
chart
```

At Step 8/14 the agent adds the `level` sort to the `bars` cell in place, re-runs it, then edits the last cell's first line to `# Step 8/14: field details` and re-runs it. It does not add a second rendering cell or a new version of `bars`, does not move the save out of the last cell, and does not delete and re-insert cells. New building-block and data cells go above the last cell, and cells above it do not display or save a chart (except chart cells written before a switch from teaching on, which stay as they are). In both modes the rendered output is the interactive chart.

If the user says "go with your defaults" after Step 7/14, Steps 8/14 to 14/14 still run one [step cycle](SKILL.md#step-cycle) each: the step's own section cell, its own code edit, a re-run of the last cell with its first line (`# Step 8/14: field details`, ..., `# Step 14/14: check`), then the agent opens that PNG. Seven steps give seven renders and seven opened PNGs; none is batched into Finish.

To check a selection state at Step 14/14, the agent sets the selection's `value=` in its building-block cell (e.g. `pick = alt.selection_point(fields=["category"], name="pick", value=[{"category": "west"}])`), re-runs that cell and the last cell, looks at the PNG the last cell saved, then removes `value=` and re-runs both. It never adds a check cell with its own selection, chart or `.save()`, even one that does not display. The selection's `add_params` stays on its one owner (one layer in a layered view); if Altair prints "Automatically deduplicated selection parameter", the agent moves `add_params` back to the owner, never calls the warning intentional.

## Walkthrough B — two views, explore (linked brush)

### Views plan (step 4)

- **View scatter:** `value` on x, `n` on y, points coloured by `category`.
- **View bars:** total `value` by `category` (sum).
- **Link:** interval brush on x in the scatter filters the bar view.

### Step order with two views (steps 5 to 11)

Every view goes through every one of steps 5 to 11, view by view, even when the user says "go with your defaults". Each item below is its own cell and its own [step cycle](SKILL.md#step-cycle) (teaching off: a re-run of the last cell with first line `# Step <n>/14 (view <name>): <title>`, then the agent opens the PNG):

- `## Step 5/14 (view scatter): mark`, `## Step 6/14 (view scatter): encodings`, `Step 7/14 (view scatter) skipped: points do not stack`, `## Step 8/14 (view scatter): field details`, `## Step 9/14 (view scatter): scales and guides`, `Step 10/14 (view scatter) skipped: one panel`, `Step 11/14 (view scatter) skipped: not a map`.
- `## Step 5/14 (view bars): mark`: the last cell now shows both views, so view bars appears at its own step 5. Then steps 6 to 11 for view bars, each as its own section or skip line and its own cycle.
- Only then the first static chart, and `## Step 12/14: Wiring the views`, 13 and 14 once for the whole chart.

It never jumps from `# Step 9/14 (view scatter)` to the first static chart while view bars still has steps without a section or skip line.

### Step card example (step 12, teaching on)

```text
**Step 12/14: Wiring the views** (view: scatter + bars)
Mode: teaching on
Best practice: Brushing selects items in one view and highlights or filters the same items in others. One paper introduced it, for linked scatterplots. Becker & Cleveland 1987, [doi:10.1080/00401706.1987.10488204](https://doi.org/10.1080/00401706.1987.10488204).
Your choice: Brush on x in the scatter; bar totals update for the brushed value range.
Altair: (brush + points & filtered_bars — see SKILL.md step 12 snippet)
Notebook: ## Step 12/14: Wiring the views (linked brush)
Next: Step 13/14: Text. Ready?
```

## Maps (step 11 only)

If the user later adds a one-feature GeoJSON as `shapes`, step 11 uses the projection snippet in `SKILL.md`. The synthetic table above is not required for that step.

## Finish

**Teaching on:** walk the final spec by grammar component (Fixed step order table), add a last chart cell with the final chart, recap decisions, optionally suggest chart-critique.

**Teaching off:** the last cell already shows the final chart; check that it is still the notebook's last cell (see **Keep it last**), edit its first line to `# Final chart` in place, re-run the building-block cells you changed and then the last cell (PNG and width check included), recap decisions, offer spec walk-through. Finish does not catch up on skipped steps: every step up to 14 already ran its step cycle.