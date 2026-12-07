#!/usr/bin/env python3
"""Collect explicitly supplied public Pinterest reference images into this skill.

Uses no account, cookies, private API, proxy, or crawling.  A linked website is
provenance to investigate, not proof of authorship or a reuse license.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import time
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from PIL import Image


SKILL_ROOT = Path(__file__).resolve().parents[1]
MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_HTML_BYTES = 6 * 1024 * 1024
MAX_PIXELS = 50_000_000
REQUEST_TIMEOUT = 15
REQUEST_DEADLINE = 30
ID_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
PIN_PATH_PATTERN = re.compile(r"/pin/(?:[A-Za-z0-9_%~-]+--)?([0-9]+)/?\Z")
PIN_HOST_PATTERN = re.compile(r"(?:[a-z0-9-]+\.)*pinterest\.com\Z")
IMAGE_EXTENSIONS = {"JPEG": ".jpg", "PNG": ".png", "GIF": ".gif", "WEBP": ".webp", "TIFF": ".tif", "BMP": ".bmp", "AVIF": ".avif"}
Image.MAX_IMAGE_PIXELS = MAX_PIXELS


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class FetchError(Exception):
    def __init__(self, message: str, *, blocked: bool = False):
        super().__init__(message)
        self.blocked = blocked


def checked_url(url: object, kind: str) -> str:
    """Reject credentials, unrelated hosts, and arbitrary Pinterest paths."""
    if not isinstance(url, str) or len(url) > 8192 or any(ord(c) < 32 for c in url):
        raise FetchError("Invalid URL")
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as exc:
        raise FetchError("Invalid URL") from exc
    if parts.scheme != "https" or parts.username or parts.password or port not in (None, 443):
        raise FetchError("Only public HTTPS URLs without credentials are allowed")
    host = (parts.hostname or "").lower()
    if kind == "pin":
        if not PIN_HOST_PATTERN.fullmatch(host) or not PIN_PATH_PATTERN.fullmatch(parts.path):
            raise FetchError("Expected an explicit pinterest.com /pin/ URL")
    elif kind == "image":
        if host != "i.pinimg.com" or not parts.path.startswith("/"):
            raise FetchError("Image host must be i.pinimg.com")
    else:
        raise ValueError("Unknown request type")
    return urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ""))


class AllowedRedirects(HTTPRedirectHandler):
    def __init__(self, kind: str, initial_url: str):
        super().__init__()
        self.kind = kind
        self.pin_id = PIN_PATH_PATTERN.fullmatch(urlsplit(initial_url).path).group(1) if kind == "pin" else None

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        checked = checked_url(newurl, self.kind)
        if self.pin_id and PIN_PATH_PATTERN.fullmatch(urlsplit(checked).path).group(1) != self.pin_id:
            raise FetchError("Redirect changed the requested pin")
        return super().redirect_request(req, fp, code, msg, headers, checked)


def fetch(url: str, kind: str, limit: int) -> tuple[bytes, str, str]:
    url = checked_url(url, kind)
    opener = build_opener(AllowedRedirects(kind, url))
    request = Request(url, headers={
        "User-Agent": "DexoticDesignAtlas/1.0 (public reference collector)",
        "Accept": "image/*" if kind == "image" else "text/html,application/xhtml+xml",
        "Accept-Encoding": "identity",
    })
    started = time.monotonic()
    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT) as response:
            final_url = checked_url(response.geturl(), kind)
            mime = response.headers.get_content_type().lower()
            if kind == "image" and not mime.startswith("image/"):
                raise FetchError("Response MIME type is not an image")
            if kind == "pin" and mime not in ("text/html", "application/xhtml+xml"):
                raise FetchError("Pin response MIME type is not HTML")
            length = response.headers.get("Content-Length")
            if length and length.isdigit() and int(length) > limit:
                raise FetchError("Response exceeds byte limit")
            chunks, total = [], 0
            while True:
                if time.monotonic() - started > REQUEST_DEADLINE:
                    raise FetchError("Request exceeded time limit")
                chunk = response.read(min(64 * 1024, limit + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
                if total > limit:
                    raise FetchError("Response exceeds byte limit")
            return b"".join(chunks), mime, final_url
    except HTTPError as exc:
        raise FetchError(f"HTTP {exc.code}", blocked=exc.code in (403, 429)) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise FetchError(f"Network request failed ({type(exc).__name__})") from exc


class PinMetadataParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.images: list[dict[str, str]] = []

    def handle_starttag(self, tag, attrs):
        attributes = {key.lower(): value or "" for key, value in attrs}
        if tag.lower() == "meta":
            key = attributes.get("property") or attributes.get("name")
            if key and attributes.get("content"):
                self.meta.setdefault(key.lower(), attributes["content"])
        elif tag.lower() == "img" and attributes.get("alt"):
            self.images.append(attributes)


def parse_pin(payload: bytes) -> dict:
    parser = PinMetadataParser()
    parser.feed(payload.decode("utf-8", errors="replace"))
    metadata = {"pin_title": parser.meta.get("og:title")}
    for source_key, target_key, kind in [
        ("og:url", "canonical_pin_url", "pin"),
        ("og:image", "pin_image_url", "image"),
    ]:
        value = parser.meta.get(source_key)
        try:
            metadata[target_key] = checked_url(value, kind) if value else None
        except FetchError:
            metadata[target_key] = None
    source = parser.meta.get("og:see_also")
    try:
        parts = urlsplit(source or "")
        metadata["linked_source_url"] = source if parts.scheme in ("http", "https") and parts.hostname and not parts.username and not parts.password else None
    except ValueError:
        metadata["linked_source_url"] = None
    primary_image = metadata.get("pin_image_url") or ""
    primary_name = urlsplit(primary_image).path.rsplit("/", 1)[-1]
    metadata["pin_primary_alt"] = None
    for attributes in parser.images:
        image_name = urlsplit(attributes.get("src", "")).path.rsplit("/", 1)[-1]
        if "pin-closeup-image" in attributes.get("data-test-id", "") or (primary_name and image_name == primary_name):
            metadata["pin_primary_alt"] = attributes["alt"][:1000]
            break
    return metadata


def inspect_image(payload: bytes, mime: str) -> dict:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(payload)) as candidate:
                width, height = candidate.size
                if width <= 0 or height <= 0 or width * height > MAX_PIXELS:
                    raise FetchError("Image exceeds 50 megapixel limit")
                image_format = candidate.format
                if image_format not in IMAGE_EXTENSIONS:
                    raise FetchError("Unsupported decoded image format")
                frame_count = int(getattr(candidate, "n_frames", 1))
                candidate.verify()
            # Decode the first frame as well as checking the container. Preserve
            # animated bytes verbatim; no claim is made about reviewing motion.
            with Image.open(io.BytesIO(payload)) as candidate:
                candidate.load()
    except FetchError:
        raise
    except Exception as exc:
        raise FetchError(f"Pillow rejected image ({type(exc).__name__})") from exc
    return {
        "byte_size": len(payload), "width": width, "height": height,
        "format": image_format, "frame_count": frame_count, "mime_type": mime,
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def verified_attribution(source: dict, previous: dict | None) -> dict:
    """Retain independently checked attribution; OG links are not evidence.

    Require a true *_verified flag and attribution_evidence[field] containing
    the inspected public URL, checked_at, and a note describing the evidence.
    Incoming verified evidence wins; otherwise preserve verified prior work.
    """
    result = {"creator": None, "original_source_url": None,
              "creator_verified": False, "original_source_verified": False,
              "attribution_evidence": {}}
    for field, flag in (("creator", "creator_verified"), ("original_source_url", "original_source_verified")):
        for candidate in (source, previous or {}):
            evidence = candidate.get("attribution_evidence")
            proof = evidence.get(field) if isinstance(evidence, dict) else None
            if candidate.get(flag) is not True or not candidate.get(field) or not isinstance(proof, dict):
                continue
            try:
                parts = urlsplit(proof.get("url", ""))
                valid_url = parts.scheme in ("http", "https") and parts.hostname and not parts.username and not parts.password
            except (ValueError, TypeError):
                valid_url = False
            if valid_url and proof.get("checked_at") and isinstance(proof.get("note"), str) and proof["note"].strip():
                result[field] = candidate[field]
                result[flag] = True
                result["attribution_evidence"][field] = dict(proof)
                break
    return result


def collect_one(source: dict, skip_pin_metadata: bool, previous: dict | None = None) -> tuple[dict, bytes | None]:
    record = dict(source)
    record.update({
        "license_status": "unknown",
        "usage": "visual_reference_only",
        "visual_review": {"status": "not_reviewed"},
        "retrieved_at": timestamp(),
        "pin_fetch_status": "skipped" if skip_pin_metadata else "unavailable",
        "pin_fetch_error": None,
        "image_fallback_used": False,
        "image_fetch_errors": [],
    })
    record.update(verified_attribution(source, previous))
    for key in ("local_path", "sha256", "byte_size", "width", "height", "format", "frame_count", "duplicate_of", "downloaded_image_url", "mime_type"):
        record.pop(key, None)
    pin_image = None
    if not skip_pin_metadata:
        try:
            page, _, _ = fetch(source.get("pinterest_url"), "pin", MAX_HTML_BYTES)
            metadata = parse_pin(page)
            record.update(metadata)
            pin_image = metadata.get("pin_image_url")
            if any(metadata.values()):
                record["pin_fetch_status"] = "fetched"
            else:
                record["pin_fetch_status"] = "metadata_missing"
                record["pin_fetch_error"] = "Public HTML contained no usable pin metadata"
        except (FetchError, ValueError) as exc:
            record["pin_fetch_error"] = str(exc)
    primary = source.get("image_url")
    candidates = [(primary, False)] if primary else []
    if pin_image and pin_image != primary:
        candidates.append((pin_image, True))
    for candidate, is_fallback in candidates:
        try:
            payload, mime, final_url = fetch(candidate, "image", MAX_IMAGE_BYTES)
            record.update(inspect_image(payload, mime))
            record.update({
                "download_status": "downloaded",
                "downloaded_image_url": final_url,
                "image_fallback_used": is_fallback,
            })
            return record, payload
        except FetchError as exc:
            record["image_fetch_errors"].append({"source": "pin_og_image" if is_fallback else "supplied_image_url", "error": str(exc)})
            if exc.blocked:
                # Do not switch image URLs to work around a 403 or 429.
                break
    record["download_status"] = "unavailable"
    if not candidates:
        record["image_fetch_errors"].append({"source": "none", "error": "No observed image URL available"})
    return record, None


def atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def valid_id(value: object) -> bool:
    return isinstance(value, str) and len(value) <= 96 and ID_PATTERN.fullmatch(value) is not None


def read_records(path: Path, *, catalog: bool = False) -> tuple[dict | None, list[dict]]:
    with path.open("r", encoding="utf-8") as source:
        document = json.load(source)
    records = document.get("references") if catalog and isinstance(document, dict) else document
    if not isinstance(records, list):
        raise ValueError(f"{path.name}: expected a JSON list of references")
    seen = set()
    for record in records:
        if not isinstance(record, dict) or not valid_id(record.get("id")):
            raise ValueError(f"{path.name}: each reference requires a safe lowercase slug id")
        if record["id"] in seen:
            raise ValueError(f"{path.name}: duplicate id {record['id']}")
        seen.add(record["id"])
    return (document if catalog else None), records


@contextmanager
def catalog_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("Another collection may be running; catalog lock already exists") from exc
    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as lock:
            lock.write(str(os.getpid()))
        yield
    finally:
        path.unlink(missing_ok=True)


def existing_path(record: dict) -> Path | None:
    relative = record.get("local_path")
    if not isinstance(relative, str):
        return None
    path = (SKILL_ROOT / relative).resolve()
    if not path.is_relative_to(SKILL_ROOT) or not path.is_file():
        return None
    return path


def build_hash_index(records: dict[str, dict]) -> dict[str, tuple[str, str]]:
    hashes = {}
    for record in records.values():
        digest = record.get("sha256")
        path = existing_path(record)
        if record.get("download_status") == "downloaded" and isinstance(digest, str) and path:
            if digest not in hashes and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
                hashes[digest] = (record["id"], record["local_path"])
    return hashes


def retain_shared_old_image(previous: dict | None, records: dict[str, dict], hashes: dict) -> None:
    """Before refreshing a canonical file, move its aliases to another ID path."""
    if not previous or not previous.get("local_path") or not previous.get("sha256"):
        return
    old_path = existing_path(previous)
    if not old_path:
        return
    aliases = [item for item in records.values() if item["id"] != previous["id"] and item.get("local_path") == previous["local_path"] and item.get("sha256") == previous["sha256"]]
    if not aliases:
        hashes.pop(previous["sha256"], None)
        return
    primary = aliases[0]
    extension = IMAGE_EXTENSIONS.get(previous.get("format"), old_path.suffix)
    relative = f"assets/images/{primary['id']}{extension}"
    target = SKILL_ROOT / relative
    conflicts = [item for item in records.values() if item["id"] != primary["id"] and item.get("local_path") == relative and item.get("sha256") != previous["sha256"]]
    if conflicts:
        raise ValueError("Cannot safely refresh an inconsistent shared image path")
    if target.resolve() != old_path:
        atomic_write(target, old_path.read_bytes())
    for alias in aliases:
        alias["local_path"] = relative
        if alias["id"] == primary["id"]:
            alias.pop("duplicate_of", None)
        else:
            alias["duplicate_of"] = primary["id"]
    hashes[previous["sha256"]] = (primary["id"], relative)


def merge_success(record: dict, payload: bytes, previous: dict | None, records: dict, hashes: dict) -> None:
    digest = record["sha256"]
    if previous and previous.get("sha256") == digest and isinstance(previous.get("visual_review"), dict):
        record["visual_review"] = previous["visual_review"]
    if previous and previous.get("sha256") != digest:
        retain_shared_old_image(previous, records, hashes)
    match = hashes.get(digest)
    if match:
        original_id, relative = match
        record["local_path"] = relative
        if original_id != record["id"]:
            record["duplicate_of"] = original_id
        return
    relative = f"assets/images/{record['id']}{IMAGE_EXTENSIONS[record['format']]}"
    atomic_write(SKILL_ROOT / relative, payload)
    record["local_path"] = relative
    hashes[digest] = (record["id"], relative)


def run(args: argparse.Namespace) -> dict:
    _, inputs = read_records(args.input)
    for record in inputs:
        # A supplied image never authorizes collection from an unrelated page.
        checked_url(record.get("pinterest_url"), "pin")
    catalog_path = SKILL_ROOT / "references" / "catalog.json"
    with catalog_lock(catalog_path.with_suffix(".collect.lock")):
        if catalog_path.exists():
            catalog, old_records = read_records(catalog_path, catalog=True)
            if not isinstance(catalog, dict) or catalog.get("schema_version") != 1:
                raise ValueError("Existing catalog has an unsupported schema; refusing to overwrite")
        else:
            catalog = {"schema_version": 1, "collection_date": timestamp().split("T")[0], "references": []}
            old_records = []
        records = {record["id"]: record for record in old_records}
        pending = [record for record in inputs if args.refresh or record["id"] not in records]
        summary = {"processed": 0, "downloaded": 0, "unavailable": 0, "duplicates": 0, "skipped_existing": len(inputs) - len(pending), "pin_metadata_unavailable": 0, "pin_metadata_missing": 0, "image_fallbacks": 0, "retained_previous_downloads": 0}
        if not pending:
            summary["catalog_total"] = len(records)
            return summary
        hashes = build_hash_index(records)
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(collect_one, item, args.skip_pin_metadata, records.get(item["id"])): item["id"] for item in pending}
            for future in as_completed(futures):
                record, payload = future.result()
                previous = records.get(record["id"])
                summary["processed"] += 1
                summary[record["download_status"]] += 1
                summary["pin_metadata_unavailable"] += record["pin_fetch_status"] == "unavailable"
                summary["pin_metadata_missing"] += record["pin_fetch_status"] == "metadata_missing"
                summary["image_fallbacks"] += bool(record.get("image_fallback_used"))
                if payload is not None:
                    merge_success(record, payload, previous, records, hashes)
                    summary["duplicates"] += "duplicate_of" in record
                    records[record["id"]] = record
                elif previous and previous.get("download_status") == "downloaded" and existing_path(previous):
                    # An offline/blocked refresh must not erase a usable saved
                    # reference or its review. Record the failed attempt apart.
                    previous["last_refresh_attempt"] = {
                        "retrieved_at": record["retrieved_at"],
                        "download_status": "unavailable",
                        "pin_fetch_error": record.get("pin_fetch_error"),
                        "image_fetch_errors": record.get("image_fetch_errors"),
                    }
                    summary["retained_previous_downloads"] += 1
                else:
                    records[record["id"]] = record
        catalog["references"] = list(records.values())
        catalog["updated_at"] = timestamp()
        atomic_write(catalog_path, (json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        summary["catalog_total"] = len(records)
        return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="JSON list of explicit reference records")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4, metavar="1..4", help="Concurrent workers, at most four (default: 4)")
    parser.add_argument("--skip-pin-metadata", action="store_true", help="Use supplied image URLs without fetching pin pages")
    parser.add_argument("--refresh", action="store_true", help="Refresh matching IDs; preserve prior downloads if retrieval fails")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), ensure_ascii=False, sort_keys=True))
    except (ValueError, FetchError, OSError, json.JSONDecodeError) as exc:
        print(f"Collection stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
