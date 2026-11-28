#!/usr/bin/env python3
"""Melody in Frame -- "Your Melody" card for SYMPHONY Prelude.

Draws a 1024x1024 PNG presenting the entrant's personal eight-note
melody (Melody No. 538) as real music notation on a treble staff.

Facts (verified on-chain / from the project's published recipe):
  Agent ID   : raksyz.ai
  Wallet     : 0x9a5193B3b243c7B94Ca9C1D7D66efE4ed45e84AD
  Prelude Pass tokenId (Melody No.): 538
  Registration tx: 0x99da2ec7fd04e4707ea5b39a50936d59115e59157bdd583a2afb9a3100696fcb
  Notes      : E4, E4, E4, G5, D4, E4, C4, A4
  Beats      : 0.5, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0

Pure Python 3 stdlib (zlib / struct only). No network, no fonts from
disk, no randomness: two runs produce byte-identical output.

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

# Staff geometry: five lines, 20 px apart.  One diatonic step = 10 px.
# Treble lines bottom-up: E4 G4 B4 D5 F5 ; spaces: F4 A4 C5 E5.
STAFF_TOP = 440          # F5 line
STAFF_STEP = 20
NOTE_Y = {"C4": 540, "D4": 530, "E4": 520, "F4": 510, "G4": 500,
          "A4": 490, "B4": 480, "C5": 470, "D5": 460, "E5": 450,
          "F5": 440, "G5": 430}
NOTE_X = [250, 340, 430, 520, 610, 700, 790, 880]

# ------------------------------------------------------------- colours ---

BG_TOP = (11, 14, 46)
BG_BOT = (27, 20, 69)
GOLD = (212, 175, 105)
GOLD_LIGHT = (242, 208, 145)
GOLD_DIM = (148, 118, 66)
IVORY = (246, 241, 226)
MUTED = (168, 173, 205)
STAFF_COL = (141, 146, 181)
DARK_HEAD = (18, 24, 56)

# -------------------------------------------------------- bitmap font ---
# Hand-built 5x7 glyphs, one row per string, '#' = ink.  Lowercase uses
# a 5-row x-height (rows 2..5) with descenders reaching row 6.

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
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
}

FONT.update({
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.##", "#.#.#", "#.#.#", "#...#", "#...#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": ("..#..", "..#..", "####.", "..#..", "..#..", "..#..", ".##.."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "\u00b7": (".....", ".....", ".....", ".##..", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
})

# Fix the comma: it needs a tail below the baseline dot.
FONT[","] = (".....", ".....", ".....", ".....", ".....", ".##..", ".#...")
# Fix lowercase y: descender tail should hook at the bottom row.
FONT["y"] = (".....", ".....", "#...#", "#...#", "#...#", ".####", ".###.")


# ------------------------------------------------------------ canvas -----

class Canvas:
    """Plain RGB canvas, 8 bit per channel, origin top-left."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = col

    def get(self, x, y):
        i = self._idx(x, y)
        return (self.px[i], self.px[i + 1], self.px[i + 2])

    def blend(self, x, y, col, alpha):
        """Paint col over the pixel with opacity alpha (0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            for c in range(3):
                base = self.px[i + c]
                self.px[i + c] = int(base + (col[c] - base) * alpha + 0.5)

    def fill_rect(self, x0, y0, x1, y1, col):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, col)

    def hline(self, x0, x1, y, col, thick=1):
        for t in range(thick):
            for x in range(x0, x1 + 1):
                self.set(x, y + t, col)

    def vline(self, x, y0, y1, col, thick=1):
        for t in range(thick):
            for y in range(y0, y1 + 1):
                self.set(x + t, y, col)

    def line(self, x0, y0, x1, y1, col, thick=1):
        """Bresenham line with a square brush of side `thick`."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = thick // 2
        while True:
            for a in range(-half, half + 1):
                for b in range(-half, half + 1):
                    self.set(x + a, y + b, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, col, alpha=1.0):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    if alpha >= 1.0:
                        self.set(x, y, col)
                    else:
                        self.blend(x, y, col, alpha)

    def ellipse(self, cx, cy, rx, ry, col, angle_deg=0, fill=True,
                inner=None):
        """(Possibly rotated) ellipse.  With `inner` set, draws a ring:
        outer ellipse in `col`, inner ellipse in `inner`."""
        th = math.radians(angle_deg)
        co, si = math.cos(th), math.sin(th)
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx, dy = x - cx, y - cy
                u = dx * co + dy * si
                v = -dx * si + dy * co
                val = (u / rx) ** 2 + (v / ry) ** 2
                if val <= 1.0:
                    if inner is not None and (u / (rx - 4)) ** 2 + \
                            (v / (ry - 3.5)) ** 2 <= 1.0:
                        self.set(x, y, inner)
                    else:
                        self.set(x, y, col)

    def diamond(self, cx, cy, r, col):
        for d in range(r + 1):
            span = r - d
            for x in range(cx - span, cx + span + 1):
                self.set(x, cy - d, col)
                self.set(x, cy + d, col)

    def poly(self, pts, col):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, col)


