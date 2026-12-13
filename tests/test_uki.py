# SPDX-License-Identifier: LGPL-2.1-or-later

import json
import socketserver
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLIENT = sys.argv.pop(1)


class Bootctl(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(5)
        request = bytearray()
        while byte := self.rfile.read(1):
            if byte == b"\0":
                break
            request.extend(byte)
        self.server.request = json.loads(request)
        for reply in self.server.replies:
            self.wfile.write(json.dumps(reply).encode() + b"\0")


class BootEntriesTest(unittest.TestCase):
    def call(self, replies):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "bootctl")
            with socketserver.UnixStreamServer(path, Bootctl) as server:
                server.replies = replies
                server.timeout = 5
                with subprocess.Popen([CLIENT, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as client:
                    server.handle_request()
                    out, err = client.communicate(timeout=5)
                self.assertEqual(server.request["method"], "io.systemd.BootControl.ListBootEntries")
                self.assertTrue(server.request["more"])
                return client.returncode, out, err

    def test_multiple_ukis(self):
        entries = [
            {"type": "type2", "uname": "6.2", "version": "image-99", "isDefault": True},
            {"type": "type2", "uname": "6.1", "isSelected": False},
            {"type": "type2", "uname": "6.2", "profile": 1},
            {"type": "type1", "uname": "not-a-uki"},
            {"type": "type2", "version": "not-a-kernel-release"},
            {"type": "type2", "uname": ""},
        ]
        replies = [{"continues": i + 1 < len(entries), "parameters": {"entry": e}} for i, e in enumerate(entries)]
        self.assertEqual(self.call(replies), (0, "6.1\n6.2\n", ""))

    def test_no_entries_or_socket(self):
        self.assertEqual(self.call([{"error": "io.systemd.BootControl.NoSuchBootEntry"}]), (0, "", ""))
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([CLIENT, Path(directory) / "absent"], check=True, capture_output=True)
            self.assertEqual(result.stdout, b"")

    def test_incomplete_listing(self):
        rc, out, err = self.call([
            {"continues": True, "parameters": {"entry": {"type": "type2", "uname": "6.2"}}},
            {"error": "org.varlink.service.PermissionDenied"},
        ])
        self.assertNotEqual(rc, 0)
        self.assertEqual(out, "")
        self.assertIn("org.varlink.service.PermissionDenied", err)


if __name__ == "__main__":
    unittest.main()
