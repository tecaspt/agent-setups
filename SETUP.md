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
| **Fable 5** | Default. Fast planning/synthesis loop; what the pilot used. |
| **Opus 5.5 (1M context)** | Long integration sessions where the orchestrator holds a lot of state. |

Effort: `max` gives the deepest reasoning but is **session-only** — it does not persist to
new sessions, so re-set it each time (or set `xhigh`, which does persist via settings).

The subagents' models come from their own files and are **independent** of this choice —
setting the orchestrator to Sonnet does not make `deep-reasoner` cheaper.

> The orchestration template says *"You (Fable) are the orchestrator."* If you orchestrate
> with a different model, edit that line in `templates/CLAUDE.md` (and in the kickoff
> prompt, if you use the self-contained one).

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

By hand:

```bash
mkdir -p .claude/agents
cp /path/to/agent-setups/agents/*.md .claude/agents/

# templates/CLAUDE.md is a SECTION (no title line), so appending is safe.
# Create the file with a title first only if it doesn't exist, and keep a blank line
# between whatever was there and the appended section:
[ -f CLAUDE.md ] || printf '# CLAUDE.md\n' > CLAUDE.md
printf '\n' >> CLAUDE.md
cat /path/to/agent-setups/templates/CLAUDE.md >> CLAUDE.md
```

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
| Effort setting seems to reset | `max` is session-only by design. Use `xhigh` if you want it to stick. |
