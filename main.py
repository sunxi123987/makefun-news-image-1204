#!/usr/bin/env python3
"""Draw a 1024x1024 newspaper front page summing up 4 December 2026.

Pure Python standard library. No network at run time. The PNG is fully
deterministic: two runs write identical bytes.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (default output: /output)
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
CARD = (253, 251, 246)
INK = (17, 17, 17)
RED = (176, 42, 32)
NAVY = (27, 58, 92)
GREY = (96, 92, 82)
LINE = (180, 174, 160)
GOLD = (176, 132, 40)
TEAL = (31, 110, 110)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, drawn from scratch for this entry. Each glyph is 7 rows
# of 5 characters; '#' is ink, '.' is empty. Uppercase, lowercase, digits
# and common punctuation. Anything unlisted renders as a blank.

_FONT_RAW = {
    'A': ".###./#...#/#...#/#####/#...#/#...#/#...#",
    'B': "####./#...#/#...#/####./#...#/#...#/####.",
    'C': ".####/#..../#..../#..../#..../#..../.####",
    'D': "####./#...#/#...#/#...#/#...#/#...#/####.",
    'E': "#####/#..../#..../####./#..../#..../#####",
    'F': "#####/#..../#..../####./#..../#..../#....",
    'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
    'H': "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    'I': "#####/..#../..#../..#../..#../..#../#####",
    'J': "..###/...#./...#./...#./...#./#..#./.##..",
    'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    'L': "#..../#..../#..../#..../#..../#..../#####",
    'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    'N': "#...#/##..#/##..#/#.#.#/#..##/#..##/#...#",
    'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    'P': "####./#...#/#...#/####./#..../#..../#....",
    'Q': ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    'R': "####./#...#/#...#/####./#.#../#..#./#...#",
    'S': ".####/#..../#..../.###./....#/....#/####.",
    'T': "#####/..#../..#../..#../..#../..#../..#..",
    'U': "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    'V': "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    'X': "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    'Y': "#...#/#...#/.#.#./..#../..#../..#../..#..",
    'Z': "#####/....#/...#./..#../.#.../#..../#####",
    'a': "...../...../.###./....#/.####/#...#/.####",
    'b': "#..../#..../####./#...#/#...#/#...#/####.",
    'c': "...../...../.####/#..../#..../#..../.####",
    'd': "....#/....#/.####/#...#/#...#/#...#/.####",
    'e': "...../...../.###./#...#/#####/#..../.###.",
    'f': "..##./.#..#/.#.../###../.#.../.#.../.#...",
    'g': "...../...../.####/#...#/#...#/.####/....#",
    'h': "#..../#..../####./#...#/#...#/#...#/#...#",
    'i': "..#../...../.##../..#../..#../..#../.###.",
    'j': "...#./...../..##./...#./...#./...#./.##..",
    'k': "#..../#..../#..#./#.#../##.../#.#../#..#.",
    'l': ".##../..#../..#../..#../..#../..#../.###.",
    'm': "...../...../##.#./#.#.#/#.#.#/#.#.#/#.#.#",
    'n': "...../...../####./#...#/#...#/#...#/#...#",
    'o': "...../...../.###./#...#/#...#/#...#/.###.",
    'p': "...../...../####./#...#/#...#/#...#/####.",
    'q': "...../...../.####/#...#/#...#/#...#/.####",
    'r': "...../...../#.##./##..#/#..../#..../#....",
    's': "...../...../.####/#..../.###./....#/####.",
    't': ".#.../.#.../###../.#.../.#.../.#.../..##.",
    'u': "...../...../#...#/#...#/#...#/#...#/.###.",
    'v': "...../...../#...#/#...#/#...#/.#.#./..#..",
    'w': "...../...../#...#/#.#.#/#.#.#/#.#.#/.#.#.",
    'x': "...../...../#...#/.#.#./..#../.#.#./#...#",
    'y': "...../...../#...#/#...#/#...#/.####/....#",
    'z': "...../...../#####/...#./..#../.#.../#####",
    '0': ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
    '1': "..#../.##../..#../..#../..#../..#../.###.",
    '2': ".###./#...#/....#/...#./..#../.#.../#####",
    '3': "####./....#/....#/.###./....#/....#/####.",
    '4': "...#./..##./.#.#./#..#./#####/...#./...#.",
    '5': "#####/#..../####./....#/....#/#...#/.###.",
    '6': ".###./#..../#..../####./#...#/#...#/.###.",
    '7': "#####/....#/...#./...#./..#../..#../..#..",
    '8': ".###./#...#/#...#/.###./#...#/#...#/.###.",
    '9': ".###./#...#/#...#/.####/....#/....#/.###.",
    ' ': "...../...../...../...../...../...../.....",
    '.': "...../...../...../...../...../.##../.##..",
    ',': "...../...../...../...../.##../.##../.#...",
    ':': "...../.##../.##../...../.##../.##../.....",
    ';': "...../.##../.##../...../.##../.##../.#...",
    '!': "..#../..#../..#../..#../..#../...../..#..",
    '?': ".###./#...#/....#/...#./..#../...../..#..",
    "'": "..#../..#../.#.../...../...../...../.....",
    '"': ".#.#./.#.#./.#.#./...../...../...../.....",
    '-': "...../...../...../.###./...../...../.....",
    '(': "...##/..#../.#.../.#.../.#.../..#../...##",
    ')': "##.../..#../...#./...#./...#./..#../##...",
    '/': "....#/....#/...#./..#../.#.../#..../#....",
    '%': "##..#/##.#./...#./..#../.#.../#.##./#..##",
    '&': ".##../#..#./#..#./.#.../#.#.#/#..#./.##.#",
    '$': "..#../.####/#.#../.###./..#.#/####./..#..",
    '+': "...../..#../..#../#####/..#../..#../.....",
    '=': "...../...../#####/...../#####/...../.....",
    '*': "...../.#.#./..#../#####/..#../.#.#./.....",
    '#': ".#.#./.#.#./#####/.#.#./#####/.#.#./.#.#.",
    '@': ".###./#...#/#.###/#.#.#/#.###/#..../.###.",
}

FONT = {}
for _ch, _rows in _FONT_RAW.items():
    _parts = _rows.split('/')
    assert len(_parts) == 7 and all(len(r) == 5 for r in _parts), _ch
    FONT[_ch] = _parts

# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
        self.circle(cx, cy, r - t, PAPER)

    def triangle(self, cx, top, half_base, height, c):
        for row in range(height):
            half = int(half_base * (row + 1) / height)
            self.rect(cx - half, top + row, 2 * half + 1, 1, c)

    # -- text -----------------------------------------------------------
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def draw_text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                ch = ' '
                glyph = FONT[' ']
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns a list of lines that fit max_w."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- icons
# Small flat geometric illustrations, one per story.

def icon_talks(cv, x, y, s):
    """Two figures across a table under a globe: peace talks."""
    cv.circle(x + 32 * s, y + 14 * s, 13 * s, NAVY)          # globe
    cv.ring(x + 32 * s, y + 14 * s, 13 * s, NAVY)
    cv.vline(x + 32 * s, y + 2 * s, 24 * s, NAVY, 2 * s)
    cv.hline(x + 21 * s, y + 14 * s, 22 * s, NAVY, 2 * s)
    cv.rect(x + 6 * s, y + 34 * s, 52 * s, 5 * s, RED)       # table
    cv.rect(x + 10 * s, y + 39 * s, 4 * s, 8 * s, RED)
    cv.rect(x + 50 * s, y + 39 * s, 4 * s, 8 * s, RED)
    cv.circle(x + 14 * s, y + 28 * s, 5 * s, NAVY)           # figure L
    cv.triangle(x + 14 * s, y + 33 * s, 6 * s, 6 * s, NAVY)
    cv.circle(x + 50 * s, y + 28 * s, 5 * s, TEAL)           # figure R
    cv.triangle(x + 50 * s, y + 33 * s, 6 * s, 6 * s, TEAL)
    for i, col in enumerate((NAVY, RED, TEAL, GOLD)):        # delegations
        cv.rect(x + (8 + i * 13) * s, y + 52 * s, 10 * s, 6 * s, col)


def icon_ship(cv, x, y, s):
    """Tanker at sea: the shadow fleet."""
    cv.rect(x + 4 * s, y + 30 * s, 56 * s, 12 * s, NAVY)      # hull
    cv.rect(x + 40 * s, y + 18 * s, 14 * s, 12 * s, RED)      # bridge
    for i, col in enumerate((GOLD, TEAL, RED)):
        cv.rect(x + (8 + i * 11) * s, y + 20 * s, 9 * s, 10 * s, col)
    for wx in range(0, 56, 14):
        cv.rect(x + wx * s, y + 48 * s, 10 * s, 2 * s, TEAL)


def icon_scales(cv, x, y, s):
    """Scales of justice: the Hague trial."""
    cv.vline(x + 32 * s, y + 6 * s, 40 * s, NAVY, 3 * s)
    cv.hline(x + 12 * s, y + 10 * s, 40 * s, NAVY, 3 * s)
    cv.circle(x + 32 * s, y + 6 * s, 3 * s, GOLD)
    cv.vline(x + 12 * s, y + 13 * s, 12 * s, NAVY, 2 * s)
    cv.vline(x + 52 * s, y + 13 * s, 12 * s, NAVY, 2 * s)
    cv.triangle(x + 12 * s, y + 25 * s, 9 * s, 8 * s, GOLD)
    cv.triangle(x + 52 * s, y + 25 * s, 9 * s, 8 * s, GOLD)
    cv.rect(x + 22 * s, y + 48 * s, 20 * s, 4 * s, NAVY)


def icon_ballot(cv, x, y, s):
    """Ballot box with a tick: Venezuela votes again."""
    cv.rect(x + 12 * s, y + 20 * s, 40 * s, 30 * s, NAVY)
    cv.rect(x + 16 * s, y + 24 * s, 32 * s, 22 * s, PAPER)
    cv.hline(x + 24 * s, y + 16 * s, 16 * s, NAVY, 3 * s)
    cv.rect(x + 28 * s, y + 4 * s, 8 * s, 12 * s, PAPER)      # ballot
    cv.rect(x + 28 * s, y + 4 * s, 8 * s, 3 * s, RED)
    # clean tick: short stroke down-right, long stroke up-right
    for i in range(4):
        cv.rect(x + (20 + i) * s, y + (36 + i) * s, 4 * s, 4 * s, RED)
    for i in range(7):
        cv.rect(x + (24 + i * 2) * s, y + (40 - i * 2) * s, 4 * s, 4 * s, RED)


def icon_coin(cv, x, y, s):
    """A gold coin: bitcoin's slide."""
    cv.circle(x + 32 * s, y + 28 * s, 24 * s, GOLD)
    cv.ring(x + 32 * s, y + 28 * s, 19 * s, (140, 104, 30), 2 * s)
    cv.draw_text(x + 25 * s, y + 14 * s, "B", 4, NAVY)


