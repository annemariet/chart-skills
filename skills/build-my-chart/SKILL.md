---
name: build-my-chart
description: Use when someone wants to build or explore charts with Altair (Python) from their data, step by step, or to be walked through making them. Works for one chart or a set of linked views (map, bars, lines) from a loaded dataframe, a file, a URL, or a notebook that already loads data. Teaching mode recommends each data and design choice, lets the user decide, and explains the grammar of graphics, best practices, and Altair 6.3 as the chart grows. Not for judging a finished chart.
compatibility: Python with Altair 6.3 (checks the installed version and offers to update). Works in any agent that reads SKILL.md files.
---

# Build my chart

Help the user build a chart step by step, and learn the grammar of graphics while doing it. "A chart" can be one view or several views wired together: layered, side by side, or linked by a shared selection such as a brush.

You are a guide. For every choice that changes the chart, the data, or how the code runs, **recommend one option, give the reason in one line, name alternatives, and ask**. The user decides; you own readable, efficient code. Never write the whole chart in one go.

This skill targets **Altair 6.3**. References: Altair user guide,[^1] Vega-Lite docs,[^2] and sourced rules in [`best-practices.md`](best-practices.md).

## When to use

- The user asks to build a chart step by step, or to be walked through making one.
- The user has data (a loaded dataframe, a file, or a URL) and wants a chart from it.
- The user wants to **continue** in a notebook that already loads data or has chart cells.

