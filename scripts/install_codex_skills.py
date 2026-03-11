#!/usr/bin/env python3
"""Install versioned Codex skills from this repository into the local Codex home."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_source() -> Path:
    return repo_root() / "codex-skills"


def default_target() -> Path:
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser() / "skills"
    return Path.home() / ".codex" / "skills"


def discover_skills(source: Path) -> list[Path]:
    if not source.exists():
        raise FileNotFoundError(f"Skills source directory not found: {source}")

    skills = []
    for child in sorted(source.iterdir()):
        if child.is_dir() and (child / "SKILL.md").exists():
            skills.append(child)
    return skills


def install_skill(source_skill: Path, target_root: Path, force: bool) -> Path:
    destination = target_root / source_skill.name
    if destination.exists():
        if not force:
            raise FileExistsError(
                f"Skill already exists: {destination}. Re-run with --force to replace it."
            )
        shutil.rmtree(destination)

    shutil.copytree(source_skill, destination)
    return destination


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install the portable Codex skills included in this repository."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=default_source(),
        help="Directory that contains the versioned skill folders.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=default_target(),
        help="Destination directory for local Codex skills.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        default=[],
        help="Install only the named skill. Repeat for multiple skills.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace installed skills with the repository version.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available repository skills and exit.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    source = args.source.expanduser().resolve()
    target = args.target.expanduser().resolve()

    try:
        skills = discover_skills(source)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.list:
        for skill in skills:
            print(skill.name)
        return 0

    selected_names = set(args.skill)
    if selected_names:
        skills = [skill for skill in skills if skill.name in selected_names]
        missing = sorted(selected_names - {skill.name for skill in skills})
        if missing:
            print(
                "Error: unknown skill(s): " + ", ".join(missing),
                file=sys.stderr,
            )
            return 1

    if not skills:
        print("No skills selected.", file=sys.stderr)
        return 1

    target.mkdir(parents=True, exist_ok=True)

    installed = []
    for skill in skills:
        destination = install_skill(skill, target, force=args.force)
        installed.append(destination)

    print(f"Installed {len(installed)} skill(s) into {target}")
    for destination in installed:
        print(f"- {destination.name}")
    print("Restart Codex to pick up new skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