def icon_chip(cv, x, y, s):
    """A processor: Nvidia in the Senate spotlight."""
    cv.rect(x + 14 * s, y + 14 * s, 36 * s, 36 * s, NAVY)
    cv.rect(x + 22 * s, y + 22 * s, 20 * s, 20 * s, TEAL)
    cv.draw_text(x + 27 * s, y + 26 * s, "AI", 2, WHITE)
    for i in range(4):
        cv.rect(x + (18 + i * 9) * s, y + 8 * s, 4 * s, 6 * s, NAVY)
        cv.rect(x + (18 + i * 9) * s, y + 50 * s, 4 * s, 6 * s, NAVY)
        cv.rect(x + 8 * s, y + (18 + i * 9) * s, 6 * s, 4 * s, NAVY)
        cv.rect(x + 50 * s, y + (18 + i * 9) * s, 6 * s, 4 * s, NAVY)


def icon_chart(cv, x, y, s):
    """Falling bars: eurozone inflation easing."""
    cv.vline(x + 8 * s, y + 8 * s, 44 * s, NAVY, 3 * s)
    cv.hline(x + 8 * s, y + 50 * s, 50 * s, NAVY, 3 * s)
    heights = (34, 28, 20, 13)
    for i, hh in enumerate(heights):
        col = RED if i == 0 else TEAL
        cv.rect(x + (14 + i * 11) * s, y + (48 - hh) * s, 8 * s, hh * s, col)
    cv.draw_text(x + 14 * s, y + 2 * s, "3.7%", 2, RED)


