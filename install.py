#!/usr/bin/env python3
"""Install the Kindle skill pack into an existing agent's skills directory."""

import argparse
from datetime import datetime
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


def install(source, destination, update=False):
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
        elif update and target.is_dir():
            pending.append((skill, target))
        else:
            conflicts.append(target)

    if conflicts:
        for path in conflicts:
            print(f"Đã có bản cục bộ khác tại {path}. Kiểm tra chênh lệch trước khi thay.", file=sys.stderr)
        if not update:
            print("Để sao lưu bản cũ rồi cài bản mới, chạy lại lệnh này với --update.", file=sys.stderr)
        return 1

    destination.mkdir(parents=True, exist_ok=True)
    # Outside the skills folder, so the agent does not load the old copy as a second skill.
    backup = destination.resolve().parent / "kindle-toolkit-backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    for skill, target in pending:
        with tempfile.TemporaryDirectory(prefix=".kindle-install-", dir=destination) as staging:
            prepared = Path(staging) / skill.name
            shutil.copytree(skill, prepared, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
            old = None
            if update and target.is_dir() and not target.is_symlink():
                backup.mkdir(parents=True, exist_ok=True)
                old = target.rename(backup / skill.name)
            if target.exists() or target.is_symlink():
                raise FileExistsError(f"Đường dẫn vừa xuất hiện trong lúc cài: {target}")
            try:
                prepared.rename(target)
            except OSError:
                if old:
                    old.rename(target)
                raise
        print(f"Đã cập nhật: {target}. Bản cũ: {old}" if old else f"Đã cài: {target}")
    return 0


def main():
    default = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=default, help="Agent skills directory")
    parser.add_argument("--update", action="store_true", help="Back up changed skills, then replace them")
    args = parser.parse_args()
    try:
        return install(Path(__file__).resolve().parent, args.dest.expanduser(), args.update)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
