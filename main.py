#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - 26 NOV 2026.

Entry program for the make.fun competition news-image-20261126,
"Sum up 26 November's world news in one image".

The program draws a single 1024x1024 newspaper-style front page that
summarises the verified world news of Thursday 26 November 2026 and
writes it as a PNG to /output/entry.png (or to the directory named by
the MAKEFUN_OUTPUT_DIR environment variable when that is set).

It uses only the Python 3.13 standard library: pixels are painted into
an in-memory RGB canvas, text is drawn with a small hand-made 5x7
bitmap font defined below, and the PNG file is encoded by hand with
zlib and struct. No network, no files read, no external assets, and
every run produces exactly the same bytes.

The stories shown, each cross-checked against at least two
independent news sources on the day:

  LEAD  US proposes new tariffs on 14 economies, citing excess
        factory capacity; an extra 20 percent on China, and markets
        slide (Reuters, Open Chronicle, Inshorts).
  1     Russia hits two grain ships near Odesa carrying more than
        100,000 tonnes of grain (Reuters).
  2     Israeli strikes kill nine in Gaza, including the
        Hamas-appointed deputy education minister Khaled Abu Nada
        (Reuters).
  3     Houthis say they hit Saudi Arabia's largest oil refinery;
        Iran says two ships struck mines in the Strait of Hormuz;
        Brent crude at 94.71 dollars (Reuters).
  4     The toll from the Giza fuel-tanker fire near Cairo rises to
        31 dead and 21 injured, 27 vehicles burned (CNN, Reuters).
  5     North Korea's Kim Jong Un calls tactical nuclear deployment
        an urgent task and signals further expansion (Open
        Chronicle, Inshorts).
  6     Bank of Korea raises its base rate 25 basis points to
        3.25 percent on a chip-export boom (Reuters, WSJ, BOK).
  FOOT  The 100th Macy's Thanksgiving Day Parade in New York is
        moved to Saturday - the first weather postponement in its
        history (CNN, Reuters, USA Today).
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- canvas

_canvas = bytearray(WIDTH * HEIGHT * 3)


def set_px(x, y, color):
    """Paint one pixel, silently clipping anything off-canvas."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        i = (y * WIDTH + x) * 3
        _canvas[i] = color[0]
        _canvas[i + 1] = color[1]
        _canvas[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    """Paint a solid rectangle."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * WIDTH + x0) * 3
        _canvas[i:i + len(row)] = row


def frame_rect(x, y, w, h, color, thick=3):
    """Paint only the border of a rectangle."""
    fill_rect(x, y, w, thick, color)
    fill_rect(x, y + h - thick, w, thick, color)
    fill_rect(x, y, thick, h, color)
    fill_rect(x + w - thick, y, thick, h, color)


def fill_circle(cx, cy, r, color):
    """Paint a filled circle using the distance test per pixel."""
    r2 = r * r
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r2:
                set_px(xx, yy, color)


def ring_circle(cx, cy, r, color, thick=3):
    """Paint a circle outline by keeping pixels near the radius."""
    outer = r * r
    inner = (r - thick) * (r - thick)
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if inner < d2 <= outer:
                set_px(xx, yy, color)


