# chart-skills

Agent skills for Altair chart **building** and **critique**:

| Skill | Role |
| --- | --- |
| **build-my-chart** | Step-by-step Altair 6.3 walk-through with teaching mode |
| **grill-my-chart** | Socratic critique — one question at a time, no spoilers |

Provenance: skill text copied from [`annemariet/compute-altair-talk@9e37f60`](https://github.com/annemariet/compute-altair-talk/commit/9e37f60dbcc022a9cf93789e2d48b253c509c572).

## Requirements

- Python 3.11–3.13
- [uv](https://docs.astral.sh/uv/)

## Install skills into Cursor / Claude Code

From this repository (after `uv sync`):

| Goal | Command |
| --- | --- |
| Verify committed project symlinks | `uv run python scripts/install_skills.py --check` |
| (Re)install project symlinks | `uv run python scripts/install_skills.py` |
| Install into another repo | `uv run python scripts/install_skills.py --target /path/to/project` |
| User home (copy) | `uv run python scripts/install_skills.py --agent cursor --scope user --copy` |
| All agents, project | `uv run python scripts/install_skills.py --agent all` |

In Cursor chat, invoke `@build-my-chart` or `@grill-my-chart` when project or user skills are wired.

**Check success:** `install_skills.py --check` prints nothing and exits `0`.

## Validate and test

```bash
uv sync
uv run agentskills validate skills/build-my-chart
uv run agentskills validate skills/grill-my-chart
uv run python scripts/install_skills.py --check
uv run pytest -W default -q
```

See [skills/README.md](skills/README.md) for skill-specific notes.