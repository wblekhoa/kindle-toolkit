#!/usr/bin/env python3
"""Check a pinned KOReader SSH connection and send verified EPUBs over SFTP."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import errno
import hashlib
import ipaddress
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import uuid
import zipfile


class TransferError(Exception):
    pass


# The saved address no longer leads to the paired Kindle: it is asleep, moved, or another device took the address.
LOST = re.compile(r"timed out|hết thời gian chờ|no route to host|connection refused|host is down|unreachable|"
                  r"could not resolve|connection reset|connection closed|host key verification failed|"
                  r"identification has changed", re.I)


def local_addresses():
    """This computer's own addresses on private networks."""
    command = {"win32": ["ipconfig"], "linux": ["ip", "-4", "addr"]}.get(sys.platform, ["ifconfig"])
    try:
        text = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        text = ""
    found = re.findall(r"(?:inet (?:addr:)?|IPv4[^:\n]*:\s*)(\d+\.\d+\.\d+\.\d+)", text)
    own = map(ipaddress.ip_address, dict.fromkeys(found))
    return [a for a in own if a.is_private and not a.is_loopback and not a.is_link_local]


def probe(address, port):
    """Return (state, banner). 'open' is an SSH server, 'alive' is a device that answered without one."""
    try:
        with socket.create_connection((address, port), timeout=1.5) as link:
            link.settimeout(3)
            try:
                banner = link.recv(64).decode("ascii", errors="replace").strip()
            except OSError:
                banner = ""
        return ("open", banner) if banner.startswith("SSH-") else ("alive", "")
    except OSError as exc:
        return ("alive" if exc.errno in (errno.ECONNREFUSED, getattr(errno, "WSAECONNREFUSED", -1)) else "silent"), ""


def scan(port):
    """Return the SSH servers on this port, and whether any other device answered. Looks at /24 private networks only."""
    own = local_addresses()
    networks = list(dict.fromkeys(ipaddress.ip_network(f"{address}/24", strict=False) for address in own))[:4]
    # This computer always answers itself, which would hide a blocked Local Network permission.
    addresses = [str(host) for network in networks for host in network.hosts() if host not in own]
    if not addresses:
        raise TransferError("Máy tính chưa có địa chỉ trong mạng Wi-Fi nội bộ.")
    with ThreadPoolExecutor(max_workers=64) as pool:
        results = list(pool.map(lambda address: probe(address, port), addresses))
    servers = [(address, banner) for address, (state, banner) in zip(addresses, results) if state == "open"]
    return servers, any(state != "silent" for state, _ in results)


def not_found(port, answered):
    steps = [f"Không thấy Kindle nào mở cổng {port} trên mạng này. Kiểm tra lần lượt:"]
    if not answered and sys.platform == "darwin":
        steps.append("- Không thiết bị nào trả lời. Có thể macOS đang chặn: System Settings → Privacy & Security → "
                     "Local Network, bật cho ứng dụng đang chạy AI, rồi mở lại ứng dụng đó.")
    elif not answered:
        steps.append("- Không thiết bị nào trả lời. Kiểm tra tường lửa, VPN và chế độ cách ly thiết bị của Wi-Fi.")
    steps += ["- Kindle đang sáng màn hình, đang mở KOReader và cùng mạng Wi-Fi với máy tính (không phải mạng khách).",
              "- KOReader → bánh răng → Network → SSH server: tắt, đợi 3 giây rồi bật lại. "
              "Dấu tích có thể vẫn hiện khi server đã dừng."]
    return "\n".join(steps)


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
        self.config = options.config.expanduser()
        self.memory = self.config.with_name(self.config.name + ".address.json")
        self.directory = PurePosixPath(options.remote_dir)
        self.options = [
            "-F", str(self.config),
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=5",
        ]
        self.base = list(self.options)

    def settings(self):
        text = run(["ssh", "-G", "-F", str(self.config), self.host])
        return dict(line.split(" ", 1) for line in text.splitlines() if " " in line)

    def use(self, address, settings):
        """Point at a new address while still demanding the host key pinned when the Kindle was paired."""
        name, port = settings["hostname"], settings.get("port", "22")
        pinned = settings.get("hostkeyalias") or (name if port == "22" else f"[{name}]:{port}")
        self.options = [*self.base, "-o", f"HostName={address}", "-o", f"HostKeyAlias={pinned}", "-o", "CheckHostIP=no"]

    def remembered(self):
        try:
            return str(ipaddress.ip_address(json.loads(self.memory.read_text(encoding="utf-8"))[self.host]))
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def remember(self, address):
        try:
            self.memory.write_text(json.dumps({self.host: address}), encoding="utf-8")
        except OSError as exc:
            print(f"Chưa lưu được địa chỉ mới. {exc}", file=sys.stderr)

    def connect(self):
        """Try the last address that worked, then the configured one, then look for the paired Kindle on this network."""
        if not self.config.is_file():
            raise TransferError(f"Chưa có cấu hình {self.config}. Ghép máy theo references/setup.md.")
        settings = self.settings()
        for address in dict.fromkeys(filter(None, (self.remembered(), settings["hostname"]))):
            self.use(address, settings)
            try:
                return self.check()
            except TransferError as exc:
                if not LOST.search(str(exc)):
                    raise
        port = int(settings.get("port", "22"))
        print("Địa chỉ đã lưu không phản hồi. Đang tìm Kindle trên mạng này…", file=sys.stderr)
        servers, answered = scan(port)
        for address, _ in servers:
            self.use(address, settings)
            try:
                self.check()
            except TransferError as exc:
                # A different device fails the pinned host key check, before any login is attempted.
                if LOST.search(str(exc)):
                    continue
                raise
            self.remember(address)
            print(f"Đã thấy đúng Kindle đã ghép tại {address}.", file=sys.stderr)
            return None
        if servers:
            raise TransferError("Có thiết bị mở cổng " + str(port) + " (" + ", ".join(a for a, _ in servers) +
                                ") nhưng khóa không khớp Kindle đã ghép. Đối chiếu fingerprint trước khi ghép lại.")
        raise TransferError(not_found(port, answered))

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
    find = commands.add_parser("find", help="List SSH servers on this Wi-Fi, for pairing. No login is attempted.")
    find.add_argument("--port", type=int, default=2222)
    send = commands.add_parser("send")
    send.add_argument("files", type=Path, nargs="+")
    options = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", options.host):
        parser.error("--host phải là một alias SSH hoặc hostname hợp lệ.")
    remote = PurePosixPath(options.remote_dir)
    if not remote.is_absolute() or remote == PurePosixPath("/") or ".." in remote.parts or re.search(r"[\x00-\x1f\x7f]", options.remote_dir):
        parser.error("--remote-dir phải là đường dẫn tuyệt đối tới thư mục sách.")
    if options.action == "find":
        try:
            servers, answered = scan(options.port)
        except TransferError as exc:
            print(exc, file=sys.stderr)
            return 1
        for address, banner in servers:
            print(f"{address}:{options.port} {banner}")
        if not servers:
            print(not_found(options.port, answered), file=sys.stderr)
        return int(not servers)
    kindle = Kindle(options)
    try:
        kindle.connect()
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
