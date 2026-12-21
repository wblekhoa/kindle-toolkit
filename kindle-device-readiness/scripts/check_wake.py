#!/usr/bin/env python3
"""Read aggregate Kindle wake diagnostics. Never print log lines or book titles."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import shutil
import sqlite3
import zipfile
import zlib
from xml.etree import ElementTree


def battery_activity(path):
    counts = Counter()
    last_change = None
    with gzip.open(path, "rb") as stream:
        for line in stream:
            if not re.match(rb"^\d{6}:\d{6} ", line):
                continue
            stamp = line[:13].decode("ascii")
            if b"batmon:Charging Status," in line:
                counts[stamp] += 1
            if b"restarting_on_wifi_change" in line:
                last_change = stamp
    peak = counts.most_common(1)
    return {"peak_per_second": peak[0][1] if peak else 0,
            "peak_at": peak[0][0] if peak else None, "last_wifi_change_marker": last_change}


def database(path):
    if not path.is_file():
        return "missing"
    if any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-journal")):
        return "pending journal, skipped"
    try:
        db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        try:
            return "ok" if db.execute("PRAGMA quick_check").fetchone() == ("ok",) else "failed"
        finally:
            db.close()
    except sqlite3.Error:
        return "unreadable"


def epub_ok(path):
    try:
        with zipfile.ZipFile(path) as book:
            if book.testzip():
                return False
            container = ElementTree.fromstring(book.read("META-INF/container.xml"))
            entry = container.find(".//{*}rootfile")
            if entry is None:
                return False
            opf = ElementTree.fromstring(book.read(entry.attrib["full-path"]))
            return opf.find("{*}spine/{*}itemref") is not None
    except (OSError, KeyError, RuntimeError, ValueError, ElementTree.ParseError, zipfile.BadZipFile, zlib.error):
        return False


def inspect(root, books=False):
    ko = root / "koreader"
    version = (ko / "git-rev").read_text().strip()
    if not re.fullmatch(r"[a-zA-Z0-9._+-]{1,100}", version):
        raise ValueError("Unexpected git-rev format")
    usage = shutil.disk_usage(root)
    report = {"koreader": version, "volume_free_percent": round(100 * usage.free / usage.total, 1)}
    logs = sorted((root / "system/logbackup").glob("log_backup_*.txt.gz"))
    report["latest_power_log"] = None
    if logs:
        try:
            report["latest_power_log"] = battery_activity(logs[-1])
        except (EOFError, OSError):
            report["latest_power_log"] = "unreadable"
    crash = ko / "crash.log"
    if crash.is_file():
        with crash.open("rb") as stream:
            report["ssh_stop_warnings"] = sum(b"SSH: graceful stop failed" in line for line in stream)
    names = ("koreader/settings/statistics.sqlite3", "koreader/settings/bookinfo_cache.sqlite3",
             "koreader/settings/vocabulary_builder.sqlite3", "system/isd.db", "system/vocabulary/vocab.db")
    report["sqlite"] = {name: database(root / name) for name in names}
    if books:
        epubs = [p for folder in ("Books", "documents") for p in (root / folder).rglob("*")
                 if p.is_file() and not p.name.startswith("._") and p.suffix.lower() == ".epub"]
        report["epub"] = {"total": len(epubs), "passed": sum(map(epub_ok, epubs))}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Mounted Kindle root, after closing KOReader")
    parser.add_argument("--books", action="store_true", help="Also check EPUB CRC, OPF and spine")
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.root, args.books), indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
