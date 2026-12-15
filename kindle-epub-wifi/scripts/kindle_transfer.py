#!/usr/bin/env python3
"""Check a pinned KOReader SSH connection and send verified EPUBs over SFTP."""

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile


class TransferError(Exception):
    pass


def run(command, *, input_text=None, timeout=20):
    try:
        result = subprocess.run(
            command, input=input_text, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise TransferError(f"{command[0]} hết thời gian chờ.") from exc
    except FileNotFoundError as exc:
        raise TransferError(f"Chưa tìm thấy {command[0]}.") from exc
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise TransferError(detail or f"{command[0]} thoát với mã {result.returncode}.")
    return result.stdout.strip()


def sftp_quote(path):
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_epub(path):
    try:
        with zipfile.ZipFile(path) as book:
            if book.read("mimetype") != b"application/epub+zip":
                raise TransferError("Tệp có mimetype khác EPUB.")
            book.getinfo("META-INF/container.xml")
    except (KeyError, zipfile.BadZipFile) as exc:
        raise TransferError("Tệp thiếu cấu trúc EPUB hợp lệ.") from exc


class Kindle:
    def __init__(self, options):
        self.host = options.host
        self.directory = PurePosixPath(options.remote_dir)
        self.options = [
            "-F", str(options.config.expanduser()),
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=5",
        ]

    def ssh(self, command, *, timeout=20):
        return run(["ssh", "-T", *self.options, self.host, command], timeout=timeout)

    def check(self):
        directory = shlex.quote(str(self.directory))
        self.ssh(
            f"test -d {directory} && test -w {directory} && "
            "command -v sha256sum >/dev/null || "
            "{ printf '%s\\n' 'Check the destination directory and sha256sum on Kindle.' >&2; exit 1; }"
        )
        if shutil.which("sftp") is None:
            raise TransferError("Chưa tìm thấy sftp.")
        run(["sftp", "-q", "-b", "-", *self.options, self.host], input_text="pwd\n")

    def remote_digest(self, path):
        quoted = shlex.quote(str(path))
        result = self.ssh(
            f"if [ -f {quoted} ] && [ ! -L {quoted} ]; then sha256sum < {quoted}; "
            f"elif [ -e {quoted} ] || [ -L {quoted} ]; then printf 'occupied\\n'; fi",
            timeout=300,
        )
        if not result:
            return None
        if result == "occupied":
            return result
        match = re.fullmatch(r"([0-9a-fA-F]{64})\s+-", result)
        if match is None:
            raise TransferError("Không đọc được SHA-256 từ Kindle.")
        return match.group(1).lower()

    def send(self, source):
        with tempfile.TemporaryDirectory(prefix="kindle-epub-") as temporary:
            local = Path(temporary) / "payload.epub"
            shutil.copyfile(source, local)
            validate_epub(local)
            expected = sha256(local)
            preferred = self.directory / source.name
            current = self.remote_digest(preferred)
            if current == expected:
                return "Đã có", preferred
            destination = preferred
            if current is not None:
                suffix = f" ({expected[:12]}).epub"
                stem = source.stem.encode("utf-8")[:255 - len(suffix)].decode("utf-8", errors="ignore")
                destination = self.directory / (stem + suffix)
                current = self.remote_digest(destination)
                if current == expected:
                    return "Đã có", destination
                if current is not None:
                    raise TransferError("Cả tên gốc và tên phân biệt đều đã được dùng.")

            staged = self.directory / f".kindle-upload-{uuid.uuid4().hex}.part"
            staged_arg = shlex.quote(str(staged))
            destination_arg = shlex.quote(str(destination))
            try:
                local_arg = sftp_quote(local.as_posix())
                run(
                    ["sftp", "-q", "-b", "-", *self.options, self.host],
                    input_text=f"put {local_arg} {sftp_quote(staged)}\n",
                    timeout=300,
                )
                if self.remote_digest(staged) != expected:
                    raise TransferError("SHA-256 không khớp sau khi chép.")
                self.ssh(f"if [ ! -e {destination_arg} ] && [ ! -L {destination_arg} ]; then mv -n {staged_arg} {destination_arg}; fi")
                if self.remote_digest(destination) != expected:
                    raise TransferError("Không xác minh được tệp đích. Hãy thử lại.")
            finally:
                try:
                    self.ssh(f"if [ -f {staged_arg} ]; then rm -f {staged_arg}; fi")
                except TransferError as exc:
                    print(f"Chưa dọn được tệp tạm {staged}. {exc}", file=sys.stderr)
            return "Đã chép và xác minh SHA-256", destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path.home() / ".ssh" / "kindle_epub_wifi.conf")
    parser.add_argument("--host", default="kindle-koreader")
    parser.add_argument("--remote-dir", default="/mnt/us/documents/EPUB")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check")
    send = commands.add_parser("send")
    send.add_argument("files", type=Path, nargs="+")
    options = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", options.host):
        parser.error("--host phải là một alias SSH hoặc hostname hợp lệ.")
    remote = PurePosixPath(options.remote_dir)
    if not remote.is_absolute() or remote == PurePosixPath("/") or ".." in remote.parts or re.search(r"[\x00-\x1f\x7f]", options.remote_dir):
        parser.error("--remote-dir phải là đường dẫn tuyệt đối tới thư mục sách.")
    kindle = Kindle(options)
    try:
        kindle.check()
    except TransferError as exc:
        print(f"Chưa kết nối được với thư mục EPUB. {exc}", file=sys.stderr)
        return 1
    if options.action == "check":
        print(f"Đã xác minh SSH, SFTP và quyền ghi tại {kindle.directory}")
        return 0

    failed = False
    for path in options.files:
        source = path.expanduser()
        try:
            if not source.is_file() or source.suffix.lower() != ".epub" or re.search(r"[\x00-\x1f\x7f]", source.name):
                raise TransferError("Cần một tệp .epub có tên hợp lệ.")
            status, destination = kindle.send(source)
            print(f"{status} — {destination}")
        except (TransferError, OSError, UnicodeError) as exc:
            failed = True
            print(f"Lỗi với {source.name!r}. {exc}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
