# Playbook

Operating principles for orchestrated builds. Each one is here because ignoring it cost
real rework in the pilot — see [`CASE-STUDY.md`](CASE-STUDY.md).

---

## 1. Contract before fan-out

Before launching parallel workers, write the contract: exact API surfaces, shared
vocabulary as literal lists, data schemas with a worked example, file ownership, and the
verification command. Workers cannot negotiate with each other; the contract is the only
thing making their outputs fit together.

**Test:** if two workers could each produce something reasonable that doesn't link with
the other's, the contract is incomplete.

## 2. One owner per file

Never give two concurrent workers write access to the same path. If a shared file must
change, either serialize the work or make the change yourself.

`isolation: worktree` looks like the structural fix but isn't a drop-in one: the worktree
branches from your **default branch**, so the worker can't see uncommitted work — including
the contract you just wrote — and a write race becomes a manual merge. Plain ownership
rules in the brief are usually simpler.

## 3. Verify with machines, not reports

The orchestrator's whole advantage is not reading the work — which means you cannot
personally confirm it. Close that gap with a checker you run yourself:

- **Static validation** — cross-references between modules: does every name one file
  references actually exist in another?
- **Headless runtime** — boot the real system in a stubbed environment and drive it.
- **End-to-end walk** — traverse the real user path start to finish, fail loudly on a dead end.

Reports are evidence; the checker is proof. Every delegated batch ends with you running it.

## 4. Terse reports, `path:line` references

A worker that pastes its output back defeats the purpose. Ask for counts, verification
results, deviations, and file references. In the pilot the delegated work totaled ~1.25M
tokens; the reports that entered the orchestrator's context totaled a few thousand.

## 5. Match effort to blast radius

Not to task size. A one-line change to a shared invariant deserves more reasoning than a
600-line file of boilerplate. Defaults: `deep-reasoner` at `xhigh`, `fast-worker` at
`medium`, override per call (`low` for renames/formatting, `high` for tricky invariants).

The suspected failure mode of under-powering a worker is plausible-but-wrong output whose
correction round-trip costs more than the effort saved. Flagging honestly: the pilot only
ever ran `medium`, so this is a hypothesis we kept, not a measured result. See
[`ROADMAP.md`](ROADMAP.md) §3.

## 6. Reason once, execute many

Spend one expensive reasoning pass up front to lock decisions (architecture, numbers,
interfaces) into a written spec. Then fan out cheap executors against that spec. Mixing
the two — asking a cheap worker to make architectural decisions mid-task — is where
inconsistency enters.

## 7. Keep the thing only you know

Anything that lives in the live conversation — user preferences, a decision made three
turns ago, why the last approach was rejected — either goes into the brief explicitly or
stays with the orchestrator. Subagents start blank every time.

## 8. Verify in the real environment

Automated checks confirm structure, not experience. In the pilot, data validation passed
cleanly while the UI rendered a visibly broken tile; screenshots caught it. Emulated
mobile passed while a real phone showed the app at a tenth of usable size. Drive the real
thing before declaring done.

## 9. Tests rot — budget for it

Checkers encode assumptions about content that existed when you wrote them. When a
collaborator added new entity types and a new backtracking route, the validator emitted
38 false errors and the end-to-end walk started looping. Neither was a product bug. When
a check fails, first ask *is this the product or the checker?* — then fix the right one.

## 10. Don't take reports at face value

Subagents are confident writers. Spot-check surprising claims, especially "all tests
pass" from a worker that also wrote the tests. Two of the most useful findings in the
pilot came from workers cross-checking *the orchestrator's own code* — that only works if
you let their reports change your mind, and verify the rest.

---

## What not to delegate

| Keep | Why |
|---|---|
| The plan and the decomposition | It's the job |
| Final integration | Only you see all the pieces |
| Decisions that need conversation context | Subagents start blank |
| Anything the user must approve | Delegation is not authorization |
| The verification run | See #3 |

## Reading the cost honestly

Delegation reduces **orchestrator context** and **cost per unit of work**; it does not
reduce total tokens. A single agent doing the same build would have spent fewer raw
tokens — and would have run out of usable context long before finishing, then degraded.
The win is finishing coherently at a size one context cannot hold, with the expensive
model spent only where judgment mattered.