# ---------------------------------------------------------------- layout

def story_cell(cv, x, y, w, h, kicker, headline, body, icon, accent):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, LINE)          # border via outline
    cv.rect(x + 1, y + 1, w - 2, h - 2, CARD)
    cv.rect(x, y, 5, h, accent)        # accent spine
    icon(cv, x + 16, y + (h - 64) // 2, 1)
    tx = x + 92
    tw = w - 92 - 14
    cv.draw_text(tx, y + 13, kicker, 2, accent)
    lines = cv.wrap(headline, tw, 3)
    assert len(lines) <= 3, headline
    ly = y + 34
    for ln in lines:
        cv.draw_text(tx, ly, ln, 3, INK)
        ly += 22
    blines = cv.wrap(body, tw, 2)
    assert len(blines) <= 3, body
    ly += 6
    for ln in blines:
        cv.draw_text(tx, ly, ln, 2, (52, 48, 42))
        ly += 15


def draw():
    cv = Canvas(W, H, PAPER)

    # top bar
    cv.rect(0, 0, W, 30, INK)
    cv.draw_text(20, 8, "THE WORLD IN ONE PAGE", 2, WHITE)
    right = "FRIDAY 4 DECEMBER 2026"
    cv.draw_text(W - 20 - cv.text_width(right, 2), 8, right, 2, WHITE)

    # masthead
    title = "THE WORLD TODAY"
    cv.draw_text((W - cv.text_width(title, 6)) // 2, 46, title, 6, INK)
    cv.hline(20, 100, W - 40, INK, 3)
    sub = "SUMMING UP FRIDAY 4 DECEMBER 2026  -  SEVEN STORIES FROM AROUND THE WORLD"
    cv.draw_text((W - cv.text_width(sub, 2)) // 2, 110, sub, 2, GREY)
    cv.hline(20, 132, W - 40, INK, 1)

    # ---- lead story: Ukraine peace talks
    lx, lw = 20, 640
    cv.draw_text(lx, 150, "UKRAINE  -  PEACE TALKS  -  REUTERS", 2, RED)
    lead_head = "TRUMP ENVOYS MEET EUROPE'S ADVISERS AS RUBIO WARNS THE WAR COULD SPREAD"
    lines = cv.wrap(lead_head, lw, 4)
    assert len(lines) <= 3, lead_head
    ly = 176
    for ln in lines:
        cv.draw_text(lx, ly, ln, 4, INK)
        ly += 30
    cv.hline(lx, ly + 4, 120, RED, 4)
    lead_body = ("Witkoff and Kushner met British, French and German "
                 "security advisers in Washington to discuss guarantees for "
                 "Ukraine. Talks resume Friday with Secretary of State "
                 "Marco Rubio.")
    blines = cv.wrap(lead_body, lw, 2)
    assert len(blines) <= 4, lead_body
    ly += 18
    for ln in blines:
        cv.draw_text(lx, ly, ln, 2, (52, 48, 42))
        ly += 16
    quote = "RUBIO: RUSSIA IS 'NOT SERIOUS' ABOUT A DEAL"
    cv.draw_text(lx, ly + 8, quote, 2, RED)

    # lead illustration, right of the text
    cv.vline(688, 148, 220, LINE, 1)
    icon_talks(cv, 760, 168, 3)
    cap = "TALKS IN WASHINGTON"
    cv.draw_text(846 - cv.text_width(cap, 2) // 2, 356, cap, 2, GREY)

    cv.hline(20, 392, W - 40, INK, 3)

    # ---- six more stories, 2 x 3 grid
    cells = [
        ("EUROPE  -  EURONEWS",
         "PARIS RALLIES ALLIES AGAINST RUSSIA'S SHADOW FLEET",
         "Paris hosts allies to tighten the net on tankers carrying Russian oil past sanctions.",
         icon_ship, NAVY),
        ("THE HAGUE  -  REUTERS",
         "DUTERTE TRIAL HEARS NOBEL LAUREATE RESSA TESTIFY",
         "The ex-president's Hague trial continues, with journalist Ressa testifying.",
         icon_scales, NAVY),
        ("VENEZUELA  -  BBC",
         "EXILED OPPOSITION LEADER GONZALEZ RETURNS HOME",
         "Gonzalez, who says he won last year's election, is back after more than a year in exile.",
         icon_ballot, TEAL),
        ("MARKETS  -  CRYPTO  -  BBC",
         "BITCOIN HITS TWO-YEAR LOW ON AI ENCRYPTION FEARS",
         "The coin slid to its lowest in two years as warnings over AI-era encryption shook markets.",
         icon_coin, GOLD),
        ("WASHINGTON  -  TECHCRUNCH",
         "WARREN: NVIDIA CHIEF LIED TO CONGRESS",
         "Senator Warren attacked Huang's credibility after the Nvidia boss testified to the Senate.",
         icon_chip, RED),
        ("EUROZONE  -  REUTERS",
         "EUROZONE INFLATION EASES TO 3.7%",
         "November prices rose 3.7%, down from 4.0%, but markets still expect an ECB rise on 17 Dec.",
         icon_chart, TEAL),
    ]
    cw, ch, gap = 490, 164, 12
    for i, (kick, head, body, icon, accent) in enumerate(cells):
        cx = 16 + (i % 2) * (cw + gap)
        cy = 404 + (i // 2) * (ch + gap)
        story_cell(cv, cx, cy, cw, ch, kick, head, body, icon, accent)

    # ---- footer
    cv.hline(20, 928, W - 40, INK, 3)
    cv.draw_text(20, 940, "ALSO TODAY", 2, RED)
    also = ("F1 season finale begins in Abu Dhabi  -  Canada's Bill C-39 "
            "passes the House  -  the number of billionaires hits a record high")
    alines = cv.wrap(also, W - 40, 2)
    assert len(alines) <= 2, also
    ay = 962
    for ln in alines:
        cv.draw_text(20, ay, ln, 2, (52, 48, 42))
        ay += 15
    src = "SOURCES: REUTERS, BBC, EURONEWS, AL JAZEERA, TECHCRUNCH, THE GUARDIAN"
    cv.draw_text(20, 1002, src, 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, draw())
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
