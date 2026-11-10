# OpenAI model routing

Reviewed: 10 November 2026.

## Decision

Use the roster in [README.md](../README.md): Sol low for orchestration, Sol high
for deep reasoning, Terra medium for implementation, Luna medium for mechanical
work, and Sol xhigh for operational review. Keep the unnamed-agent fallback at
Sol low so unclassified work does not silently inherit a larger reasoning budget.

This adopts lower reasoning for frequent work while retaining an expensive review
role where mistakes can cause data loss, downtime, or lockout. These defaults are
a routing hypothesis; this repository has not run a controlled OpenAI comparison.
The historical Claude pilot does not validate the OpenAI defaults.

## Evidence and limits

- [Official model selection](https://developers.openai.com/api/docs/guides/model-selection)
  positions Sol for complex tasks and Terra for visual workflows and scoped code
  fixes with clear inputs and verification. This supports bounded Terra handoffs,
  not blanket delegation of ambiguous production engineering.
- [Official GPT-6 guidance](https://developers.openai.com/api/docs/guides/latest-model)
  recommends starting Terra at medium and comparing representative workflows.
- [Codex model documentation](https://learn.chatgpt.com/docs/models) requires
  CLI 0.159.0+ for Terra. Destination-account availability still needs checking.
- [VulcanBench's firsthand effort sweep](https://vulcanbench.com/benchmarks/swe-v4-gpt61-terra-v329.html)
  reports 12/23 fully solved tasks at Terra medium and 23/23 at max. It tested
  one attempt per task and effort, with hidden tests and model-judged quality.
  This small, specialized model-and-harness comparison does not establish the
  best effort for this repository.
- [LeanZero's firsthand agentic benchmark](https://leanzero.net/blog/gpt-6-1-terra-benchmark)
  ranks Terra below Sol in its Gauntlet test and describes reliability failures
  in longer simulated workflows. Its task mix and scoring differ from VulcanBench.
- [Firsthand community usage reports](https://www.reddit.com/r/codex/comments/1xhhzme/gpt61_terra_medium_burns_through_usage_limits/)
  include unexpectedly high subscription usage at medium. These are anecdotes,
  not controlled measurements or verified quota rules. Lower per-token API
  pricing does not prove lower subscription usage or lower cost per completed task.

## Routing and escalation

Give Terra a bounded task, a known approach, file ownership, constraints, and
observable acceptance checks. It can implement production code, tests, scripts,
CI, and repository configuration within those bounds.

Return architecture decisions, uncertain shared-state behavior, security choices,
and repeated failed fixes without new evidence to deep_reasoner. After diagnosis,
the parent can implement the harder step at Sol medium/high or explicitly choose
Sol for a scoped implementation handoff. This is a routing instruction, not an
automatic runtime model switch.

Keep Luna medium for specified mechanical work. Trial low on trivial renames or
formatting only when a deterministic check makes mistakes easy to detect.

Keep ops_sentinel at xhigh for its defined high-risk role. Routine status reads do
not require invoking that role. Raise the parent from low when integration or
conflicting evidence needs more judgment. Reserve higher efforts for concrete
failures or difficult decisions.

## Evaluation before broader rollout

Compare the previous Sol-high implementer with Terra-medium on representative
scoped fixes, tests, scripts, and CI changes. Include a separate ambiguous or
shared-state case to verify escalation behavior. Hold the brief, tools, context,
and acceptance checks constant.

Record task completion, regressions, rework, wall time, tokens, and actual billed
cost or subscription usage where available. A lower-effort default is useful only
if completed work stays correct and total effort falls. Do not extrapolate
benchmark ranks or API prices into guaranteed savings.

Parse all five embedded TOML examples and check the exact roster and permission
constraints. Then verify configuration and agent loading in a fresh trusted
destination session. This source update does not change already installed project
copies, global settings, running sessions, or production services.
