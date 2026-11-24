# Agent skills (canonical source)

Provenance: copied verbatim from [`annemariet/compute-altair-talk`](https://github.com/annemariet/compute-altair-talk) at [`a485590`](https://github.com/annemariet/compute-altair-talk/commit/a485590461df8546983d06793b2c45a86b75dcc8).

| Skill | Role |
| --- | --- |
| [`grill-my-chart/`](grill-my-chart/) | Socratic critique of one Altair chart at a time |
| [`build-my-chart/`](build-my-chart/) | Step-by-step grammar-of-graphics builder for Altair 6.3 |

Fresh clones expose skills via **committed relative symlinks** (when present):

- `.claude/skills/<name>` → `skills/<name>` (Claude Code; Cursor also reads this tree)
- `.cursor/skills/<name>` → `skills/<name>` (Cursor project skills)
- `.agents/skills/<name>` → `skills/<name>` (Codex)

## Install

```bash
uv sync
uv run python scripts/install_skills.py --check
```

**Expected output (success):** no lines on stdout; exit code `0`.

Install into **this repo** (project scope, symlinks):

```bash
uv run python scripts/install_skills.py
```

Install into **another project** (e.g. `chart-skills-lab`):

```bash
uv run python scripts/install_skills.py --target /path/to/your-project
```

Copy into the **user** home tree (Cursor Cloud, Windows, or when symlinks are disabled):

```bash
uv run python scripts/install_skills.py --agent cursor --scope user --copy
```

Add `--force` to replace a foreign install.

## Validate

```bash
uv sync
uv run agentskills validate skills/grill-my-chart
uv run agentskills validate skills/build-my-chart
uv run pytest -W default -q
```

**Expected pytest output:** `... passed` (all green).