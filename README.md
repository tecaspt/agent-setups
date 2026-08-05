# agent-setups

Reusable Claude Code orchestration configurations: an **orchestrator** that plans and
synthesizes, plus specialist **subagents** that do the heavy lifting in their own
context windows.

**The goal of this exercise: spend fewer orchestrator tokens without losing accuracy.**

Everything here exists to serve that one trade-off. Read [`docs/PLAYBOOK.md`](docs/PLAYBOOK.md)
for the operating principles and [`docs/CASE-STUDY.md`](docs/CASE-STUDY.md) for measured
results from the pilot project.

---

## The thesis in one paragraph

A single agent doing a large build fills its context with things it will never need
again: file dumps, failed searches, generated code, tool output. Once the window fills,
quality degrades and you pay to re-read and re-summarize. Delegation fixes this by
moving that volume into **disposable contexts**: a subagent burns 300k tokens exploring
and generating, then returns a 400-token report. The orchestrator keeps the report and
throws away the mess. Accuracy is preserved not by trusting subagents, but by
**contracts** (so parallel work integrates) and **machine verification** (so the
orchestrator never has to take a worker's word for anything).

Three distinct wins, worth separating because they are often conflated:

| Win | Mechanism | Honest caveat |
|-----|-----------|---------------|
| **Context preservation** | Delegated work never enters the orchestrator's window | The main win. Enables long sessions without compaction. |
| **Cost** | Bulk volume runs on Sonnet, not Opus | You still pay for subagent tokens — total spend can *rise*; cost per unit of work falls. |
| **Wall-clock** | Independent work runs concurrently | Only if tasks are genuinely independent (needs a contract). |

## The roster

| Agent | Model | Effort | Use for |
|-------|-------|--------|---------|
| *Orchestrator* (main session) | Fable 5 | max | Planning, decomposition, integration, synthesis |
| [`deep-reasoner`](agents/deep-reasoner.md) | `claude-opus-5` | `xhigh` | Architecture, hard debugging, algorithm/design decisions |
| [`fast-worker`](agents/fast-worker.md) | `claude-sonnet-5` | `medium` | Boilerplate, tests, formatting, well-specified edits; run many in parallel |

**Why `medium` for fast-worker** (not `low`): in the pilot, "mechanical" workers routinely
produced 500–1,800 line modules and *caught their own bugs* — and one caught a real bug in
the orchestrator's code. Under-powering that role trades a small token saving for extra
orchestrator round-trips, which costs more than it saves. Override per call when the task
is genuinely trivial (`low`) or has tricky invariants (`high`).

> **Effort principle:** match effort to *how expensive a mistake is to catch downstream*,
> not to how large the task looks.

## Quickstart

```bash
# project-scoped (this project only)
mkdir -p .claude/agents
curl -sL https://raw.githubusercontent.com/tecaspt/agent-setups/main/agents/deep-reasoner.md -o .claude/agents/deep-reasoner.md
curl -sL https://raw.githubusercontent.com/tecaspt/agent-setups/main/agents/fast-worker.md  -o .claude/agents/fast-worker.md
# then append templates/CLAUDE.md into your project's CLAUDE.md
```

For every-project availability, put the two files in `~/.claude/agents/` instead.
Full instructions, including the manual `/model` step and the one case that needs a
session restart: **[`SETUP.md`](SETUP.md)**.

## Repo map

| Path | What it is |
|------|-----------|
| [`SETUP.md`](SETUP.md) | End-to-end setup: manual steps, file creation, verification |
| [`agents/`](agents/) | The subagent definitions — copy these into `.claude/agents/` |
| [`templates/CLAUDE.md`](templates/CLAUDE.md) | Orchestration section to add to a project's CLAUDE.md |
| [`prompts/00-kickoff.md`](prompts/00-kickoff.md) | Prompts to start a new orchestrated conversation |
| [`prompts/delegation-brief.md`](prompts/delegation-brief.md) | How to write a subagent brief that comes back correct |
| [`docs/PLAYBOOK.md`](docs/PLAYBOOK.md) | Operating principles, learned the hard way |
| [`docs/CASE-STUDY.md`](docs/CASE-STUDY.md) | Pilot project: numbers, what worked, what broke |
| [`docs/FRONTMATTER.md`](docs/FRONTMATTER.md) | Verified agent-file schema reference |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Open questions and where to take this next |

## Status

Early. Two agents, one completed pilot, principles extracted but not yet re-tested on a
second project. See [`docs/ROADMAP.md`](docs/ROADMAP.md) — the highest-value next step is
adding a **verifier** archetype and measuring token spend per project properly.

Verified against Claude Code **2.1.222**. Schema details in [`docs/FRONTMATTER.md`](docs/FRONTMATTER.md).
