#!/usr/bin/env python3
"""Install the Kindle skill pack into an existing agent's skills directory."""

import argparse
import filecmp
import os
from pathlib import Path
import shutil
import sys
import tempfile


SKILLS = (
    "kindle-toolkit",
    "kindle-device-readiness",
    "kindle-koreader-setup",
    "kindle-ui-customization",
    "kindle-library",
    "kindle-epub-wifi",
)


def source_files(skill):
    return sorted(
        path.relative_to(skill)
        for path in skill.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
        and path.suffix != ".pyc" and path.name != ".DS_Store"
    )


def install(source, destination):
    pending = []
    conflicts = []
    for name in SKILLS:
        skill = source / name
        target = destination / name
        files = source_files(skill)
        if Path("SKILL.md") not in files:
            raise ValueError(f"Thiếu SKILL.md trong gói {name}.")
        if target.is_symlink():
            conflicts.append(target)
        elif not target.exists():
            pending.append((skill, target))
        elif target.is_dir() and all(
            (target / file).is_file()
            and filecmp.cmp(skill / file, target / file, shallow=False)
            for file in files
        ):
            print(f"Đã có cùng nội dung: {name}")
        else:
            conflicts.append(target)

    if conflicts:
        for path in conflicts:
            print(f"Đã có bản cục bộ khác tại {path}. Kiểm tra chênh lệch trước khi thay.", file=sys.stderr)
        return 1

    destination.mkdir(parents=True, exist_ok=True)
    for skill, target in pending:
        with tempfile.TemporaryDirectory(prefix=".kindle-install-", dir=destination) as staging:
            prepared = Path(staging) / skill.name
            shutil.copytree(skill, prepared, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
            if target.exists() or target.is_symlink():
                raise FileExistsError(f"Đường dẫn vừa xuất hiện trong lúc cài: {target}")
            prepared.rename(target)
        print(f"Đã cài: {target}")
    return 0


def main():
    default = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=default, help="Agent skills directory")
    args = parser.parse_args()
    try:
        return install(Path(__file__).resolve().parent, args.dest.expanduser())
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
