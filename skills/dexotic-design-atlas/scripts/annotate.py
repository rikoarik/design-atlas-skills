#!/usr/bin/env python3
"""Apply notes from actual image inspection; never change downloaded source bytes.

Input: JSON objects keyed by reference ID. Each value supplies visual_review,
optionally visual_tags, style_tags, category_slug, reference_scope, reference_kind,
curation_flags, quality_flags, curation_status, and an editorial title_correction.
This validates data shape, not whether a human/agent actually inspected the image.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviews", nargs="+", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    catalog_path = root / "references/catalog.json"
    if catalog_path.with_suffix(".collect.lock").exists():
        parser.error("Wait until image collection completes before applying reviews")
    try:
        catalog = load(catalog_path)
        records = {r["id"]: r for r in catalog["references"]}
        styles = {s["id"] for s in load(root / "references/style-profiles.json")["styles"]}
        categories = {c for p in load(root / "references/project-profiles.json")["projects"] for c in p["category_weights"]}
        notes = {}
        for path in args.reviews:
            data = load(path)
            if not isinstance(data, dict):
                raise ValueError("Review input must be an object keyed by ID")
            notes.update(data)
        for rid, note in notes.items():
            if rid not in records or not isinstance(note, dict):
                raise ValueError(f"Unknown reference or invalid note: {rid}")
            review = note.get("visual_review")
            if not isinstance(review, dict) or review.get("status") != "reviewed":
                raise ValueError(f"{rid}: expected a completed visual_review")
            observations = review.get("observations")
            if not isinstance(observations, list) or not observations or not all(isinstance(v, str) and v.strip() for v in observations):
                raise ValueError(f"{rid}: observations must be nonempty strings")
            if not isinstance(review.get("transfer_principle"), str) or not review["transfer_principle"].strip():
                raise ValueError(f"{rid}: missing transfer principle")
            for field in ["style_tags", "visual_tags"]:
                if field in note and (not isinstance(note[field], list) or not all(isinstance(v, str) for v in note[field])):
                    raise ValueError(f"{rid}: {field} must be a list of strings")
            if set(note.get("style_tags", [])) - styles:
                raise ValueError(f"{rid}: unknown style tag")
            if note.get("category_slug", records[rid]["category_slug"]) not in categories:
                raise ValueError(f"{rid}: unknown category")
            record = records[rid]
            record["visual_review"] = review
            record["visual_inspected"] = True
            record["tags"] = list(dict.fromkeys(record.get("tags", []) + note.get("visual_tags", [])))
            for field in ["style_tags", "reference_scope", "reference_kind", "curation_flags", "quality_flags", "curation_status"]:
                if field in note:
                    record[field] = note[field]
            if "category_slug" in note and note["category_slug"] != record["category_slug"]:
                record.setdefault("discovery_category_slug", record["category_slug"])
                record["category_slug"] = note["category_slug"]
            correction = note.get("title_correction") or review.get("title_correction")
            if isinstance(correction, str) and correction.strip():
                record.setdefault("discovery_title", record.get("title"))
                record["title"] = correction.strip()
                record["title_type"] = "editorial_label_after_visual_review"
            record["review_notes_supersede_search_metadata"] = True
        catalog["references"] = sorted(records.values(), key=lambda r: r["id"])
        catalog["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        fd, temp = tempfile.mkstemp(prefix=".catalog-review-", suffix=".tmp", dir=catalog_path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as out:
                json.dump(catalog, out, ensure_ascii=False, indent=2)
                out.write("\n")
            os.replace(temp, catalog_path)
        finally:
            Path(temp).unlink(missing_ok=True)
        print(json.dumps({"applied": len(notes), "catalog_total": len(records)}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Cannot apply reviews: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
