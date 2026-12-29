import os
import sys
try:
    import termios
except ImportError:
    ...
import atexit
from select import select
WINDOWS = False
try:
    import msvcrt
    WINDOWS = True
except ImportError:
    WINDOWS=False


class Keyboard:
    WINDOWS_ARROWS = {b"H": "w", b"P": "s", b"K": "a", b"M": "d"}
    TERMINAL_ARROWS = {b"A": "w", b"B": "s", b"D": "a", b"C": "d"}

    def __init__(self) -> None:
        self._prefix = b""
        if not WINDOWS:
            self.fd: int = sys.stdin.fileno()
            self.new_term: list = termios.tcgetattr(self.fd)
            self.old_term: list = termios.tcgetattr(self.fd)

            self.new_term[3] = (self.new_term[3] & ~termios.ICANON & ~termios.ECHO)
            termios.tcsetattr(self.fd, termios.TCSAFLUSH, self.new_term)

            atexit.register(self.setNormalTerm)
    
    def setNormalTerm(self) -> None:
        termios.tcsetattr(self.fd, termios.TCSAFLUSH, self.old_term)
    
    def getch(self) -> str:
        """Read one key without waiting, mapping arrow keys to WASD."""
        # Keep incomplete key sequences across frames. On POSIX, read the
        # descriptor directly so select() sees the remaining bytes.
        while self.hit():
            key = msvcrt.getch() if WINDOWS else os.read(self.fd, 1)
            prefix, self._prefix = self._prefix, b""
            if WINDOWS:
                if prefix:
                    return self.WINDOWS_ARROWS.get(key, "")
                if key in (b"\x00", b"\xe0"):
                    self._prefix = key
                    continue
            elif key == b"\x1b":
                self._prefix = key
                continue
            elif prefix == b"\x1b" and key in (b"[", b"O"):
                self._prefix = prefix + key
                continue
            elif prefix in (b"\x1b[", b"\x1bO") and key in self.TERMINAL_ARROWS:
                return self.TERMINAL_ARROWS[key]
            return key.decode("ascii", errors="ignore")
        return ""
    
    def hit(self) -> bool:
        if not WINDOWS:
            return bool(select([self.fd], [], [], 0)[0])
        else:
            return msvcrt.kbhit()


def save(content) -> None:
    content = str(content)
    with open("file.txt", "w") as f:
        f.write(content)


if __name__ == "__main__":
    kb = Keyboard()
    print("esc to stop")
    while True:
        c = kb.getch()
        if c:
            print(ord(c))
