#!/usr/bin/env python3
"""Restore catalogued image bytes from Pinterest's public CDN (Python 3.10+).

Existing valid files are retained. Changed files are never overwritten. Every
download must match its catalogued byte count and SHA-256 before publication.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "skills/dexotic-design-atlas"
MAX_BYTES = 12 * 1024 * 1024


def checked_url(url):
    if not isinstance(url, str):
        raise ValueError("Missing image URL")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname != "i.pinimg.com"
            or parsed.port not in (None, 443) or parsed.username or parsed.password):
        raise ValueError("Image URLs must use HTTPS on i.pinimg.com")
    return url


class CDNRedirects(HTTPRedirectHandler):
    max_redirections = 5

    def redirect_request(self, request, response, code, message, headers, newurl):
        checked_url(newurl)
        return super().redirect_request(request, response, code, message, headers, newurl)


def existing_is_valid(path, expected_size, expected_hash):
    if path.is_symlink():
        raise ValueError(f"Refusing image symlink: {path}")
    if not path.exists():
        return False
    if (not path.is_file() or path.stat().st_size != expected_size
            or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash):
        raise ValueError(f"Existing image differs from catalog; refusing overwrite: {path}")
    return True


def load_assets(root):
    catalog = json.loads((root / "references/catalog.json").read_text(encoding="utf-8"))
    records = catalog.get("references") if isinstance(catalog, dict) else None
    if not isinstance(records, list) or not records:
        raise ValueError("Catalog must contain a nonempty references list")
    assets, seen = [], set()
    for record in records:
        raw = record.get("local_path", "")
        relative = PurePosixPath(raw)
        if (not raw.startswith("assets/images/") or "\\" in raw or relative.is_absolute()
                or any(part in ("", ".", "..") for part in raw.split("/"))):
            raise ValueError(f"Unsafe image path: {raw}")
        path = root.joinpath(*relative.parts)
        if not path.resolve().is_relative_to(root) or any(p.is_symlink() for p in [path, *path.parents] if p != root):
            raise ValueError(f"Image path escapes the skill or follows a symlink: {raw}")
        if path in seen:
            raise ValueError(f"Duplicate catalog image path: {raw}")
        seen.add(path)
        size, digest = record.get("byte_size"), record.get("sha256", "")
        if type(size) is not int or not 0 < size <= MAX_BYTES:
            raise ValueError(f"Invalid expected byte size: {raw}")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError(f"Invalid SHA-256: {raw}")
        urls = list(dict.fromkeys(checked_url(url) for url in
                    [record.get("downloaded_image_url"), record.get("image_url")] if url))
        if not urls:
            raise ValueError(f"No source image URL: {raw}")
        assets.append((path, size, digest.lower(), urls))
    return assets


def restore(asset, timeout):
    path, size, digest, urls = asset
    if existing_is_valid(path, size, digest):
        return "skipped"
    path.parent.mkdir(parents=True, exist_ok=True)
    opener = build_opener(CDNRedirects())
    last_error = None
    for attempt in range(3):
        fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
        try:
            request = Request(urls[min(attempt, len(urls) - 1)], headers={
                "User-Agent": "DexoticDesignAtlas/1.0 (public reference collector)",
                "Accept": "*/*",
            })
            total, checksum = 0, hashlib.sha256()
            with os.fdopen(fd, "wb") as output, opener.open(request, timeout=timeout) as response:
                checked_url(response.geturl())
                if response.status != 200:
                    raise ValueError(f"Unexpected HTTP status: {response.status}")
                while chunk := response.read(min(65536, size - total + 1)):
                    total += len(chunk)
                    if total > size:
                        raise ValueError("Image exceeds its catalogued byte size")
                    checksum.update(chunk)
                    output.write(chunk)
            if total != size or checksum.hexdigest() != digest:
                raise ValueError("Downloaded bytes do not match catalog size/SHA-256")
            try:
                # Same-filesystem hard linking publishes atomically without
                # replacing a file created by another process during download.
                os.link(temporary, path)
            except FileExistsError:
                existing_is_valid(path, size, digest)
                return "skipped"
            return "restored"
        except (OSError, URLError, ValueError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
        finally:
            Path(temporary).unlink(missing_ok=True)
    raise ValueError(f"{path.name}: failed after 3 attempts: {last_error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Skill root containing references/catalog.json")
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--timeout", type=float, default=25, help="Per-request timeout in seconds (1–120)")
    args = parser.parse_args()
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    try:
        assets = load_assets(args.root.expanduser().resolve())
        missing = [asset for asset in assets if not existing_is_valid(*asset[:3])]
        counts = {"references": len(assets), "restored": 0, "skipped": len(assets) - len(missing), "failed": 0}
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(restore, asset, args.timeout): asset[0].name for asset in missing}
            for future in as_completed(futures):
                try:
                    status = future.result()
                    counts[status] += 1
                    print(f"{status}: {futures[future]}", flush=True)
                except (OSError, ValueError) as exc:
                    counts["failed"] += 1
                    print(f"failed: {exc}", file=sys.stderr, flush=True)
        print(json.dumps(counts))
        return 1 if counts["failed"] else 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Cannot restore assets: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
