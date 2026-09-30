# Roadmap

State: two agent archetypes, one completed pilot, principles extracted but **not yet
re-tested on a second project**. Ordered by expected value.

---

## 1. Add a `verifier` archetype  *(highest value)*

The pilot's biggest lever was machine verification, and it was hand-rolled every time.
An adversarial verifier subagent — briefed to **refute** a claim rather than confirm it —
would generalize it.

Sketch: Opus, `effort: high`, read-only tools (no Write/Edit), prompt biased toward
"default to REFUTED if uncertain", returns a structured verdict with evidence. Use it on
anything a worker declares done, and on the orchestrator's own risky claims.

Open question: one skeptical verifier, or three with different lenses (correctness /
security / does-it-actually-reproduce) and a majority vote? The second is more reliable
and 3× the cost.

## 2. Prove it on a second project

Everything here generalizes from one build in one language with one contributor. Run a
different shape — a service with a database, or an existing large codebase rather than a
greenfield one — and see which principles survive. Specifically untested:

- Does contract-first fan-out work when the "contract" is an existing legacy interface?
- Does the coupled/self-contained split hold when the coupling is a schema, not an API?
- What's the right pattern when workers must run migrations or touch shared state?

## 3. Measure properly

The pilot's token ledger was reconstructed from harness notifications after the fact.
Worth building: a small script that reads session/task transcripts and reports tokens per
subagent, orchestrator context growth over time, and report-to-work compression ratio.
Without measurement, "saves tokens" stays folklore.

Also worth capturing: **rework rate** — what fraction of delegated deliverables needed a
second pass, split by effort level. That is the number that should drive effort defaults.

## 4. A reusable contract template

`prompts/delegation-brief.md` covers the brief; the *contract* (the document all workers
read) is still bespoke. Extract a fill-in template: module table, shared-vocabulary lists,
data schema with worked example, ownership matrix, verification command.

## 5. Explore more schema keys

Verified as available; most remain unexercised:

| Key | Hypothesis worth testing |
|---|---|
| `isolation: worktree` | Might replace manual "you own only file X" discipline — but it branches from the **default branch**, so workers can't see uncommitted work (breaking contract-first fan-out unless you commit first) and races become manual merges. Measure whether it ever beats ownership rules. |
| `memory` | Cross-session learning: could a worker accumulate project conventions instead of re-reading them every brief? Risk: stale memory silently overriding current instructions. |
| `tools` / `disallowedTools` | `deep-reasoner` now denies file-write tools. Next experiment: whether a tighter allowlist improves safety without hurting debugging evidence-gathering. |
| `skills` | Preloading a project's conventions skill into every worker instead of pasting them into each brief. |
| `maxTurns` | Cheap runaway protection on mechanical work. |

## 6. Right-size the roster

Two archetypes covered the pilot, but two gaps showed:

- **researcher** — external/API/doc lookups (the schema verification in this repo was
  done by a general-purpose agent; a dedicated one with web tools and a "cite or say
  uncertain" bias would be better).
- **integrator** — the orchestrator did all integration by hand. Unclear whether that
  *should* be delegated; integration needs whole-system context, so possibly not. Worth
  one experiment before assuming.

Resist adding archetypes that merely sound useful. Each one is a routing decision the
orchestrator has to get right; overlapping descriptions cause misrouting.

## 7. Open questions

- **When is delegation net-negative?** There is a task size below which briefing costs
  more than doing. Nobody has measured where that line is.
- **How should effort scale with model?** `xhigh` on Opus and `xhigh` on Sonnet are not
  the same trade. Current defaults are informed guesses.
- **Report format** — would forcing structured output (JSON schema) beat prose reports
  for orchestrator context efficiency? Probably, for anything the orchestrator machine-reads.
- **Failure handling** — no convention yet for a worker that half-finishes. Currently it
  reports and the orchestrator decides; a retry/escalation policy might be better.

---

## Contributing

Keep the bar: **claims in this repo should be traceable to something that actually
happened.** If you add a principle, add the incident that taught it. If you change a
default (model, effort), say what evidence moved it. Speculation belongs in this file,
under "Open questions" — not in the playbook.
