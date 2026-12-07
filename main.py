#!/usr/bin/env python3
"""PythonEye — a full-screen, text-rendered animated eye.

Run with: python main.py
Controls: move the mouse to direct the gaze; Alt+F4 closes the terminal window.
Only the Python standard library is used.
"""
from __future__ import annotations

import math
import os
import random
import shutil
import sys
import time

ESC = "\x1b["
RESET = ESC + "0m"
ALT_ON = ESC + "?1049h"
ALT_OFF = ESC + "?1049l"
HIDE_CURSOR = ESC + "?25l"
SHOW_CURSOR = ESC + "?25h"
CLEAR = ESC + "2J"
HOME = ESC + "H"
RED = (226, 36, 48)
DARK_RED = (95, 10, 20)
GLYPHS = " .,:;irsXA253hMHGS#9B&@"

def rgb(color: tuple[int, int, int], char: str, bold: bool = False) -> str:
    r, g, b = color
    return f"{ESC}{'1;' if bold else ''}38;2;{r};{g};{b}m{char}"

def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

class Eye:
    def __init__(self):
        self.x = self.y = self.target_x = self.target_y = 0.0
        self.started = time.monotonic()
        self.rng = random.Random(21)
        self.blink = 0.0
        self.next_blink = 2.4

    def update(self, dt: float):
        self.x += (self.target_x - self.x) * min(1, dt * 5.5)
        self.y += (self.target_y - self.y) * min(1, dt * 5.5)
        t = time.monotonic() - self.started
        if t >= self.next_blink:
            self.blink = min(1.0, self.blink + dt * 7)
            if self.blink >= 1:
                self.next_blink = t + self.rng.uniform(2.2, 4.5)
        elif self.blink > 0:
            self.blink = max(0.0, self.blink - dt * 5)

    def render(self, width: int, height: int) -> str:
        # Use most of the terminal: more character cells means finer ASCII detail.
        w = max(24, min(width - 2, int(width * .86)))
        h = max(8, min(height - 2, int(height * .56)))
        left = (width - w) // 2
        top = (height - h) // 2
        out = [HOME]
        t = time.monotonic() - self.started
        iris_cx = w * (.5 + self.x * .16)
        iris_cy = h * (.50 + self.y * .12)
        rx, ry = w * .205, h * .37
        pupil_rx, pupil_ry = rx * .48, ry * .53
        blink_scale = max(.035, 1.0 - self.blink * .97)

        for yy in range(height):
            row = []
            for xx in range(width):
                x, y = xx - left, yy - top
                nx = (x - w / 2) / (w * .46)
                ny = (y - h / 2) / (h * .43)
                edge = max(0.0, 1.0 - abs(nx) ** 1.65) ** .68
                opening = edge * blink_scale
                inside = abs(ny) < opening and -0.98 < nx < 0.98
                iris_dx = (x - iris_cx) / rx
                iris_dy = (y - iris_cy) / max(1, ry * blink_scale)
                ir = math.sqrt(iris_dx * iris_dx + iris_dy * iris_dy)
                pr = math.sqrt(((x - iris_cx) / pupil_rx) ** 2 +
                               ((y - iris_cy) / max(1, pupil_ry * blink_scale)) ** 2)
                if inside:
                    if pr < 1:
                        highlight = (((x - (iris_cx - pupil_rx * .30)) / max(1, pupil_rx * .17)) ** 2 +
                                     ((y - (iris_cy - pupil_ry * .35)) / max(1, pupil_ry * .18)) ** 2)
                        if highlight < 1:
                            row.append(rgb((245, 242, 232), "@", True))
                        else:
                            row.append(rgb((2, 2, 4), random.choice(" .:;"), True))
                    elif ir < 1:
                        angle = math.atan2(iris_dy, iris_dx)
                        fiber = (math.sin(angle * 47 + ir * 18 + t * .6) +
                                 .45 * math.sin(angle * 83 - ir * 13))
                        ring = abs(ir - .60) < .035
                        if ring or fiber > .55:
                            c = RED if ir < .78 else DARK_RED
                        else:
                            c = mix((44, 48, 51), (146, 148, 143), 1 - ir)
                        glyph = GLYPHS[min(len(GLYPHS)-1, int((1-ir) * (len(GLYPHS)-1)))]
                        row.append(rgb(c, glyph, ring))
                    else:
                        shade = max(0.0, min(1.0, 1 - abs(ny) / max(.01, opening)))
                        grain = math.sin(x * 1.7 + y * .7 + t * 1.8) * 7
                        c = mix((19, 17, 20), (173, 174, 169), shade * .85)
                        c = tuple(max(0, min(255, int(v + grain))) for v in c)
                        row.append(rgb(c, random.choice(" .,:;irsXA")))
                else:
                    noise = math.sin(x * .19 + y * .43 + t * 1.4) * math.cos(y * .31 - t)
                    streak = (int(t * 11 + y * 3) % 37 == 0 and
                              self.rng.random() < .045)
                    if abs(ny) < 1.35 and abs(nx) < 1.12 and (noise > .87 or streak):
                        row.append(rgb((72, 12, 22), random.choice(".,:;")))
                    else:
                        row.append(" ")
            out.append("".join(row) + RESET)

        return "\n".join(out)

