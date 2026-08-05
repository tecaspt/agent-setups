# Case study — the pilot project

The configuration in this repo was extracted from one real build: a complete
browser-based 2D game (vanilla JS, Canvas, no dependencies, no build step), taken from a
written brief to a deployed, playable product inside a single orchestrated session, then
iterated on afterwards.

Details are anonymized; what matters here is the process and the numbers.

---

## Shipped

| | |
|---|---|
| Application code | ~7,680 lines across 11 modules |
| Verification tooling | ~826 lines across 3 harnesses |
| Content | 16 data-driven levels, 63 scripted scenes, ~290 code-drawn sprites, fully procedural audio |
| Features | 3 difficulty modes, checkpoint saves, desktop + mobile input, offline/installable |
| Runtime | 60fps at a fixed internal resolution; no external assets |

## Token ledger

Harness-reported usage per subagent. **Essentially none of this volume entered the
orchestrator's context** — each agent's exploration, tool output and generated code stayed
in its own window, and only a short report came back.

| # | Delegated unit | Model | Tokens |
|---|---|---|---|
| 1 | Design spec: mechanics, numbers, content plan, ending | Opus | 16,831 |
| 2 | Art module (sprites, palette, bitmap font) | Sonnet | 343,769 |
| 3 | Content data — set A | Sonnet | 226,065 |
| 4 | Content data — set B | Sonnet | 263,235 |
| 5 | Content data — set C | Sonnet | 163,217 |
| 6 | Procedural audio module | Sonnet | 84,039 |
| 7 | Art fix pass | Sonnet | 71,605 |
| 8 | Touch input module | Sonnet | 48,230 |
| 9 | Offline/installable layer | Sonnet | 28,029 |
| | **Build subtotal** | | **1,245,020** |
| 10 | Config schema verification (later session) | — | 35,857 |
| | **Total** | | **~1.28M** |

**The ratio that matters:** ~1.25M tokens of delegated build work came back as an
estimated ~4k tokens of reports — on the order of **300:1 compression**. That is why a
build of this size finished coherently in one session instead of drowning in its own
context.

*Caveat, stated plainly:* the numerator is reconstructed from harness notifications after
the fact, and the denominator is an estimate — report sizes were never logged. Treat the
order of magnitude as real and the precise ratio as indicative. Proper instrumentation is
[`ROADMAP.md`](ROADMAP.md) §3, and until it exists this number is evidence, not proof.

**Read honestly:** total spend was *higher* than a solo agent doing the same work. What
delegation bought was (a) an orchestrator that never lost the plot, (b) ~1.2M of those
tokens running on Sonnet rather than Opus, and (c) five modules being written at once.

## Division of labour

| Orchestrator kept | Delegated |
|---|---|
| Plan and decomposition | The one heavy design-reasoning pass |
| **The contract** (module APIs, asset naming, data schema) | Self-contained modules behind that contract |
| The interlocking core: engine, scene runner, script data, menus | Bulk content data |
| Integration, verification runs, all fixes | Isolated fix passes |
| Every decision needing conversation context | — |

The split is not "hard vs. easy" — it is **coupled vs. self-contained**. Anything whose
correctness depends on how three other things behave stayed with the orchestrator. Anything
that could be specified completely in a brief went out.

## What worked

**Contract-first fan-out.** A contract document pinning exact API names, the shared asset
vocabulary as literal lists, and a worked data-schema example was written *before* five
workers launched in parallel. When all five landed, the first full integration run
reported zero cross-module errors; two cosmetic naming mismatches were fixed in minutes.
Five independently-written modules integrating that cleanly is largely attributable to that
document — though with n=1 and no control, "attributable" is judgement, not measurement.

**Workers auditing the orchestrator.** Two of the build's most useful findings came from
subagents checking their brief against the real code rather than following it blindly:
one found that the orchestrator's engine requested asset frame names that didn't match
the agreed naming scheme (and shipped defensive aliases), another found a fallback path
that would silently render the wrong asset. Both were the orchestrator's bugs.

**Machine verification as the safety net.** Three harnesses — a static cross-reference
validator, a headless runtime driver, and an end-to-end walk of the full user path —
made it safe to accept work the orchestrator never read. The end-to-end walk later caught
a genuine softlock introduced by an unrelated change.

**Real-environment checks.** Automated checks were clean while a visibly broken tile was
rendering; screenshots caught it. Emulated mobile passed while a real phone showed the app
at a fraction of usable size, with a control the tester couldn't even see.

## What broke

| Problem | Root cause | Fix / rule |
|---|---|---|
| `Agent type not found` right after creating the agents | Claude Code watches the agents directory, but the watcher doesn't cover a directory that didn't exist when the session started | New session after creating `.claude/agents/` for the first time. Later *edits* hot-reload fine. |
| 38 false validation errors + an end-to-end walk that looped forever | A second contributor added new entity types and a new backtracking route; the checkers encoded the old content model | Distinguish "product broke" from "checker is stale". Budget for harness maintenance. |
| Menu clicks silently dead for mouse *and* touch | Input flags were consumed one frame before the hit-test ran; keyboard testing masked it entirely | Test the input path real users take, not the one that's easiest to script. |
| A modal state could starve the death/respawn timer | Two independent early-returns in the same update loop, order-dependent | Added a regression test that reproduces the exact interaction. |

## Timeline shape

1. **Reason once** — one Opus agent turned the brief into a decision-form spec (no code).
2. **Contract** — orchestrator wrote the module/asset/data contract.
3. **Foundation** — orchestrator wrote the core loop and input layer by hand.
4. **Fan out** — five Sonnet workers in parallel against the contract.
5. **Core** — while they ran, the orchestrator wrote the coupled engine and scene systems.
6. **Integrate & verify** — three harnesses, fix passes, real-browser screenshots.
7. **Ship**, then iterate from real-device feedback (two more workers).
8. **Collaborate** — a second human contributor's work merged in; harness rot surfaced.

Step 5 matters: the orchestrator was not idle while workers ran. Fan-out is only free if
you have coupled work to do in the meantime.

## Transferable conclusions

- Delegation scales **volume**, not judgment. Everything coupled stayed central and that
  was correct.
- The contract is the product of the orchestrator's most valuable thinking. Time spent
  there converts directly into parallelism that works.
- Verification is not optional overhead in a delegated build — it *is* the mechanism that
  lets you not read the work. ~10% of the codebase was test tooling and it earned its place.
- Effort tuning is real: workers at `medium` self-corrected repeatedly. The failure mode
  of a too-cheap worker is confident, plausible wrongness, which costs more to unwind than
  it saved.
