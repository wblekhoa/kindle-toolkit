import contextlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("install", root / "install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class Update(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.skills = self.home / "skills"
        self.assertEqual(self.install(), 0)
        self.edited = self.skills / "kindle-epub-wifi/SKILL.md"
        self.edited.write_text("my edit", encoding="utf-8")

    def install(self, **options):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return installer.install(root, self.skills, **options)

    def backups(self):
        return list(self.home.glob("kindle-toolkit-backups/*/*"))

    def test_plain_install_never_replaces(self):
        self.assertEqual(self.install(), 1)
        self.assertEqual(self.edited.read_text(encoding="utf-8"), "my edit")
        self.assertEqual(self.backups(), [])

    def test_update_keeps_the_old_copy_and_touches_only_changed_skills(self):
        self.assertEqual(self.install(update=True), 0)
        self.assertEqual(self.edited.read_bytes(), (root / "kindle-epub-wifi/SKILL.md").read_bytes())
        self.assertEqual([p.name for p in self.backups()], ["kindle-epub-wifi"])
        self.assertEqual((self.backups()[0] / "SKILL.md").read_text(encoding="utf-8"), "my edit")
        self.assertEqual(self.install(update=True), 0)
        self.assertEqual(len(self.backups()), 1)

    def test_failed_update_restores_the_old_copy(self):
        rename = Path.rename

        def fail(path, target):
            if ".kindle-install-" in str(path):
                raise OSError("disk")
            return rename(path, target)
        with patch.object(Path, "rename", fail), self.assertRaises(OSError):
            self.install(update=True)
        self.assertEqual(self.edited.read_text(encoding="utf-8"), "my edit")

    def test_linked_skill_is_left_alone(self):
        target = self.skills / "kindle-library"
        target.rename(self.home / "mine")
        try:
            target.symlink_to(self.home / "mine", target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.install(update=True), 1)
        self.assertTrue(target.is_symlink())


if __name__ == "__main__":
    unittest.main()
