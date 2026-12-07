#!/usr/bin/env python3
"""Select visually reviewed references by project function and explicit style.

Scores are editorial retrieval heuristics, never claims of measured design quality.
This command reads local files only. It never treats style_candidate as evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from catalog import expanded
from reference_assets import metadata

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def terms(value):
    return set(re.findall(r"[a-z0-9]+", str(value).casefold()))


def dump(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def run(args):
    root = args.root.resolve()
    catalog = read_json(root / "references/catalog.json")["references"]
    projects = read_json(root / "references/project-profiles.json")["projects"]
    styles = read_json(root / "references/style-profiles.json")["styles"]
    project_map = {p["id"]: p for p in projects}
    style_map = {s["id"]: s for s in styles}
    aliases = {}
    for style in styles:
        for alias in [style["id"], style["label"], *style.get("aliases", [])]:
            aliases[alias.casefold()] = style["id"]
    if args.list_projects:
        dump([{"id": p["id"], "label": p["label"]} for p in projects])
        return 0
    if args.list_styles:
        coverage = Counter(s for r in catalog if r.get("visual_review", {}).get("status") == "reviewed" for s in r.get("style_tags", []))
        dump([{"id": s["id"], "label": s["label"], "reviewed_references": coverage[s["id"]], "signature": s["signature"]} for s in styles])
        return 0
    if args.project not in project_map:
        raise ValueError("Select a project from --list-projects")
    requested = []
    for raw in args.style:
        key = aliases.get(raw.casefold())
        if not key:
            raise ValueError(f"Unknown style {raw!r}; use --list-styles")
        if key not in requested:
            requested.append(key)
    profile = project_map[args.project]
    category_weights = profile["category_weights"]
    query = terms(args.brief)
    query_groups = {word: expanded(word) for word in query}
    candidates = []
    style_counts = Counter()
    for record in catalog:
        if record.get("download_status") != "downloaded" or record.get("visual_review", {}).get("status") != "reviewed":
            continue
        if record.get("curation_status") == "rejected":
            continue
        relative = record.get("local_path")
        if not isinstance(relative, str):
            continue
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            continue
        try:
            metadata(record)
        except ValueError:
            continue
        weight = category_weights.get(record.get("category_slug"), 0)
        if not weight:
            continue
        confirmed = set(record.get("style_tags", [])) & set(style_map)
        style_counts.update(confirmed)
        matched = confirmed & set(requested)
        if requested and not matched:
            continue
        text = [record.get("title", ""), record.get("tags", []), record.get("visual_review", {}).get("observations", [])]
        tokens = terms(text)
        overlap = {word for word, group in query_groups.items() if group & tokens}
        domain_overlap = set(profile.get("reference_keywords", [])) & tokens
        preferred = confirmed & set(profile.get("preferred_styles", [])) if not requested else set()
        score = weight * 20 + len(overlap) * 4 + min(len(domain_overlap), 4) * 3 + len(matched) * 12 + len(preferred) * 2
        candidates.append((score, record, sorted(overlap), sorted(matched)))
    candidates.sort(key=lambda item: (-item[0], item[1]["id"]))
    # Prefer variety when relevance is comparable. Preserve at least one primary
    # category anchor; never fill an explicit style request with nonmatching work.
    selected, used_hashes, category_count, source_count = [], set(), Counter(), Counter()
    remaining = list(candidates)
    while remaining and len(selected) < args.limit:
        def diverse_score(item):
            _, r, _, _ = item
            source = r.get("linked_source_url") or r.get("discovery_source_url") or ""
            return item[0] - category_count[r.get("category_slug")] * 5 - (source_count[source] * 3 if source else 0)
        best = max(range(len(remaining)), key=lambda i: (diverse_score(remaining[i]), -i))
        item = remaining.pop(best)
        record = item[1]
        digest = record.get("sha256")
        if digest and digest in used_hashes:
            continue
        if digest:
            used_hashes.add(digest)
        selected.append(item)
        category_count[record.get("category_slug")] += 1
        source_count[record.get("linked_source_url") or record.get("discovery_source_url") or ""] += 1
    primary = {cat for cat, weight in category_weights.items() if weight == max(category_weights.values())}
    results = []
    for _, record, overlap, matched in selected:
        reasons = ["Kategori mendukung fungsi proyek: " + record["category_slug"]]
        if matched:
            reasons.append("Gaya yang telah ditinjau cocok: " + ", ".join(matched))
        if overlap:
            reasons.append("Istilah brief cocok: " + ", ".join(overlap))
        results.append({
            "id": record["id"], "title": record.get("title"),
            "selection_role": "structure_anchor" if record.get("category_slug") in primary and record.get("reference_kind") not in {"moodboard", "video_thumbnail", "sparse_motion_frame", "concept_art"} and record.get("reference_scope") not in {"illustrative-concept", "moodboard", "video-thumbnail"} else "supporting_direction",
            "category_slug": record["category_slug"], "style_tags": record.get("style_tags", []),
            "local_path": record["local_path"], "cached": (root / record["local_path"]).is_file(),
            "remote_image_url": metadata(record)[3][0], "snapshot_url": metadata(record)[3][-1],
            "pinterest_url": record.get("pinterest_url"),
            "why_selected": reasons, "visual_review": record.get("visual_review"),
            "usage": record.get("usage"), "license_status": record.get("license_status"),
            "reference_kind": record.get("reference_kind"), "curation_flags": record.get("curation_flags", []),
            "reference_scope": record.get("reference_scope"), "quality_flags": record.get("quality_flags", []),
        })
    dump({
        "project": {"id": profile["id"], "label": profile["label"]},
        "brief": args.brief, "style_filter": requested,
        "style_matching": "OR across explicitly requested styles, AND with project category and reviewed/downloaded status",
        "missing_styles_for_project": [s for s in requested if not style_counts[s]],
        "has_structure_anchor": any(r["selection_role"] == "structure_anchor" for r in results),
        "results": results,
        "component_examples": profile["component_examples"],
        "icon_candidates": profile["icon_candidates"],
        "next_step": "Ambil hanya ID terpilih melalui scripts/reference_assets.py --ids, lalu buka gambar pada ukuran memadai; pilih arah berdasarkan isi proyek. Periksa anti-slop-ui.md, reusable-components.md, dan iconography.md untuk implementasi.",
        "limitation": "Urutan memakai heuristik editorial. Ia tidak membuktikan mutu UX, interaktivitas, lisensi produksi, atau kelengkapan gaya. Jika hasil kosong atau tanpa jangkar struktur, cari referensi yang lebih tepat.",
    })
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--project", help="Profile id from --list-projects")
    parser.add_argument("--brief", default="", help="Optional keywords from the real brief")
    parser.add_argument("--style", action="append", default=[], help="Confirmed style id/alias; repeat to match any requested style")
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument("--list-projects", action="store_true")
    parser.add_argument("--list-styles", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 30:
        parser.error("--limit must be 1..30")
    try:
        return run(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Cannot recommend: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
