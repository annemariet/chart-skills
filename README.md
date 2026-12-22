# chart-skills

Agent skills that teach **[Altair](https://altair-viz.github.io/)** chart **building** and **critique** for coding agents (Cursor, Claude Code, Codex, and others that read `SKILL.md` files).

| Skill | Role |
| --- | --- |
| [**build-my-chart**](skills/build-my-chart/) | Step-by-step Altair 6.3 walk-through with teaching mode |
| [**grill-my-chart**](skills/grill-my-chart/) | Socratic critique: one question at a time, no spoilers |

Developed for **[Compute! Paris 2026](https://pretalx.com/compute-paris-2026/talk/RGZ7QL/)** (*Open Data Visualization is Beautiful with Altair*). Slides and narrative live in the companion repository [**chart-skills-talk**](https://github.com/annemariet/chart-skills-talk). Hands-on exercises and eval harnesses are in [**chart-skills-lab**](https://github.com/annemariet/chart-skills-lab).

This repository (**[chart-skills](https://github.com/annemariet/chart-skills)**) is the canonical source for the skill text, install script, and regression tests.

## Requirements

- Python 3.11–3.13
- [uv](https://docs.astral.sh/uv/) (recommended)

## Quick start (fresh clone)

```bash
git clone https://github.com/annemariet/chart-skills.git
cd chart-skills
uv sync --group dev
```

**Success:** `uv sync` finishes without errors and creates `.venv/`.

Wire skills into this checkout (symlinks under `.cursor/skills`, `.claude/skills`, `.agents/skills`):

```bash
uv run python scripts/install_skills.py --check
```

**Success:** no output on stdout, exit code `0`.

Validate skills and run tests:

```bash
uv run agentskills validate skills/build-my-chart
uv run agentskills validate skills/grill-my-chart
uv run pytest -W default -q
```

**Success:** two lines `Valid skill: …`, then pytest passes with no failures (one Playwright test skips unless the browser is installed).

In Cursor chat, invoke `@build-my-chart` or `@grill-my-chart` when project or user skills are wired.

## Install skills elsewhere

From this repository (after `uv sync`):

| Goal | Command |
| --- | --- |
| Verify committed project symlinks | `uv run python scripts/install_skills.py --check` |
| (Re)install project symlinks | `uv run python scripts/install_skills.py` |
| Install into another repo | `uv run python scripts/install_skills.py --target /path/to/project` |
| User home (copy) | `uv run python scripts/install_skills.py --agent cursor --scope user --copy` |
| All agents, project | `uv run python scripts/install_skills.py --agent all` |

See [skills/README.md](skills/README.md) for skill-specific notes.

## License

See [LICENSE](LICENSE) (MIT for code and skill text in this repo). Datasets used in talks or in **chart-skills-lab** may have separate terms (for example [Open Food Facts](https://world.openfoodfacts.org/) under ODbL for the database and DbCL for contents). This repo does not bundle OFF data.