def thick_line(x0, y0, x1, y1, color, thick=4):
    """Paint a straight line by stamping small squares along it."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    half = thick // 2
    for s in range(steps + 1):
        xx = x0 + (x1 - x0) * s // steps
        yy = y0 + (y1 - y0) * s // steps
        fill_rect(xx - half, yy - half, thick, thick, color)


def triangle(x0, y0, x1, y1, x2, y2, color):
    """Paint a filled triangle via barycentric sign tests."""
    minx = max(0, min(x0, x1, x2))
    maxx = min(WIDTH - 1, max(x0, x1, x2))
    miny = max(0, min(y0, y1, y2))
    maxy = min(HEIGHT - 1, max(y0, y1, y2))

    def sign(ax, ay, bx, by, px, py):
        return (px - bx) * (ay - by) - (ax - bx) * (py - by)

    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            d1 = sign(x0, y0, x1, y1, xx, yy)
            d2 = sign(x1, y1, x2, y2, xx, yy)
            d3 = sign(x2, y2, x0, y0, xx, yy)
            has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
            has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
            if not (has_neg and has_pos):
                set_px(xx, yy, color)

# ------------------------------------------------------------------ font
# A hand-drawn 5x7 bitmap font. Each glyph is seven rows of five
# characters; '#' marks a painted pixel. Only the characters the front
# page needs are defined; anything else renders as a blank space.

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
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": (".##..", ".#...", "#....", "#....", "#....", ".#...", ".##.."),
    ")": ("..##.", "...#.", "....#", "....#", "....#", "...#.", "..##."),
}

BLANK_GLYPH = FONT[" "]


def text_width(text, scale):
    """Pixel width of a string: 5 glyph columns plus 1 gap, per char."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    """Draw one line of upper-case text with its top-left at (x, y)."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, BLANK_GLYPH)
        for row_i, row in enumerate(glyph):
            for col_i, mark in enumerate(row):
                if mark == "#":
                    fill_rect(cx + col_i * scale, y + row_i * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx - scale


def draw_centered(cx_center, y, text, scale, color):
    """Draw one line of text centred on the given x coordinate."""
    w = text_width(text, scale)
    draw_text(cx_center - w // 2, y, text, scale, color)


def draw_lines(x, y, lines, scale, color, leading=6):
    """Draw several pre-wrapped lines; returns the y below them."""
    yy = y
    for line in lines:
        draw_text(x, yy, line, scale, color)
        yy += 7 * scale + leading
    return yy

# --------------------------------------------------------------- palette

PAPER = (247, 243, 234)
CARD = (255, 254, 248)
INK = (18, 24, 38)
NAVY = (16, 32, 64)
NAVY_SOFT = (38, 58, 96)
RED = (196, 30, 42)
GOLD = (232, 164, 32)
TEAL = (14, 116, 110)
ORANGE = (224, 102, 26)
PURPLE = (96, 58, 150)
GRAY = (92, 98, 112)
PALE = (203, 210, 224)

# ----------------------------------------------------------------- icons
# Small flat pictograms, each drawn inside a 44x44 box whose top-left
# corner is (x, y). They sit at the top-right of each story card.


def icon_ship(x, y, color):
    """A cargo ship: hull, bridge block and two container stacks."""
    fill_rect(x + 4, y + 28, 36, 8, color)
    triangle(x + 4, y + 36, x + 40, y + 36, x + 34, y + 42, color)
    fill_rect(x + 8, y + 20, 10, 8, color)
    fill_rect(x + 20, y + 20, 10, 8, color)
    fill_rect(x + 32, y + 14, 6, 14, color)
    fill_rect(x + 30, y + 10, 10, 4, color)
    thick_line(x + 2, y + 42, x + 14, y + 42, color, 3)
    thick_line(x + 20, y + 42, x + 32, y + 42, color, 3)


def icon_burst(x, y, color):
    """An eight-point starburst for an explosion or strike."""
    cx, cy = x + 22, y + 22
    for dx, dy in ((0, -18), (0, 18), (-18, 0), (18, 0),
                   (-13, -13), (13, -13), (-13, 13), (13, 13)):
        thick_line(cx, cy, cx + dx, cy + dy, color, 5)
    fill_circle(cx, cy, 7, color)


def icon_drop(x, y, color):
    """An oil drop: a triangle tip over a round body."""
    triangle(x + 22, y + 2, x + 8, y + 26, x + 36, y + 26, color)
    fill_circle(x + 22, y + 28, 13, color)
    fill_circle(x + 17, y + 30, 4, CARD)


def icon_flame(x, y, color):
    """A simple flame made of two stacked triangles and a core."""
    triangle(x + 22, y + 0, x + 8, y + 30, x + 36, y + 30, color)
    triangle(x + 22, y + 14, x + 13, y + 34, x + 31, y + 34, color)
    fill_rect(x + 10, y + 30, 24, 10, color)
    fill_circle(x + 22, y + 34, 6, GOLD)


def icon_atom(x, y, color):
    """A nucleus with three orbit rings suggested by dots."""
    fill_circle(x + 22, y + 22, 6, color)
    ring_circle(x + 22, y + 22, 19, color, 3)
    fill_circle(x + 22, y + 3, 4, color)
    fill_circle(x + 6, y + 32, 4, color)
    fill_circle(x + 38, y + 32, 4, color)


def icon_chart(x, y, color):
    """Rising bars with an arrow: a rate decision and growth."""
    fill_rect(x + 4, y + 28, 8, 12, color)
    fill_rect(x + 16, y + 20, 8, 20, color)
    fill_rect(x + 28, y + 10, 8, 30, color)
    thick_line(x + 4, y + 24, x + 34, y + 6, color, 4)
    triangle(x + 28, y + 2, x + 40, y + 2, x + 40, y + 12, color)
    fill_rect(x + 2, y + 40, 40, 3, color)


# ------------------------------------------------------------- composing

STORIES = [
    {
        "tag": "UKRAINE - WAR",
        "color": NAVY_SOFT,
        "icon": icon_ship,
        "headline": ["RUSSIA HITS TWO", "GRAIN SHIPS - ODESA"],
        "body": ["FOREIGN CARGO SHIPS WITH", "100,000+ TONNES OF GRAIN",
                 "HIT OVERNIGHT - KYIV SAYS"],
    },
    {
        "tag": "GAZA - MIDDLE EAST",
        "color": RED,
        "icon": icon_burst,
        "headline": ["STRIKES KILL NINE", "IN GAZA OVERNIGHT"],
        "body": ["DEPUTY EDUCATION MINISTER", "KHALED ABU NADA KILLED AT",
                 "DEIR AL-BALAH - MEDICS SAY"],
    },
    {
        "tag": "ENERGY - HORMUZ",
        "color": TEAL,
        "icon": icon_drop,
        "headline": ["HOUTHIS CLAIM HIT", "ON SAUDI REFINERY"],
        "body": ["IRAN: TWO SHIPS STRUCK", "MINES IN HORMUZ STRAIT",
                 "BRENT CRUDE AT $94.71"],
    },
    {
        "tag": "EGYPT - DISASTER",
        "color": ORANGE,
        "icon": icon_flame,
        "headline": ["TANKER FIRE TOLL", "RISES TO 31 DEAD"],
        "body": ["21 INJURED IN GIZA BLAZE", "27 VEHICLES BURNED ON THE",
                 "CAIRO RING ROAD - MINISTRY"],
    },
    {
        "tag": "NORTH KOREA - ASIA",
        "color": PURPLE,
        "icon": icon_atom,
        "headline": ["KIM VOWS NUCLEAR", "EXPANSION"],
        "body": ["TACTICAL DEPLOYMENT CALLED", "AN URGENT TASK AFTER A",
                 "NUCLEAR FACILITY VISIT"],
    },
    {
        "tag": "SOUTH KOREA - ECONOMY",
        "color": TEAL,
        "icon": icon_chart,
        "headline": ["KOREA RATE UP TO", "3.25% ON CHIP BOOM"],
        "body": ["CENTRAL BANK HIKE OF 25BP", "2027 GROWTH FORECAST ALSO",
                 "LIFTED TO 4.1% - SEOUL"],
    },
]


def draw_masthead():
    """Navy band with the paper's name and a red date badge."""
    fill_rect(0, 0, WIDTH, 118, NAVY)
    draw_text(28, 20, "THE WORLD IN ONE DAY", 6, CARD)
    draw_text(30, 76, "ONE PICTURE OF THE DAY'S NEWS", 2, GOLD)
    fill_rect(764, 14, 232, 90, RED)
    draw_centered(880, 26, "THURSDAY", 3, CARD)
    draw_centered(880, 56, "26 NOV 2026", 3, CARD)
    fill_rect(0, 118, WIDTH, 8, RED)


def draw_lead():
    """The dominant lead block: the new US tariff proposal."""
    fill_rect(16, 138, 992, 282, CARD)
    frame_rect(16, 138, 992, 282, INK, 3)
    fill_rect(32, 154, 252, 28, RED)
    draw_text(44, 161, "LEAD - TRADE WAR", 2, CARD)
    draw_text(32, 198, "US PROPOSES NEW", 6, INK)
    draw_text(32, 254, "TARIFFS ON 14", 6, INK)
    draw_text(32, 310, "ECONOMIES", 6, RED)
    draw_text(32, 372, "WASHINGTON CITES EXCESS FACTORY CAPACITY.", 2, INK)
    draw_text(32, 394, "EXTRA 20% ON CHINA - MARKETS SLIDE.", 2, GRAY)
    # Oversized gold "14" emblem on the right of the lead block.
    fill_circle(872, 268, 104, GOLD)
    ring_circle(872, 268, 104, INK, 4)
    draw_centered(872, 202, "14", 13, INK)
    draw_centered(872, 316, "ECONOMIES", 2, INK)
    draw_centered(872, 338, "TARGETED", 2, INK)


def draw_card(x, y, story):
    """One secondary story card, 488x156, with tag, icon and text."""
    w, h = 488, 156
    fill_rect(x, y, w, h, CARD)
    frame_rect(x, y, w, h, INK, 2)
    fill_rect(x, y, w, 8, story["color"])
    draw_text(x + 16, y + 18, story["tag"], 2, story["color"])
    story["icon"](x + w - 60, y + 14, story["color"])
    yy = y + 44
    for line in story["headline"]:
        draw_text(x + 16, yy, line, 3, INK)
        yy += 24
    yy += 2
    for line in story["body"]:
        draw_text(x + 16, yy, line, 2, GRAY)
        yy += 18


def draw_grid():
    """Six story cards in two columns and three rows."""
    xs = (16, 520)
    ys = (436, 604, 772)
    idx = 0
    for row_y in ys:
        for col_x in xs:
            draw_card(col_x, row_y, STORIES[idx])
            idx += 1


def draw_footer():
    """Dark strip with the day's lighter closing story and sources."""
    fill_rect(0, 944, WIDTH, 80, NAVY)
    fill_rect(0, 944, WIDTH, 6, GOLD)
    draw_text(28, 958, "ALSO TODAY - THANKSGIVING IN NEW YORK:", 2, GOLD)
    draw_text(28, 980, "100TH MACY'S PARADE MOVED TO SATURDAY - FIRST "
                       "WEATHER POSTPONEMENT EVER", 2, CARD)
    draw_text(28, 1002, "SOURCES: REUTERS - CNN - WSJ - BANK OF KOREA - "
                        "EGYPT HEALTH MINISTRY", 1, PALE)


def build_image():
    """Paint the whole front page onto the canvas."""
    fill_rect(0, 0, WIDTH, HEIGHT, PAPER)
    draw_masthead()
    draw_lead()
    draw_grid()
    draw_footer()

# ------------------------------------------------------------ PNG output


def _chunk(tag, payload):
    """One PNG chunk with its CRC32 checksum."""
    return (struct.pack(">I", len(payload)) + tag + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))


def encode_png():
    """Encode the canvas as PNG bytes: filter 0 rows, zlib level 9."""
    raw = bytearray()
    stride = WIDTH * 3
    for yy in range(HEIGHT):
        raw.append(0)
        start = yy * stride
        raw.extend(_canvas[start:start + stride])
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def main():
    """Draw the page and write entry.png to the output directory."""
    build_image()
    data = encode_png()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output"
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            out_dir = "output"
            os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote", path, len(data), "bytes")


if __name__ == "__main__":
    main()
