# Atlas website — Next.js

The root website is a Next.js App Router project. The portable Agent Skills package remains under `skills/dexotic-design-atlas/` and does not depend on Node.js or the website.

## Run

Use Node.js 22 or newer.

```sh
npm install
npm run dev
```

The predev/prebuild script prepares website assets from verified local cache or remote source bytes, preferring the pinned historical snapshot and falling back to approved source URLs. It checks the catalogued size and SHA-256, then uses Sharp to generate WebP thumbnails. This website build requires network access unless all images are cached locally, but ordinary skill installation does not. No reference image binaries are tracked in the current working tree. The detail dialog uses the original full-size image. Static export uses Next Image with the default optimizer disabled because thumbnails are generated during the build.

```sh
npm test
npm run typecheck
npm run build
npm run preview
```

The static build is emitted to `out/`. On Vercel choose the Next.js framework preset and repository root. A static host can serve `out/` directly. No backend, credentials, AI calls, or MCP connection are required.

## Language and navigation

Indonesian is the default at `/`; English is served at `/en/`. Both routes are statically rendered with the correct document language. The language selector changes the URL rather than hiding an alternate language behind JavaScript. Prompt language is independent. Favorites and selected reference IDs remain browser-local.

The header is sticky at desktop and mobile widths. A ResizeObserver updates the CSS scroll-padding offset so anchor navigation accounts for header height; Lenis uses this offset. All visible dropdowns use the same Radix Select-based component with custom editorial styling, keyboard navigation, typeahead, Escape dismissal, selected states, scrollable lists and a portal above the sticky header. Radix may render hidden form controls for accessibility/form behavior.

## Production SEO and GEO

Set `SITE_URL` to the actual public HTTPS origin (no path or query), e.g. your production custom domain, in the build environment. On Vercel the fallback is `VERCEL_PROJECT_PRODUCTION_URL` when available. See `.env.example`. With an unknown or invalid origin, metadata deliberately uses noindex, omits canonical/hreflang URLs, and emits an empty sitemap rather than fabricating a domain. Preview builds are also noindex.

- Per-language title, description, canonical, bidirectional hreflang (including x-default), Open Graph and Twitter metadata; two original 1200×630 share cards are generated during asset preparation.
- `/robots.txt` permits public crawling; `/sitemap.xml` includes the two production language URLs when configured.
- Server-rendered descriptive content, a visible About/FAQ section, and JSON-LD WebSite, WebPage and SoftwareSourceCode entities. No fabricated ratings, testimonials, or guaranteed rich results.
- `/llms.txt` provides an optional machine-readable summary, actual source links, current catalog counts, install instructions and limitations for consumers that support it. It is not a Google ranking requirement or a promise of citation by AI assistants.
- Optional `GOOGLE_SITE_VERIFICATION` for Search Console ownership verification.

After production deployment: verify both pages return 200, inspect the initial HTML (lang, title, description, canonical, reciprocal hreflang, robots and JSON-LD), fetch sitemap/robots/llms, test both share images, submit sitemap in Search Console, and check indexing. Validate structured data and audit mobile Core Web Vitals, keyboard and reduced-motion behavior. Indexing and AI citation are not guaranteed.

Official guidance:
- https://developers.google.com/search/docs/specialty/international/localized-versions
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- https://nextjs.org/docs/app/getting-started/metadata-and-og-images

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
