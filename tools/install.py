#!/usr/bin/env python3
"""Copy the complete design skill into a local AI harness (Python 3.10+).

This offline installer copies skill instructions and metadata, excluding optional image caches.
It does not grant project trust, modify harness settings, or replace an existing
installation. To update a copy made by this installer, move the existing copy
to a backup location before running this installer again.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
from typing import Mapping, Sequence
from urllib.parse import urlsplit

SKILL_NAME = "dexotic-design-atlas"
REPOSITORY = Path(__file__).resolve().parents[1]
SOURCE = REPOSITORY / "skills" / SKILL_NAME
AGENTS = ("claude-code", "codex", "opencode", "hermes-agent")
PROJECT_DIRECTORIES = {
    "claude-code": ".claude",
    "codex": ".agents",
    "opencode": ".opencode",
    "hermes-agent": ".hermes",
}


class InstallError(ValueError):
    """An installation cannot proceed without changing existing user files."""


def resolve_targets(
    agents: Sequence[str],
    *,
    scope: str,
    project_dir: Path,
    user_home: Path,
    environment: Mapping[str, str],
    destination_parent: Path | None = None,
) -> list[Path]:
    """Resolve native discovery paths without changing environment variables."""
    if destination_parent is not None:
        return [destination_parent.expanduser().absolute() / SKILL_NAME]
    if scope not in {"user", "project"}:
        raise InstallError(f"Unknown scope: {scope}")

    def configured(name: str, fallback: Path) -> Path:
        value = environment.get(name, "")
        return Path(value).expanduser() if value.strip() else fallback

    user_directories = {
        "claude-code": configured("CLAUDE_CONFIG_DIR", user_home / ".claude") / "skills",
        "codex": user_home / ".agents" / "skills",
        "opencode": configured("XDG_CONFIG_HOME", user_home / ".config") / "opencode" / "skills",
        "hermes-agent": configured("HERMES_HOME", user_home / ".hermes") / "skills",
    }
    targets = []
    for agent in agents:
        if agent not in AGENTS:
            raise InstallError(f"Unknown agent: {agent}")
        parent = (
            project_dir / PROJECT_DIRECTORIES[agent] / "skills"
            if scope == "project"
            else user_directories[agent]
        )
        target = parent.expanduser().absolute() / SKILL_NAME
        if target not in targets:
            targets.append(target)
    if not targets:
        raise InstallError("Select at least one agent or a custom destination")
    return targets


def validate_source(source: Path) -> dict[str, int]:
    """Validate package metadata, with optional local assets for legacy bundles."""
    source = source.resolve()
    if not source.is_dir() or source.name != SKILL_NAME:
        raise InstallError(f"Expected a source directory named {SKILL_NAME}")
    skill = source / "SKILL.md"
    if not skill.is_file():
        raise InstallError(f"Missing source: {skill}")
    text = skill.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    names = re.findall(r"^name:\s*(.*?)\s*$", frontmatter.group(1), re.M) if frontmatter else []
    if len(names) != 1 or names[0].strip("\"'") != SKILL_NAME:
        raise InstallError("SKILL.md must declare name: " + SKILL_NAME)
    for entry in source.rglob("*"):
        if entry.is_symlink():
            raise InstallError(f"Source contains a symlink: {entry.relative_to(source)}")
    catalog = json.loads((source / "references" / "catalog.json").read_text(encoding="utf-8"))
    records = catalog.get("references") if isinstance(catalog, dict) else None
    if not isinstance(records, list) or not records:
        raise InstallError("Catalog has no references")
    delivery = source / "references/asset-sources.json"
    remote = delivery.is_file() and json.loads(delivery.read_text(encoding="utf-8")).get("mode") == "remote-on-demand"
    image_paths = set()
    for record in records:
        raw = record.get("local_path") if isinstance(record, dict) else None
        if not isinstance(raw, str) or not raw:
            raise InstallError("A catalog record is missing its local image path")
        relative = PurePosixPath(raw)
        if relative.is_absolute() or ".." in relative.parts or "\\" in raw:
            raise InstallError(f"Unsafe catalog path: {raw}")
        path = source.joinpath(*relative.parts).resolve()
        if not path.is_relative_to(source):
            raise InstallError(f"Missing or unsafe catalog image: {raw}")
        if remote:
            if not re.fullmatch(r"assets/images/[A-Za-z0-9_-][A-Za-z0-9_.-]*\.(?:jpg|jpeg|png|webp|gif)", raw, re.I):
                raise InstallError(f"Unsafe catalog path: {raw}")
            url = urlsplit(record.get("downloaded_image_url") or record.get("image_url") or "")
            if url.scheme != "https" or url.hostname != "i.pinimg.com" or url.username or url.password or url.port not in (None, 443):
                raise InstallError(f"Invalid remote image URL: {raw}")
            if type(record.get("byte_size")) is not int or not 0 < record["byte_size"] <= 12 * 1024 * 1024 or not re.fullmatch(r"[0-9a-f]{64}", record.get("sha256") or ""):
                raise InstallError(f"Invalid remote image metadata: {raw}")
        elif not path.is_file():
            raise InstallError(f"Missing or unsafe catalog image: {raw}")
        image_paths.add(raw)
    return {"references": len(records), "images": 0 if remote else len(image_paths), "remote_references": len(image_paths) if remote else 0}


def preflight(source: Path, targets: Sequence[Path]) -> list[Path]:
    """Reject all known collisions before creating any destination directories."""
    source = source.resolve()
    resolved = []
    for target in targets:
        if target.name != SKILL_NAME:
            raise InstallError(f"Destination directory must be named {SKILL_NAME}: {target}")
        if target.is_symlink() or target.exists():
            raise InstallError(
                f"Destination already exists: {target}. No files were replaced. "
                "To update this copy, move it to a backup location before rerunning."
            )
        actual = target.resolve()
        if actual == source or actual.is_relative_to(source) or source.is_relative_to(actual):
            raise InstallError(f"Source and destination must not contain each other: {target}")
        if any(actual == previous or actual.is_relative_to(previous) or previous.is_relative_to(actual)
               for previous in resolved):
            raise InstallError(f"Install destinations overlap: {target}")
        resolved.append(actual)
    return resolved


def install(source: Path, targets: Sequence[Path], *, dry_run: bool = False) -> dict:
    summary = validate_source(source)
    source = source.resolve()
    targets = preflight(source, targets)
    if dry_run:
        return {"status": "dry-run", **summary, "destinations": [str(p) for p in targets]}

    stages: list[tuple[Path, Path]] = []
    installed: list[Path] = []
    try:
        # Finish every copy before publishing the first install. A copy failure
        # leaves no half-populated skill in a harness discovery directory.
        for target in targets:
            target.parent.mkdir(parents=True, exist_ok=True)
            stage_root = Path(tempfile.mkdtemp(prefix=f".{SKILL_NAME}-stage-", dir=target.parent))
            stages.append((stage_root, target))
            def ignore_cache(directory, names):
                ignored = set(shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".pytest_cache")(directory, names))
                if summary["remote_references"] and Path(directory).resolve() == source / "assets":
                    ignored.add("images")
                return ignored
            shutil.copytree(source, stage_root / SKILL_NAME, ignore=ignore_cache)
        for stage_root, target in stages:
            # Reserve the destination exclusively, avoiding rename() replacing
            # even an empty directory created by another installer meanwhile.
            target.mkdir(exist_ok=False)
            installed.append(target)
            payload = stage_root / SKILL_NAME
            children = sorted(payload.iterdir(), key=lambda p: p.name == "SKILL.md")
            for entry in children:
                entry.rename(target / entry.name)
            shutil.copystat(payload, target)
    except OSError as exc:
        completed = ", ".join(str(p) for p in installed) or "none"
        raise InstallError(f"Install stopped: {exc}. Created destinations: {completed}") from exc
    finally:
        for stage_root, _ in stages:
            shutil.rmtree(stage_root, ignore_errors=True)
    return {"status": "installed", **summary, "destinations": [str(p) for p in installed]}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--agent", nargs="+", choices=AGENTS, help="One or more harnesses")
    selection.add_argument("--all", action="store_true", help="Install to all four supported harnesses")
    selection.add_argument("--dest", type=Path, help="Custom parent skills directory (the skill name is appended)")
    parser.add_argument("--scope", choices=("user", "project"), default="user")
    parser.add_argument("--project-dir", type=Path, default=Path.cwd(), help="Project root for --scope project")
    parser.add_argument("--dry-run", action="store_true", help="Check and print destinations without writing files")
    args = parser.parse_args(argv)
    try:
        targets = resolve_targets(
            AGENTS if args.all else (args.agent or []),
            scope=args.scope,
            project_dir=args.project_dir,
            user_home=Path.home(),
            environment=os.environ,
            destination_parent=args.dest,
        )
        result = install(SOURCE, targets, dry_run=args.dry_run)
        if args.scope == "project" and (args.all or "hermes-agent" in (args.agent or [])):
            result["hermes_note"] = "Hermes requires project trust; review the project and use hermes skills trust yourself."
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (InstallError, OSError, ValueError, TypeError) as exc:
        print(f"Cannot install: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
