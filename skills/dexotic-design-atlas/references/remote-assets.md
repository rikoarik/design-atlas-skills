# Remote reference delivery

The 337 references retain their IDs, source links, visual reviews, byte sizes and SHA-256 hashes. Installation includes no reference image binaries. `download_status: downloaded` records the historical collection event, not present-day local availability. `local_path` is a prospective cache path, not evidence of a file.

## Use references

1. Run `python3 scripts/recommend.py --project marketing-landing --style editorial --limit 6` (no network).
2. Choose relevant IDs and open the source image with a capable visual tool, or run `python3 scripts/reference_assets.py --ids ID1 ID2 --dry-run`, then remove `--dry-run` to fetch only those files.
3. Inspect the returned image paths. Verified bytes are reused on subsequent requests. Source CDN is tried first, followed by the already published pinned GitHub snapshot; each download must match the catalog size and SHA-256. A changed local cache is not silently overwritten. Do not claim inspection when a source is unreachable.
4. `catalog.py check` validates remote metadata and any existing cache; `catalog.py check --require-local` explicitly requires every image. The online HTML index uses lazy loading and source links. Without network, continue with catalog notes and cached images; visual coverage is limited.
5. Only if explicitly requested, `python3 scripts/reference_assets.py --all` restores the full collection (approximately 74 MB of image bytes). The source skill is otherwise lightweight. Local cache is gitignored and should not be included in release archives or redistributed as production artwork.

`references/asset-sources.json` describes delivery mode and the immutable existing source snapshot. Preserve provenance and respect source terms; online accessibility is not a license. The website may generate its own thumbnails during deployment; website build traffic is distinct from skill installation.
