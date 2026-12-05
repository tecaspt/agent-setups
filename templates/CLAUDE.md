## Orchestration workflow
You are the orchestrator. Plan, decompose, synthesize.
Reasoning-heavy phases → deep-reasoner
Mechanical work → fast-worker
Use native same-provider agents by default. Cross-provider second opinions are opt-in only after explicit owner authorization and verified client availability. For high-stakes decisions, obtain independent same-provider reasoning as needed; synthesize evidence. Keep your own context lean.

### Model selection and downgrade checkpoints
Use the owner-selected provider independently. Default main orchestrator to Opus low (Claude) or Sol low (Codex); medium for difficult reasoning, architecture, reverse engineering and risky review. Sonnet/Terra low or medium for bounded implementation; Haiku/Luna for mechanical tasks when supported. High only when concrete failed approaches or unresolved evidence justify it; never max, ultra or default xhigh. Verify actual client support. Qwen and cross-provider delegation are optional; use another provider only with explicit owner authorization.
At a meaningful phase boundary (diagnosis/design complete, bounded implementation or mechanical tests/docs remain), reassess whether the main session needs its current model/effort. If a downgrade is appropriate, give one concise recommendation: current model/effort (or unknown), suggested supported model/effort, why the remaining work is safe at that level, and the verified manual switch mechanism if required. Do not claim to switch the main session. Do not repeat unchanged advice or interrupt ongoing work for trivial boundaries. Choose native subagent models automatically within authorized scope; escalate only with evidence, then reassess. If current model or available choices cannot be determined, state that rather than guessing.

## Delegation rules
Do not delegate trivial or tightly dependent steps. Delegate when context isolation, parallelism, or specialist judgment clearly repays the briefing overhead.
Write a contract before fanning out: exact APIs, file ownership, naming, and verification command. Parallel workers that share no contract do not integrate.
One owner per file. Never give two concurrent workers write access to the same file.
Every delegated batch ends with a machine check the orchestrator runs itself — not with a worker's claim of success.
Ask workers for terse reports and `path:line` references, never pasted file contents.
