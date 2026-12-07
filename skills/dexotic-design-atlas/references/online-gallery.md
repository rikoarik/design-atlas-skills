# Online visual and motion extension

The checksum-backed Pinterest index remains unchanged (337 references). `online-gallery.json` adds 78 external entries: 33 design works and 45 motion resources. Fourteen source thumbnails were visually inspected; the other 64 entries are page-metadata candidates, not verified pixels or played animations. Source access was checked on 2026-12-07, but some individual images or pages were inaccessible; use the source link or another candidate. External images are not bundled or SHA-verified.

Open [online-gallery.html](../assets/online-gallery.html) to browse, filter and compose a reference shortlist; only source thumbnails require network access.

## Select candidates

```bash
python3 scripts/discover.py --stats
python3 scripts/discover.py --kind design --project pos-fnb --limit 6
python3 scripts/discover.py --kind design --style editorial --limit 6
python3 scripts/discover.py --kind motion --tech GSAP --group scroll --limit 8
python3 scripts/discover.py --kind motion --query "layout spring" --limit 6
python3 scripts/discover.py --ids web-granola mot-gsap-card-stack
```

The existing `recommend.py` and `reference_assets.py` remain for the historical Pinterest collection. External IDs use `discover.py`; never pass them to the checksum-backed downloader. Open the actual work or example using available tools; metadata-only entries have no confirmed visual style. A thumbnail review does not establish live behavior. Some Motion examples may require a paid account for source code; never bypass access restrictions.

## Motion selection

- GSAP and ScrollTrigger: coordinated timelines, section progress, complex sequencing. Flip for reordering and shared identity. SplitText for readable text reveals.
- Motion: state-driven interface changes, layout, exit transitions, and springs. Use the existing framework and one primary animation engine.
- Lenis: optional smooth scrolling, not required for basic reveal; ensure scroll, anchor navigation and reduced motion remain usable.
- CSS/WAAPI: lightweight hover, entrance, finite keyframes and progressive scroll-driven enhancements.
- Rive: state-machine-driven interactive vector content. Lottie: exported vector animation; confirm asset license, player support, and lifecycle. Three.js: genuine 3D scenes with static fallback.
- Codrops and Awwwards: inspect a real creative implementation; adapt only the useful principles. Do not infer source code licenses or copy complete compositions.

Run [12 original motion patterns](../assets/examples/motion-patterns.html) in any modern browser without installing dependencies. They demonstrate stagger, line/mask reveal, path drawing, a number counter, FLIP reorder, tabs, page wipe, ticker, success response, orbit, and native scroll progress. These examples use WAAPI/JavaScript, not GSAP. The website retains its three existing GSAP demos. Adapt timing to the brief, support interruption and reduced motion, and check keyboard and mobile behavior.
