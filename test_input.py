import unittest
from collections import deque
from unittest.mock import patch

import input as keyboard


class KeyboardTest(unittest.TestCase):
    def setUp(self):
        # Avoid changing the real terminal during tests.
        with patch.object(keyboard, "WINDOWS", True):
            self.kb = keyboard.Keyboard()
        self.kb.fd = 0
        self.keys = deque()

    def feed(self, keys):
        self.keys.extend(bytes([key]) for key in keys)

    @patch.object(keyboard, "WINDOWS", True)
    @patch.object(keyboard, "msvcrt", create=True)
    def test_windows_arrows_and_wasd(self, console):
        console.kbhit.side_effect = lambda: bool(self.keys)
        console.getch.side_effect = self.keys.popleft
        for prefix in (b"\xe0", b"\x00"):
            for code, direction in zip(b"HPKM", "wsad"):
                self.feed(prefix + bytes([code]) + direction.encode())
                self.assertEqual(self.kb.getch(), direction)
                self.assertEqual(self.kb.getch(), direction)
        self.feed(b"\x00;d")  # F1 followed by d
        self.assertEqual(self.kb.getch(), "")
        self.assertEqual(self.kb.getch(), "d")
        self.assertEqual(self.kb.getch(), "")
        self.feed(b"\xe0")
        self.assertEqual(self.kb.getch(), "")
        self.feed(b"H")
        self.assertEqual(self.kb.getch(), "w")

    @patch.object(keyboard, "WINDOWS", False)
    @patch.object(keyboard, "select")
    @patch("os.read")
    def test_terminal_arrows_and_wasd(self, read, select):
        select.side_effect = lambda *args: ([0] if self.keys else [], [], [])
        read.side_effect = lambda fd, size: self.keys.popleft()
        for prefix in (b"\x1b[", b"\x1bO"):
            for code, direction in zip(b"ABDC", "wsad"):
                self.feed(prefix + bytes([code]) + direction.encode())
                self.assertEqual(self.kb.getch(), direction)
                self.assertEqual(self.kb.getch(), direction)

        self.feed(b"\x1b")
        self.assertEqual(self.kb.getch(), "")
        self.feed(b"[")
        self.assertEqual(self.kb.getch(), "")
        self.feed(b"C\x1bw")
        self.assertEqual(self.kb.getch(), "d")
        self.assertEqual(self.kb.getch(), "w")
        self.assertEqual(self.kb.getch(), "")
