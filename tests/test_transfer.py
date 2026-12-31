import importlib.util
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "kindle-epub-wifi/scripts/kindle_transfer.py"
spec = importlib.util.spec_from_file_location("kindle_transfer", path)
kt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kt)

SETTINGS = {"hostname": "192.168.68.52", "port": "2222"}


class Finding(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        config = Path(directory.name) / "kindle.conf"
        config.touch()
        self.kindle = kt.Kindle(types.SimpleNamespace(host="kindle-koreader", config=config, remote_dir="/books"))
        self.kindle.settings = lambda: SETTINGS
        self.tried = []

    def answers(self, table):
        def check():
            address = next(o[9:] for o in self.kindle.options if o.startswith("HostName="))
            self.tried.append(address)
            if table.get(address):
                raise kt.TransferError(table[address])
        self.kindle.check = check

    def test_moved_kindle_is_found_and_remembered(self):
        self.answers({"192.168.68.52": "ssh: connect to host 192.168.68.52 port 2222: No route to host",
                      "192.168.2.7": "Host key verification failed."})
        with patch.object(kt, "scan", return_value=([("192.168.2.7", ""), ("192.168.2.42", "")], True)) as scan:
            self.kindle.connect()
            self.assertIn("HostKeyAlias=[192.168.68.52]:2222", self.kindle.options)
            self.kindle.connect()
        scan.assert_called_once()
        self.assertEqual(self.tried, ["192.168.68.52", "192.168.2.7", "192.168.2.42", "192.168.2.42"])

    def test_login_problem_does_not_start_a_scan(self):
        self.answers({"192.168.68.52": "root@192.168.68.52: Permission denied (publickey)."})
        with patch.object(kt, "scan") as scan, self.assertRaisesRegex(kt.TransferError, "Permission denied"):
            self.kindle.connect()
        scan.assert_not_called()

    def test_other_devices_are_never_accepted(self):
        self.answers({"192.168.68.52": "Operation timed out", "192.168.2.7": "Host key verification failed."})
        with patch.object(kt, "scan", return_value=([("192.168.2.7", "")], True)):
            with self.assertRaisesRegex(kt.TransferError, "khóa không khớp"):
                self.kindle.connect()
        self.assertIsNone(self.kindle.remembered())

    def test_macos_permission_is_named_only_when_nothing_answers(self):
        with patch.object(kt.sys, "platform", "darwin"):
            self.assertIn("Local Network", kt.not_found(2222, False))
            self.assertNotIn("Local Network", kt.not_found(2222, True))

    def test_only_private_networks_are_scanned(self):
        text = ("inet 127.0.0.1 netmask\ninet 192.168.2.10 netmask\ninet 192.168.2.11 netmask\n"
                "inet 8.8.4.4 netmask\ninet 169.254.3.3 netmask\n   IPv4 Address. . . : 10.0.5.9\n")
        with patch.object(kt.subprocess, "run", return_value=types.SimpleNamespace(stdout=text)):
            self.assertEqual([str(a) for a in kt.local_addresses()], ["192.168.2.10", "192.168.2.11", "10.0.5.9"])

    def test_this_computer_does_not_count_as_an_answer(self):
        own = [kt.ipaddress.ip_address("192.168.2.10")]
        seen = []

        def probe(address, port):
            seen.append(address)
            return ("alive" if address == "192.168.2.10" else "silent"), ""
        with patch.object(kt, "local_addresses", return_value=own), patch.object(kt, "probe", probe):
            self.assertEqual(kt.scan(2222), ([], False))
        self.assertEqual(len(seen), 253)


if __name__ == "__main__":
    unittest.main()
