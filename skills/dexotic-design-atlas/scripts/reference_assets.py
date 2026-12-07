#!/usr/bin/env python3
"""Resolve and fetch reviewed Atlas references on demand, without bulk installation."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "https://raw.githubusercontent.com/rikoarik/design-atlas-skills/7a89ece4a728e08fe5d58684b57f7d4bb53ba4f8/skills/dexotic-design-atlas/"
MAX_BYTES = 12 * 1024 * 1024


def safe_url(url):
    if not isinstance(url, str):
        raise ValueError("Missing URL")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.username or parsed.password or
            parsed.port not in (None, 443)):
        raise ValueError("Expected a public HTTPS image URL")
    if parsed.hostname == "i.pinimg.com":
        return url
    if url.startswith(SNAPSHOT) and re.fullmatch(r"assets/images/[A-Za-z0-9_.-]+", url[len(SNAPSHOT):]):
        return url
    raise ValueError("Image source is not an approved Atlas host")


def metadata(record):
    relative = record.get("local_path", "")
    if not isinstance(relative, str) or not re.fullmatch(r"assets/images/[A-Za-z0-9_-][A-Za-z0-9_.-]*\.(?:jpg|jpeg|png|webp|gif)", relative, re.I):
        raise ValueError("Unsafe image cache path")
    size, digest = record.get("byte_size"), record.get("sha256")
    if type(size) is not int or not 0 < size <= MAX_BYTES or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Missing or invalid image size/SHA-256")
    urls = []
    for url in (record.get("downloaded_image_url"), record.get("image_url")):
        if url:
            url = safe_url(url)
            if url not in urls:
                urls.append(url)
    if not urls:
        raise ValueError("No approved source image URL")
    urls.append(safe_url(SNAPSHOT + relative))
    return relative, size, digest, urls


class ApprovedRedirects(HTTPRedirectHandler):
    max_redirections = 5
    def redirect_request(self, request, response, code, message, headers, newurl):
        safe_url(newurl)
        return super().redirect_request(request, response, code, message, headers, newurl)


def cache_path(record, root):
    relative, _, _, _ = metadata(record)
    root = root.resolve()
    path = root / relative
    if not path.resolve().is_relative_to(root) or any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
        raise ValueError("Image cache path escapes root or uses a symlink")
    return path


def valid_cache(path, size, digest):
    if path.is_symlink():
        raise ValueError("Refusing a symlink cache entry")
    if not path.exists():
        return False
    if not path.is_file() or path.stat().st_size != size or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Existing cache differs from catalog; remove it manually before retrying")
    return True


def fetch(record, root=ROOT, timeout=20, opener=None):
    relative, size, digest, urls = metadata(record)
    path = cache_path(record, root)
    if valid_cache(path, size, digest):
        return path, "cached"
    path.parent.mkdir(parents=True, exist_ok=True)
    opener = opener or build_opener(ApprovedRedirects())
    errors = []
    for url in urls:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".atlas-", delete=False) as output:
                temporary = Path(output.name)
                request = Request(url, headers={"User-Agent":"DexoticDesignAtlas/2.1", "Accept":"image/*"})
                with opener.open(request, timeout=timeout) as response:
                    safe_url(response.geturl())
                    if response.status != 200:
                        raise ValueError("Unexpected HTTP status")
                    total, checksum = 0, hashlib.sha256()
                    while chunk := response.read(min(65536, size-total+1)):
                        total += len(chunk)
                        if total > size:
                            raise ValueError("Image exceeds catalog size")
                        checksum.update(chunk)
                        output.write(chunk)
                if total != size or checksum.hexdigest() != digest:
                    raise ValueError("Image does not match catalog size/SHA-256")
            try:
                os.link(temporary, path)
            except FileExistsError:
                valid_cache(path, size, digest)
                return path, "cached"
            return path, "downloaded"
        except (OSError, ValueError) as exc:
            errors.append(str(exc))
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    raise ValueError("All image sources failed: " + "; ".join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--ids", nargs="+", help="Selected reference IDs; at most 30 per request")
    selection.add_argument("--all", action="store_true", help="Explicit opt-in to fetch the entire collection")
    parser.add_argument("--dry-run", action="store_true", help="Show selected URLs and bytes without network or writes")
    parser.add_argument("--timeout", type=float, default=20)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 120:
        parser.error("timeout must be 1..120 seconds")
    if args.ids and len(set(args.ids)) > 30:
        parser.error("select at most 30 IDs; --all is explicit bulk mode")
    try:
        root = args.root.expanduser().resolve()
        records = json.loads((root / "references/catalog.json").read_text(encoding="utf-8"))["references"]
        chosen = records if args.all else [r for r in records if r["id"] in set(args.ids)]
        if not chosen or (args.ids and {r["id"] for r in chosen} != set(args.ids)):
            raise ValueError("Unknown reference ID; use catalog.py or recommend.py first")
        plan = []
        for record in chosen:
            relative, size, digest, urls = metadata(record)
            path = cache_path(record, root)
            plan.append({"id":record["id"],"path":str(path),"bytes":size,"cached":valid_cache(path,size,digest),"urls":urls})
        if args.dry_run:
            print(json.dumps({"dry_run":True,"download_bytes":sum(x["bytes"] for x in plan if not x["cached"]),"references":plan},ensure_ascii=False,indent=2))
            return 0
        results = []
        for record in chosen:
            try:
                path, status = fetch(record, root, args.timeout)
                results.append({"id":record["id"],"path":str(path),"status":status})
            except (OSError, ValueError) as exc:
                results.append({"id":record["id"],"status":"failed","error":str(exc)})
        print(json.dumps({"references":results},ensure_ascii=False,indent=2))
        return int(any(r["status"]=="failed" for r in results))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc),file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
