# Setup — end to end

Two kinds of steps. **Manual steps** are slash commands only you can run (Claude cannot
change its own model). **File steps** can be done by hand or by pasting a prompt.

Total time: about two minutes.

---

## Step 1 — Set the orchestrator model *(manual)*

In a Claude Code session in your project:

```
/model      # pick your orchestrator model
/effort     # if your build exposes effort separately
```

| Orchestrator choice | When it fits |
|---|---|
| **Fable 5, max effort** | Default. Fast planning/synthesis loop; what the pilot used. |
| **Opus 5 (1M context)** | Long integration sessions where the orchestrator must hold a lot of state. |

The subagents' models are pinned in their own files and are **independent** of this
choice — setting the orchestrator to Sonnet does not make `deep-reasoner` cheaper.

> If you orchestrate with something other than Fable, edit the first line of the
> orchestration block in `templates/CLAUDE.md` accordingly.

## Step 2 — Remote control *(manual, optional)*

```
/remote-control <name>     # drive the session from the Claude web/phone app
/remote-control            # (no argument) disconnect
```

Pure convenience — skip it if you don't need it.

## Step 3 — Create the files

Three files. Either copy them from this repo, or paste
[`prompts/00-kickoff.md`](prompts/00-kickoff.md) and let Claude write them.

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
cat /path/to/agent-setups/templates/CLAUDE.md >> CLAUDE.md   # or create it
```

**Scope:** `.claude/agents/` = this project only. `~/.claude/agents/` = every project.
On a name collision the project file wins (and with nested projects, the definition
closest to your working directory wins).

## Step 4 — Make sure they registered

Claude Code **watches** the agent directories and picks up new or edited agent files
**within a few seconds — no restart needed** in the normal case.

**One exception, and it is the one that bites:** if `.claude/agents/` did not exist
before, the watcher was not covering it, so the *first* file you create there is not
seen. **Start a new session after creating that directory.** (Same applies to sessions
launched with `--disable-slash-commands`.)

Verify either way:

```
/agents
```

`deep-reasoner` and `fast-worker` should be listed. If you get
`Agent type 'deep-reasoner' not found`, the file is fine — the session simply predates
the directory. Start a new session.

## Step 5 — Work

Paste your real task. Delegate deliberately:

```
Have deep-reasoner decide the storage schema for X and return a decision-form spec.

fast-worker: implement the four handlers in src/api/ following the existing pattern
in src/api/users.ts, run `npm test`, report back.
```

Launch independent workers **in a single message** so they run concurrently. Then run
your own verification before believing any of it — see
[`docs/PLAYBOOK.md`](docs/PLAYBOOK.md).

---

## Verifying the setup actually works

A 30-second smoke test that proves both agents are live and correctly pinned:

```
Ask fast-worker to report which model and effort level it is running at,
and do the same for deep-reasoner. Report both answers back to me.
```

Self-reported model names are not always reliable; the authoritative check is `/agents`
plus the `model:`/`effort:` lines in the files themselves.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Agent type '…' not found` | Session started before `.claude/agents/` existed → new session. Edits to *existing* files hot-reload fine. |
| Subagent runs on the wrong model | Check `model:` in its file. A per-call override beats the file; context-inheriting forks always use the parent's model. |
| Agents missing in another project | They are project-scoped — move to `~/.claude/agents/`. |
| Subagent ignores instructions / drifts | Brief was under-specified. See [`prompts/delegation-brief.md`](prompts/delegation-brief.md). |
| Parallel workers overwrite each other | No file-ownership rule in the briefs. One owner per file, always. |
| Orchestrator context still fills up | You are reading subagent output in full. Demand terse reports and `path:line` references. |