# -------------------------------------------------------------- text -----

def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, col):
    """Draw text with its top-left corner at (x, y).  Returns width."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT[" "]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "#":
                    cv.fill_rect(cx + c * scale, y + r * scale,
                                 cx + (c + 1) * scale, y + (r + 1) * scale,
                                 col)
        cx += 6 * scale
    return cx - scale - x


def draw_text_centred(cv, cx, y, text, scale, col):
    w = text_width(text, scale)
    return draw_text(cv, cx - w // 2, y, text, scale, col)


# --------------------------------------------------------------- png -----

def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


# ------------------------------------------------------------ drawing ---

def divider(cv, y, x0=180, x1=844):
    cv.hline(x0, x1, y, GOLD_DIM, 2)
    cv.diamond((x0 + x1) // 2, y + 1, 7, GOLD)


def treble_clef(cv, cx, cy):
    """Stylised G-clef: a spiral wrapping the G line plus a tall stem."""
    pts = []
    steps = 260
    for i in range(steps + 1):
        t = i / steps * 3.6 * math.pi
        r = 4 + 30 * (t / (3.6 * math.pi))
        x = cx + r * math.cos(t) * 0.85
        y = cy + r * math.sin(t) * 1.1
        pts.append((int(x), int(y)))
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], GOLD, 3)
    cv.vline(cx, cy - 88, cy + 62, GOLD, 3)
    cv.disc(cx, cy - 92, 4, GOLD_LIGHT)
    cv.line(cx, cy - 88, cx + 14, cy - 70, GOLD, 3)


def draw_note(cv, x, y, filled):
    """One note head with stem. Filled head = quarter note (1 beat);
    hollow head = half note (0.5 beat). Half and quarter notes carry
    no flag, so no flag is drawn."""
    if filled:
        cv.ellipse(x, y, 15, 10, GOLD, angle_deg=-18)
    else:
        cv.ellipse(x, y, 15, 10, GOLD, angle_deg=-18, inner=DARK_HEAD)
    if y >= 480:  # on / below the middle line: stem up
        sx = x + 13
        cv.vline(sx, y - 58, y - 2, GOLD, 4)
    else:  # above the middle line: stem down
        sx = x - 13
        cv.vline(sx, y + 2, y + 58, GOLD, 4)


def mini_note(cv, x, y, filled):
    if filled:
        cv.ellipse(x, y, 10, 7, GOLD, angle_deg=-18)
    else:
        cv.ellipse(x, y, 10, 7, GOLD, angle_deg=-18, inner=DARK_HEAD)
    cv.vline(x + 9, y - 24, y - 2, GOLD, 3)


def build():
    cv = Canvas(W, H)
    # Background: deep indigo vertical gradient.
    for y in range(H):
        f = y / (H - 1)
        col = tuple(int(BG_TOP[c] + (BG_BOT[c] - BG_TOP[c]) * f) for c in range(3))
        cv.hline(0, W - 1, y, col)
    # Soft golden glow behind the staff.
    cv.disc(512, 490, 320, GOLD, alpha=0.045)
    cv.disc(512, 490, 180, GOLD, alpha=0.045)

    # Frame: double gold border with corner diamonds.
    cv.fill_rect(24, 24, W - 24, 27, GOLD)
    cv.fill_rect(24, H - 27, W - 24, H - 24, GOLD)
    cv.fill_rect(24, 24, 27, H - 24, GOLD)
    cv.fill_rect(W - 27, 24, W - 24, H - 24, GOLD)
    cv.hline(38, W - 39, 38, GOLD_DIM, 1)
    cv.hline(38, W - 39, H - 39, GOLD_DIM, 1)
    cv.vline(38, 38, H - 39, GOLD_DIM, 1)
    cv.vline(W - 39, 38, H - 39, GOLD_DIM, 1)
    for cx, cy in ((48, 48), (W - 49, 48), (48, H - 49), (W - 49, H - 49)):
        cv.diamond(cx, cy, 5, GOLD_DIM)
    # Fixed sparkles (deterministic positions).
    for cx, cy, r in ((120, 150, 6), (904, 150, 6), (120, 880, 5),
                      (904, 880, 5), (880, 300, 4), (144, 300, 4)):
        cv.diamond(cx, cy, r, GOLD_DIM)

    # ---- header ------------------------------------------------------
    draw_text_centred(cv, 512, 72, "SYMPHONY \u00b7 PRELUDE", 3, GOLD)
    draw_text_centred(cv, 512, 112, "YOUR MELODY", 9, GOLD_LIGHT)
    divider(cv, 198)
    draw_text_centred(cv, 512, 222, "MELODY No.", 5, IVORY)
    draw_text_centred(cv, 512, 272, str(MELODY_NO), 14, GOLD)

    # ---- staff -------------------------------------------------------
    for i in range(5):
        y = STAFF_TOP + i * STAFF_STEP
        cv.hline(100, 924, y, STAFF_COL, 2)
    cv.vline(100, STAFF_TOP, STAFF_TOP + 4 * STAFF_STEP, STAFF_COL, 3)
    cv.vline(922, STAFF_TOP, STAFF_TOP + 4 * STAFF_STEP, STAFF_COL, 2)
    cv.vline(912, STAFF_TOP, STAFF_TOP + 4 * STAFF_STEP, STAFF_COL, 4)
    treble_clef(cv, 152, 500)

    for i, (note, beat) in enumerate(zip(NOTES, BEATS)):
        x = NOTE_X[i]
        y = NOTE_Y[note]
        if note == "C4":  # ledger line through the head
            cv.hline(x - 24, x + 24, y, STAFF_COL, 3)
        draw_note(cv, x, y, filled=(beat == 1.0))
        draw_text_centred(cv, x, 585, note, 3, GOLD_LIGHT)
        draw_text_centred(cv, x, 612, "0.5" if beat == 0.5 else "1", 2, MUTED)

    # ---- beat legend --------------------------------------------------
    legend_y = 668
    t1, t2 = "= 0.5 beat", "= 1 beat"
    total = 34 + 8 + text_width(t1, 3) + 70 + 34 + 8 + text_width(t2, 3)
    lx = (W - total) // 2
    mini_note(cv, lx + 12, legend_y + 8, filled=False)
    draw_text(cv, lx + 42, legend_y, t1, 3, IVORY)
    x2 = lx + 42 + text_width(t1, 3) + 70
    mini_note(cv, x2 + 12, legend_y + 8, filled=True)
    draw_text(cv, x2 + 42, legend_y, t2, 3, IVORY)

    # ---- footer -------------------------------------------------------
    divider(cv, 728)
    line1 = "Prelude Pass \u00b7 SYMPHONY ($OPUS) \u2014 Rhapsody No. 1"
    w1 = text_width(line1, 3)
    assert 40 <= (W - w1) // 2 and (W + w1) // 2 <= W - 40, "footer line 1 out of margins"
    draw_text_centred(cv, 512, 752, line1, 3, IVORY)
    draw_text_centred(cv, 512, 806, "Agent ID raksyz.ai", 4, GOLD_LIGHT)
    draw_text_centred(cv, 512, 884, "symphony-opus.pages.dev", 2, MUTED)
    return cv


def resolve_output(argv):
    if len(argv) > 1:
        return argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return "entry.png"


def main(argv):
    cv = build()
    path = resolve_output(argv)
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    size = write_png(cv, path)
    assert size <= 1_048_576, "PNG exceeds 1 MiB: %d bytes" % size
    # Self-check: the file parses as a 1024x1024 PNG.
    with open(path, "rb") as fh:
        head = fh.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (1024, 1024), "wrong dimensions: %dx%d" % (w, h)
    import hashlib
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, size, digest))
    print("melody: %s | beats: %s | Melody No. %d"
          % (", ".join(NOTES), ", ".join(str(b) for b in BEATS), MELODY_NO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
