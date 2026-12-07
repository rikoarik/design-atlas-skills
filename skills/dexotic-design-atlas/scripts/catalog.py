#!/usr/bin/env python3
"""Browse and validate the Dexotic Design Atlas without network access.

Search uses OR across query words and their bilingual synonyms, ranked by weighted
field matches. Category and reviewed filters are AND restrictions. Zero matching
query words return zero results. Pillow is needed only for contact-sheet creation.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import sys
import textwrap
import unicodedata
from urllib.parse import urlparse
from reference_assets import metadata


ROOT = Path(__file__).resolve().parents[1]
REVIEWED = {"reviewed", "verified", "inspected", "visually_reviewed", "complete", "completed"}
DOWNLOADED = {"downloaded", "success", "saved", "complete", "completed"}
SYNONYMS = [
    "web website situs landing homepage beranda portfolio portofolio",
    "mobile app apps aplikasi seluler smartphone ponsel",
    "grafis graphic graphics komunikasi visual",
    "paket packaging package kemasan bungkus label",
    "merek brand branding identity identitas logo",
    "typography tipografi type huruf lettering font poster",
    "editorial publikasi publication magazine majalah book buku katalog catalogue catalog cetak print",
    "motion gerak animasi animation kinetic kinetik",
    "interior ruang ruangan spatial space arsitektur architecture architectural",
    "3d render rendering dimensional dimensi cgi",
    "illustration ilustrasi icon icons ikon iconography piktogram",
    "social sosial sosmed campaign kampanye iklan advertising",
    "data dashboard chart grafik infographic infografis visualization visualisasi",
    "ecommerce commerce toko shop shopping retail belanja store",
    "kasir pos cashier checkout payment pembayaran",
    "order ordering pesanan cart keranjang checkout transaksi transaction",
    "menu makanan food dish restaurant restoran cafe kafe",
    "fintech bank banking finance financial keuangan",
    "coffee cafe kafe kopi kedai",
    "food makanan kuliner restaurant restoran fnb snack camilan",
    "travel wisata perjalanan tourism transport transportasi",
    "minimal minimalis minimalist minimalism bersih clean",
    "dark gelap malam navy",
    "light terang putih white",
    "bold tebal kuat",
    "color warna colourful colorful palette palet",
]


def words(value):
    value = unicodedata.normalize("NFKD", str(value)).lower()
    value = "".join(c for c in value if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", value))


SYNONYM_SETS = [words(s) for s in SYNONYMS]


def expanded(word):
    result = {word}
    for group in SYNONYM_SETS:
        if word in group:
            result.update(group)
    return result


def review_status(record):
    review = record.get("visual_review") or {}
    return str(review.get("status", "unreviewed")) if isinstance(review, dict) else "unreviewed"


def is_reviewed(record):
    return review_status(record).lower() in REVIEWED


def pin_key(value):
    if not value:
        return None
    parsed = urlparse(str(value))
    if parsed.hostname and (parsed.hostname == "pinterest.com" or parsed.hostname.endswith(".pinterest.com")):
        match = re.search(r"/pin/(?:[^/]*--)?(\d+)(?:/|$)", parsed.path)
        if match:
            return match.group(1)
    return str(value).rstrip("/")


def asset_path(record, root):
    value = record.get("local_path")
    if not value:
        return None
    path = (root / str(value)).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        raise ValueError(f"{record.get('id', '?')}: local_path escapes the skill directory")
    return path


def image_info(data):
    """Read common raster image dimensions and media type using only the stdlib."""
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return (*struct.unpack(">II", data[16:24]), "image/png")
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        return (*struct.unpack("<HH", data[6:10]), "image/gif")
    if data[:2] == b"\xff\xd8":
        position = 2
        while position < len(data):
            if data[position] != 0xFF:
                position += 1
                continue
            while position < len(data) and data[position] == 0xFF:
                position += 1
            if position >= len(data):
                break
            marker = data[position]
            position += 1
            if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            if position + 2 > len(data):
                break
            length = int.from_bytes(data[position:position + 2], "big")
            if length < 2 or position + length > len(data):
                break
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF} and length >= 7:
                height, width = struct.unpack(">HH", data[position + 3:position + 7])
                return width, height, "image/jpeg"
            position += length
    if len(data) >= 30 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        offset = 12
        while offset + 8 <= len(data):
            kind = data[offset:offset + 4]
            size = int.from_bytes(data[offset + 4:offset + 8], "little")
            chunk = data[offset + 8:offset + 8 + size]
            if kind == b"VP8X" and len(chunk) >= 10:
                return int.from_bytes(chunk[4:7], "little") + 1, int.from_bytes(chunk[7:10], "little") + 1, "image/webp"
            if kind == b"VP8 " and len(chunk) >= 10 and chunk[3:6] == b"\x9d\x01\x2a":
                width, height = struct.unpack("<HH", chunk[6:10])
                return width & 0x3FFF, height & 0x3FFF, "image/webp"
            if kind == b"VP8L" and len(chunk) >= 5 and chunk[0] == 0x2F:
                bits = int.from_bytes(chunk[1:5], "little")
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1, "image/webp"
            offset += 8 + size + (size % 2)
    raise ValueError("unsupported or invalid image header (expected JPEG, PNG, GIF, or WebP)")


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def load_catalog(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("references"), list):
        raise ValueError("catalog must be an object with a references array")
    if any(not isinstance(item, dict) for item in data["references"]):
        raise ValueError("every reference must be an object")
    return data, data["references"]


def selected(records, args):
    ids = {part.strip() for part in args.ids.split(",") if part.strip()} if getattr(args, "ids", None) else None
    return [r for r in records if (not getattr(args, "category", None) or r.get("category_slug") == args.category)
            and (ids is None or str(r.get("id")) in ids)]


def stats(records, root, data):
    present = 0
    for record in records:
        try:
            path = asset_path(record, root)
            present += bool(path and path.is_file())
        except ValueError:
            pass
    emit({"collection_date": data.get("collection_date"), "references": len(records),
          "unique_pin_urls": len({pin_key(r.get("pinterest_url")) for r in records if r.get("pinterest_url")}),
          "local_files_present": present, "delivery": "remote-on-demand", "visually_reviewed": sum(is_reviewed(r) for r in records),
          "by_category": dict(sorted(Counter(r.get("category_slug", "uncategorized") for r in records).items())),
          "by_download_status": dict(sorted(Counter(str(r.get("download_status", "unknown")) for r in records).items())),
          "by_review_status": dict(sorted(Counter(review_status(r) for r in records).items())),
          "by_style": dict(sorted(Counter(style for r in records if is_reviewed(r) for style in r.get("style_tags", [])).items()))})


def search(records, args):
    groups = [expanded(word) for word in sorted(words(args.query))]
    ranked = []
    for record in selected(records, args):
        if args.reviewed and not is_reviewed(record):
            continue
        review = record.get("visual_review") or {}
        if not isinstance(review, dict):
            review = {}
        fields = [(record.get("title", ""), 4), (record.get("tags", []), 5),
                  (record.get("style_tags", []), 6),
                  (record.get("category_slug", ""), 4), (review.get("observations", []), 2),
                  (review.get("transfer_principle", ""), 3), (record.get("search_query", ""), 1)]
        token_fields = [(words(value), weight) for value, weight in fields]
        score = sum(sum(weight for tokens, weight in token_fields if group & tokens) for group in groups)
        if score:
            ranked.append((score, record))
    ranked.sort(key=lambda pair: (-pair[0], -int(is_reviewed(pair[1])), str(pair[1].get("id", ""))))
    emit({"query": args.query, "matching": "OR across query words and bilingual synonyms; category/reviewed filters use AND",
          "total_matches": len(ranked), "returned": min(args.limit, len(ranked)),
          "results": [{"id": r.get("id"), "title": r.get("title"), "category_slug": r.get("category_slug"),
                       "score": score, "review_status": review_status(r), "local_path": r.get("local_path"),
                       "pinterest_url": r.get("pinterest_url"), "remote_image_url": r.get("downloaded_image_url") or r.get("image_url"), "visual_review": r.get("visual_review")}
                      for score, r in ranked[:args.limit]]})


def check(records, root, data, require_local=False):
    errors, warnings = [], []
    ids, pins, hashes = defaultdict(list), defaultdict(list), defaultdict(list)
    checked = remote_only = 0
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    for index, record in enumerate(records):
        rid = record.get("id")
        if not isinstance(rid, str) or not rid.strip():
            errors.append(f"record {index}: missing nonempty string id")
        else:
            ids[rid].append(index)
        label = rid or f"record {index}"
        pin = pin_key(record.get("pinterest_url"))
        if not pin:
            errors.append(f"{label}: missing pinterest_url")
        else:
            pins[pin].append(label)
        try:
            path = asset_path(record, root)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        declared_download = str(record.get("download_status", "")).lower() in DOWNLOADED
        if path is None:
            if declared_download:
                errors.append(f"{label}: downloaded record has no local_path")
            continue
        try:
            _, size, expected_hash, _ = metadata(record)
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
            continue
        hashes[expected_hash].append(label)
        if not path.is_file():
            remote_only += 1
            if require_local:
                errors.append(f"{label}: local file missing: {record.get('local_path')}")
            continue
        try:
            content = path.read_bytes()
            width, height, media_type = image_info(content)
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: {exc}")
            continue
        checked += 1
        digest = hashlib.sha256(content).hexdigest()
        if len(content) != size:
            errors.append(f"{label}: byte size mismatch")
        if not declared_download:
            warnings.append(f"{label}: file exists but download_status is {record.get('download_status')!r}")
        if record.get("sha256") != digest:
            errors.append(f"{label}: sha256 missing or does not match file")
        if record.get("width") != width or record.get("height") != height:
            errors.append(f"{label}: dimensions mismatch: catalog {record.get('width')}x{record.get('height')}; file {width}x{height}")
    duplicates = {"ids": {key: refs for key, refs in ids.items() if len(refs) > 1},
                  "pins": {key: refs for key, refs in pins.items() if len(refs) > 1},
                  "assets": {key: refs for key, refs in hashes.items() if len(refs) > 1}}
    for kind, groups in duplicates.items():
        if groups:
            errors.append(f"duplicate {kind}: {len(groups)} groups, {sum(len(v) - 1 for v in groups.values())} extra records")
    emit({"ok": not errors, "references": len(records), "files_checked": checked,
          "remote_only": remote_only, "unique_catalog_hashes": len(hashes), "unique_image_files": checked, "duplicate_groups": duplicates, "errors": errors, "warnings": warnings})
    return 0 if not errors else 1


def contact_sheet(records, root, args):
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as exc:
        raise ValueError("contact-sheet needs Pillow. Use a Python runtime with Pillow installed.") from exc
    usable, skipped = [], []
    for record in selected(records, args):
        path = asset_path(record, root)
        if path and path.is_file():
            usable.append((record, path))
        else:
            skipped.append(str(record.get("id")))
    if not usable:
        raise ValueError("no local images match the requested selection")
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
        bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
    except OSError:
        font = bold = ImageFont.load_default()
    paths, failures = [], []
    cell_w, cell_h, padding, header = 360, 455, 18, 80
    pages = (len(usable) + args.page_size - 1) // args.page_size
    for page_number in range(pages):
        batch = usable[page_number * args.page_size:(page_number + 1) * args.page_size]
        columns = min(4, len(batch))
        rows = (len(batch) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * cell_w, header + rows * cell_h), "white")
        draw = ImageDraw.Draw(sheet)
        draw.text((padding, 17), "DEXOTIC DESIGN ATLAS", fill="#14213a", font=bold)
        draw.text((padding, 47), f"{args.category or 'Selected references'} | Page {page_number + 1}/{pages} | Source IDs below each image", fill="#4b5563", font=font)
        for index, (record, path) in enumerate(batch):
            left, top = (index % columns) * cell_w, header + (index // columns) * cell_h
            draw.rectangle((left + 8, top + 6, left + cell_w - 8, top + cell_h - 6), outline="#d9dfe8", width=1)
            try:
                with Image.open(path) as source:
                    thumb = ImageOps.exif_transpose(source).convert("RGBA")
                    thumb.thumbnail((cell_w - 2 * padding, cell_h - 110), Image.Resampling.LANCZOS)
                    x = left + (cell_w - thumb.width) // 2
                    y = top + padding + (cell_h - 110 - thumb.height) // 2
                    sheet.paste(thumb, (x, y), thumb)
            except (OSError, ValueError) as exc:
                failures.append({"id": record.get("id"), "error": str(exc)})
                draw.text((left + padding, top + padding), "Image unavailable", fill="#9b1c31", font=font)
            draw.text((left + padding, top + cell_h - 88), str(record.get("id", "")), fill="#14213a", font=bold)
            lines = textwrap.wrap(str(record.get("title", "Untitled")), width=35)[:2]
            for line_index, line in enumerate(lines):
                draw.text((left + padding, top + cell_h - 58 + line_index * 23), line, fill="#343e50", font=font)
        path = output.with_suffix(".jpg") if pages == 1 else output.with_name(f"{output.stem}-{page_number + 1:02}.jpg")
        sheet.save(path, "JPEG", quality=92, optimize=True)
        paths.append(str(path))
    emit({"pages": paths, "references": len(usable), "skipped_without_files": skipped, "image_errors": failures})
    return 1 if failures else 0


def gallery(records, root, args):
    items, skipped, embedded = [], [], 0
    output = Path(args.output).expanduser().resolve()
    for record in records:
        row = dict(record)
        row["preview"] = None
        if args.image_mode == "remote":
            try:
                row["preview"] = metadata(record)[3][0]
                embedded += 1
            except ValueError as exc:
                skipped.append({"id": record.get("id"), "reason": str(exc)})
            items.append(row)
            continue
        try:
            path = asset_path(record, root)
            if path and path.is_file():
                content = path.read_bytes()
                width, height, media_type = image_info(content)
                if args.image_mode == "relative":
                    row["preview"] = Path(os.path.relpath(path, output.parent)).as_posix()
                else:
                    row["preview"] = f"data:{media_type};base64," + base64.b64encode(content).decode("ascii")
                embedded += 1
        except (OSError, ValueError) as exc:
            skipped.append({"id": record.get("id"), "reason": str(exc)})
        items.append(row)
    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    page = GALLERY_HTML.replace("__CATALOG_DATA__", payload)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    emit({"output": str(output), "references": len(items), "images_available": embedded,
          "image_mode": args.image_mode,
          "bytes": output.stat().st_size, "image_errors": skipped, "network_required": args.image_mode == "remote"})
    return 1 if skipped else 0


GALLERY_HTML = r'''<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dexotic Design Atlas</title><style>
:root{color-scheme:dark;--bg:#101725;--card:#172235;--line:#2e3b51;--ink:#edf2f9;--muted:#b2bfd1;--accent:#b5d7ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header,main{max-width:1500px;margin:auto;padding:32px}header{padding-bottom:18px}h1{font-size:clamp(28px,5vw,45px);letter-spacing:-.04em;line-height:1.1;margin:8px 0 14px}p{color:var(--muted);max-width:780px}
.brand{color:var(--accent);font-size:12px;letter-spacing:.16em}.controls{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}.field{display:grid;gap:6px;min-width:220px;flex:1}.field:last-child{flex:.6}label{color:var(--muted);font-size:13px}input,select{width:100%;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:9px;padding:13px;font:inherit}
button,a,input,select{outline-offset:4px}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--accent)}#count{margin:18px 0 0;font-size:14px}main{padding-top:10px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}.card button{display:block;width:100%;padding:0;border:0;color:inherit;background:none;text-align:left;cursor:pointer;font:inherit}.thumb{width:100%;height:280px;display:flex;align-items:center;justify-content:center;background:white;color:#38475e}.thumb img{max-height:100%;max-width:100%;object-fit:contain;display:block}.info{padding:17px;display:block}.meta{color:var(--accent);font-size:12px}.title{display:block;font-size:17px;line-height:1.35;margin:7px 0 12px;font-weight:650}.status{color:var(--muted);font-size:12px}.empty{padding:35px;border:1px dashed var(--line);border-radius:12px;color:var(--muted)}
dialog{width:min(1250px,96vw);max-height:92vh;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:15px;padding:0}dialog::backdrop{background:#060a13dd}.detail-head{display:flex;align-items:center;gap:16px;padding:20px 24px;border-bottom:1px solid var(--line)}.detail-head h2{font-size:21px;line-height:1.3;margin:0;flex:1}.close{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:9px 15px;cursor:pointer;font:inherit}.detail-body{display:grid;grid-template-columns:1.5fr 1fr;gap:24px;padding:24px}.full-image{background:#fff;display:flex;align-items:center;justify-content:center;min-height:280px}.full-image img{max-width:100%;max-height:70vh;object-fit:contain}.detail-copy{overflow-wrap:anywhere}dl{display:grid;grid-template-columns:100px 1fr;gap:8px;font-size:14px}dt{color:var(--muted)}dd{margin:0}.detail-copy h3{font-size:15px;margin:25px 0 8px}.detail-copy p,.detail-copy li{font-size:14px}.links{display:flex;flex-wrap:wrap;gap:9px;margin:18px 0}.links a{display:inline-block;background:var(--card);border:1px solid var(--line);border-radius:6px;color:var(--accent);padding:9px 12px;font-size:14px;text-decoration:none}footer{max-width:1500px;padding:20px 32px 40px;margin:auto;color:var(--muted);font-size:13px}@media(max-width:700px){header,main{padding:22px 18px}.detail-body{grid-template-columns:1fr;padding:16px}.detail-head{padding:16px}.full-image img{max-height:55vh}.grid{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}}
</style></head><body>
<header><div class="brand">DEXOTIC / REFERENCE COLLECTION</div><h1>Design Atlas</h1><p>Telusuri referensi berdasarkan bidang dan kata kunci. Buka gambar untuk melihat sumber, status peninjauan, dan catatan yang tersedia.</p>
<div class="controls"><div class="field"><label for="query">Cari judul, tag, atau catatan</label><input id="query" type="search" placeholder="Contoh: mobile, typography, packaging" autocomplete="off"></div><div class="field"><label for="category">Kategori</label><select id="category"><option value="">Semua kategori</option></select></div><div class="field"><label for="style">Gaya yang sudah ditinjau</label><select id="style"><option value="">Semua gaya</option></select></div></div><p id="count" aria-live="polite"></p></header>
<main><div id="grid" class="grid"></div><div id="empty" class="empty" hidden>Tidak ada referensi yang cocok. Coba kata lain atau ganti kategori.</div></main>
<footer>Referensi visual dimuat sesuai mode galeri; mode online membutuhkan internet. Hak penggunaan kembali mengikuti ketentuan pemilik karya. Catatan visual hanya berlaku jika status peninjauannya sudah selesai.</footer>
<dialog id="detail" aria-labelledby="detail-title"><div class="detail-head"><h2 id="detail-title"></h2><button type="button" class="close" id="close">Tutup</button></div><div class="detail-body"><div id="full-image" class="full-image"></div><div id="detail-copy" class="detail-copy"></div></div></dialog>
<script type="application/json" id="catalog-data">__CATALOG_DATA__</script>
<script>
'use strict';
const refs=JSON.parse(document.getElementById('catalog-data').textContent);
const $=id=>document.getElementById(id), grid=$('grid'), query=$('query'), category=$('category'), style=$('style'), modal=$('detail');
const normalize=s=>String(s||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const text=(tag,value,cls)=>{const e=document.createElement(tag);e.textContent=String(value??'');if(cls)e.className=cls;return e};
const review=r=>r.visual_review&&typeof r.visual_review==='object'?r.visual_review:{};
const state=r=>review(r).status||'unreviewed';
const reviewed=r=>['reviewed','verified','inspected','visually_reviewed','complete','completed'].includes(normalize(state(r)));
const safeURL=value=>{try{const u=new URL(String(value));return ['https:','http:'].includes(u.protocol)?u.href:null}catch{return null}};
const index=new Map(refs.map(r=>[r,normalize([r.id,r.title,r.category_slug,JSON.stringify(r.tags||[]),JSON.stringify(r.style_tags||[]),JSON.stringify(review(r).observations||[]),review(r).transfer_principle||''].join(' '))]));
for(const name of [...new Set(refs.map(r=>r.category_slug||'uncategorized'))].sort()){const option=text('option',name.replaceAll('-',' '));option.value=name;category.append(option)}
for(const name of [...new Set(refs.flatMap(r=>r.style_tags||[]))].sort()){const option=text('option',name.replaceAll('-',' '));option.value=name;style.append(option)}
function render(){const tokens=normalize(query.value).trim().split(/\s+/).filter(Boolean);const rows=refs.filter(r=>(!category.value||(r.category_slug||'uncategorized')===category.value)&&(!style.value||(r.style_tags||[]).includes(style.value))&&(!tokens.length||tokens.some(token=>index.get(r).includes(token))));grid.replaceChildren();$('empty').hidden=rows.length>0;$('count').textContent=`${rows.length} dari ${refs.length} referensi · pencarian mencocokkan salah satu kata`;
 for(const r of rows){const card=text('article','','card'),button=document.createElement('button'),thumb=text('span','','thumb');button.type='button';button.setAttribute('aria-label',`Buka ${r.id}: ${r.title||''}`);if(r.preview){const img=document.createElement('img');img.src=r.preview;img.alt=r.title||r.id;img.loading='lazy';img.decoding='async';img.referrerPolicy='no-referrer';img.addEventListener('error',()=>{thumb.textContent='Gambar tidak dapat dimuat; buka sumber pada detail.'},{once:true});thumb.append(img)}else{thumb.textContent='Gambar belum tersedia'}const info=text('span','','info');info.append(text('span',`${r.id} / ${(r.category_slug||'').replaceAll('-',' ')}`,'meta'),text('span',r.title||'Tanpa judul','title'),text('span',reviewed(r)?'Visual sudah ditinjau':'Visual belum ditinjau','status'));button.append(thumb,info);button.addEventListener('click',()=>openDetail(r));card.append(button);grid.append(card)} }
function openDetail(r){$('detail-title').textContent=`${r.id} — ${r.title||'Tanpa judul'}`;const image=$('full-image');image.replaceChildren();if(r.preview){const img=document.createElement('img');img.src=r.preview;img.alt=r.title||r.id;img.referrerPolicy='no-referrer';img.addEventListener('error',()=>{image.textContent='Gambar tidak dapat dimuat; lihat tautan sumber.'},{once:true});image.append(img)}else image.append(text('p','Gambar belum tersedia'));const box=$('detail-copy');box.replaceChildren();const dl=document.createElement('dl');for(const [label,value] of [['Kategori',r.category_slug],['Peninjauan',state(r)],['Cara tinjau',review(r).inspection_level||'Belum tercatat'],['Gaya',(r.style_tags||[]).join(' · ')||'Belum diklasifikasi'],['Ukuran',r.width&&r.height?`${r.width} × ${r.height}`:'Belum diketahui'],['Kreator',r.creator||'Belum terverifikasi']]){dl.append(text('dt',label),text('dd',typeof value==='object'?JSON.stringify(value):value))}box.append(dl);const links=text('div','','links');for(const [label,value] of [['Buka Pinterest',r.pinterest_url],['Sumber asli',r.original_source_url],['Tautan dari Pin',r.linked_source_url],['Halaman penemuan',r.discovery_source_url]]){const url=safeURL(value);if(url){const a=text('a',label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';links.append(a)}}box.append(links);const vr=review(r);if(Array.isArray(vr.observations)&&vr.observations.length){box.append(text('h3','Observasi visual'));const list=document.createElement('ul');for(const item of vr.observations)list.append(text('li',typeof item==='object'?JSON.stringify(item):item));box.append(list)}if(vr.transfer_principle){box.append(text('h3','Prinsip yang dapat diterapkan'),text('p',vr.transfer_principle))}if(Array.isArray(vr.limitations)&&vr.limitations.length){box.append(text('h3','Batas peninjauan'));const list=document.createElement('ul');for(const item of vr.limitations)list.append(text('li',item));box.append(list)}if(Array.isArray(r.tags)&&r.tags.length){box.append(text('h3','Tag'),text('p',r.tags.join(' · ')))}if(r.notes){box.append(text('h3','Catatan sumber'),text('p',r.notes))}modal.showModal()}
$('close').addEventListener('click',()=>modal.close());modal.addEventListener('click',e=>{if(e.target===modal){const b=modal.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)modal.close()}});query.addEventListener('input',render);category.addEventListener('change',render);style.addEventListener('change',render);render();
</script></body></html>'''


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalog", type=Path, default=ROOT / "references" / "catalog.json", help="catalog JSON path")
    parser.add_argument("--root", type=Path, default=ROOT, help="directory against which local_path is resolved")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("stats", help="summarize categories, download status, and visual review status")
    finder = commands.add_parser("search", help="rank OR matches across bilingual query terms; zero hits returns none")
    finder.add_argument("query")
    finder.add_argument("--category")
    finder.add_argument("--limit", type=positive, default=12)
    finder.add_argument("--reviewed", action="store_true", help="include only visually reviewed references")
    show = commands.add_parser("show", help="print the complete JSON record for an ID")
    show.add_argument("id")
    verify = commands.add_parser("check", help="validate metadata and existing cache")
    verify.add_argument("--require-local", action="store_true")
    sheet = commands.add_parser("contact-sheet", help="create paginated JPG contact sheets (requires Pillow)")
    sheet.add_argument("--category")
    sheet.add_argument("--ids", help="comma-separated reference IDs")
    sheet.add_argument("--output", required=True, help="output image path; multiple pages receive -01, -02 suffixes")
    sheet.add_argument("--page-size", type=positive, default=20, help="images per page, maximum 20")
    web = commands.add_parser("gallery", help="create a responsive offline HTML gallery with embedded images")
    web.add_argument("--output", required=True)
    web.add_argument("--image-mode", choices=["embedded", "relative", "remote"], default="remote", help="embed images for one file, or retain relative paths for a skill bundle")
    args = parser.parse_args()
    if args.command == "contact-sheet" and args.page_size > 20:
        parser.error("--page-size may not exceed 20")
    try:
        data, records = load_catalog(args.catalog.expanduser().resolve())
        root = args.root.expanduser().resolve()
        if args.command == "stats":
            stats(records, root, data)
        elif args.command == "search":
            search(records, args)
        elif args.command == "show":
            matches = [r for r in records if r.get("id") == args.id]
            if len(matches) != 1:
                raise ValueError(f"expected one record for {args.id!r}; found {len(matches)}")
            emit(matches[0])
        elif args.command == "check":
            return check(records, root, data, args.require_local)
        elif args.command == "contact-sheet":
            return contact_sheet(records, root, args)
        elif args.command == "gallery":
            return gallery(records, root, args)
        return 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        emit({"error": str(exc)})
        return 2


if __name__ == "__main__":
    sys.exit(main())
