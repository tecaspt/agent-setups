# Agent file schema (reference)

Verified against the official Claude Code sub-agents documentation for **v2.1.222**
(`https://code.claude.com/docs/en/sub-agents`). Re-verify when your CLI version changes —
this surface has been moving.

Agent files are Markdown with YAML frontmatter, placed in `.claude/agents/` (project) or
`~/.claude/agents/` (all projects). The body is the subagent's system prompt.

```markdown
---
name: fast-worker
description: Use for mechanical tasks, boilerplate, tests, formatting, simple edits.
model: claude-sonnet-5
effort: medium
color: green
---

<system prompt goes here>
```

## Keys

| Key | Required | Meaning |
|---|---|---|
| `name` | **yes** | Unique lowercase id (hyphens ok, no colons). Also the `agent_type` in hooks. |
| `description` | **yes** | When to delegate here. Drives automatic delegation — write it for the router, not for humans. |
| `model` | no | `claude-opus-5`-style full id, an alias (`opus`/`sonnet`/`haiku`/`fable`), or `inherit`. Default `inherit`. |
| `effort` | no | `low` \| `medium` \| `high` \| `xhigh` \| `max`. Overrides session effort. Available levels depend on the model. Default: inherit session. |
| `tools` | no | Allowlist of tools. Inherits all available subagent tools if omitted. |
| `disallowedTools` | no | Denylist. Applied first if both are set. |
| `maxTurns` | no | Cap on agentic turns before the subagent stops. |
| `skills` | no | Skills preloaded into its context at startup. |
| `memory` | no | Persistent memory scope: `user` \| `project` \| `local`. Enables cross-session learning. |
| `background` | no | `true` to always run in background. Unset = Claude chooses. |
| `isolation` | no | `worktree` runs it in its own git worktree (auto-cleaned if unchanged). |
| `color` | no | Display colour: red, blue, green, yellow, purple, orange, pink, cyan. |
| `mcpServers` | no | MCP servers by name or inline. |
| `hooks` | no | Lifecycle hooks scoped to this subagent. |
| `permissionMode` | no | How permission prompts are handled. **We deliberately leave this unset** so subagents inherit the session's normal prompting; see the official docs before changing it. |
| `initialPrompt` | no | Auto-submitted first turn when the agent runs as a main session (`--agent`). |

## Model pinning

`model: opus` always resolves to the **newest** Opus. `model: claude-opus-5` pins that
generation. This repo pins full ids so behaviour doesn't shift under you when a new model
ships — at the cost of needing a deliberate bump later.

Precedence at call time: an explicit per-call model override beats the file. Agents that
inherit the parent's conversation context always run on the parent's model regardless.

## Loading and precedence

Claude Code **watches** `~/.claude/agents/` and `.claude/agents/` and picks up added or
edited files within a few seconds — **no restart needed**.

Two exceptions:

1. **The first file in a newly created `agents/` directory.** The watcher only covers
   directories that existed when the session started, so a brand-new `.claude/agents/`
   is invisible until you start a new session. *This is the cause of nearly every
   "Agent type not found" report.*
2. Sessions started with `--disable-slash-commands` don't watch at all.

Resolution order, highest wins:

1. Managed settings (organization-wide)
2. `--agents` CLI flag (current session)
3. `.claude/agents/` (project — with nested projects, the definition closest to the
   working directory wins)
4. `~/.claude/agents/` (all projects)
5. Plugin `agents/` directories

## Invoking

- **Automatic** — Claude routes to a subagent when the task matches its `description`.
  This is why `description` should read like a routing rule.
- **Explicit** — name it: *"have deep-reasoner analyze X"*, *"fast-worker: do Y"*.
- **Parallel** — request several in a single message so they run concurrently.
- **Verify registration** — `/agents`.
