#!/usr/bin/env python3
"""Offline source configuration checks and disposable Claude installer fixtures."""
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

try:
    import yaml
except ImportError:
    raise SystemExit("Install PyYAML in your chosen development environment before running validation.")

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def check(condition, message):
    if not condition:
        raise AssertionError(message)

roles = {
    "deep-reasoner": ("opus", "medium"),
    "fast-worker": ("sonnet", "medium"),
}
kickoff = read("prompts/00-kickoff.md")
for name, (model, effort) in roles.items():
    source = read(f"agents/{name}.md")
    frontmatter = yaml.safe_load(source.split("---", 2)[1])
    check(frontmatter["name"] == name, f"Name mismatch: {name}")
    check(frontmatter["model"] == model and frontmatter["effort"] == effort, f"Routing mismatch: {name}")
    check(bool(frontmatter["description"]), f"Missing description: {name}")
    check(source.strip() in kickoff, f"Self-contained prompt drift: {name}")
    if name == "deep-reasoner":
        check(frontmatter["permissionMode"] == "plan", "Advisory permission drift")
        check(set(frontmatter["disallowedTools"].split(", ")) == {"Write", "Edit", "NotebookEdit"}, "Advisory tool boundary drift")

check(read("templates/CLAUDE.md").strip() in kickoff, "Self-contained template drift")
blocks = [tomllib.loads(b) for b in re.findall(r"```toml\n(.*?)\n```", read("codex/INSTALL.md"), re.S)]
check(len(blocks) == 5, "Expected five embedded Codex TOML files")
main, *agents = blocks
check(main["model"] == "gpt-6.2-sol" and main["model_reasoning_effort"] == "low", "Parent routing drift")
check(main["approval_policy"] == "on-request" and main["sandbox_mode"] == "workspace-write", "Parent permission drift")
check(main["sandbox_workspace_write"]["network_access"] is False, "Network default drift")
check(main["agents"]["default_subagent_model"] == "gpt-6.2-sol" and main["agents"]["default_subagent_reasoning_effort"] == "low", "Fallback routing drift")
expected = {
    "deep_reasoner": ("gpt-6.2-sol", "medium", "read-only"),
    "implementer": ("gpt-6.1-terra", "medium", "workspace-write"),
    "fast_worker": ("gpt-6-luna", "low", "workspace-write"),
    "ops_sentinel": ("gpt-6.2-sol", "medium", "read-only"),
}
check({a["name"]: (a["model"], a["model_reasoning_effort"], a["sandbox_mode"]) for a in agents} == expected, "Codex role drift")
for a in agents:
    check(bool(a["developer_instructions"]) and bool(a["description"]), "Missing agent instructions")
check("repo is PRIVATE" not in read("README.md"), "Stale privacy instruction")
check("private repo)" not in kickoff, "Stale privacy instruction")
print("Source YAML/TOML, canonical prompt copies and expected routing/permissions: passed.")

def run(project, *flags, ok=True):
    result = subprocess.run([sys.executable, str(ROOT / "scripts/install_claude.py"), str(project), *flags], capture_output=True, text=True)
    check((result.returncode == 0) == ok, f"Unexpected installer result: {result.stdout} {result.stderr}")
    return result.stdout

def snapshot(project):
    return {str(p.relative_to(project)): p.read_bytes() for p in project.rglob("*") if p.is_file()}

with tempfile.TemporaryDirectory(prefix="agent-setups-fixtures-") as directory:
    project = Path(directory) / "project"
    project.mkdir()
    original = b"# Existing project\n\nKeep this instruction verbatim.\n"
    (project / "CLAUDE.md").write_bytes(original)
    initial = snapshot(project)
    run(project, "--dry-run")
    check(snapshot(project) == initial, "Dry run changed target")
    log = run(project)
    backup = Path(re.search(r"Backup directory: (.+)", log)[1])
    try:
        check((backup / "CLAUDE.md").read_bytes() == original, "Backup mismatch")
        installed = snapshot(project)
        check(installed["CLAUDE.md"].startswith(original), "Existing text overwritten")
        for name in roles:
            check(installed[f".claude/agents/{name}.md"] == (ROOT / f"agents/{name}.md").read_bytes(), "Agent content mismatch")
        run(project)
        check(snapshot(project) == installed, "Reinstall was not idempotent")
        (project / ".claude/agents/fast-worker.md").write_text("Customized")
        before = snapshot(project)
        run(project, ok=False)
        check(snapshot(project) == before, "Conflict mutated target")
    finally:
        import shutil
        shutil.rmtree(backup)
    other = Path(directory) / "conflict"
    other.mkdir()
    (other / "CLAUDE.md").write_text("# Project\n## Orchestration workflow\ncustom\n")
    before = snapshot(other)
    run(other, ok=False)
    check(snapshot(other) == before, "Heading conflict mutated target")
    link = Path(directory) / "symlink"
    link.mkdir()
    (link / "CLAUDE.md").symlink_to(project / "CLAUDE.md")
    run(link, ok=False)
    check(not (link / ".claude").exists(), "Symlink conflict mutated target")
print("Claude installer dry-run, backup, preservation, repeat installation, conflict and symlink checks: passed.")
