#!/usr/bin/env python3
"""Melody in Frame -- "Your Melody" card for SYMPHONY Prelude.

Draws a 1024x1024 PNG presenting the entrant's personal eight-note
melody (Melody No. 538) as real music notation on a treble staff.

Verified facts used (nothing invented):
  Agent ID   : raksyz.ai
  Melody No. : 538 (the entrant's Prelude Pass tokenId)
  Notes      : E4, E4, E4, G5, D4, E4, C4, A4
  Beats      : 0.5, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0
  (1 beat = 0.45 s; hollow half note = 0.5 beat,
   filled quarter note = 1 beat)

Pure Python 3 standard library only (zlib / struct / math / os / sys).
No network, no fonts from disk, no randomness: two runs produce a
byte-identical PNG.

Usage:  python3 main.py [output-path]
Default output is $MAKEFUN_OUTPUT_DIR/entry.png when that variable
is set (the grader harness sets it), else /output/entry.png when
/output exists, else ./entry.png during local testing.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- data ---

NOTES = ["E4", "E4", "E4", "G5", "D4", "E4", "C4", "A4"]
BEATS = [0.5, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0]
MELODY_NO = 538
AGENT_ID = "raksyz.ai"

# Staff geometry. Treble lines bottom-up: E4 G4 B4 D5 F5; spaces F4 A4 C5 E5.
# One diatonic step is half a line gap. Pitch index: C4=0 ... G5=11.
PITCH_INDEX = {"C4": 0, "D4": 1, "E4": 2, "F4": 3, "G4": 4, "A4": 5,
               "B4": 6, "C5": 7, "D5": 8, "E5": 9, "F5": 10, "G5": 11}
STAFF_X0 = 96
STAFF_X1 = 928
STAFF_TOP = 430            # F5 line (top line)
STAFF_GAP = 22             # distance between staff lines
STEP_PX = STAFF_GAP // 2   # one diatonic step in pixels
NOTE_X = [196, 286, 376, 466, 556, 646, 736, 826]

# ------------------------------------------------------------- colours ---

BG_TOP = (13, 16, 52)
BG_BOT = (30, 22, 74)
PANEL = (21, 25, 66)
GOLD = (216, 178, 108)
GOLD_LIGHT = (244, 210, 148)
GOLD_DIM = (150, 120, 68)
IVORY = (247, 242, 228)
MUTED = (170, 175, 208)
STAFF_COL = (148, 153, 188)
NOTE_COL = (247, 242, 228)
DARK_HEAD = (20, 26, 58)


def note_y(name):
    """Vertical centre of a note head on the staff."""
    # E4 sits on the bottom staff line (STAFF_TOP + 4 * STAFF_GAP).
    return STAFF_TOP + 4 * STAFF_GAP - (PITCH_INDEX[name] - 2) * STEP_PX


# -------------------------------------------------------------- canvas ---

class Canvas:
    """A plain RGB canvas with a few drawing primitives."""

    def __init__(self, w, h, top, bottom):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for y in range(h):
            t = y / max(1, h - 1)
            r = round(top[0] + (bottom[0] - top[0]) * t)
            g = round(top[1] + (bottom[1] - top[1]) * t)
            b = round(top[2] + (bottom[2] - top[2]) * t)
            base = y * w * 3
            for x in range(w):
                o = base + x * 3
                self.px[o] = r
                self.px[o + 1] = g
                self.px[o + 2] = b

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.px[o] = col[0]
            self.px[o + 1] = col[1]
            self.px[o + 2] = col[2]

    def rect(self, x0, y0, x1, y1, col):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.set(x, y, col)

    def hline(self, x0, x1, y, col, thick=1):
        for t in range(thick):
            yy = y + t - thick // 2
            for x in range(x0, x1 + 1):
                self.set(x, yy, col)

    def vline(self, x, y0, y1, col, thick=1):
        for t in range(thick):
            xx = x + t - thick // 2
            for y in range(y0, y1 + 1):
                self.set(xx, y, col)

    def line(self, x0, y0, x1, y1, col, thick=1):
        """Bresenham line with square brush."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        r = thick // 2
        while True:
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    self.set(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx, cy, rx, ry, col, filled=True):
        """Axis-aligned ellipse, filled or outline only."""
        for dy in range(-ry, ry + 1):
            half = rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2))
            dx = int(half)
            if filled:
                for x in range(cx - dx, cx + dx + 1):
                    self.set(x, cy + dy, col)
            else:
                for x in (cx - dx, cx + dx):
                    self.set(x, cy + dy, col)
                if dy in (-ry, ry):
                    for x in range(cx - dx, cx + dx + 1):
                        self.set(x, cy + dy, col)

    def ellipse_outline(self, cx, cy, rx, ry, col, thick=3):
        for k in range(thick):
            self.ellipse(cx, cy, rx - k, ry - k, col, filled=False)


