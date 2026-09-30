# Agent file schema (reference)

The original schema pass was verified against Claude Code **v2.1.222**. Model aliases,
permission modes, and tool restrictions were re-checked against the current Claude Code
subagent documentation on **1 October 2026**. Re-verify when your CLI version changes —
this surface has been moving.

Agent files are Markdown with YAML frontmatter, placed in `.claude/agents/` (project) or
`~/.claude/agents/` (all projects). The body is the subagent's system prompt.

```markdown
---
name: fast-worker
description: Use for mechanical tasks, boilerplate, tests, formatting, simple edits.
model: sonnet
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
| `model` | no | `claude-opus-5-5`-style full id, an alias (`opus`/`sonnet`/`haiku`/`fable`), or `inherit`. Default `inherit`. |
| `effort` | no | `low` \| `medium` \| `high` \| `xhigh` \| `max`. Overrides session effort. Available levels depend on the model. Default: inherit session. |
| `tools` | no | Allowlist of tools. Inherits all available subagent tools if omitted. |
| `disallowedTools` | no | Denylist — **removed from** the inherited or `tools`-specified list, so it wins over `tools`. |
| `maxTurns` | no | Cap on agentic turns before the subagent stops. |
| `skills` | no | Skills preloaded into its context at startup. |
| `memory` | no | Persistent memory scope: `user` \| `project` \| `local`. Enables cross-session learning. |
| `background` | no | `true` to always run in background. Since v2.1.198 background **is** the default — which also gives the subagent a narrower built-in tool set, so don't assume foreground tool access. |
| `isolation` | no | `worktree` runs it in its own git worktree (auto-cleaned if unchanged). **Read the caveats below before using it.** |
| `color` | no | Display colour: red, blue, green, yellow, purple, orange, pink, cyan. |
| `mcpServers` | no | MCP servers by name or inline. |
| `hooks` | no | Lifecycle hooks scoped to this subagent. |
| `permissionMode` | no | How permission prompts are handled. `deep-reasoner` uses `plan` for read-only exploration; note that some parent modes can override a subagent's mode, so structural tool denies still matter. |
| `initialPrompt` | no | Auto-submitted first turn when the agent runs as a main session (`--agent`). |

## Model selection

`model: opus` resolves to the recommended current Opus for **your provider** — on the Anthropic API
that is Opus 5.5; `sonnet` resolves to Sonnet 5.5. Some providers can lag a generation.
A full id such as `claude-opus-5-5` pins the generation explicitly. Opus 5.5 requires
Claude Code 2.1.280+ and Sonnet 5.5 requires 2.1.284+.

This repo uses **aliases** (`opus` / `sonnet`) so setups track the newest models
automatically. Switch to full ids if you need reproducible behaviour across a model
release, or if your provider's alias resolves to something older than you want.

**Resolution order — highest wins:**

1. `CLAUDE_CODE_SUBAGENT_MODEL` environment variable (overrides everything below)
2. Per-invocation `model` parameter
3. The agent file's `model:` frontmatter
4. The main conversation's model

An organisation-level `availableModels` allowlist can also substitute a different model
silently. Agents that inherit the parent's conversation context always run on the parent's
model regardless of the above.

## `isolation: worktree` — caveats

It gives a worker its own git worktree, but it is **not** a drop-in fix for concurrent
writers:

- The worktree is branched from your **default branch, not the parent session's `HEAD`** —
  so the worker **cannot see your uncommitted work**, including a contract file you just
  wrote. That silently breaks contract-first fan-out unless you commit first.
- It converts a write race into a **merge you still have to resolve manually**.

For most fan-outs, plain file-ownership rules in the brief are simpler and safer.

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
- **Verify registration** — on current versions `/agents` prints a management reminder
  rather than listing your subagents, so confirm by actually delegating a trivial task and
  checking the transcript shows the subagent running.
