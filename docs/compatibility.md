# Compatibility and installation notes

Documentation reviewed: **7 December 2026**. The shared skill uses the [Agent Skills specification](https://agentskills.io/specification): a directory named `dexotic-design-atlas` containing `SKILL.md` with a matching `name`, a `description`, and relative supporting files.

## Requirements by capability

| Capability | Requirement |
|---|---|
| Read the workflow and existing visual notes | A harness that can read Markdown/JSON files |
| Inspect reference pixels | Image-viewing capability in the harness, or images attached to a vision-capable model |
| Search, recommend, validate, generate the gallery | Python 3.10+, standard library |
| Create contact sheets or collect new references | Python 3.10+ and Pillow |
| Search for new references | The harness's own web/image search capability |
| Use the recommended Skills CLI installer | Git and Node.js 22.20+ |
| Use the repository's offline installer | Python 3.10+ and an already downloaded full repository |

The skill does not prescribe an MCP provider, model API, cloud session, private credential, or permission override. It uses the tools actually available to the current harness.

## Claude Code

Native discovery supports `.claude/skills/<name>/` for a project and `~/.claude/skills/<name>/` for the user. `CLAUDE_CONFIG_DIR` can change the user configuration root. Invoke `/dexotic-design-atlas`, or let Claude select it from its description.

Local files are not automatically available in a separate cloud/Cowork environment. Install or upload the complete package into the environment that will run it.

Sources: [Claude Code skills](https://code.claude.com/docs/en/skills), [settings](https://code.claude.com/docs/en/settings).

## Codex

Current native discovery uses `.agents/skills/<name>/` within a repository and `~/.agents/skills/<name>/` for the user. The repository's Python installer uses those current paths. `agents/openai.yaml` is optional Codex metadata; other harnesses use `SKILL.md` and can ignore it.

Use `$dexotic-design-atlas` or the skill selector. Older installations may use additional legacy paths; use `--dest` only when that runtime's own documentation specifies the destination.

Source: [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills).

## OpenCode

Native project discovery includes `.opencode/skills/`; native user discovery includes `~/.config/opencode/skills/`. OpenCode also recognizes `.agents/skills/` and `.claude/skills/` compatibility locations. The Python installer uses the native directories and honors `XDG_CONFIG_HOME`; Vercel's installer may use the shared project location.

Source: [OpenCode skills](https://opencode.ai/docs/skills/).

## Hermes

User skills live under `~/.hermes/skills/`, or the profile selected by `HERMES_HOME`. Current project discovery includes `.hermes/skills/` and `.agents/skills/` at the nearest Git root. Project-local skills require the user's explicit `hermes skills trust` decision; this repository's installer does not grant it.

Hermes's native GitHub/URL import documentation describes copying the entry point and referenced support files. Many of this atlas's image paths live inside `catalog.json`. Prefer the recommended Skills CLI command or the Python full-folder copier so all 337 files are present; a standalone `SKILL.md` import is insufficient.

Sources: [Hermes skills](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/skills.md), [Hermes profiles](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/profiles.md).

## Other harnesses

The [Skills CLI supported-agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) includes additional harnesses. Select the appropriate target in its interactive install flow. For any other runtime, copy the whole skill directory to its documented skills location or explicitly ask its agent to read the entry point and supporting files.

Agent Skills compatibility covers the package format. Image handling, tool permissions, invocation syntax, and model behavior remain runtime-specific. No universal runtime execution guarantee is claimed.

## Installing the complete collection

Use the GitHub repository source `rikoarik/design-atlas-skills` with the Skills CLI. Its direct-download transport documents limits smaller than this image bundle; downloading a raw entry point or a small supporting-file subset is not equivalent to cloning the repository.

The Python fallback makes independent full copies, so installing all four harnesses can use roughly four times the image storage. The Skills CLI supports links and `--copy`; choose the mode appropriate to your machine and runtime.

Sources: [Skills CLI README](https://github.com/vercel-labs/skills), [command reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md), [agent mappings](https://github.com/vercel-labs/skills/blob/main/src/agents.ts).