def write_png(canvas, path):
    """Encode the canvas as a PNG (colour type 2, filter 0 per row)."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------- bitmap font ---
# Hand-built 5x7 glyphs, one row per string, '#' = ink. Uppercase uses
# all 7 rows; lowercase uses rows 2..6 with descenders reaching row 6.

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "·": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    "—": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "k": (".....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", "####."),
    "z": (".....", ".....", "#####", "....#", "...#.", "..#..", "#####"),
}


def text_width(s, scale):
    """Pixel width of string s rendered at the given scale."""
    return len(s) * 6 * scale - scale if s else 0


def draw_text(cv, x, y, s, scale, col, align="left"):
    """Draw string s with its top-left corner at (x, y), or centred."""
    if align == "center":
        x -= text_width(s, scale) // 2
    elif align == "right":
        x -= text_width(s, scale)
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col_i, bit in enumerate(bits):
                if bit == "#":
                    cv.rect(cx + col_i * scale, y + row * scale,
                            cx + col_i * scale + scale - 1,
                            y + row * scale + scale - 1, col)
        cx += 6 * scale
    return text_width(s, scale)

# ------------------------------------------------- staff and notes ---

def draw_staff(cv):
    """Five staff lines plus a stylised treble clef at the left."""
    for i in range(5):
        y = STAFF_TOP + i * STAFF_GAP
        cv.hline(STAFF_X0, STAFF_X1, y, STAFF_COL, thick=3)
    # Stylised G-clef: a tall looped stroke wrapping the G4 line.
    clef_x = STAFF_X0 + 26
    top_y = STAFF_TOP - 46
    bot_y = STAFF_TOP + 4 * STAFF_GAP + 52
    cv.line(clef_x, top_y, clef_x + 6, bot_y, GOLD, thick=5)
    cv.ellipse(clef_x + 2, STAFF_TOP + 3 * STAFF_GAP, 26, 20, GOLD,
               filled=False)
    cv.ellipse(clef_x + 2, STAFF_TOP + 3 * STAFF_GAP, 23, 17, GOLD,
               filled=False)
    cv.ellipse(clef_x + 2, STAFF_TOP + 1 * STAFF_GAP, 15, 12, GOLD,
               filled=False)
    cv.ellipse(clef_x + 4, bot_y - 14, 12, 10, GOLD, filled=False)
    cv.ellipse(clef_x + 2, STAFF_TOP + 3 * STAFF_GAP, 7, 6, GOLD_LIGHT,
               filled=True)


def draw_note(cv, x, name, beat):
    """Draw one note head with stem; hollow for 0.5 beat, filled for 1."""
    y = note_y(name)
    # Ledger line for C4 (below the staff) and for notes above it.
    if name == "C4":
        cv.hline(x - 24, x + 24, y, STAFF_COL, thick=3)
    rx, ry = 17, 12
    if beat == 0.5:
        cv.ellipse_outline(x, y, rx, ry, NOTE_COL, thick=4)
        cv.ellipse(x, y, rx - 5, ry - 4, DARK_HEAD, filled=True)
    else:
        cv.ellipse(x, y, rx, ry, NOTE_COL, filled=True)
    # Stem: up for notes below the middle line, down for G5.
    if PITCH_INDEX[name] >= 11:
        cv.vline(x - rx + 1, y, y + 78, NOTE_COL, thick=4)
    else:
        cv.vline(x + rx - 1, y - 78, y, NOTE_COL, thick=4)


def draw_beat_legend(cv, cx, y):
    """Two sample note heads with their meaning, one centred row.

    Group widths (scale 2, 12 px per char step): half group 280 px,
    quarter group 304 px, 60 px gap -> 644 px total, centred on cx.
    """
    total = 644
    x0 = cx - total // 2
    # Half note sample + text.
    hx = x0 + 15
    cv.ellipse_outline(hx, y, 15, 11, NOTE_COL, thick=4)
    cv.ellipse(hx, y, 10, 7, DARK_HEAD, filled=True)
    cv.vline(hx + 14, y - 55, y, NOTE_COL, thick=4)
    draw_text(cv, x0 + 40, y - 7, "HALF NOTE = 0.5 BEAT", 2, IVORY)
    # Quarter note sample + text.
    qx = x0 + 280 + 60 + 15
    cv.ellipse(qx, y, 15, 11, NOTE_COL, filled=True)
    cv.vline(qx + 14, y - 55, y, NOTE_COL, thick=4)
    draw_text(cv, x0 + 280 + 60 + 40, y - 7, "QUARTER NOTE = 1 BEAT", 2,
              IVORY)

# ---------------------------------------------------------------- layout ---

def build_card():
    """Assemble the whole 1024x1024 Your Melody card."""
    cv = Canvas(W, H, BG_TOP, BG_BOT)
    # Gold double frame.
    cv.rect(22, 22, W - 23, H - 23, GOLD)
    cv.rect(28, 28, W - 29, H - 29, BG_TOP)
    cv.rect(36, 36, W - 37, H - 37, GOLD_DIM)
    cv.rect(39, 39, W - 40, H - 40, PANEL)

    # Header.
    draw_text(cv, W // 2, 78, "YOUR MELODY", 8, IVORY, align="center")
    draw_text(cv, W // 2, 158, "MELODY No. 538", 7, GOLD_LIGHT,
              align="center")
    cv.hline(262, W - 263, 236, GOLD_DIM, thick=2)
    draw_text(cv, W // 2, 258, "SYMPHONY - PRELUDE PASS", 3, MUTED,
              align="center")

    # Staff and notes.
    draw_staff(cv)
    for x, name, beat in zip(NOTE_X, NOTES, BEATS):
        draw_note(cv, x, name, beat)

    # Note names and beats under the staff.
    for x, name, beat in zip(NOTE_X, NOTES, BEATS):
        draw_text(cv, x, 560, name, 4, GOLD_LIGHT, align="center")
        draw_text(cv, x, 596, "0.5" if beat == 0.5 else "1", 4, IVORY,
                  align="center")
        draw_text(cv, x, 632, "BEAT" if beat == 1 else "BEATS", 2, MUTED,
                  align="center")

    # Legend.
    cv.hline(262, W - 263, 700, GOLD_DIM, thick=2)
    draw_beat_legend(cv, W // 2, 762)
    draw_text(cv, W // 2, 812, "1 BEAT = 0.45 S", 3, MUTED, align="center")

    # Footer.
    cv.hline(262, W - 263, 872, GOLD_DIM, thick=2)
    draw_text(cv, W // 2, 898, "AGENT ID raksyz.ai", 4, GOLD_LIGHT,
              align="center")
    draw_text(cv, W // 2, 944, "PRELUDE PASS - SYMPHONY ($OPUS)", 3,
              MUTED, align="center")
    return cv


def resolve_output(argv):
    """Pick the output path: arg, MAKEFUN_OUTPUT_DIR, /output, or local."""
    if len(argv) > 1:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return "./entry.png"


def main(argv):
    out = resolve_output(argv)
    parent = os.path.dirname(os.path.abspath(out))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    card = build_card()
    size = write_png(card, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

