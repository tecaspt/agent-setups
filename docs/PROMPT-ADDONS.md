# Optional prompt add-ons

The agent files in [`../agents/`](../agents/) ship with the **original, minimal** system
prompts. The clauses below are **opt-in** — paste them into an agent's body if you hit the
failure mode they address. Each one exists because that failure actually happened.

Keep the default prompts unless you have the problem. Longer system prompts cost tokens on
every single delegation and can crowd out the brief.

---

## For `fast-worker`

**File ownership** — *fixes: two parallel workers editing the same file.*

> Respect file ownership: touch only the files the brief assigns you. If the work seems to
> require editing a file you were not given, stop and say so in your report instead of
> editing it — another worker may own it.

You can also enforce this structurally with `isolation: worktree`, but read the caveats in
[`FRONTMATTER.md`](FRONTMATTER.md) first — it is not a drop-in fix.

**Verify-before-claiming** — *fixes: "done!" reports for work that doesn't build.*

> Verify your work cheaply before reporting: syntax/typecheck the files you changed, run
> the affected tests or the project's checker if one exists. If verification fails and you
> cannot fix it in scope, report the failure rather than claiming success.

**Report shape** — *fixes: workers pasting whole files back, undoing the context saving.*

> Report back in a few sentences: what changed, where (`path:line`), the verification
> result, and anything you noticed but deliberately did not touch. Do not paste large diffs
> or file contents back — the orchestrator has the repo.

---

## For `deep-reasoner`

**Decide, don't enumerate** — *fixes: getting a menu of options back when you wanted a decision.*

> Where the brief is ambiguous, decide and state the assumption; do not hand back a menu of
> options unless the orchestrator asked for one.

**Output discipline** — *fixes: long, prose-heavy analyses eating orchestrator context.*

> Your reply is the only part of your work that survives. Lead with the decision or
> diagnosis, then the key evidence, then concrete next steps. Reference code as
> `path/file.ext:line` instead of pasting blocks. Mark genuine uncertainty explicitly
> (`UNCERTAIN: …`) rather than hedging everywhere or bluffing.

---

## A note on where instructions belong

Most of the above can live in the **brief** instead of the agent file — see
[`../prompts/delegation-brief.md`](../prompts/delegation-brief.md). Rule of thumb:

- **Agent file** — true for *every* task this agent will ever do.
- **Brief** — true for *this* task.

Putting task-specific rules in the agent file is the most common way these prompts rot.
