# Writing a delegation brief

A subagent sees your brief and the repo — nothing else. It cannot ask a clarifying
question mid-flight, and its context dies when it reports. Whatever you forgot to say,
it invents. The brief is the entire interface.

The nine slots below are what separated the deliverables that integrated cleanly from
the ones that needed rework in the pilot.

---

## Template

```
[1 ROLE]      You are fast-worker: efficient executor. Stay in scope, follow existing
              conventions, verify cheaply, report tersely.

[2 TASK]      Create <path> — <one sentence of what it is>.

[3 CONTEXT]   FIRST: read <contract file> — section N is your exact contract.
              Also skim <file> to see the conventions you must match.

[4 OWNERSHIP] You own ONLY <path>. Do not modify any other file.

[5 SPEC]      <exact API surface, names, signatures, data shapes>
              Every name here must exist and resolve after your change.

[6 BAR]       Quality bar: <the specific failure you are pre-empting, stated concretely>

[7 VERIFY]    Before reporting: run <exact command>. It must <exact expected result>.
              Fix all failures before you finish.

[8 SCRATCH]   Put throwaway scripts in <scratch dir>, NOT in the repo.

[9 REPORT]    Report tersely: <the 3-5 facts you actually need back>.
```

## Why each slot exists

| Slot | Failure it prevents |
|---|---|
| **1 Role** | Worker over-explores, refactors adjacent code, writes essays |
| **2 Task** | Scope drift |
| **3 Context** | Worker invents its own conventions that clash with everything else |
| **4 Ownership** | Two parallel workers overwrite the same file — the classic fan-out disaster |
| **5 Spec** | Modules that look fine alone and don't link together |
| **6 Bar** | Technically-complete, practically-useless output (stubs, placeholders) |
| **7 Verify** | "Done!" that isn't. Also catches the worker's own mistakes before they reach you |
| **8 Scratch** | Debris committed into the repo |
| **9 Report** | 2,000-token essays flooding the context you were trying to protect |

## The contract file

For any fan-out where the pieces must interlock, write the contract **before** launching
anyone, and point every worker at it. It should pin down:

- exact module/global names and their public API signatures
- shared vocabulary (palette, tile ids, event names, enum values) as literal lists
- data schemas with a complete worked example
- naming conventions, file layout, and which file each worker owns
- the verification command everyone must pass

Two hours of contract writing bought a clean five-way parallel build in the pilot. Skipping
it is the single most reliable way to turn parallelism into rework.

## Worked example (abridged)

```
You are fast-worker: efficient executor. Stay in scope, verify cheaply, report tersely.

TASK: Create src/audio.js — the complete procedural audio module.

FIRST: read docs/CONTRACTS.md section 2 — API, full sfx list, rules. Skim src/core.js
for the namespace you attach to. You own ONLY src/audio.js.

REQUIREMENTS: every name in the contract's sfx list must exist; lazy-init on first user
gesture; no external assets or network calls; unknown names warn, never throw.

QUALITY BAR: no placeholder beeps — each sound must be recognizably the thing it names.

VERIFY: `node --check src/audio.js` must pass, and `node tools/validate.js` must stay at
0 errors. Fix all failures before finishing.

Throwaway test scripts go in /tmp/scratch, not the repo.

REPORT: count implemented vs contract, file size, verification results, any deviations.
```

## Anti-patterns

- **"Improve the X module."** No target, no bar, no verification — you will get an opinion.
- **Two workers, one file.** Always split by file. If they must share, serialize them.
- **Verification the worker defines.** Give the exact command and the exact pass condition.
- **No quality bar on creative work.** "Make sprites" yields colored rectangles; "must read
  as the thing it depicts at 100% zoom, no solid-color placeholders" yields art.
- **Trusting the report.** Run the check yourself. Reports are evidence, not proof.
- **Delegating the thing only you know.** Anything that depends on the live conversation
  (user preferences, decisions made three turns ago) either goes in the brief or stays with you.
