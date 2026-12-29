"""Install a standalone skill snapshot without replacing user edits."""
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

IGNORE = shutil.ignore_patterns(".DS_Store", ".ruff_cache", "__pycache__", "*.pyc", ".venv", ".git")


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def files(root):
    for folder, dirs, names in os.walk(root):
        ignored = IGNORE(folder, dirs + names)
        dirs[:] = [d for d in dirs if d not in ignored]
        for name in dirs + names:
            if name in ignored:
                continue
            path = Path(folder) / name
            if linked(path):
                raise SystemExit(f"Unexpected link: {path}")
            if name in names:
                yield path.relative_to(root)


def install(name):
    if not re.fullmatch("[a-z0-9-]+", name):
        raise SystemExit("Invalid skill name")
    source = Path(__file__).resolve().parent / "skills" / name
    if linked(source) or not (source / "SKILL.md").is_file():
        raise SystemExit(f"Unknown skill: {name}")
    target = Path.home() / ".agents" / "skills" / name
    alias = Path.home() / ".claude" / "skills" / name
    if linked(target) or (target.exists() and not target.is_dir()):
        raise SystemExit(f"Existing installation preserved: {target}")
    if linked(alias) or alias.exists():
        if not linked(alias) or alias.resolve() != target.resolve():
            raise SystemExit(f"Existing installation preserved: {alias}")
    paths = set(files(source))
    if target.exists():
        if paths != set(files(target)) or any(
            (target / p).read_bytes() != (source / p).read_bytes() for p in paths
        ):
            raise SystemExit(f"Existing installation differs, preserved: {target}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        stage = Path(tempfile.mkdtemp(prefix=".install-", dir=target.parent))
        for p in paths:
            (stage / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / p, stage / p)
        stage.rename(target)
    if os.name != "nt" and not linked(alias):
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.symlink_to(target, target_is_directory=True)
    print(f"Installed: {target}")


if __name__ == "__main__":
    install(sys.argv[1])
