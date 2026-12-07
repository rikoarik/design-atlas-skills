# Dexotic Design Atlas

A portable design skill that chooses references by **what you are building**, then turns visual observations into a design direction, reusable components, and a consistent icon system.

The collection includes **337 downloaded reference images**, **20 design categories**, **32 style profiles**, and **22 project profiles**. Every image has a source Pin and a visual review. The image files occupy about **74 MB** and are included in the repository.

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
git clone https://github.com/rikoarik/design-atlas-skills.git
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

The Python installer copies the **whole skill folder**, including all images and nested references. It refuses to overwrite an existing installation and checks every destination before copying. `--all` means the four named harnesses, not every AI product on the machine.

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

For **Hermes project installations**, run `hermes skills trust` from the intended Git project after reviewing the skill. The installer does not grant that trust automatically. For this asset-heavy package, use a full-folder installation; importing only `SKILL.md` or referenced Markdown can omit images whose paths are stored in the JSON catalog. See [compatibility details](docs/compatibility.md).

## Universal design workflows

The offline 337-image catalog is unchanged. The skill now also provides a multi-source discovery directory, specific external landing-page and motion candidates, a native Figma workflow, and a runnable original motion demo. External links are not downloaded assets or verified motion recordings.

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

For Figma-native output connect the official remote Figma MCP and use the official Figma skills, with a supported client and edit rights. No MCP is required for offline reference browsing or design guidance. Design-only requests must not default to code.

## Design Atlas website

The same repository includes the public-facing Atlas website and interactive workspace at [`index.html`](index.html). It uses the skill's existing catalog, project/style profiles, and image files directly, without duplicating the collection or requiring a backend.

- Visual gallery with search, category/style filters, source links, reference detail, favorites and shortlists.
- Prompt Studio with eight starting templates, Indonesian/English output, editable brief, style and motion preferences, and selected reference IDs.
- Motion Lab, external discovery directory, and an installer command builder.
- Favorites and shortlist are stored locally in your browser. Prompts are assembled in the browser, not sent to an AI service.

Preview from the repository root:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. A local HTTP server is needed because the website loads JSON with Fetch; opening the source HTML directly from disk may not load the gallery.

For static hosting (e.g. Vercel or GitHub Pages), use the repository root and retain the `skills/dexotic-design-atlas/` directory alongside `index.html`. No build step, environment variables, or backend are required. The installed skill remains in its own folder and is independent of the website. The website does not include private Figma data or install tools automatically.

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

Open `skills/dexotic-design-atlas/assets/gallery.html` in a browser. The gallery uses local relative image paths and supports category, style, and text filters.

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

Search, recommendations, catalog checks, and gallery generation work without network access or third-party Python packages. **Pillow is optional**, needed for contact-sheet generation and collecting new images:

```bash
python3 -m pip install -r skills/dexotic-design-atlas/requirements.txt
```

Read [the collection workflow](skills/dexotic-design-atlas/references/collection-workflow.md) before adding references. The collector accepts explicitly supplied public Pin/image URLs; it does not log into Pinterest or crawl every board.

## Restore missing images

Normal installations include the images. If a local checkout has lost some image files, restore the missing files from their recorded public source URLs:

```bash
python3 tools/restore_assets.py
```

The restorer requires the original SHA-256 and byte size to match before accepting a download. It skips existing valid files and refuses to overwrite a changed existing image. If a source has disappeared or changed, it reports failure instead of silently substituting another image.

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
| `skills/dexotic-design-atlas/assets/images/` | The 337 original downloaded reference files |
| `skills/dexotic-design-atlas/assets/gallery.html` | Offline visual browser |
| `skills/dexotic-design-atlas/scripts/` | Catalog, recommendations, collection, and annotation utilities |
| `tools/install.py` | Python full-folder installer |
| `tools/validate.py` | Package integrity and reference checks |
| `tools/restore_assets.py` | Restore missing source images only when their recorded checksums match |
| `docs/compatibility.md` | Verified installation paths, requirements, and limits |
| `THIRD_PARTY_NOTICES.md` | Source-image provenance and rights boundaries |

## Verification and scope

Run the package checks and focused installer tests:

```bash
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

Verified for this snapshot: the Skills CLI discovered the package and installed full copies for Claude Code, Codex, OpenCode, and Hermes into an isolated test project; every installed image matched its catalog SHA-256. The Python installer also copied all 337 images correctly, and its six focused tests passed. Package validation checks the relative links, image integrity, reviewed entries, and style vocabulary. Documentation-based compatibility does **not** mean every model/runtime has been tested end to end. To inspect reference pixels, the chosen harness needs an image-viewing tool or an attached image; text-only agents can use the existing review notes and must state that limitation.

This is a curated snapshot, not every Pin or every possible style/project combination. Motion references are mostly stills. Reference imagery is third-party material with unverified reuse rights, not a production asset license. See [collection status](skills/dexotic-design-atlas/references/collection-status.md) and [third-party notices](THIRD_PARTY_NOTICES.md).