def enable_windows_ansi():
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        mode = ctypes.c_uint()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass

def read_windows_mouse_events():
    import ctypes
    from ctypes import wintypes

    class COORD(ctypes.Structure):
        _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]

    class MOUSE_EVENT_RECORD(ctypes.Structure):
        _fields_ = [("dwMousePosition", COORD), ("dwButtonState", wintypes.DWORD),
                    ("dwControlKeyState", wintypes.DWORD), ("dwEventFlags", wintypes.DWORD)]

    class EVENT_UNION(ctypes.Union):
        _fields_ = [("MouseEvent", MOUSE_EVENT_RECORD), ("raw", ctypes.c_byte * 16)]

    class INPUT_RECORD(ctypes.Structure):
        _fields_ = [("EventType", wintypes.WORD), ("Event", EVENT_UNION)]

    kernel = ctypes.windll.kernel32
    handle = kernel.GetStdHandle(-10)
    count = wintypes.DWORD()
    events = []
    while kernel.GetNumberOfConsoleInputEvents(handle, ctypes.byref(count)) and count.value:
        batch_count = min(count.value, 64)
        batch = (INPUT_RECORD * batch_count)()
        read = wintypes.DWORD()
        if not kernel.ReadConsoleInputW(handle, batch, batch_count, ctypes.byref(read)):
            break
        for record in batch[:read.value]:
            if record.EventType == 2:
                mouse = record.Event.MouseEvent
                if mouse.dwEventFlags == 1:
                    events.append((mouse.dwMousePosition.X + 1, mouse.dwMousePosition.Y + 1))
    return events

def main():
    enable_windows_ansi()
    old_mode = None
    kernel = None
    handle = None
    if os.name == "nt":
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-10)
        mode = ctypes.c_uint()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            old_mode = mode.value
            # Mouse input + extended flags; disable Quick Edit so clicks don't freeze animation.
            kernel.SetConsoleMode(handle, (mode.value | 0x0010 | 0x0080 | 0x0004) & ~0x0040)

    eye = Eye()
    print(ALT_ON + HIDE_CURSOR + CLEAR, end="", flush=True)
    last = time.monotonic()
    try:
        while True:
            now = time.monotonic()
            dt = min(.05, now - last)
            last = now
            if os.name == "nt":
                mouse_events = read_windows_mouse_events()
            else:
                import select
                import termios
                import tty
                if old_mode is None:
                    old_mode = termios.tcgetattr(sys.stdin.fileno())
                    tty.setcbreak(sys.stdin.fileno())
                mouse_events = []
                if select.select([sys.stdin], [], [], 0)[0]:
                    data = os.read(sys.stdin.fileno(), 256).decode("utf-8", "ignore")
                    import re
                    for match in re.finditer(r"\x1b\[<\d+;(\d+);(\d+)M", data):
                        mouse_events.append((int(match.group(1)), int(match.group(2))))
            for mouse_x, mouse_y in mouse_events:
                size = shutil.get_terminal_size((100, 32))
                eye.target_x = max(-1.0, min(1.0, (mouse_x - size.columns / 2) / max(1, size.columns * .34)))
                eye.target_y = max(-1.0, min(1.0, (mouse_y - size.lines / 2) / max(1, size.lines * .34)))
            size = shutil.get_terminal_size((100, 32))
            eye.update(dt)
            sys.stdout.write(eye.render(size.columns, size.lines))
            sys.stdout.flush()
            time.sleep(max(0, 1 / 30 - (time.monotonic() - now)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(RESET + "\x1b[?1003l\x1b[?1006l" + SHOW_CURSOR + ALT_OFF + "\n")
        sys.stdout.flush()
        if os.name == "nt" and old_mode is not None:
            kernel.SetConsoleMode(handle, old_mode)
