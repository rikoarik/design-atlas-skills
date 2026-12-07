#!/usr/bin/env python3
"""Validate the portable atlas package without network or third-party packages."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dexotic-design-atlas"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors = []
    required = [
        ROOT / "README.md", ROOT / "LICENSE", ROOT / "THIRD_PARTY_NOTICES.md",
        ROOT / "docs/compatibility.md", ROOT / "tools/install.py",
        SKILL / "SKILL.md", SKILL / "agents/openai.yaml",
        SKILL / "assets/gallery.html", SKILL / "assets/templates/design-contract.json",
        SKILL / "references/catalog.json", SKILL / "references/asset-sources.json",
        SKILL / "scripts/reference_assets.py", SKILL / "references/project-profiles.json",
        SKILL / "references/style-profiles.json", SKILL / "references/anti-slop-ui.md",
        SKILL / "references/reusable-components.md", SKILL / "references/iconography.md",
    ]
    for path in required:
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, indent=2))
        return 1

    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    fields = {}
    if frontmatter:
        fields = dict(re.findall(r"^([a-z-]+):\s*(.+)$", frontmatter.group(1), re.M))
    if fields.get("name") != SKILL.name:
        errors.append("Skill frontmatter name must match its directory")
    if not 1 <= len(fields.get("description", "")) <= 1024:
        errors.append("Skill description must be between 1 and 1024 characters")

    links_checked = 0
    for file in ROOT.rglob("*.md"):
        if any(part in {".git", "node_modules", ".venv", "__pycache__"} for part in file.parts):
            continue
        content = file.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", content):
            target = target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith("#"):
                continue
            path = (file.parent / unquote(parsed.path)).resolve()
            links_checked += 1
            if not path.is_relative_to(ROOT) or not path.exists():
                errors.append(f"Invalid local link in {file.relative_to(ROOT)}: {target}")

    catalog = read_json(SKILL / "references/catalog.json")["references"]
    styles = read_json(SKILL / "references/style-profiles.json")["styles"]
    projects = read_json(SKILL / "references/project-profiles.json")["projects"]
    style_ids = {s["id"] for s in styles}
    if len(style_ids) != len(styles):
        errors.append("Duplicate style profile IDs")
    if len({p["id"] for p in projects}) != len(projects):
        errors.append("Duplicate project profile IDs")
    coverage = Counter()
    for record in catalog:
        tags = set(record.get("style_tags", []))
        coverage.update(tags)
        if tags - style_ids:
            errors.append(f"Unknown style tags: {record['id']}")
        review = record.get("visual_review", {})
        if review.get("status") != "reviewed" or not review.get("observations") or not review.get("transfer_principle"):
            errors.append(f"Missing completed visual review: {record['id']}")
    for project in projects:
        if set(project.get("preferred_styles", [])) - style_ids:
            errors.append(f"Unknown preferred style: {project['id']}")

    gallery = (SKILL / "assets/gallery.html").read_text(encoding="utf-8")
    marker = '<script type="application/json" id="catalog-data">'
    rows = json.loads(gallery.split(marker, 1)[1].split("</script>", 1)[0])
    previews = {r["id"]: r.get("preview") for r in rows}
    for record in catalog:
        expected = record.get("downloaded_image_url") or record.get("image_url")
        if previews.get(record["id"]) != expected:
            errors.append(f"Remote gallery URL missing or changed: {record['id']}")

    check = subprocess.run(
        [sys.executable, str(SKILL / "scripts/catalog.py"), "check"],
        check=False, capture_output=True, text=True,
    )
    try:
        image_check = json.loads(check.stdout)
    except ValueError:
        image_check = {"ok": False, "errors": [check.stderr.strip() or "Catalog check returned no JSON"]}
    if check.returncode or not image_check.get("ok"):
        errors.extend(image_check.get("errors", ["Catalog check failed"]))

    online_check = subprocess.run(
        [sys.executable, str(SKILL / "scripts/discover.py"), "--check"],
        check=False, capture_output=True, text=True,
    )
    if online_check.returncode:
        errors.append("Online index validation failed: " + (online_check.stderr or online_check.stdout))
    online_entries = json.loads((SKILL / "references/online-gallery.json").read_text(encoding="utf-8"))["entries"]
    portable = (SKILL / "assets/online-gallery.html").read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="online-data">(.*?)</script>', portable, re.DOTALL)
    if not match:
        errors.append("Portable online index data missing")
    else:
        embedded = json.loads(match.group(1))
        if isinstance(embedded, dict):
            embedded = embedded.get("entries")
        if embedded != online_entries:
            errors.append("Portable online index differs from canonical catalog")
    result = {
        "online_design_references": sum(r["kind"] == "design" for r in online_entries),
        "online_motion_references": sum(r["kind"] == "motion" for r in online_entries),
        "ok": not errors,
        "skill": SKILL.name,
        "references": len(catalog),
        "images_checked": image_check.get("files_checked", 0),
        "remote_references": image_check.get("remote_only", 0),
        "categories": len({r["category_slug"] for r in catalog}),
        "styles": len(styles),
        "styles_with_references": len(coverage),
        "project_profiles": len(projects),
        "local_markdown_links_checked": links_checked,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, indent=2))
        raise SystemExit(1)
