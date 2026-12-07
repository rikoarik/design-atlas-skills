# Landing pages and motion playbook

Read [multi-source.md](multi-source.md) and [online-gallery.md](online-gallery.md) for external candidates. Use `scripts/discover.py --kind motion --tech GSAP` to locate individual demo pages and tutorials; play the example before assessing actual motion. Use the existing local project/style routing, then choose references per section rather than copying an entire website. Open [original interactive demo](../assets/examples/landing-motion.html) in a browser; it is a teaching example, not a fixed template for every brief.

## Design recipes

| Direction | Content sequence | Motion hypothesis |
|---|---|---|
| Product-led SaaS | outcome + CTA + actual UI, workflow, proof, comparison, pricing/CTA | stagger hero, staged product demonstration, subtle tab/hover feedback |
| Minimal editorial portfolio | strong thesis, 3-6 selected works, approach, contact | image mask reveal, restrained scroll entry, hover metadata, reduced-motion static layout |
| Luxury/product | clear product, material/detail, story, variants, purchase | slow crop/scale on detail, chapter transitions, no autoplay blocking the CTA |
| Commerce/F&B | recognizable offer, categories, real product photos, availability, checkout/contact | immediate selection feedback, subtle product reveal; no scroll hijacking |
| Creative launch | sharp single proposition, cinematic demonstration, detail/proof, CTA | controlled sequence, kinetic typography, scene transitions, optional 3D with static fallback |

Do not add an eyebrow, bento grid, glow, pill, gradient, video or 3D by default. Choose one visual narrative per section. Use actual product screenshots, licensed imagery or original assets. Keep CTA and critical content visible without motion, JS or hover. Never fake testimonials or metrics.

## Specify movement before choosing a library

| Pattern | Suggested starting values (not universal) | Use / constraints |
|---|---|---|
| Microinteraction | 120-180 ms, ease-out | button pressed, toggle, icon response; keyboard equivalent |
| Entrance | 300-500 ms, 8-24 px translation, opacity | one-time entry for supporting content; primary copy stays visible |
| Stagger | 50-90 ms offset | related items only; cap total delay |
| Mask reveal | 400-700 ms, ease-out | editorial imagery, clipped noninteractive decoration |
| Scroll-linked | progress 0-1 tied to a section | explain a story, never trap scroll or hide content permanently |
| Shared layout | 250-400 ms or a tuned spring | preserve identity between states, focus and reading order |
| Page transition | 150-300 ms | maintain focus/history, avoid delaying navigation |
| Kinetic type / 3D | storyboard with timestamps and static poster | optional spectacle, monitor performance and mobile fallback |

For each motion record: element, purpose, trigger, from/to, duration, easing, stagger, exit/reversal, interruption, touch/keyboard equivalent, reduced-motion behavior, acceptance check. Separate observed timings from proposed timings. For video/reels record scene timecodes, camera, typography, transitions and sound cues; never infer these from a still image. Use CSS/WAAPI for simple animation; Motion for interaction/layout, GSAP for complex timelines, Lottie/Rive for suitable vector animation, WebGL only when justified. Check current documentation and actual libraries in the project. HyperFrames or other video tools may use the storyboard when available; no tool is mandatory.

## QA

Review at 360, 768 and 1440 px or actual target breakpoints; keyboard, touch, slow device, resize, interrupted transitions, no-JS and prefers-reduced-motion. Use transforms/opacity when possible, avoid persistent animation loops, respect pause/stop needs, and do not claim FPS or Lighthouse numbers without measuring. Verify real navigation and actions, no overflow, no false controls, and no blocking intro. Check motion separately from the still screenshot.
