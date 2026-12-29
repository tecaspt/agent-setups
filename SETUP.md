# Setup — end to end

Two kinds of steps, tagged on every heading:

- **[manual]** — you type it. Slash commands change the harness itself, which Claude
  cannot do from inside a conversation.
- **[file]** — creating files. Do it by hand, or paste a prompt and let Claude do it.

Total time: about two minutes for the by-hand path.

---

## Step 1 — Set the orchestrator model **[manual]**

Run `/model` and pick your orchestrator. If your build exposes effort separately, run
`/effort` too.

Type the bare command — don't paste a trailing comment after it, since Claude Code treats
whatever follows as an argument.

| Orchestrator choice | When it fits |
|---|---|
| **Opus** | Default, low effort; medium when complexity demands it. |
| **Sonnet** | Optional downgrade after architecture and diagnosis are complete. |

Use low by default, medium for complex decisions, and high only for evidence-based escalation when supported. Never use max or ultra; xhigh is not a default.

The subagents' models come from their own files and are **independent** of this choice —
setting the orchestrator to Sonnet does not make `deep-reasoner` cheaper.

The orchestration template is model-agnostic; changing the parent model does not require
editing `templates/CLAUDE.md`.

## Step 2 — Remote control **[manual, optional]**

Run `/remote-control <name>` to drive the session from the Claude web/phone app. Pure
convenience — skip it if you don't need it. (In the terminal, running it again shows a
status panel with the session URL and QR code; the "run again to disconnect" behaviour is
the VS Code extension's banner, not the CLI.)

## Step 3 — Create the files **[file]**

Three files. Copy them from this repo, or paste the install prompt from
[`README.md`](README.md) / a variant from [`prompts/00-kickoff.md`](prompts/00-kickoff.md).

```
<project>/
├─ CLAUDE.md                    # append the orchestration section
└─ .claude/agents/
   ├─ deep-reasoner.md          # from agents/
   └─ fast-worker.md            # from agents/
```

Use the provided installer (Python 3.11+), with an explicitly chosen project path:

```bash
python3 /path/to/agent-setups/scripts/install_claude.py /path/to/project --dry-run
python3 /path/to/agent-setups/scripts/install_claude.py /path/to/project
```

The preflight checks all target files before writing. Identical agent files and an
already-installed canonical section are unchanged. Customized agent files, conflicting
or duplicate orchestration headings, symlinks and non-regular targets cause a stop.
Review conflicts manually, preserving the project's existing instructions and stricter
permissions. The installer saves any changed existing file to a uniquely named temporary
backup directory and prints its path. Keep that backup until verification is complete.
Run in a quiescent project (no other editors or agents changing these files).

Manual equivalent: inspect all three targets first; stop on differing agent files or
existing differing workflow sections. Back up existing files before any edits. Create
only absent agent files byte-for-byte; if the exact workflow section is absent and no
conflict exists, add it as a section under the existing CLAUDE.md without removing any
content. Re-run the dry-run to check there are no pending changes.

**Scope:** `.claude/agents/` = this project only. `~/.claude/agents/` = every project.
On a name collision the project file wins (with nested projects, the definition closest to
your working directory wins).

## Step 4 — Confirm the agents registered **[manual]**

Claude Code **watches** the agent directories and picks up new or edited agent files
**within a few seconds — no restart needed** in the normal case.

**One exception, and it is the one that bites:** if `.claude/agents/` did not exist when
the session started, the watcher was not covering it, so the *first* file you create there
is invisible. **Start a new session.** (Same for sessions launched with
`--disable-slash-commands`.)

**How to actually verify.** On current versions `/agents` prints a management reminder
rather than listing your subagents, so don't rely on it as proof. Instead, delegate a
trivial task and confirm the subagent actually runs:

```
Ask fast-worker to reply with just the word READY.
```

If the transcript shows a `fast-worker` invocation, it is registered. If you get
`Agent type 'fast-worker' not found`, that **usually** means the session predates the
directory — start a new session. If a fresh session doesn't fix it, check the file itself:
valid YAML frontmatter, a `name:` with no colon in it, and no duplicate `name` elsewhere in
the agent search path.

## Step 5 — Work **[normal use]**

Paste your real task and delegate deliberately:

```
Have deep-reasoner decide the storage schema for X and return a decision-form spec.

fast-worker: implement the four handlers in src/api/ following the existing pattern
in src/api/users.ts, run `npm test`, report back.
```

Launch independent workers **in a single message** so they run concurrently. Then run your
own verification before believing any of it — see [`docs/PLAYBOOK.md`](docs/PLAYBOOK.md).

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Agent type '…' not found` | Usually: session started before `.claude/agents/` existed → new session. If that doesn't fix it: malformed YAML, a `:` inside `name`, or a duplicate `name` higher in the search path. |
| Subagent runs on the wrong model | Check `model:` in its file — then check for a `CLAUDE_CODE_SUBAGENT_MODEL` env var, which overrides both the file and any per-call setting. Context-inheriting forks always use the parent's model. |
| Agents missing in another project | They are project-scoped — move them to `~/.claude/agents/`. |
| Subagent ignores instructions / drifts | Brief was under-specified. See [`prompts/delegation-brief.md`](prompts/delegation-brief.md). |
| Parallel workers overwrite each other | No file-ownership rule in the briefs. One owner per file, always. |
| Orchestrator context still fills up | You are reading subagent output in full. Demand terse reports and `path:line` references. |
| Effort setting seems to reset | Verify the selected model and low/medium effort in the active client; do not assume persistence. |
