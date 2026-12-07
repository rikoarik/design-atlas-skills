# Figma and other design destinations

## Route by the requested deliverable

- Design-only: deliver moodboard, direction, token/typography decisions, annotated wireframes or editable design. Do not generate production code unless requested.
- Figma-native: discover available Figma MCP tools and permissions. Use native frames, auto layout, components/instances, variants, text styles and variables. Keep a separate page/section for exploratory work; do not overwrite existing components or publish a library without authorization.
- Figma-to-code: read selected frame context, screenshot, component/variable mapping and Code Connect where available; inspect the existing codebase; map to existing primitives before adding new ones. Test responsive behavior and interaction states, not just pixels.
- Code-to-Figma: use the available capture tool if supported and authorized. Captured layers are not necessarily linked to design-system components; reconcile them deliberately. Native canvas edits and live capture are different operations.
- Other tools (Penpot, Framer, Webflow, vector, motion tools): inspect their actual available integration, reuse the same design contract, then produce the requested native artifact or an honest portable handoff. Do not assume MCP is universal.

## Official Figma MCP

Remote endpoint: https://mcp.figma.com/mcp. Use the official Figma plugin/skills where supported, especially `figma-use` for canvas writes. Desktop MCP is not a substitute for remote write capabilities. The user must authenticate and have the appropriate plan, seat, edit access and supported client. Check the tool list in the session; never assume a particular operation is exposed.

- Claude Code: `claude plugin install figma@claude-plugins-official` (preferred), or `claude mcp add --scope user --transport http figma https://mcp.figma.com/mcp`, then `/mcp` to authenticate.
- Codex: official Figma plugin preferred, or `codex mcp add figma --url https://mcp.figma.com/mcp` and authenticate when prompted.
- Cursor and other clients: use the supported-client guide. For OpenCode/Hermes or an unsupported client, verify current server compatibility before promising direct canvas access.

Docs: https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/ ; https://developers.figma.com/docs/figma-mcp-server/write-to-canvas/ ; https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/ .

## Build sequence

1. Read the brief and references; identify page, file/selection, existing library and target device. Read existing styles/variables/components before inventing duplicates. Load the official Figma skills if available.
2. Make a reference board with source URLs and adaptation notes, not pasted third-party content with unknown rights. Define type scale, semantic color roles, spacing, radii, icons, breakpoints and component states.
3. Create/edit native canvas content using the authorized MCP tools. Prefer auto layout and reusable instances; use meaningful layer names and constraints. Reuse library variables; create only missing semantic tokens. Start with representative desktop/mobile frames; add error, empty, loading and interaction variants when relevant.
4. For motion, specify triggers, matching layer names, start/end states, duration, easing, order and reduced-motion fallback. Create prototype links or Smart Animate only when the available tools support them. Otherwise create storyboard frames and a motion specification rather than claiming a working prototype.
5. Read back node IDs and screenshots if supported. Check overflow, alignment, typography, contrast, mobile hierarchy and component reuse. Return the actual file/selection link, changes, and limitations. Never report a Figma file was created if no canvas write succeeded.

Without Figma MCP or edit access: deliver an editable handoff specification, tokens, responsive frame sizes, component/variant list, motion storyboard and implementation notes. Ask for a file link or connection only when actual editing is needed. Do not silently substitute an HTML page for requested native Figma editing.
