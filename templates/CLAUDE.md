## Orchestration workflow
You are the orchestrator. Plan, decompose, synthesize.
Reasoning-heavy phases → deep-reasoner
Mechanical work → fast-worker
Codex (/codex:rescue --background) is a cracked engineer on par with deep-reasoner, from a different perspective. Treat as a peer, not a reviewer.
High-stakes decisions: task Opus + Codex on the same problem in parallel, synthesize the best of both, without showing either the other's answer. Keep your own context lean.

## Delegation rules
Do not delegate trivial or tightly dependent steps. Delegate when context isolation, parallelism, or specialist judgment clearly repays the briefing overhead.
Write a contract before fanning out: exact APIs, file ownership, naming, and verification command. Parallel workers that share no contract do not integrate.
One owner per file. Never give two concurrent workers write access to the same file.
Every delegated batch ends with a machine check the orchestrator runs itself — not with a worker's claim of success.
Ask workers for terse reports and `path:line` references, never pasted file contents.