Not for judging a finished chart. If a chart-critique skill is installed, suggest it at the end (see [Finish](#finish)).

## Rules

- **One step per turn.** Ask the step's question, wait for the answer, reply with the step card, stop. When the user says "go with your defaults", you answer each step's question with your recommendation, but every step still runs its own [step cycle](#step-cycle), one after the other.
- **14 steps, cited with progress.** Step 1 is intent (with 1b, Altair version, and 1c, teaching mode); data preparation runs after it when needed; grammar steps 2→14 follow in order. **Cite every step** so the user sees progress, as `Step <n>/14: <title>` (e.g. `Step 1/14: define your goal`, `Step 5/14: mark`), on the card and as the step's heading (`## Step <n>/14: <title>`). Sub-steps keep the total: `Step 1b/14: Altair version`. Use exactly one heading per step **per view**: `## Step 5/14 (view B): mark` when steps 5 to 11 run again for another view (see [Fixed step order](#fixed-step-order)). Do not start step *n+1* until step *n* is saved or **explicitly skipped**. Every step you do not run (including 10–11 when not applicable) must appear **in both chat and the notebook** (or script) as one line: `Step <n>/14 skipped: <reason>`, or `Step <n>/14 (view <name>) skipped: <reason>` when there are several views (including Step 1c).
- **Notebook only in Jupyter or marimo.** Use a notebook (create it, write the steps in it, run its cells) only when you are working in Jupyter or marimo, or when the user explicitly asks for one. Otherwise work in chat and put the code in a plain Python script; wherever this skill says *notebook*, use the script (decisions and step headings as comments) and chat instead.
- **Every step question is recommend-first.** After your recommendation, ask—including step 7 (overlap).
- **Read the data yourself.** Never ask the user to describe the data. Ask which dataset and which columns, then inspect it.
- **Recommend, then ask.** For every choice that changes the chart, the data, or how the code runs (dataframe library, caching, where a transform lives, cleaning rules, teaching mode), recommend one option, give the reason in one line, name the alternatives, and ask. Do not decide for the user. **No code before the answer:** in **data prep** and grammar steps alike, do not write cells that depend on a choice until the user answers—including **`import pandas` / `import polars`**, profiling loads, cache reads/writes, or cleaning transforms. Data prep **always** asks the **dataframe library** before any profiling code. **Exceptions (you just do):** variable names, how code is split into cells, formatting, comment wording **after** the library is chosen.
  - Card shape: `I recommend <option>, because <one-line reason>. Other options: <a>, <b>. Which do you want?`
- **Best practice explanations.** Every best practice in the card and notebook uses: **rule** (one sentence) → **why** (plain words) → **strength** (how classic or debated, and whether it depends on chart type or task; use the strength words in [`best-practices.md`](best-practices.md)) → a final **`Sources:`** line (at most two **external** works copied from the **Source** column only). Never bury a citation only inside **Strength**. Copy authors, years, titles, and links **verbatim** from [`best-practices.md`](best-practices.md)—never recall DOIs from memory (omit a DOI if you cannot copy it from that file). Map topics to the right row (e.g. bar-end sample *n* → Wainer 2007 / Correll & Heer 2017; overlap stacks → row 7; direct text on marks → Tufte 1983 / Wilke 2019 row 13—not Cleveland & McGill for *n* labels). Never cite `best-practices.md`, `SKILL.md`, or the skill-step label as a source. The two-source cap covers **all** commentary on that point—no extra “Caveat” paragraphs with additional citations. Never show tag, rule number, or rule ID. Do not cite evident-charts prominently.
- **Correctness is not a best practice.** Only rows of the best-practices **table** get `Best practice:`, and always with a real strength (classic, well supported, single source, taste). Library behaviour and arithmetic (e.g. shares after a selection use the selection's total) come from [Correctness rules](best-practices.md#correctness-rules-not-best-practices) and are written `Correctness: <rule>. <why>.` with no strength and no `Sources:` line. Never write a `Best practice:` line whose strength is "not a best practice".
- **Fractions and shares.** When you report a percent or share, state **numerator and denominator** in words (e.g. “12% = 1,200 rows with a tag / 10,000 rows in the table after filters”), not only the percent. Do not call a share “overall”, “country-wide”, or similar unless that **exact** row set is the denominator. Reference lines and baselines must be **labelled** on the chart or defined in the subtitle, with the same honest denominator.
- **Do not re-ask settled choices.** If the user’s opening message already fixed explore vs communicate, audience, comparison, or teaching on/off, record it in Step 1 and do **not** ask again at 1c or later. Step 1 questions 2–4 and Step 14 still use **recommend, then ask** when not already answered.
- **First render keeps approved layers.** On the first chart render (the first step that gives a mark something to draw, usually step 5 or 6), include every encoding the user already chose (bar labels, reference lines, tooltips, …). Do not defer them to a later step without saying so on the card.
- **Adapt questions to the intent** from step 1: a chart to explore asks different questions than a chart to communicate one point.
- **Smallest code.** Each step's notebook cells add only this step's change, with the user's field names. Teaching off, the chart code lives in building-block cells and the last cell renders it (see [Chart cells](#chart-cells-by-teaching-mode)): edit only the lines this step decided, in place.
- **No invented facts.** Numbers, units, and field meanings come from the data or the user.
- **Cleaning is a question first.** Any rule that changes which rows count or where they go (fold, drop, split, dedupe) is a question first, with the number of rows it affects and your recommendation. Do not write cleaning code for a rule the user has not answered.
- **Verify interactions.** Do not say what a click, hover, or control does, or cannot do, until you have tried it: render that state with the param set, or click in a browser. Otherwise write **untested**. Check each state against earlier decisions (e.g. tooltip fields). If empty-map click clears a selection, verify it or note **untested** in the subtitle; if it does not, say **double-click to clear** (or equivalent) in the subtitle. Keep reference/rule lines from crossing category labels where it would hide them. **Layered sorted categories:** when layering marks that share a categorical axis (bars + text labels, highlight layers), use the **same** explicit `sort=` list on every layer—e.g. `order = df_chart["category"].tolist()` and `alt.Y("category:N", sort=order)` on a shared base—never `sort="-x"` on one layer and a different sort on another (avoids Vega-Lite unioned-domain sort warnings). **Opacity:** set conditional opacity on **one** layer only, not on both parent and child layers (otherwise dimmed states multiply, e.g. `0.25²`).
- **Notebook from step 1** (notebook contexts, see above). Create the walk-through notebook on disk when step 1 intent is complete (before 1b). Append every decision there before you say that step is done—do not “record in chat” only.
- **Save the notebook.** Save to disk before saying a step is done.
- **Run the notebook.** After adding a step’s cells, **execute them in the notebook kernel** with working directory = the notebook’s folder (same as JupyterLab default). Numbers you tell the user must come from that run, not from a separate shell one-liner. Do not call a step done until the new cells run without error. Prefer self-contained cells (pandas/polars + Altair + paths the user chose); avoid `import` from repo `scripts/` unless the setup cell ran and the user opted in.
- **Show the chart at every step** (notebook contexts). From the first step that gives a mark something to draw, the notebook shows the chart as it stands after each step that changes it, in both teaching modes; see [Chart cells](#chart-cells-by-teaching-mode). Teaching on: a **new** chart cell per step. Teaching off: **building-block cells** that never display or save, each edited in place, and **one last cell**, the only cell that renders the current chart(s) and saves the PNG; re-run them in every step's [step cycle](#step-cycle), even on "go with your defaults", and never stack rendered versions. Every chart must fit the [width budget](#width-budget).
- **Interactive in the notebook, PNG to check.** Keep the renderer already active; do not call `alt.renderers.enable`. The environment's renderer keeps every chart in the notebook interactive (enabling another one, even `"default"`, can load Vega from a CDN and leave charts blank offline). To check a chart yourself, save a PNG with `chart.save(...)` (vl-convert) **from the cell that displays the chart** (teaching off: the last cell; never from a separate cell) to a folder next to the notebook, look at it with the [PNG checks](#png-checks), then go on. The PNG is for you; the notebook shows the interactive chart.
- **Count lines before run.** Before save or execute, count **non-blank** lines in each new code cell; if **>40**, split it before run (teaching off: into more building-block cells). Profiling uses **one column per cell** (no `UNION ALL` across tag fields). Put **`display(...)` / `concat` / print** in its own cell when the compute cell would cross 40 lines.
- **Evidence before story claims.** Never say a filter or bucket “does not change the story” (or similar) unless the notebook shows **before/after row counts** or a **before/after view** from the current kernel run for the encoding that matters.
- **Best-practice sources only from the table.** Card and notebook **sources** come from the **Source** column in [`best-practices.md`](best-practices.md) only—never “step 12 small n in this skill”, `SKILL.md`, or the internal step label.
- **No interaction by default.** After the chart is **static** (marks, encodings, scales—no `selection_*`, no bound `alt.param`, no `transform_filter` driven by a param), run [Phase 1 — Static to interactive](#phase-1--static-to-interactive) before any step 12 interaction code. Do not wire brushing, clicking, or dropdowns until the user answers that phase.
- **Step 14 sources match the claim.** Each **States checked** row gets strength and a **`Sources:`** line only when they support **that specific** misread risk. If nothing in [`best-practices.md`](best-practices.md) applies, write **no source**—do not attach Tufte lie factor, Huff, or other unrelated citations.
- **Plotted numbers are verbatim.** Before step 14 or [Phase 2](#phase-2--taking-a-step-back) chat, print a compact summary table of the final plotted dataframe (`df_chart` or equivalent) in the notebook. Copy every count, *n*, and share in step 14 and Phase 2 from that printed output only—never estimate or recall numbers from earlier unfiltered tables.
- **Derived labels on the working frame.** Row labels, top-*n* text, and share columns come from the **current plot table** (`df_work` or the filtered aggregate), not the raw export.
- **Continue from an existing notebook.** When the target notebook already has data-loading or chart cells: **inspect** the cells yourself—do **not** rely on marker cells or tags (e.g. `STARTER_STATIC_DONE`); infer state from code and markdown. On the card, **summarize** what is there: data source and filters, each chart’s **mark and encodings**, and which skill **steps or phases** those cells already cover. **Recommend where to resume**, with a one-line reason, and **ask**. Do **not** change existing cells without an explicit yes (the teaching-off building-block cells and last cell you created yourself are yours to edit); add new cells **after** the current ones unless the user agrees otherwise.

## Step 1: define your goal (intent)

Short, one question per turn, before anything else:

1. What is the chart for: **explore** the data (no headline yet) or **communicate** one point?
2. Explore: what question are you asking? Communicate: what is the message, in one sentence?
3. Who will read it?
4. Which comparison matters most?

For items 2–4 when the user has not already answered in their opening message: **recommend one option, one-line reason, name alternatives, ask** (same card shape as Rules). Do not write the answers for the user. Keep them; later steps refer to them. If the user wants a longer intent session and an intent or chart-critique skill is installed, you may suggest it, then resume here.

When step 1 is complete, **create the notebook file** (path the user picks or a default under their project), with a markdown **`## Step 1/14: define your goal`** section listing their answers and the **setup** code cell from [Notebook](#notebook). Save before continuing to 1b.

## Step 1b: Altair version

Check the installed version before writing code:

```python setup
from importlib.metadata import version

installed = version("altair")
```

- **6.3 or later:** say so in one line and continue.
- **Older, or not installed:** tell the user, and offer to update (for example `uv add "altair>=6.3"` or `pip install -U "altair>=6.3"`). Do not change their environment without a yes.
- **The user keeps an older version:** follow it, and say once which snippets may differ.

## Step 1c: teaching mode

**Skip this block** when the user’s opening message already chose teaching on or off—record that in Step 1 intent and post the same line in **chat and the notebook**: `Step 1c/14 skipped: teaching mode set in opening message`.

After step 1b, ask once:

> Do you want me to explain the Altair code as we go, with a new chart cell for each step so you can scroll back through how it grew? Or just make the decisions with you, with one chart at the bottom of the notebook that I update after each step? **I recommend explaining**, since that is what this skill is for.

- If the user does not say, **teaching mode is on**.
- The user can switch at any step ("teaching off" / "teaching on").
- Say the active mode in one line on every step card.

**Teaching on:** question, decision, best practice, Altair snippet on the card; full notebook markdown template; a **new chart cell** for each step that changes the chart, from the first step that gives a mark something to draw (usually step 5 or 6), so the notebook keeps a scrollable trail.

**Teaching off:** same questions, decisions, and best practices; card says `Code: notebook, Step <n>/14` instead of a snippet; short notebook markdown (no Altair feature / How it works / Try); named code parts (`base`, `bars`, `pick`, `map_m`, …) in **building-block cells** that never display or save, and **one last cell**, always the last cell of the notebook, that renders the current chart(s) and saves the PNG (see **Keep it last**). After each decision, edit the cells it touches in place and re-run them, then the last cell, so the notebook shows the chart as it stands at that step, once; the last cell's first line is a comment naming the step, e.g. `# Step 6/14: colour`, so a half-built chart does not read as a bug. That is the [step cycle](#step-cycle), run once per step and per view, even on "go with your defaults". Step 14 checks each state by changing the building blocks and re-running the last cell, which saves the PNGs; no other cell ever saves, displays or renders a check.

**Mid-switch:** off → on: add the full template and a new chart cell from the next step; leave the building-block cells and the last cell where they are; offer to backfill earlier steps. on → off: chart cells written before the switch stay as they are, as the record of what was done; from then on, building-block cells hold the chart code and one last cell at the bottom renders it. From the switch on, only that last cell displays or saves a chart.

## Grammar of Graphics (teaching mode on)

Before grammar step 2, add one short notebook markdown section (and a one-paragraph recap on the step 2 card the first time). Use the same four-part explanation as best practices (here the **rule** is the concept).

**Layered grammar (what you are building each step):**

- **Rule:** A chart is built in layers. Data is your DataFrame at the grain you plot. Transforms (aggregate, bin, calculate) work like a pandas groupby but inside the chart. A mark is the shape drawn: bar, point, line. Encodings say which column drives x, y, colour or size; ggplot calls them aesthetic mappings. Position adjustment is stacking or dodging. Scales turn values into pixels or colours, and axes and legends are their guides. The coordinate system is Cartesian or a map projection. Facets draw one panel per group. Composition layers or places views side by side. Vega-Lite adds selections, called **params** since Vega-Lite 5, for interaction.
- **Why:** Naming the layer stops you from mixing “colour palette” with “grain of the table.” Each skill step adds one layer so the spec stays readable.
- **Kind:** Teaching concept, not a best practice: a framework for describing what a chart is made of (Wilkinson’s grammar, which Wickham’s layered version builds on).
- **Sources:** Wilkinson 2005, *The Grammar of Graphics*, 2nd ed., Springer, [doi:10.1007/0-387-28695-0](https://doi.org/10.1007/0-387-28695-0); Wickham 2010, “A Layered Grammar of Graphics”, *JCGS*, [doi:10.1198/jcgs.2009.07098](https://doi.org/10.1198/jcgs.2009.07098).

**Altair / Vega-Lite (how this skill implements it):**

- **Rule:** Altair builds a Vega-Lite JSON spec; Vega-Lite is a declarative grammar of interactive graphics—marks, encodings, scales, composition, and params in one spec.
- **Why:** The notebook follows spec structure, not arbitrary script order; `to_dict()` is the map of what each step added.
- **Kind:** Teaching concept, not a best practice: how the library works (one paper). Satyanarayan et al. 2017 call interactive state **selections**; [Vega-Lite 5 parameter docs](https://vega.github.io/vega-lite/docs/parameter.html) use **params** (what Altair 6.3 targets).
- **Sources:** Satyanarayan, Moritz, Wongsuphasawat & Heer 2017, “Vega-Lite: A Grammar of Interactive Graphics”, *IEEE TVCG* 23(1):341–350, [doi:10.1109/TVCG.2016.2599030](https://doi.org/10.1109/TVCG.2016.2599030).

Put **Grammar component:** in every notebook template using the **Fixed step order** table below (that column is the only vocabulary).

Teaching off: skip this **Grammar of Graphics** section after step 1c; still record **Grammar component:** from the Fixed step order table in each step section.

## Data preparation (before grammar step 2)

Run this **dialogue phase** after intent (step 1), Altair version (step 1b), and teaching mode (step 1c), **before** grammar step 2, whenever the loaded table is not yet clean enough to plot.

**Goal:** every transform is an explicit user decision. Nothing silent: no hidden filters, no implied geography, no dropped rows without counts.

**Rules (same as main skill):** one question per turn; recommend then ask; read the data yourself.

**Typical sequence (adapt to the dataset):**

0. **Dataframe library (before profiling)** — Recommend **pandas** for Altair (types infer cleanly); name **polars** when preparation on a large file dominates. Ask and wait. **No profiling code** until the user answers (no `import pandas`, no `import polars`, no reads of the table for fill rates).
1. **Analysis scope (label the frame)** — If the chart is a **subset** of the loaded table (a country, period, category, or any other slice), apply that **strict** filter **before** profiling fill rates or value counts. Use the columns and values that actually define the slice, not a looser proxy. Build **`df_work`**, print **rows before / after**, and **label every table** with that slice (name the slice and the row count). Do not profile the unfiltered table while calling it the slice. **One job per cell:** filter-only cell; separate cell if you assign `df_work`.
2. **Starting table & candidate columns** — Which path or variable is the source of truth on **`df_work`**? **Candidate-column profiling (required):** for each column that could encode a **category** (e.g. a category or tag field), show (a) **fill rate** on `df_work` and (b) **distinct values** with counts and shares, flagging **placeholders** (`unknown`, `en:unknown`, `(null)`, empty, etc.). Surface the dominant placeholders in chat and **recommend then ask**: drop, keep, or remap to a bucket—show **rows removed** if the user drops. Never skip value counts for category columns you might encode. **Structure:** **cell A** `import pandas as pd` only; **cell B** helpers only; **cells C…** one **`column_fill_profile` + `column_value_profile` call pair** per candidate column (two lines or two adjacent one-line cells); **display cell** concatenates `profile_rows` / `value_rows` only. No DuckDB `UNION ALL` across columns.

Layout (markdown in the notebook):

```text
## Data prep: scope + candidate columns
Cell 1 — import pandas as pd (line 1 only)
Cell 2 — column_fill_profile + column_value_profile helpers
Cell 3 — slice filter: n_before, n_after (one job)
Cell 4 — df_work = ... if not done in cell 3
Cell 5 — profile the first candidate column only (fill + value tables)
Cell 6 — profile the next candidate column only
Cell 7 — display concat(profile_rows), concat(value_rows)
```

Runnable pattern (pandas, **after** item 0; **one** fenced setup below—extra columns are **new notebook cells** that only `append`, not another fence):

```python setup
import pandas as pd

PLACEHOLDER_VALUES = frozenset({"", "unknown", "en:unknown", "(null)", "nan", "none"})

def is_null_or_placeholder(s: pd.Series) -> pd.Series:
    as_str = s.astype(str).str.strip().str.lower()
    return s.isna() | as_str.isin(PLACEHOLDER_VALUES)

def column_fill_profile(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    s = frame[column]
    good = ~is_null_or_placeholder(s)
    return pd.DataFrame(
        [{"column": column, "fill_rate": round(float(good.mean()), 4), "n_filled": int(good.sum()), "n_rows": len(frame)}]
    )

def column_value_profile(frame: pd.DataFrame, column: str, top_n: int = 12) -> pd.DataFrame:
    # On `*_tags` columns, split comma lists before counting if you need per-tag placeholders.
    s = frame[column]
    as_str = s.where(s.notna(), "nan").astype(str).str.strip()
    counts = as_str.value_counts().head(top_n)
    out = pd.DataFrame({"value": counts.index.astype(str), "n": counts.to_numpy()})
    out["share"] = (out["n"] / len(frame)).round(4)
    out["is_placeholder"] = out["value"].str.lower().isin(PLACEHOLDER_VALUES)
    out.insert(0, "column", column)
    return out

def drop_nulls_and_placeholders(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    mask = ~is_null_or_placeholder(frame[column])
    n_before = len(frame)
    out = frame.loc[mask].copy()
    print(f"dropped {n_before - len(out)} / {n_before} rows ({column}: nulls + placeholders)")
    return out

df_work = pd.DataFrame(
    {
        "category": ["Cheese", "unknown", "unknown", "", "Fruit"],
        "tags": ["organic", "", "organic", "x", ""],
    }
)
profile_rows = [column_fill_profile(df_work, "category")]
value_rows = [column_value_profile(df_work, "category")]
```

Per-column cells in the notebook (kernel has helpers and lists):

```text
profile_rows.append(column_fill_profile(df_work, "tags"))
value_rows.append(column_value_profile(df_work, "tags"))
```

After value tables exist for a category column, **recommend then ask** what to do with flagged placeholders; on approval, use **`drop_nulls_and_placeholders`** in a **new** cell (same mask as profiling) before `groupby`, cache writes, or plotting so zero null/placeholder rows leak into aggregates.

3. **Audience & grain** — What is one row? What comparison needs which grain?
4. **Geography / position signal** — If the chart uses place: which **original column(s)** define it, and at what **resolution**? Challenge mixing incompatible resolutions.
5. **Filters** — Propose one filter at a time. Before and after each: row count. Ask **why** rows drop. User approves or tightens (**cleaning is a question first**).
6. **Missing & ambiguous values** — For each encoded field (especially category columns): keep, drop, map to a bucket, or separate facet? Tie back to the **value profile** table. User chooses (**cleaning is a question first**).
7. **Record** — **Required** markdown decision block in the notebook whenever a cleaning rule was applied: columns used, each filter with before/after row counts, missing policy, geography resolution, and **decided by: user** per rule.

Stop when the user says the table is ready, or when you can state the working frame in one line. Then enter **grammar step 2**.

If the user skips prep with acknowledged gaps, note those gaps once and still ask before any filter in later steps.

## Fixed step order

After data preparation when needed, go through the steps in this order **without jumping ahead** (e.g. do not run encodings before mark, scales before field details, or step 12 before step 8–9). Skip a step only when it does not apply or the user says so, in chat **and** in the notebook as one line (`Step 11/14 skipped: not a map`). With several views, steps 5 to 11 run **once per view**, view by view in the order of the step 4 plan (view A's steps 5 to 11, then view B's, then view C's); steps 12 to 14 then run once for the whole chart. **Every view goes through every one of steps 5 to 11**, in order, each step as its own [step cycle](#step-cycle), even when the user says "go with your defaults". Say which view you are on; never two headings for the same step **and** view; never jump to the first static chart or step 12 while a view still has steps 5 to 11 without a section or skip line.

| # | Step | Grammar component | Question to adapt |
| --- | --- | --- | --- |
| 2 | Data | Data — table at plot grain | Which dataset: a variable already loaded, a file path, or a URL? Which columns matter? Then inspect and report. Show the **candidate-column table** and **value profiles** from data prep (including placeholders), or build them now if prep was skipped (if skipped, **ask dataframe library before any import**, same as data prep item 0). If library was chosen in prep, record **Your choice** only. **Cache:** recommend DuckDB, cleaned parquet, `joblib.Memory`, `functools.cache`, or none; ask **before** cache read/write code. **Cache rules:** (1) **write is its own cell** after the user approves that aggregate; (2) **each path is written once**; (3) filtered table → new filename or no cache; (4) never filter + write + `head()` in one cell; (5) session parquets under **`tables/notebooks/.session_cache/`** (gitignored)—**not** beside the `.ipynb` under `notebooks/`. |
| 3 | Summaries | Statistical transformation | For each field: show each value, a distribution, counts, or means/medians? Which bin size or time unit? Any filter? Computed before the chart or in the spec? **Worked measure example:** if the measure is not a plain count, add a 2–3 row numeric worked example in the notebook and a one-line definition on the chart. |
| 4 | Views | Composition — view plan | One view or several? If several: which fields go in which view, and how are the views connected? |
| 5 | Mark | Geometric object (mark) | Which shape lets the reader make the comparison from step 1? |
| 6 | Encodings | Aesthetic mappings — channels | For each field in this view, which channel: x, y, colour, size, shape, opacity, tooltip, or none? Which comparison goes on position? |
| 7 | Overlap | Position adjustment | **Recommend** stack vs dodge vs transparency first, then ask: do marks overlap or stack? Stack, normalize, dodge, or transparency? |
| 8 | Field details | Aesthetic mappings — types, sort, format | Types are inferred from the data; confirm them. Natural order? Precision and units? Time unit? Codes posing as numbers? |
| 9 | Scales and guides | Scales and guides | Domain, zero, colour scheme? Which axes and legends does the reader need? |
| 10 | Small multiples | Facet | Would one panel per group make the comparison easier, or repeat it? |
| 11 | Projection (maps only) | Coordinate system (projection) | Which projection, and does it distort what the reader compares? |
| 12 | Wiring the views | Composition and interaction (params, linking) | **Only after [Phase 1](#phase-1--static-to-interactive) approval** (or explicit “add no interaction”): layer, concatenate, or link with a selection? Shared or independent scales? What should a brush or click change in the other views? One new param or link per turn; tooltips for interaction get their own cell. |
| 13 | Text | Guides and annotation | What should the title say, given step 1? Units on axes? Data source? (Exploration titles: ask; no sourced rule.) |
| 14 | Check | Whole spec — integrity check | How could a careless reader misread this chart? Include the **States checked** list — each selection and control, how verified or **untested**. |

Grammar component names in this table are the only labels for templates, Finish, and `best-practices.md` step rows. Wickham (2010) and Satyanarayan et al. 2017 back the layered grammar; Vega-Lite 5 **params** (Altair 6.3) supersede the 2017 paper’s **selections** naming.

### Step cycle

One step is one cycle, for each view, steps 5 to 14 and every step after a change. Run it in full before the next step starts, also when the user says "go with your defaults" (defaults only means you answer the step's question with your recommendation instead of asking):

1. **Write this step only.** Add this step's notebook section as its own cell (`## Step <n>/14 (view <name>): <title>`, or its one `Step <n>/14 (view <name>) skipped: <reason>` line), and write only this step's code into the building-block cells. Never batch several steps' notes into one cell, or several steps' code into one edit.
2. **Render.** Re-run the building-block cells you edited, then the last cell, with its first line changed to `# Step <n>/14 (view <name>): <title>` (teaching on: run this step's new chart cell). A skipped step still re-runs the last cell if anything in the chart changed since the last render.
3. **Open the PNG.** Open the PNG this render saved and look at it (not only its printed width), with the [PNG checks](#png-checks).
4. **Next step.** Only now start the next step.

A view appears in the render at its own step 5: from then on, the last cell composes it with the views before it. The first static chart is never the first render of a view, and Finish never catches up on a missed cycle.

## After the first static chart

**Checkpoint:** The **first static chart** is the earliest render with the chosen mark, encodings, and scales, and **no** `add_params`, `selection_*`, or selection-driven `transform_filter`. Usually after step 9 (or step 6 if no further scale/legend work). **Pause** before step 12 code until Phase 1 is resolved.

### Phase 1 — Static to interactive

**Purpose:** Decide whether interaction earns its place for the step 1 comparison—not every chart needs it.

1. State what the **static** chart already shows (one line).
2. Name **at most two** interaction patterns that could help: interval brush, point click (`alt.selection_point`), bound `alt.param` (dropdown), layer/concat link (`|` or `&`), highlight-only opacity (`alt.when`), richer **tooltips** (only if the reader task needs detail on hover).
3. **Recommend one** interaction, one-line **why** it fits step 1, name alternatives, **ask**. Wait.
4. If the user declines interaction: record **Your choice: static only (no step 12 interaction)** in the notebook; skip step 12 interaction cells; continue step 13–14 on the static spec. That single outcome replaces offering separate “no interaction” and “static only” paths.
5. If the user accepts: step 12 adds **one** interaction at a time—`add_params` in one cell, `transform_filter` or `alt.when` in the next; linked views in separate cells; verify each state in step 14 (teaching off: from the last cell only, see [Chart cells](#chart-cells-by-teaching-mode)).

**Best practice on the card (when recommending):** use wiring rows from [`best-practices.md`](best-practices.md) (e.g. Becker & Cleveland 1987 for brush; Shneiderman 1996 for overview-first)—**not** the internal step label.

Runnable pattern (only after user approves a brush; synthetic `df`):

```python chart
import altair as alt

static_points = alt.Chart(df).mark_point().encode(x="value:Q", y="n:Q", color="category:N")
brush = alt.selection_interval(encodings=["x"], name="brush")
interactive_points = static_points.add_params(brush)
interactive_points.to_dict()
```

Linked filter (notebook: second cell—kernel already has `brush` and `static_points`):

```text
filtered_bars = alt.Chart(df).mark_bar().encode(
    x="sum(value):Q", y="category:N",
).transform_filter(brush)
chart = static_points & filtered_bars
```

Self-contained check (snippet test):

```python chart
import altair as alt

brush = alt.selection_interval(encodings=["x"], name="brush")
points = alt.Chart(df).mark_point().encode(x="value:Q", y="n:Q", color="category:N").add_params(brush)
bars = alt.Chart(df).mark_bar().encode(x="sum(value):Q", y="category:N").transform_filter(brush)
(points & bars).to_dict()
```

### Phase 2 — Taking a step back

**When:** After step 14, or after a static-only finish.

1. Summarize **insights from the data** (plain language). Counts and shares must match the **printed final plotted dataframe summary** in the notebook—never earlier tables.
2. Ask how the chart should **communicate** those insights: title stating the finding, annotation, emphasis (which channel carries the message), **declutter** (drop encodings that distract), **scale honesty** (zero bar baseline, fixed colour domain, show *n* where groups are small—sources from **Source** column only).
3. **Recommend** one improvement at a time; **ask** before changing the spec.
4. If a chart-critique skill is installed, **offer an explicit hand-off**: `@grill-my-chart` with step 1 intent and the current chart path or spec—do not critique in this skill (see the grill-my-chart skill, **Hand-off after grilling**, when grilling finishes).

Record Phase 2 answers in markdown (`## Taking a step back`) even when the user keeps the chart unchanged.

## Concepts to explain (teaching mode on)

The first time each concept appears, add up to four lines under **How it works** in the notebook (or on the card if no notebook yet). Later steps: one line or nothing if unchanged.

| Concept | First comes up | What to explain the first time | Docs |
| --- | --- | --- | --- |
| How Altair works | step 2 | Altair writes a JSON spec. Vega-Lite draws it in the browser, with the data embedded, hence the 5,000-row limit. `to_dict()` shows the spec. | [Altair data guide](https://altair-viz.github.io/user_guide/data.html) |
| Grain and tidy data | steps 2–3 | The grain is what one row stands for: one mark, or one unit per filter value. Pre-aggregating picks a grain, not a reshuffle of tidy vs wide. | [Altair data guide](https://altair-viz.github.io/user_guide/data.html) |
| Marks | step 5 | A mark is the shape drawn. Fixed properties sit on the mark; data-driven ones are encodings. | [marks](https://altair-viz.github.io/user_guide/marks/index.html) |
| Encodings, channels, types | steps 6, 8 | Each channel maps to a field. Type (`:Q`, `:O`, `:N`, `:T`) picks scale and legend. Shorthand like `"sum(x):Q"` aggregates in the spec. | [encodings](https://altair-viz.github.io/user_guide/encodings/index.html), [type](https://vega.github.io/vega-lite/docs/type.html) |
| Transforms | step 3, again at 12 | Order: filter, then aggregate or joinaggregate, then calculate. Spec vs dataframe is a choice: recommend in-spec when a selection must change it; ask. | [transforms](https://altair-viz.github.io/user_guide/transform/index.html) |
| Scales, domains, legends | step 9 | Scale type, domain, colour scheme, `reverse`. Fixed domain vs refit after filtering. Legend is the scale's guide. | [scale](https://vega.github.io/vega-lite/docs/scale.html) |
| Params and selections | step 12 | Point vs interval selections, `fields`. Selection as condition in `when` and `transform_filter`. `bind` → widget. Clearing and toggling. | [parameter](https://vega.github.io/vega-lite/docs/parameter.html), [selection](https://vega.github.io/vega-lite/docs/selection.html), [bind](https://vega.github.io/vega-lite/docs/bind.html) |
| Composition | step 4 (plan), 11 | `+` layers with shared scales by default; `\|` and `&` place views; `resolve_scale` splits scales. | [compound charts](https://altair-viz.github.io/user_guide/compound_charts.html), [scale resolution](https://altair-viz.github.io/user_guide/scale_resolve.html) |

Workarounds (`to_dict()`/`from_dict()` to share views, `labelExpr` to switch a scale, etc.) get their own **How it works**: what Altair cannot do directly and why the workaround is safe. Teaching off: one line only if it changes what the reader sees.

## Notebook

Write the walk-through as a notebook, **one section per step**. The file must exist from **step 1** onward.

**Setup cell (once, after step 1):**

```python setup
from pathlib import Path
import sys

_root = Path.cwd()  # the notebook's folder; never search the folders above it
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))
```

Prefer chart code that only needs the user’s data paths and the dataframe library they chose—**not** `from scripts…` imports. Never look for files (a `pyproject.toml`, a project root, helpers) in the folders above the working directory: only the working directory and the paths the user gives you. If the user explicitly needs a helper that lives elsewhere, ask for its path, and confirm the setup cell ran in the same kernel first.

Each section starts with a markdown cell from the template for the current mode. Then **one or more code cells** add **only this step's layer change**:

- **One job per cell:** imports alone; helpers alone; filter with counts alone; assign `df_work` alone; one profiling column alone; one cache write alone—never `import` + helper, or slice filter + build frame, in one cell.
- **Cell ids:** every code and markdown cell needs an `id` (nbformat 5). If Jupyter warns `MissingIDFieldWarning`, assign `id` (e.g. eight hex chars from `uuid.uuid4().hex[:8]`) on **every** cell before the step is done.
- **Never** two grammar steps in one cell, except teaching-off building-block cells and the last cell, which hold the chart as it stands; each step edits only its own lines there.
- **Never** combine filter, aggregate, and chart build in one cell when they belong to separate turns—split them.
- **Never** combine a dataframe transform with **writing the cache** (`to_parquet`, DuckDB `COPY`, etc.) in one cell—the write is always the next cell after the user approved the transform.
- **Never overwrite a cache file** with a filtered subset—use a new path or skip caching the filter step.
- **Hard cap: 40 lines per code cell** (fewer is better), including **data prep** profiling. Teaching off, split a growing chart into more building-block cells instead. Candidate profiling: **one column per cell** (see data prep layout)—not one union query for all tag fields.
- **Before run:** count lines in each new code cell; if **>40**, split before save or execute.

Before you say a step is done: **save**, **run the new cells in the notebook kernel** (cwd = notebook folder), and fix errors. Keep the chat card short and point to `## Step <n>/14: <title>`.

### Chart cells by teaching mode

In Jupyter or marimo, the user sees the chart grow in the notebook in both modes. A step "changes the chart" when it changes the spec (mark, encodings, transforms in the spec, scales, layout, params, text); data prep steps and skipped steps do not.

- **Teaching on: one new chart cell per step.** Each step that changes the chart ends its section with a **new** code cell that displays the chart as it stands after that step (e.g. `chart` as the cell's last line). Earlier chart cells stay as they are, so scrolling up shows how the chart grew.
- **Teaching off: building-block cells, and only the last cell renders.**
  - **Building-block cells.** Split the chart code into cells for changes that can be made on their own, so no cell is giant: the data transform for the chart, the base encodings, each sub-chart (`base`, `bars`, `map_m`, …). A building-block cell only defines names: it **never displays a chart and never saves anything**.
  - **Edit in place.** Once a building-block cell exists, **edit it in place** with the notebook's edit tool. Never delete it and insert a new one, and never add a new version of it below (no `bars_v2` cells).
  - **Only the last cell renders.** The **last cell** of the notebook composes the current chart(s) from the building blocks, **displays** them (`chart` as its last line) and does the **PNG self-check save** and the width check. Create it at the first step that gives a mark something to draw (usually step 5), never later; this is not optional, even when the user says "go with your defaults". Its first line is a comment naming the step, e.g. `# Step 6/14: colour`; update it every step, so a half-built chart does not read as a bug. Never put the PNG save in another cell.
  - **Re-run, never stack.** After each step, re-run the building-block cells you edited, then re-run the last cell. **Never stack rendered versions**: no second rendering cell, no rendered chart per step; the notebook shows each chart once, as it stands now, in the last cell.
  - **Every step re-renders, even on defaults.** Every step, for every view, is one [step cycle](#step-cycle) (write that step, re-run the last cell with its first line, open the PNG), steps 13 and 14 too. "Go with your defaults" never means batching steps. No step may be skipped silently, merged with another step, or batched into Finish.
  - **Keep it last.** Add the last cell at the **end** of the notebook, at an explicit position: read the notebook's cell list, then insert the new cell below the current last cell by its id, or at the end index (the current cell count; `-1` only when the tool documents `-1` as append). Tool names differ; one example is Jupyter AI's notebook tools, `add_cell` with `cell_id` = the last cell's id and `add_above=False`. Never rely on a tool's default position: with no anchor, some tools insert below the focused cell, which can be anywhere. Every cell added later (data prep, building blocks, step markdown) goes **above** it: insert it before the last cell, by the last cell's id (in the example tool, `add_above=True`). Before you call it the last cell (on a card, in a summary, at Finish), read the cell list and check that it really is the last cell. If any cell sits below it, move it to the end (with a move tool if there is one; otherwise add a copy below the current last cell, delete the old one, and re-run the copy: the one allowed delete-and-re-add) and say so.
  - Put new building-block cells, each step's markdown and other non-chart cells (data, printed counts) **above** the last cell. Cells above it must not display or save a chart; the one exception is chart cells written before a switch from teaching on, which stay as they are (see **Mid-switch**).
  - **Checks only in the last cell.** No cell except the last one ever saves, displays or renders a verification PNG. Verification renders (selection-state PNGs, width checks) happen only in the last cell. A check that needs a different state (a selection value, a filter value) is done by changing the building blocks (e.g. a selection's `value=`) and re-running the last cell, then undoing the change and re-running it again; never by a side chart, a second selection, or a new chart cell, even one that only saves. Remove temporary check lines once the PNG is saved.
  - A selection is defined once, in a building-block cell, and `add_params` goes on its owner sub-chart only (see **One selection, one owner**): one layer of one view, never two.
- **Both modes:** keep the renderer already active; do not call `alt.renderers.enable`, so the charts stay interactive. Save the PNG from the cell that displays the chart (teaching off: the last cell), after each re-run: `chart.save(path, scale_factor=1)` (vl-convert) to a folder next to the notebook (create it first: `Path("chart_checks").mkdir(exist_ok=True)`), then look at it before you describe the chart. Outside a notebook, the script keeps one chart definition and you save the same PNG after each step.
- **Teaching off example:** see `examples.md`, *Chart cells in the notebook*.

#### Width budget

A notebook output area is about 900 px wide (a heuristic: padding and screen width vary); anything wider is clipped on the right in the notebook, even when the saved PNG shows the whole chart. In both modes:

- The **whole chart, including legends and titles, fits about 900 px wide.** Size the panels from that budget (e.g. `width` per view = budget / number of columns, minus axis labels), put a legend at the bottom or top (`legend=alt.Legend(orient="bottom")`) instead of on the right of a wide layout, or use `autosize=alt.AutoSizeParams(type="fit", contains="padding")` with an explicit total `width`.
- **Check it in numbers, not by eye.** Read the saved PNG's pixel width and divide by the scale factor; with `scale_factor=1`: `png_width = int.from_bytes(Path(path).read_bytes()[16:20], "big")` (the PNG header). If `png_width` is over 900, resize and re-run before you go on.

#### PNG checks

Look at each saved PNG for these before you describe the chart or call the step done:

- **More reads as more.** On a sequential scale for a magnitude (counts, totals, shares), darker or more saturated means more. Find the largest value in the plotted table and check its mark in the PNG: it must not be the palest. If it is, fix the scale (scheme, domain, or `reverse`) or say why on the card.
- **Nothing clipped.** Every view, axis label, legend, and title is inside the image, with no edge cut off (often the right side of a side-by-side layout). If something is cut, adjust `width`/`height` or the layout (e.g. `autosize`), save again and re-check.
- **Every encoding shows.** Each channel set so far is visible in the PNG from the step that sets it (colour from step 6 on, not first at step 11). If a colour encoding shows as one flat colour, something overrides it or matched nothing: a mark-level `fill` or `color` (e.g. `mark_geoshape(fill=...)`) beats the `color` encoding in Vega-Lite, and a lookup with no matching ids leaves every mark empty. Fix it in this step; for a grey no-data background on a map, follow [Maps with land and sea layers](#maps-with-land-and-sea-layers).
- **Fits the notebook.** The PNG's pixel width (divided by the scale factor) is at most the [width budget](#width-budget), about 900 px. A PNG that shows the whole chart can still be clipped in the notebook if it is wider.

Cache write pattern (aggregate approved; filter in a later cell; paths under gitignored cache dir):

```python setup
from pathlib import Path

cache_dir = Path("tables/notebooks/.session_cache")
cache_dir.mkdir(parents=True, exist_ok=True)
df_agg = df.groupby("category", as_index=False)["value"].sum()
df_agg.to_parquet(cache_dir / "working_agg.parquet")
```

**Template, teaching on** (markdown before code):

```text
## Step <n>/14 (view <name>): <step>
**Grammar component:** <copy the Grammar component column from Fixed step order for Step <n>/14>
**Best practice:** <rule>. <why>. <strength: classic / well supported / single source / taste, and where it applies>.
**Correctness:** <only for a correctness rule, instead of Best practice and Sources: rule. why.>
**Sources:** <≤2 works copied verbatim from best-practices.md Source column>
**Your choice:** <the user's decision, in their words>
**Altair feature:** <API name(s)> → <Vega-Lite concept, with a docs link>
**How it works:** <4 lines at most, only if the code doesn't make it obvious>
**What changes in the chart:** <one line the reader can check in the render>
**Try:** <optional one-line edit to run>
```

**Template, teaching off:**

```text
## Step <n>/14 (view <name>): <step>
**Grammar component:** <copy the Grammar component column from Fixed step order for Step <n>/14>
**Best practice:** <rule>. <why>. <strength>.
**Sources:** <same as teaching on>
**Correctness:** <only for a correctness rule, instead of Best practice and Sources>
**Your choice:** <the user's decision, in their words>
**Chart cells:** <which building-block cells this step added or edited, e.g. "colour scale in `map_m`"; the last cell re-renders>
```

Working rules (candidate-column table, cleaning is a question first, worked measure example, verify interactions, save the notebook) appear in the notebook as **Your choice** and decision blocks, not as **Best practice** rows.

## Step card

After the user answers, reply in this shape. One line: `Mode: teaching on` or `Mode: teaching off`. Then run the step's [step cycle](#step-cycle) before the next card; on "go with your defaults", one card (or one skip line) and one cycle per step and view, never one card for several steps.

**Teaching on:**

```text
**Step <n>/14: <step>** (view: <name>, if several)
Mode: teaching on
<Recommend/ask lines if this step has a new choice>
Best practice: <rule>. <why>. <strength: classic / well supported / single source / taste>.
Sources: <≤2 works copied verbatim from best-practices.md Source column>
(or, for a correctness rule, one line instead of the two above) Correctness: <rule>. <why>.
Your choice: <user's decision; or one follow-up if against a classic/well supported rule>
Altair: <smallest snippet with the user's field names>
Notebook: ## Step <n>/14: <step> (<what changed>)
Next: Step <n+1>/14: <step>. Ready?
```

**Teaching off:** same, but no Altair block; instead `Code: notebook, Step <n>/14`.

For step 2, the card also lists what you found in the data, the **candidate-column table**, and **top category values / placeholders** before any column is chosen.

For step 14, **recommend** the highest-risk misread you see (one line, why), then ask what to check; include the **States checked** list with per-row sources or **no source** as above.

## Snippets by step

Templates for Altair 6.3. Replace `df`, field names, and values with the user's. Each snippet runs on its own; show only the lines the step adds in the notebook.

**1. Data: load and inspect**

```python setup
import pandas as pd  # use polars only if the user chose it

df = pd.read_csv(path)        # or pd.read_parquet(path), or a dataframe already loaded
df = df[["category", "group", "level", "value", "n"]]  # the columns the user picked

summary = {
    "rows": len(df),
    "types": df.dtypes.astype(str).to_dict(),
    "missing_share": df.isna().mean().round(3).to_dict(),
    "distinct": df.nunique().to_dict(),
    "ranges": df.describe().loc[["min", "max"]].to_dict(),
}
```

```python chart
import altair as alt

base = alt.Chart(df)  # data only; the mark comes in step 5
url_chart = alt.Chart(url).mark_point().encode(x="value:Q", y="n:Q")  # data stays at the URL
# More than 5,000 rows in the spec: alt.data_transformers.enable("vegafusion")
```

**2. Summaries**

```python chart
# Counts per category, in the spec
counts = alt.Chart(df).mark_bar().encode(x="count():Q", y="category:N")

# A distribution: binned values
histogram = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", bin=alt.Bin(maxbins=20)),
    y="count():Q",
)

# Means per category
means = alt.Chart(df).mark_bar().encode(x="mean(value):Q", y="category:N")

# A share of each group's total, keeping the total for tooltips
shares = alt.Chart(df).transform_joinaggregate(
    total="sum(value)", groupby=["category"]
).transform_calculate(
    share="datum.value / datum.total"
).mark_bar().encode(x="share:Q", y="category:N", tooltip=["value:Q", "total:Q"])
```

**3. Views**

No code yet: write the plan as a short list, for example "View A: value by category (bars). View B: value vs n (points). A brush on B filters A."

**4. Mark**

```python chart
chart = alt.Chart(df).mark_bar()
```

**5. Encodings**

```python chart
chart = alt.Chart(df).mark_point().encode(
    x=alt.X("value:Q", title="Value (unit)"),
    y=alt.Y("n:Q", title="Count"),
    color="category:N",
    size="n:Q",
    tooltip=["category:N", "value:Q", "n:Q"],
)
```

**6. Position adjustment**

```python chart
# Stacked to 100 % within each category
stacked = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", stack="normalize", axis=alt.Axis(format="%")),
    y="category:N",
    color="level:O",
)

# Side by side instead of stacked
side_by_side = alt.Chart(df).mark_bar().encode(
    x="category:N",
    xOffset="level:O",
    y="value:Q",
    color="level:O",
)
```

**7. Field details**

```python chart
chart = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", axis=alt.Axis(format=".1f"), title="Value (unit)"),
    y=alt.Y("category:N", sort="-x"),
    color=alt.Color("level:O", sort=LEVEL_ORDER),
    tooltip=[alt.Tooltip("value:Q", format=".1f"), "level:O"],
)
```

**8. Scales and guides**

```python chart
chart = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", scale=alt.Scale(zero=True)),
    y="category:N",
    color=alt.Color(
        "level:O",
        sort=LEVEL_ORDER,
        scale=alt.Scale(domain=LEVEL_ORDER, scheme="blues"),
        legend=alt.Legend(title="Level"),
    ),
)
```

**9. Small multiples**

```python chart
chart = alt.Chart(df).mark_bar().encode(
    x="value:Q",
    y="category:N",
).facet(row="group:N")
```

**10. Projection (maps only)**

```python chart
chart = alt.Chart(shapes).mark_geoshape().encode(
    color="value:Q",
).project(type="mercator")
```

##### Maps with land and sea layers

Layer a map **bottom to top**: sea areas first, then an opaque land base with every land shape (the grey no-data background), then the land values, filtered to the rows that have data. Sea polygons often cross the coast; the land base covers that part, so a sea area never paints over land. Each data layer gets only its own rows (sea rows on the sea shapes, land rows on the land shapes). Never put a sea layer above land, and never lower a layer's opacity to let the other show through. In the PNG, every coastline must show land colours, not a sea tint.

```python chart
# Bottom to top: sea areas, opaque land base, land values (rows with data only)
sea_layer = alt.Chart(sea_shapes).mark_geoshape(stroke="white").encode(color="value:Q")
land_base = alt.Chart(shapes).mark_geoshape(fill="#e8e8e8", stroke="white")
land_values = (
    alt.Chart(shapes)
    .mark_geoshape(stroke="white")
    .transform_filter("isValid(datum.value)")
    .encode(color="value:Q")
)
land_and_sea = alt.layer(sea_layer, land_base, land_values).project(type="equalEarth")
```

**11. Wiring the views**

```python chart
# Overlay on shared axes — identical sort on every layer (no sort="-x" on one layer only)
order = df.sort_values("value", ascending=False)["category"].drop_duplicates().tolist()
y_cat = alt.Y("category:N", sort=order)
bars = alt.Chart(df).mark_bar().encode(x="value:Q", y=y_cat)
labels = alt.Chart(df).mark_text(align="left", dx=3).encode(x="value:Q", y=y_cat, text="n:Q")
layered = bars + labels  # same as alt.layer(bars, labels)

# Side by side (|) or stacked (&), with independent colour scales
side = (bars | alt.Chart(df).mark_point().encode(x="value:Q", y="n:Q", color="level:O")).resolve_scale(
    color="independent"
)

# Linked views: a brush on the scatter filters the bars; only the scatter owns it (add_params), the bars filter on it
brush = alt.selection_interval(encodings=["x"], name="brush")
points = alt.Chart(df).mark_point().encode(
    x="value:Q",
    y="n:Q",
    color=alt.when(brush).then(alt.Color("category:N")).otherwise(alt.value("lightgray")),
).add_params(brush)
filtered_bars = alt.Chart(df).mark_bar().encode(
    x="sum(value):Q",
    y="category:N",
).transform_filter(brush)
linked = points & filtered_bars
```

One selection, one owner in a layered view (the warning-free pattern):

```python chart
# Layered view + linked view: one layer owns the click; the other layer and the other view only reference it
place_pick = alt.selection_point(fields=["category"], name="place_pick")
place_bars = alt.Chart(df).mark_bar().encode(
    x="sum(value):Q",
    y="category:N",
    opacity=alt.when(place_pick).then(alt.value(1)).otherwise(alt.value(0.3)),
).add_params(place_pick)  # the owner: this layer only
place_labels = alt.Chart(df).mark_text(align="left", dx=3).encode(
    x="sum(value):Q", y="category:N", text="sum(value):Q"
)  # no add_params: a layer that only shows
level_bars = alt.Chart(df).mark_bar().encode(x="sum(value):Q", y="level:N").transform_filter(place_pick)
owned = (place_bars + place_labels) | level_bars  # no dedup warning
```

```python chart
# A click on one view highlights the same category in another
pick = alt.selection_point(fields=["category"], name="pick")
legend_bars = alt.Chart(df).mark_bar().encode(
    x="count():Q",
    y="category:N",
    opacity=alt.when(pick).then(alt.value(1)).otherwise(alt.value(0.3)),
).add_params(pick)
highlighted_points = alt.Chart(df).mark_point().encode(
    x="value:Q",
    y="n:Q",
    opacity=alt.when(pick).then(alt.value(1)).otherwise(alt.value(0.1)),
)
clicked = legend_bars | highlighted_points

# Category click filters another view; recompute shares for the selection (filter before joinaggregate)
category_pick = alt.selection_point(fields=["category"], name="category_pick")
filtered = alt.Chart(df).transform_filter(category_pick).transform_joinaggregate(
    total="sum(value)", groupby=["group"]
).transform_calculate(
    share="datum.value / datum.total"
).mark_bar().encode(x="share:Q", y="group:N").add_params(category_pick)

# A dropdown bound to a parameter, used as a filter
choice = alt.param(
    name="group_choice",
    value="a",
    bind=alt.binding_select(options=["a", "b"], name="Group "),
)
dropdown = alt.Chart(df).mark_bar().encode(x="value:Q", y="category:N").add_params(
    choice
).transform_filter(alt.datum.group == choice)
```

**Filtered population** — Altair demo for the **12. Wiring** rows *scales across filter states*, *small n*, *class breaks*, and *minimum n for refitting*, and the step 12 *recompute* correctness rule, in [`best-practices.md`](best-practices.md):

- **Share on position:** bar length is `share` within the brushed selection; colour tiers are secondary (*scales across filter states*).
- **Subset minimum and tiers:** no colour refit and global \[0, 1\] tier breaks below `MIN_SUBSET_N`; min–max rescale within the selection at or above; banner states which mode (*minimum n for refitting* — author design).
- **Unit minimum:** units with `unit_count` below `MIN_UNIT_N` render at reduced opacity (0.3) (*small n*).
- **Labels:** live subset *n* and both thresholds appear in the banner text (thresholds as minimums).

```python chart
# Filtered population (12. Wiring rows in best-practices.md): overview holds the brush; detail filters on it only.
MIN_SUBSET_N = 4
MIN_UNIT_N = 2

year_brush = alt.selection_interval(encodings=["x"], name="year_brush", empty=True)
cat_click = alt.selection_point(fields=["category"], name="cat_click", empty=True)

tier_expr = (
    f"datum.N < {MIN_SUBSET_N} ? "
    "(datum.share < 0.2 ? 't1' : datum.share < 0.4 ? 't2' : datum.share < 0.6 ? 't3' : "
    "datum.share < 0.8 ? 't4' : 't5') : "
    "(datum.share_norm < 0.2 ? 't1' : datum.share_norm < 0.4 ? 't2' : "
    "datum.share_norm < 0.6 ? 't3' : datum.share_norm < 0.8 ? 't4' : 't5')"
)

year_overview = (
    alt.Chart(df)
    .transform_filter(cat_click)
    .mark_bar(color="lightgray")
    .encode(x=alt.X("year:O", title="Year"), y=alt.Y("count():Q", title="Records"))
    .add_params(year_brush)
)

share_by_category = (
    alt.Chart(df)
    .transform_filter(year_brush)
    .transform_aggregate(w="sum(value)", unit_count="count()", groupby=["category"])
    .transform_joinaggregate(W="sum(w)", N="sum(unit_count)")
    .transform_calculate(share="datum.w / datum.W")
    .transform_joinaggregate(min_share="min(share)", max_share="max(share)")
    .transform_calculate(
        share_norm=(
            "datum.max_share == datum.min_share ? 0.5 : "
            "(datum.share - datum.min_share) / (datum.max_share - datum.min_share)"
        )
    )
    .transform_calculate(colour_tier=tier_expr)
)

subset_banner = (
    alt.Chart(df)
    .transform_filter(year_brush)
    .transform_aggregate(records="count()")
    .transform_calculate(
        N="datum.records",
        subset_label=(
            f"'subset n = ' + datum.N + ' (min {MIN_SUBSET_N}); units faded below n = {MIN_UNIT_N}'"
        ),
        domain_note=(
            f"datum.N < {MIN_SUBSET_N} ? "
            "'Global colour breaks (subset below minimum)' : "
            "'Colours rescale within selection'"
        ),
        banner="datum.subset_label + '; ' + datum.domain_note",
    )
    .mark_text(align="left", baseline="top", fontSize=11, dx=8, dy=4)
    .encode(text="banner:N")
    .properties(height=44)
)

population_bars = share_by_category.mark_bar().encode(
    x=alt.X("category:N", title="Unit"),
    y=alt.Y("share:Q", title="Share within selection"),
    color=alt.Color(
        "colour_tier:O",
        scale=alt.Scale(domain=["t1", "t2", "t3", "t4", "t5"], scheme="blues"),
    ),
    opacity=alt.condition(f"datum.unit_count < {MIN_UNIT_N}", alt.value(0.3), alt.value(1)),
).add_params(cat_click)  # the owner: the bars layer, not the labels

population_labels = share_by_category.mark_text(dy=-8, fontSize=10).encode(
    x="category:N",
    y="share:Q",
    text=alt.Text("unit_count:Q", format="d"),
)

population_plot = alt.layer(population_bars, population_labels)
filtered_population = subset_banner & population_plot
linked_filtered_population = year_overview & filtered_population
```

**12. Text**

```python chart
chart = alt.Chart(df).mark_bar().encode(
    x=alt.X("value:Q", title="Value (unit)"),
    y=alt.Y("category:N", title=None),
).properties(
    title=alt.Title("Title for this chart", subtitle="Source: <dataset, date>")
)
```

**13. Check**

```python chart
chart = alt.Chart(df).mark_bar().encode(x="value:Q", y="category:N")
spec = chart.to_dict()  # read the Vega-Lite spec: types, transforms, scales, params
```

## Altair 6.3 notes

- Conditions: `alt.when(predicate).then(...).otherwise(...)`. `alt.condition(...)` still works if the user's code has it; do not call it an error.
- Selections: `alt.selection_point()`, `alt.selection_interval()`, `alt.param(...)`, attached with `.add_params(...)`. Not `selection_single`, `selection_multi`, or `add_selection` (deprecated since Altair 5.0).
- **One selection, one owner.** Define each selection once, with an explicit distinct `name=` (e.g. `name="brush"`). Exactly one subchart owns it: attach it with `.add_params(...)` only to the one subchart that owns it (the view the reader clicks or drags). Every other subchart only references it (`transform_filter`, `alt.when` or `alt.condition`). In a layered view (a map with a base layer, bars with text labels), the owner is **one layer**, the one the reader clicks (e.g. the choropleth, not the base map); the other layers and views only reference it. Never call `.add_params` on a `|` or `&` composition, and never on two layers or two concat members: Altair then copies the selection into each subchart and prints `UserWarning: Automatically deduplicated selection parameter with identical configuration`. That warning means this rule was broken: move `add_params` to the one owner and re-run. Never call it intentional, never accept it, and never silence that warning. If the reader should click in two views, recommend one owner and ask. Layered example: step 11's *one layer owns the click* snippet.
- Composition: `+` / `alt.layer`, `|` / `alt.hconcat`, `&` / `alt.vconcat`, `.facet(...)`, `.resolve_scale(...)`.
- Titles and subtitles: `alt.Title(text, subtitle=...)`. Themes: `alt.theme`, not `alt.themes`.
- Saving to PNG or SVG needs `vl-convert-python>=1.9`; large in-spec data uses VegaFusion 2 (`alt.data_transformers.enable("vegafusion")`, which needs `pyarrow`).
- **Dataframes:** recommend **pandas** for Altair 6.3 (encoding types infer from pandas columns). [Altair data guide](https://altair-viz.github.io/user_guide/data.html): polars and pyarrow support is experimental and needs declared types. Recommend polars when preparation on a large file dominates, then hand Altair a table at plot grain.

## Finish

After step 14, run **[Phase 2 — Taking a step back](#phase-2--taking-a-step-back)** before closing.

**Teaching on:**

- Walk through the final spec using the **Grammar component** values from the [Fixed step order](#fixed-step-order) table, in step order 2→14 (skip steps that do not apply). Under each heading, note which view owns it and link to `## Step <n>/14`. Mention workarounds once under the component they belong to.
- Add a last chart cell with the final chart, within the [width budget](#width-budget).
- Recap decisions with their best practices. No new judgments.
- Complete Phase 2; offer **`@grill-my-chart`** when installed (step 1 intent + chart path). Do not critique yourself.

**Teaching off:**

- The last cell already shows the final chart: check that it is still the notebook's last cell (see **Keep it last**), edit its first line to `# Final chart` in place, re-run the building-block cells you changed and then the last cell, and check its PNG (including the width budget). Do not add a new chart cell for the final chart. Finish never catches up on steps: every step up to 14 already ran its [step cycle](#step-cycle); if one did not, say so instead of hiding it in the final render.
- Recap decisions with their best practices.
- Offer the spec walk-through; do not show it unless the user asks.
- Complete Phase 2; same chart-critique hand-off offer as above.

If the user comes back with changes, resume at the step the change belongs to.

## How this skill evolves

- Aim: changes come from what evals reveal (see the repo's evals for this skill), written generically: no dataset names, case ids, or chart-specific values.
- Maintainers can also propose changes directly.
- Every snippet must keep running on the targeted Altair version; a test checks this.

## Files

- [`best-practices.md`](best-practices.md): rules with strength and primary sources (≤2 per card).
- [`examples.md`](examples.md): worked walk-throughs and filled notebook templates.

[^1]: [Altair user guide](https://altair-viz.github.io/user_guide/data.html)
[^2]: [Vega-Lite docs](https://vega.github.io/vega-lite/docs/)
