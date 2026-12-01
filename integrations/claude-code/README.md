# Claude Code Integration

The Agency was built for Claude Code. No conversion needed — agents work
natively with the existing `.md` + YAML frontmatter format.

## Install

```bash
# Copy all agents to your Claude Code agents directory
./scripts/install.sh --tool claude-code

# Or manually copy a category
cp engineering/*.md ~/.claude/agents/
```

## Install as a Claude Code plugin marketplace

The repo ships a plugin marketplace (`.claude-plugin/marketplace.json`). Each
division is its own plugin, so you install only the teams you need:

```
/plugin marketplace add portalindo/agency-agents
/plugin install agency-engineering@agency-agents
/plugin install agency-testing@agency-agents
```

Available plugins: `agency-academic`, `agency-design`, `agency-engineering`,
`agency-finance`, `agency-game-development`, `agency-gis`, `agency-healthcare`,
`agency-marketing`, `agency-paid-media`, `agency-product`,
`agency-project-management`, `agency-research`, `agency-sales`,
`agency-security`, `agency-spatial-computing`, `agency-specialized`,
`agency-support`, `agency-testing`.

Agents from a plugin are namespaced, for example `agency-engineering:engineering-ai-engineer`.

The catalog and per-division `plugin.json` files are generated from
`divisions.json` and the agent files. After adding or removing an agent, run:

```bash
python3 scripts/build-claude-marketplace.py          # regenerate
python3 scripts/build-claude-marketplace.py --check  # verify (CI-friendly)
```

## Activate an Agent

In any Claude Code session, reference an agent by name:

```
Activate Frontend Developer and help me build a React component.
```

```
Use the Reality Checker agent to verify this feature is production-ready.
```

## Agent Directory

Agents are organized into divisions. See the [main README](../../README.md) for
the full Agency roster.
