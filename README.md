# agent-setups

Reusable multi-agent orchestration configurations for **Claude Code** and
**OpenAI Codex**: an orchestrator that plans and synthesizes, plus specialist
subagents that do the heavy lifting in their own context windows. Each setup is
project-local and can be installed independently or alongside the other.

**The goal of this exercise: spend fewer orchestrator tokens without losing accuracy.**

Everything here serves that one trade-off. Read [`docs/PLAYBOOK.md`](docs/PLAYBOOK.md) for
the operating principles and [`docs/CASE-STUDY.md`](docs/CASE-STUDY.md) for measured
results from the pilot.

---

## Quick start

Choose one or both providers. This is a project-local setup, not a hosted service.
Review the templates before installing; never run instructions from an untrusted checkout.

Get the public repository (no GitHub account or `gh` login required):

```bash
git clone https://github.com/tecaspt/agent-setups.git
```

For reproducible installs, list [published releases](https://github.com/tecaspt/agent-setups/releases)
and check out a specific available tag or commit before installing. Keep that checkout
separate from the destination project.

### Claude Code

From a terminal, with Python 3.11+ available, preview and then install:

```bash
python3 /path/to/agent-setups/scripts/install_claude.py /path/to/project --dry-run
python3 /path/to/agent-setups/scripts/install_claude.py /path/to/project
```

Or paste this into Claude Code opened in the destination project:

```
Read SETUP.md from a reviewed local checkout of https://github.com/tecaspt/agent-setups.
Run its Claude installer against this project's root, first with --dry-run.
Preserve existing instructions and customized agents; stop on conflicts instead of
overwriting. Confirm the result and explain the remaining manual registration checks.
Do not invoke subagents until I confirm.
```

See [SETUP.md](SETUP.md) for safety, manual steps and registration, or
[prompt variants](prompts/00-kickoff.md) if you cannot access the repository.

### OpenAI Codex

Open Codex at the destination project root and paste:

```
Read codex/INSTALL.md in full from a reviewed local checkout of
https://github.com/tecaspt/agent-setups. Keep the current working directory as the
destination project root. Carry out its project-local merge/install specification,
back up existing target files, preserve stricter settings, stop on conflicts,
and parse all generated TOML. Do not modify application code, the source checkout,
global configuration, or credentials. Report the exact fresh-session command
and do not invoke the installed agents during bootstrap.
```

The Codex installer creates or merges project-root `AGENTS.md`, project-local
`.codex/config.toml`, and four custom agents. Read [the specification](codex/INSTALL.md)
first, and verify your client exposes the pinned models and configuration keys.

## The thesis in one paragraph

A single agent doing a large build fills its context with things it will never need
again: file dumps, failed searches, generated code, tool output. Once the window fills,
quality degrades and you pay to re-read and re-summarize. Delegation fixes this by moving
that volume into **disposable contexts**: a subagent burns tens to hundreds of thousands
of tokens exploring and generating, then returns a short report. The orchestrator keeps
the report and throws away the mess. Accuracy is preserved not by trusting subagents, but
by **contracts** (so parallel work integrates) and **machine verification** (so the
orchestrator never has to take a worker's word for anything).

Three distinct wins, worth separating because they are often conflated:

| Win | Mechanism | Honest caveat |
|-----|-----------|---------------|
| **Context preservation** | Delegated work never enters the orchestrator's window | The main win. Enables long sessions without compaction. |
| **Cost** | Bulk volume runs on Sonnet, not Opus | You still pay for subagent tokens — total spend can *rise*; cost per unit of work may fall. |
| **Wall-clock** | Independent work runs concurrently | Only if tasks are genuinely independent (needs a contract). |

## Claude Code roster

| Agent | Model | Effort | Use for |
|-------|-------|--------|---------|
| *Orchestrator* (main session) | `opus` | `low` | Planning, decomposition, integration, synthesis |
| [`deep-reasoner`](agents/deep-reasoner.md) | `opus` | `medium` | Architecture, hard debugging, algorithm/design decisions; read-only advisory role |
| [`fast-worker`](agents/fast-worker.md) | `sonnet` | `medium` | Boilerplate, tests, formatting, well-specified edits; run many in parallel |
| *Codex* (optional, external) | — | — | Second opinion on high-stakes calls, from a different engine |

**Model aliases, not pinned ids.** `opus` / `sonnet` track the recommended current model
for your provider, which is what you usually want. On the direct Anthropic API, current
Claude Code resolves them to **Opus 5.5** and **Sonnet 5.5**. Other providers can lag
behind, so check your provider mapping if you are not using Anthropic directly. Opus 5.5
requires Claude Code 2.1.280+ and Sonnet 5.5 requires 2.1.284+. Pin a full id
(`claude-opus-5-5`) only if you need that specific generation.

**Why deep-reasoner is write-hardened.** It requests `plan` mode and denies the built-in
file-write tools. That makes the advisory boundary stronger than prompt wording alone
while still leaving inspection and evidence-gathering available. Some parent permission
modes can override the subagent's `plan` mode, so shell safety still depends on the parent
policy and the agent's explicit non-mutating instruction.

**Why `medium` for fast-worker.** In the pilot, workers at `medium` produced 500–1,800 line
modules and repeatedly self-corrected — one caught a real bug in the orchestrator's own
code. We never ran a `low` arm, so this is "medium worked, we kept it," not a measured
optimum (see [`docs/ROADMAP.md`](docs/ROADMAP.md) §3). Override per call: `low` for genuinely
trivial edits, `high` for tricky invariants.

> **Effort heuristic:** match effort to *how expensive a mistake is to catch downstream*,
> not to how large the task looks.

**Provider independence.** Native same-provider delegation is the default. Cross-provider second opinions require explicit owner authorization and a verified installed integration; no automatic use of another subscription.

### Model selection and downgrade checkpoints
Use the owner-selected provider independently. Default main orchestrator to Opus low (Claude) or Sol low (Codex); medium for difficult reasoning, architecture, reverse engineering and risky review. Sonnet/Terra low or medium for bounded implementation; Haiku/Luna for mechanical tasks when supported. High only when concrete failed approaches or unresolved evidence justify it; never max, ultra or default xhigh. Verify actual client support. Qwen and cross-provider delegation are optional; use another provider only with explicit owner authorization.
At a meaningful phase boundary (diagnosis/design complete, bounded implementation or mechanical tests/docs remain), reassess whether the main session needs its current model/effort. If a downgrade is appropriate, give one concise recommendation: current model/effort (or unknown), suggested supported model/effort, why the remaining work is safe at that level, and the verified manual switch mechanism if required. Do not claim to switch the main session. Do not repeat unchanged advice or interrupt ongoing work for trivial boundaries. Choose native subagent models automatically within authorized scope; escalate only with evidence, then reassess. If current model or available choices cannot be determined, state that rather than guessing.

## OpenAI Codex roster

| Agent | Model | Effort | Mode | Use for |
|-------|-------|--------|------|---------|
| *Orchestrator* (main session) | `gpt-6.2-sol` | `low` | workspace-write | Planning, routing, synthesis, final decisions |
| `deep_reasoner` | `gpt-6.2-sol` | `medium` | read-only | Architecture, difficult debugging, algorithms, migrations |
| `implementer` | `gpt-6.1-terra` | `medium` | workspace-write | Production code, tests, scripts, CI, containers, repository config |
| `fast_worker` | `gpt-6-luna` | `low` | workspace-write | Bounded mechanical and high-volume work |
| `ops_sentinel` | `gpt-6.2-sol` | `medium` | read-only | Production operations, security, recovery, high-blast-radius review |

The parent uses `low` for frequent routing and synthesis, with Sol at `medium` for
hard reasoning and operational review. Terra at `medium` implements
bounded changes once the approach and validation criteria are clear. If discovery
reveals ambiguous behavior, shared invariants, security decisions, or repeated
failed fixes, return to Sol for diagnosis before continuing implementation.

These are economical starting points, not a measured optimum for this repo.
See [`codex/MODEL-ROUTING.md`](codex/MODEL-ROUTING.md) for the evidence, escalation
policy, and evaluation checklist. GPT-6.2 Sol was added to the CLI model catalog in **0.171.0**; verify
model availability in the destination account before installation.

## Repo map

| Path | What it is |
|------|-----------|
| [`SETUP.md`](SETUP.md) | End-to-end setup: manual steps, file creation, verification |
| [`codex/INSTALL.md`](codex/INSTALL.md) | One-time, project-local OpenAI Codex workflow installer |
| [`agents/`](agents/) | The subagent definitions — copy these into `.claude/agents/` |
| [`templates/CLAUDE.md`](templates/CLAUDE.md) | Orchestration section to append to a project's CLAUDE.md |
| [`prompts/00-kickoff.md`](prompts/00-kickoff.md) | Kickoff prompt variants, including a fully self-contained one |
| [`prompts/delegation-brief.md`](prompts/delegation-brief.md) | How to write a subagent brief that comes back correct |
| [`docs/PLAYBOOK.md`](docs/PLAYBOOK.md) | Operating principles, learned the hard way |
| [`docs/CASE-STUDY.md`](docs/CASE-STUDY.md) | Pilot project: numbers, what worked, what broke |
| [`docs/FRONTMATTER.md`](docs/FRONTMATTER.md) | Verified agent-file schema reference |
| [`docs/PROMPT-ADDONS.md`](docs/PROMPT-ADDONS.md) | Optional hardening clauses for the agent prompts |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Open questions and where to take this next |

## Status and verification

Run local static validation with Python 3.11+ and PyYAML (`python3 scripts/validate.py`).
The checks parse source configuration and exercise the Claude installer against temporary
projects; they do not prove live agent registration, subscription savings or Codex installation.
Read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) before submitting changes.
This repository is released under the [MIT license](LICENSE).

The Claude Code setup is early: two agents, one completed pilot, principles extracted but
not yet re-tested on a second project. Highest-value next steps are a **verifier** archetype
and real token measurement — see [`docs/ROADMAP.md`](docs/ROADMAP.md).

The Claude agent frontmatter schema was originally verified against Claude Code
**2.1.222** ([`docs/FRONTMATTER.md`](docs/FRONTMATTER.md)); current Opus/Sonnet alias
behavior was re-checked on **30 September 2026**. Use Claude Code 2.1.284+ if you want
both aliases to resolve to Opus 5.5 / Sonnet 5.5 on the direct Anthropic API.

The Codex installer was re-verified against the official OpenAI Codex documentation on
**1 October 2026**. Re-verify either setup when its CLI or configuration surface
changes.

The OpenAI model roster and reasoning defaults were reviewed on **28 December 2026**.
This was a model-routing update; no destination-project installation or live model
evaluation was performed.
