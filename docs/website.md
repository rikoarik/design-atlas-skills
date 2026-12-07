# Atlas website — Next.js

The root website is a Next.js App Router project. The portable Agent Skills package remains under `skills/dexotic-design-atlas/` and does not depend on Node.js or the website.

## Run

Use Node.js 22 or newer.

```sh
npm install
npm run dev
```

The predev/prebuild script copies the existing 337 source references into a generated public directory and uses Sharp to generate small WebP thumbnails. The source catalog and images remain authoritative; no image files are duplicated in Git. The detail dialog uses the original full-size image. Static export uses Next Image with the default optimizer disabled because thumbnails are generated during the build.

```sh
npm test
npm run typecheck
npm run build
npm run preview
```

The static build is emitted to `out/`. On Vercel choose the Next.js framework preset and repository root. A static host can serve `out/` directly. No backend, credentials, AI calls, or MCP connection are required.

## Design

- App Router and TypeScript, Tailwind utilities and shared editorial design tokens.
- GSAP timelines, ScrollTrigger, Lenis with desktop parallax and reduced-motion support. ScrollTrigger refreshes when gallery height changes. Motion is decorative and does not gate key content.
- Lucide controls with accessible labels, native dialog, Zustand browser-local favorites and shortlist.
- Eight prompt presets, 22 project profiles, 32 styles, Indonesian/English output, copy/download, selected reference IDs, and destination-specific instructions.
- 337 references, 20 categories, search, filter, pagination, detail, original source links and full image previews.
- Offline demo and external-source directory.

Existing HTML prototype is preserved in Git history. All reference reuse rights remain subject to the source license. This website uses the original collection for visual study only.

## Validation

The Node test suite exercises actual catalog mapping, combined filtering, preset validity, Figma prompts, safe URLs and installer command generation. A complete build and browser review at desktop/mobile sizes is required before treating a deployment as verified. Run the commands above after dependency installation; do not report them as successful without actual output.
