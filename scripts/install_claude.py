#!/usr/bin/env python3
"""Install the canonical Claude agents into an explicit project, never globally."""
import argparse
import shutil
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
AGENTS = ("deep-reasoner.md", "fast-worker.md")
HEADINGS = (b"## Orchestration workflow", b"## Delegation rules")

def install(project: Path, dry_run: bool = False):
    project = project.resolve(strict=True)
    if not project.is_dir() or project == SOURCE or SOURCE in project.parents:
        raise ValueError("Choose an existing destination project outside the source checkout.")
    paths = [project / ".claude", project / ".claude/agents", project / "CLAUDE.md"]
    paths += [project / ".claude/agents" / name for name in AGENTS]
    for path in paths:
        if path.is_symlink():
            raise ValueError(f"Refusing symlink: {path}")
    for path in paths[:2]:
        if path.exists() and not path.is_dir():
            raise ValueError(f"Not a directory: {path}")
    for path in paths[2:]:
        if path.exists() and not path.is_file():
            raise ValueError(f"Not a regular file: {path}")
    changes = []
    for name in AGENTS:
        dest = project / ".claude/agents" / name
        expected = (SOURCE / "agents" / name).read_bytes()
        if dest.exists():
            if dest.read_bytes() != expected:
                raise ValueError(f"Existing customized agent: {dest}; review and merge manually.")
        else:
            changes.append((dest, None, expected))
    doc = project / "CLAUDE.md"
    old = doc.read_bytes() if doc.exists() else None
    section = (SOURCE / "templates/CLAUDE.md").read_bytes().strip()
    if old is not None and any(old.count(h) > 1 for h in HEADINGS):
        raise ValueError("Duplicate workflow headings; review CLAUDE.md manually.")
    if old is None or section not in old:
        if old is not None and any(h in old for h in HEADINGS):
            raise ValueError("Existing workflow section differs; review and merge manually.")
        prefix = old if old is not None else b"# CLAUDE.md\n"
        changes.append((doc, old, prefix + (b"\n" if prefix.endswith(b"\n") else b"\n\n") + section + b"\n"))
    if not changes:
        print("Already installed: no changes.")
        return
    for dest, old, _ in changes:
        print(("UPDATE" if old is not None else "CREATE"), dest.relative_to(project))
    if dry_run:
        return
    # Back up before any writes; do not copy unrelated project data.
    backup = Path(tempfile.mkdtemp(prefix="agent-setups-claude-"))
    for dest, old, _ in changes:
        if old is not None:
            saved = backup / dest.relative_to(project)
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_bytes(old)
    print(f"Backup directory: {backup}")
    for dest, old, new in changes:
        if dest.is_symlink() or (dest.exists() and (old is None or dest.read_bytes() != old)) or (old is not None and not dest.exists()):
            raise ValueError(f"Destination changed since inspection: {dest}. Stop and review backup.")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if old is None:
            with dest.open("xb") as stream:
                stream.write(new)
        else:
            # Write a complete replacement in the same directory, preserving permissions.
            with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as stream:
                staged = Path(stream.name)
                stream.write(new)
            try:
                shutil.copymode(dest, staged)
                staged.replace(dest)
            finally:
                staged.unlink(missing_ok=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        install(args.project, args.dry_run)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Installation stopped: {error}\n")
