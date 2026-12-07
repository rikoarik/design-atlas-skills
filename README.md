# Dexotic Design Atlas

A portable design skill that chooses references by **what you are building**, then turns visual observations into a design direction, reusable components, and a consistent icon system.

The collection includes **337 reviewed online reference images**, **20 design categories**, **32 style profiles**, and **22 project profiles**. Every image has a source Pin, a visual review and a checksum. The lightweight skill ships only instructions, metadata and tools (no reference image binaries). The approximately 74 MB of original image bytes remain accessible in the pinned historical snapshot and source URLs.

Built in the [Agent Skills format](https://agentskills.io/specification), with installation paths for **Claude Code, Codex, OpenCode, Hermes**, and other compatible harnesses. The skill does not require a ChatGPT account, a Pinterest login, an MCP server, or an API key for its local catalog.

## Install

### Recommended: Skills CLI

Requires Git and **Node.js 22.20+**, according to the current [Skills CLI documentation](https://github.com/vercel-labs/skills).

Install for all four named harnesses across your projects:

```bash
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -a claude-code codex opencode hermes-agent -g
```

Install for one harness:

```bash
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -a claude-code -g
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -a codex -g
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -a opencode -g
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -a hermes-agent -g
```

For project installation, run the command from the target project and omit `-g`. To choose another supported harness interactively:

```bash
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -g
```

Use `--copy` if you want independent copies instead of the installer's default link behavior. The exact Hermes agent ID is **`hermes-agent`**. See the upstream [agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) and [command reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md).

### Without Node.js: Python installer

Requires Git and **Python 3.10+**. No Python packages are needed to install or search the existing collection.

```bash
git clone --depth=1 https://github.com/rikoarik/design-atlas-skills.git
cd design-atlas-skills
python3 tools/install.py --all
```

On Windows, use `py -3` instead of `python3` if that is how Python is installed.

Choose specific harnesses, inspect destinations first, or install into a project:

```bash
python3 tools/install.py --agent claude-code codex --dry-run
python3 tools/install.py --agent claude-code codex
python3 tools/install.py --agent opencode --scope project --project-dir /path/to/project
python3 tools/install.py --agent hermes-agent --scope project --project-dir /path/to/project
```

The Python installer copies the **whole lightweight skill folder**, excluding optional image caches. It refuses to overwrite an existing installation and checks every destination before copying. `--all` means the four named harnesses, not every AI product on the machine.

For another harness with a documented skills directory, supply its **parent skills directory**:

```bash
python3 tools/install.py --dest /path/to/harness/skills
```

This creates `/path/to/harness/skills/dexotic-design-atlas/`. A folder copy makes the files available; the harness must support Agent Skills discovery or be instructed to read `SKILL.md` directly.

### Default locations

| Harness | Python installer: user scope | Python installer: project scope |
|---|---|---|
| Claude Code | `~/.claude/skills/dexotic-design-atlas/` | `.claude/skills/dexotic-design-atlas/` |
| Codex | `~/.agents/skills/dexotic-design-atlas/` | `.agents/skills/dexotic-design-atlas/` |
| OpenCode | `~/.config/opencode/skills/dexotic-design-atlas/` | `.opencode/skills/dexotic-design-atlas/` |
| Hermes | `~/.hermes/skills/dexotic-design-atlas/` | `.hermes/skills/dexotic-design-atlas/` |

The Python installer respects nonempty `CLAUDE_CONFIG_DIR`, `XDG_CONFIG_HOME`, and `HERMES_HOME`. The Skills CLI may use compatible shared directories, such as `.agents/skills/` for OpenCode. Both paths are documented by OpenCode.

For **Hermes project installations**, run `hermes skills trust` from the intended Git project after reviewing the skill. The installer does not grant that trust automatically. Use the complete lightweight folder; importing only `SKILL.md` omits essential metadata and scripts. See [compatibility details](docs/compatibility.md).

## Universal design workflows

The local metadata index for all 337 online images is unchanged. The skill now also provides a multi-source discovery directory, specific external landing-page and motion candidates, a native Figma workflow, and a runnable original motion demo. External links are not downloaded assets or verified motion recordings.

- [Multi-source reference atlas](skills/dexotic-design-atlas/references/multi-source.md)
- [Figma MCP and design destinations](skills/dexotic-design-atlas/references/figma-workflow.md)
- [Landing page and motion playbook](skills/dexotic-design-atlas/references/landing-motion.md)
- [Interactive offline demo](skills/dexotic-design-atlas/assets/examples/landing-motion.html) — open the downloaded HTML in a browser.

Global interactive agent selection:

```bash
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -g
```

Install to all CLI-supported targets (not every AI product):

```bash
npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas --agent '*' -g -y
```

For Figma-native output connect the official remote Figma MCP and use the official Figma skills, with a supported client and edit rights. No MCP is required for local metadata search or design guidance; visual inspection needs network access or cached images. Design-only requests must not default to code.

## Design Atlas website

The same repository contains the **Next.js App Router** website, with a searchable visual gallery, prompt studio, saved references, GSAP motion demonstrations and an installer command builder. The website reads the existing skill catalog and generates thumbnails during build; it does not require an API key or backend.

```bash
npm install
npm run dev
```

Open http://localhost:3000. For a static deployment, run `npm run build` and serve `out/`. The repository root is also suitable for the Vercel Next.js framework preset.

The website defaults to Bahasa Indonesia with an English route at `/en/`, custom accessible dropdowns and a sticky header. SEO and AI-readable content are included. Set `SITE_URL` to your production HTTPS domain before building (Vercel may supply its production URL automatically); without a valid origin, the website is noindex.

See [website setup, SEO, and testing](docs/website.md). The skill installation commands below continue to use the independent Agent Skills folder, not the Next.js app.

## Use it

Ask your agent to use **Dexotic Design Atlas**. In Claude Code, invoke `/dexotic-design-atlas`; in Codex, use `$dexotic-design-atlas` or the skill selector. Other harnesses can select the skill through their own skill mechanism.

Examples:

> Use Dexotic Design Atlas to design a tablet POS for a restaurant. Choose references for the product catalog, cart, and payment states. Reuse the existing components and choose one icon family.

> Use Dexotic Design Atlas for a fashion landing page with a bold Y2K direction. Inspect the references, explain what you will adapt, and implement the page with reusable components.

> Pakai Dexotic Design Atlas untuk poster festival musik retro maximalist dan turunkan sistemnya menjadi carousel Instagram. Pertahankan karakter yang ekspresif dan informasi acara yang terbaca.

The instructions are written in Indonesian with bilingual tags and an English discovery description. The agent is instructed to answer in the user's language.

## What the skill does

- **Routes by project:** POS/F&B, SaaS dashboards, portfolios, marketing pages, ecommerce, mobile apps, fintech, LMS, identity, posters, packaging, editorial, illustration, motion, 3D, products, interiors, architecture, textiles, infographics, and design systems.
- **Honors the requested style:** it uses reviewed visual tags, distinguishes structural references from supporting inspiration, and reports gaps instead of pretending every style fits every project.
- **Inspects actual references:** source images, observations, transfer principles, and limitations stay together in the catalog.
- **Checks anti-slop UI:** content-driven layouts, specific copy, real evidence, purposeful effects, meaningful actions, responsive priorities, and relevant component states.
- **Uses reusable components:** existing-stack audit, semantic tokens, primitives, composites, domain components, and page composition.
- **Chooses icons intentionally:** Lucide, Phosphor, Tabler, Heroicons, Radix Icons, and Material Symbols, with guidance on family consistency, semantics, sizing, and accessible labels.

The 32 style profiles cover minimal, editorial, Swiss grid, typography-led, brutalist, neo-brutalist, luxury/refined, playful, maximalist, retro/vintage, Y2K, futuristic/cyber, glassmorphism, neumorphism, skeuomorphic, organic/tactile, flat illustration, isometric, 3D clay, geometric/Bauhaus, collage/grunge, monochrome, gradient mesh, Art Deco, Art Nouveau, Japandi, industrial, dense-functional, dark UI, hand-drawn, floral/botanical, and traditional pattern.

## Browse the collection locally

Open `skills/dexotic-design-atlas/assets/gallery.html` in a browser. The gallery lazy-loads remote source images and supports category, style, and text filters. Without internet, use metadata and cached images.

From the repository root:

```bash
python3 skills/dexotic-design-atlas/scripts/catalog.py stats
python3 skills/dexotic-design-atlas/scripts/catalog.py search "mobile checkout" --limit 8
python3 skills/dexotic-design-atlas/scripts/recommend.py --list-projects
python3 skills/dexotic-design-atlas/scripts/recommend.py --list-styles
python3 skills/dexotic-design-atlas/scripts/recommend.py --project pos-fnb --brief "tablet pesanan checkout" --limit 6
python3 skills/dexotic-design-atlas/scripts/recommend.py --project poster-campaign --style retro-vintage --style maximalist --limit 6
python3 skills/dexotic-design-atlas/scripts/catalog.py check
```

Search, recommendations, metadata/cache checks, and generation of the online gallery HTML work without network access or third-party Python packages. Displaying uncached images requires internet. **Pillow is optional**, needed for contact-sheet generation and collecting new images:

```bash
python3 -m pip install -r skills/dexotic-design-atlas/requirements.txt
```

Read [the collection workflow](skills/dexotic-design-atlas/references/collection-workflow.md) before adding references. The collector accepts explicitly supplied public Pin/image URLs; it does not log into Pinterest or crawl every board.

## Download reference images only when needed

The default installation does not download any reference image. Select relevant IDs with the recommendation script, then preview the bandwidth and fetch only selected images:

```bash
cd skills/dexotic-design-atlas
python3 scripts/reference_assets.py --ids dig-023 ext-006 --dry-run
python3 scripts/reference_assets.py --ids dig-023 ext-006
```

Use `python3 scripts/reference_assets.py --all` only if you explicitly want the entire collection offline (about 74 MB).

The on-demand fetcher uses the recorded source URLs and a pinned existing GitHub snapshot as fallback. It requires the original SHA-256 and byte size to match before accepting a download. It skips existing valid files and refuses to overwrite a changed existing image. If a source has disappeared or changed, it reports failure instead of silently substituting another image.

## Update

For Skills CLI installations, follow its [update workflow](https://github.com/vercel-labs/skills/blob/main/docs/commands.md):

```bash
npx skills check
npx skills update dexotic-design-atlas
```

For the Python fallback, pull the repository with `git pull --ff-only`, back up any locally modified installation, move that installed skill folder aside, then rerun the same installer command. The copier never deletes or silently replaces your changes.

## Package contents

| Path | Purpose |
|---|---|
| `skills/dexotic-design-atlas/SKILL.md` | Portable agent workflow and entry point |
| `skills/dexotic-design-atlas/references/` | Catalog, project/style profiles, design guidance, source notes |
| `skills/dexotic-design-atlas/assets/images/` | Optional, ignored local cache; absent from a fresh checkout |
| `skills/dexotic-design-atlas/assets/gallery.html` | Online visual browser with local metadata |
| `skills/dexotic-design-atlas/scripts/` | Catalog, recommendations, collection, and annotation utilities |
| `tools/install.py` | Python full-folder installer |
| `tools/validate.py` | Package integrity and reference checks |
| `skills/dexotic-design-atlas/scripts/reference_assets.py` | Download selected reference IDs with verified checksum and cache |
| `docs/compatibility.md` | Verified installation paths, requirements, and limits |
| `THIRD_PARTY_NOTICES.md` | Source-image provenance and rights boundaries |

## Verification and scope

Run the package checks and focused installer tests:

```bash
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

The original asset-inclusive package was tested with Claude Code, Codex, OpenCode and Hermes. The lightweight distribution preserves the skill format and catalog but replaces bundled image delivery with explicit on-demand downloads. Run the installer and validation tests for this revision before deploying; image-viewing and network capabilities remain harness-dependent.

This is a curated snapshot, not every Pin or every possible style/project combination. Motion references are mostly stills. Reference imagery is third-party material with unverified reuse rights, not a production asset license. See [collection status](skills/dexotic-design-atlas/references/collection-status.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Extended online index & motion library

The historical checksum-backed Pinterest catalog is retained (337 images). A separate online index adds **33 design works and 45 motion references**, for 415 total indexed references. Fourteen new thumbnails were visually reviewed; other new entries are source metadata, not verified playback. No new image binaries ship with the skill.

```bash
python3 skills/dexotic-design-atlas/scripts/discover.py --kind motion --tech GSAP --limit 8
python3 skills/dexotic-design-atlas/scripts/discover.py --kind design --project marketing-landing --limit 8
python3 skills/dexotic-design-atlas/scripts/discover.py --check
```

The website's online index uses the same catalog, shared shortlist, custom filters and bilingual controls. The portable [online gallery](skills/dexotic-design-atlas/assets/online-gallery.html) uses remote thumbnails; the [12 original motion patterns](skills/dexotic-design-atlas/assets/examples/motion-patterns.html) are dependency-free WAAPI/JavaScript demonstrations. External GSAP, Motion, Codrops and other examples are linked at source, not copied or embedded. Inspect live behavior and source licensing before adapting.
