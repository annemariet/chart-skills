# grill-my-chart (Cursor skill)

Plain Markdown skill for **Socratic chart critique** on **any** Altair chart. Primary home: [`skills/grill-my-chart/SKILL.md`](SKILL.md).

Questions in `question-examples.md` are **generic templates**. The agent must **adapt** each one to the fields, marks, encodings, data preparation, and claim of the specific chart supplied — not recite OFF or talk-specific wording unless the user’s chart uses that data.

**Intent first:** complete an [`intent-card.md`](intent-card.md) before deep technical grilling — **objective** first (decides EXPLORE vs COMMUNICATE), then mode fields, then variants.

**Evolving the skill:** evals report **gaps**, not benchmark scores; skill edits generalize eval failures and must stay case-agnostic — do not load `evals/` during grilling (see `SKILL.md` → How this skill evolves).

## Use in Cursor

1. Reference the skill (`@grill-my-chart` or ask the agent to follow `grill-my-chart`).
2. Paste Altair code and/or Vega-Lite JSON; attach a PNG when you have one.
3. Answer one question at a time. Say **stop** when done.
4. For eval calibration, add **test mode** (writes `evals/grill-my-chart/.test-issue-log.yaml` with generic issue tags).

## JupyterLab Jupyter AI

**Can Jupyter AI load Cursor agent skills?** No — Cursor skills are Markdown instructions for Cursor’s agent, not a Jupyter AI plugin format.

**What Jupyter AI supports instead (current docs):**

- **Custom personas** via Python subclasses of `BasePersona` registered under `[project.entry-points."jupyter_ai.personas"]`, or experimental `*persona*.py` files in a chat’s `.jupyter/personas/` with `/refresh-personas`.
- Persona metadata includes a `system_prompt` field; behavior lives in `process_message()`.

**Practical workaround in JupyterLab:**

1. Copy the **Non-negotiables**, **Generic questions, specific charts**, and **Session flow** sections from `SKILL.md` into a persona’s `system_prompt`.
2. Paste the chart spec/code into the chat; attach notebook output as an image when possible.
3. Personas do not automatically parse Vega-Lite — you still paste JSON or code each session.

Markdown-based persona files (YAML frontmatter + body) are discussed upstream but not universally shipped; treat Python personas as the supported path today.

## Eval vs critique notebooks (split)

| Artifact | Role |
| --- | --- |
| **This skill** | Dataset-agnostic grilling rules and question templates |
| [`evals/grill-my-chart/`](../../evals/grill-my-chart/) | Regression cases (some OFF charts; scorer uses generic issue keywords) |
| [`notebooks/critique/`](../../notebooks/critique/) | Talk prep scaffolds on Open Food Facts — **not** bundled into the skill; includes example **adapted** grill prompts |
