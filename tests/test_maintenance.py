import gzip
import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import zipfile


def load(skill, name):
    path = Path(__file__).resolve().parents[1] / skill / "scripts" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = load("kindle-device-readiness", "check_wake")
pw3 = load("kindle-koreader-setup", "prepare_pw3")


def menu(label):
    return f'''        ["hold_corner"] = {{
            ["history"] = true,
            ["settings"] = {{
                ["name"] = "{label}",
                ["show_as_quickmenu"] = true,
                ["order"] = {{
                    "history",
                }},
                ["quickmenu_action_names"] = {{
                    ["history"] = "History",
                }},
            }},
        }},
'''


class Maintenance(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        home = Path(directory.name)
        self.out = home / "output"
        self.root = home / "volume"
        self.ko = self.root / "koreader"
        (self.ko / "settings").mkdir(parents=True)
        (self.root / "system/logbackup").mkdir(parents=True)
        (self.root / "system/version.txt").write_text("Kindle 5.16.2.1.1 (409747 002)")
        (self.ko / "git-rev").write_text("v2026.07.1")
        (self.ko / "version.log").write_text("v2026.07.1, KindlePaperWhite3")
        self.gestures = self.ko / "settings/gestures.lua"
        self.gestures.write_text("return {\n" + menu("Library Menu") + menu("Reading Menu") + "}\n")

    def test_aggregate_does_not_echo_sources(self):
        folder = self.root / "system/logbackup"
        with gzip.open(folder / "log_backup_01.txt.gz", "wb") as log:
            log.write(b"260101:112233 batmon:Charging Status, private\n" * 4)
            log.write(b"260101:113333 restarting_on_wifi_change private\n")
        (self.ko / "crash.log").write_text("SSH: graceful stop failed: private")
        report = check.inspect(self.root)
        self.assertEqual(report["latest_power_log"]["peak_per_second"], 4)
        self.assertEqual(report["latest_power_log"]["last_wifi_change_marker"], "260101:113333")
        self.assertEqual(report["ssh_stop_warnings"], 1)
        self.assertNotIn("private", json.dumps(report))

    def test_missing_and_truncated_log(self):
        self.assertIsNone(check.inspect(self.root)["latest_power_log"])
        (self.root / "system/logbackup/log_backup_1.txt.gz").write_bytes(b"bad gzip")
        self.assertEqual(check.inspect(self.root)["latest_power_log"], "unreadable")

    def test_read_only_sqlite(self):
        db = self.ko / "settings/statistics.sqlite3"
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE t (id INTEGER)")
        conn.close()
        before = db.read_bytes()
        self.assertEqual(check.database(db), "ok")
        self.assertEqual(before, db.read_bytes())
        Path(str(db) + "-wal").touch()
        self.assertIn("skipped", check.database(db))

    def test_epub_structure(self):
        folder = self.root / "Books"
        folder.mkdir()
        with zipfile.ZipFile(folder / "private.epub", "w") as z:
            z.writestr("META-INF/container.xml", '<container><rootfile full-path="p.opf"/></container>')
            z.writestr("p.opf", "<package><spine><itemref/></spine></package>")
        (folder / "broken.EPUB").write_bytes(b"incomplete")
        (folder / "._private.epub").touch()
        self.assertEqual(check.inspect(self.root, True)["epub"], {"total": 2, "passed": 1})

    def test_output_is_separate_and_preserves_original(self):
        original = self.gestures.read_bytes()
        result = pw3.prepare(self.ko, self.out, menus=True)
        name = "koreader/settings/gestures.lua"
        after = (self.out / "after" / name).read_bytes()
        self.assertEqual(result[name]["after"], pw3.digest(after))
        self.assertEqual((self.out / "before" / name).read_bytes(), original)
        self.assertEqual(self.gestures.read_bytes(), original)
        for action in (b"flush_settings", b"show_network_info", b"battery_statistics", b"full_refresh"):
            self.assertEqual(after.count(action), 3)
        with self.assertRaises(ValueError):
            pw3.quickmenus(after.decode())
        with self.assertRaises(ValueError):
            pw3.prepare(self.ko, self.out, menus=True)

    def test_no_output_under_kindle(self):
        with self.assertRaises(ValueError):
            pw3.prepare(self.ko, self.root / "tmp", menus=True)

    def test_private_output_excluded_from_git(self):
        repo = self.out.parent / "repo"
        (repo / ".git").mkdir(parents=True)
        with self.assertRaises(ValueError):
            pw3.prepare(self.ko, repo / "private", menus=True)
        self.assertFalse((repo / "private").exists())

    def test_existing_binding_is_not_overwritten(self):
        text = self.gestures.read_text().replace('["history"] = true', '["show_network_info"] = false')
        with self.assertRaises(ValueError):
            pw3.quickmenus(text)

    def test_foreign_version_is_rejected(self):
        (self.ko / "git-rev").write_text("other")
        with self.assertRaises(ValueError):
            pw3.prepare(self.ko, self.out, menus=True)
        self.assertFalse(self.out.exists())

    def test_unknown_plugin_and_incompatible_menus(self):
        with patch.object(pw3, "fetch") as fetch:
            for name in pw3.FIXES:
                with self.assertRaises(ValueError):
                    pw3.backport(name, b"custom")
            fetch.assert_not_called()
        with self.assertRaises(ValueError):
            pw3.quickmenus(menu("Library Menu"))

    def test_checksum_failure(self):
        with patch.object(pw3, "urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value = b"unexpected"
            with self.assertRaises(ValueError):
                pw3.fetch("https://example.org/test", "0000")


if __name__ == "__main__":
    unittest.main()
