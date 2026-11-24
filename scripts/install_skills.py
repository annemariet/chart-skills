#!/usr/bin/env python3
"""Install agent skills from this repo's ./skills into Cursor, Claude Code, or Codex skill directories."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
MANAGED_MARKER = ".chart-skills-skill"

AGENT_TARGETS = {
    "claude": (".claude/skills", Path.home() / ".claude" / "skills"),
    "cursor": (".cursor/skills", Path.home() / ".cursor" / "skills"),
    "codex": (".agents/skills", Path.home() / ".agents" / "skills"),
}


def _skill_names() -> list[str]:
    if not SKILLS_ROOT.is_dir():
        return []
    return sorted(p.name for p in SKILLS_ROOT.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def _project_root(target: Path | None) -> Path:
    return (target or REPO_ROOT).resolve()


def _dest_dir(agent: str, scope: str, project_root: Path) -> Path:
    rel, user = AGENT_TARGETS[agent]
    return (project_root / rel) if scope == "project" else user


def _link_target_resolves(link: Path, canonical: Path) -> bool:
    try:
        target = (link.parent / os.path.normpath(link.readlink())).resolve()
        return target == canonical.resolve()
    except OSError:
        return False


def _managed_copy(dest: Path, skill: str) -> bool:
    marker = dest / MANAGED_MARKER
    return marker.is_file() and marker.read_text(encoding="utf-8").strip() == skill


def _owned_link_or_copy(path: Path, canonical: Path, skill: str) -> bool:
    if not path.exists():
        return False
    if path.is_symlink():
        return _link_target_resolves(path, canonical)
    if path.is_dir() and _managed_copy(path, skill):
        return (path / "SKILL.md").is_file()
    return False


def _write_managed_marker(dest: Path, skill: str) -> None:
    (dest / MANAGED_MARKER).write_text(f"{skill}\n", encoding="utf-8")


def _install_one(
    skill: str,
    dest_root: Path,
    *,
    use_copy: bool,
    force: bool,
) -> None:
    src = SKILLS_ROOT / skill
    dest = dest_root / skill
    if not src.is_dir():
        raise SystemExit(f"missing skill: {skill}")
    dest_root.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if _owned_link_or_copy(dest, src, skill):
            if use_copy:
                if dest.is_symlink() or dest.is_file():
                    dest.unlink()
                else:
                    shutil.rmtree(dest)
            elif dest.is_symlink():
                return
        elif not force:
            raise SystemExit(f"refusing to overwrite foreign {dest} (use --force)")
        elif dest.is_symlink() or dest.is_file():
            dest.unlink()
        elif dest.is_dir():
            shutil.rmtree(dest)
    if dest.exists():
        return
    if use_copy:
        shutil.copytree(src, dest, symlinks=True)
        _write_managed_marker(dest, skill)
    else:
        dest.symlink_to(os.path.relpath(src.resolve(), dest.parent.resolve()))


def _check(dest_root: Path) -> list[str]:
    problems: list[str] = []
    for name in _skill_names():
        dest = dest_root / name
        canonical = (SKILLS_ROOT / name).resolve()
        if not dest.exists():
            problems.append(f"missing: {dest}")
            continue
        if dest.is_symlink():
            if not _link_target_resolves(dest, canonical):
                problems.append(f"broken or foreign symlink: {dest} -> {dest.readlink()}")
        elif dest.is_dir():
            if not _owned_link_or_copy(dest, canonical, name):
                problems.append(f"foreign skill tree (not repo symlink or managed copy): {dest}")
            elif not (dest / "SKILL.md").is_file():
                problems.append(f"no SKILL.md in {dest}")
        else:
            problems.append(f"not a skill symlink or directory: {dest}")
    return problems


def _uninstall(dest_root: Path, skill: str, *, force: bool) -> None:
    dest = dest_root / skill
    canonical = SKILLS_ROOT / skill
    if not dest.exists():
        return
    if not force and not _owned_link_or_copy(dest, canonical, skill):
        raise SystemExit(f"refusing to remove foreign {dest} (use --force)")
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
    elif dest.is_dir():
        shutil.rmtree(dest)


def _package(skill: str, out_dir: Path) -> Path:
    src = SKILLS_ROOT / skill
    skill_md = src / "SKILL.md"
    if not skill_md.is_file():
        raise SystemExit(f"missing {skill_md}")
    agentskills = Path(sys.executable).with_name("agentskills")
    if not agentskills.is_file():
        raise SystemExit("agentskills CLI missing (uv sync)")
    subprocess.run(
        [str(agentskills), "validate", str(src)],
        check=True,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / f"{skill}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(src.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(src).as_posix())
    return archive


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="project root for --scope project (default: this repo)",
    )
    parser.add_argument("--agent", choices=["claude", "cursor", "codex", "all"], default="all")
    parser.add_argument("--scope", choices=["project", "user"], default="project")
    parser.add_argument("--copy", action="store_true", help="copy skill trees instead of symlinking")
    parser.add_argument("--check", action="store_true", help="report missing or broken installs")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--package", metavar="DIR", type=Path, help="write one zip per skill under DIR")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skill", action="append", help="limit to skill folder name (default: all)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    names = args.skill or _skill_names()
    if not names:
        raise SystemExit("no skills under skills/")
    project_root = _project_root(args.target)
    if args.package is not None:
        created = [_package(n, args.package).as_posix() for n in names]
        if args.json:
            print(json.dumps({"packages": created}))
        else:
            for p in created:
                print(p)
        return 0
    agents = list(AGENT_TARGETS) if args.agent == "all" else [args.agent]
    exit_code = 0
    report: dict[str, list[str]] = {}
    for agent in agents:
        dest_root = _dest_dir(agent, args.scope, project_root)
        if args.check:
            problems = _check(dest_root)
            report[agent] = problems
            if problems:
                exit_code = 1
            continue
        if args.uninstall:
            for name in names:
                _uninstall(dest_root, name, force=args.force)
            continue
        for name in names:
            _install_one(name, dest_root, use_copy=args.copy, force=args.force)
    if args.check:
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            for agent, problems in report.items():
                for line in problems:
                    print(f"{agent}: {line}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())