#!/usr/bin/env python3
"""Deny Everything: an editorial cartoon drawn in pure Python.

A golden retriever sits proudly in the middle of a sofa cushion
that has well and truly exploded — white fluff everywhere, a tuft
on his head, one spring still boinging — wearing the unshakeable
calm of a dog who is certain nothing happened. No caption: the
burst seam, the drift of fluff, where he chose to sit, and that
sideways innocent face carry the whole joke.

The picture is rasterised with nothing but the standard library:
scanline spans for ellipses and polygons, thick lines stamped from
small discs, then a hand-rolled PNG encoder (zlib + struct).
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024
INK = (74, 48, 32)          # warm brown outline
WALL = (246, 231, 205)      # cream wall
WALL_LOW = (238, 216, 182)
FLOOR = (196, 141, 96)
RUG = (168, 74, 64)
RUG_RING = (222, 178, 120)
SOFA = (46, 116, 118)       # teal sofa
SOFA_DARK = (34, 92, 95)
SOFA_LIGHT = (72, 143, 144)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (226, 222, 210)
GOLD = (232, 170, 82)       # retriever coat
GOLD_DARK = (199, 132, 56)
CREAM = (250, 226, 182)
NOSE = (58, 40, 34)
PINK = (238, 150, 150)

pixels = bytearray(W * H * 3)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = y * W * 3
    pixels[row + x0 * 3: row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def outlined_ellipse(cx, cy, rx, ry, color, width=5):
    ellipse(cx, cy, rx + width, ry + width, INK)
    ellipse(cx, cy, rx, ry, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color)


def line(p1, p2, width, color):
    steps = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 3))
    for i in range(steps + 1):
        x = p1[0] + (p2[0] - p1[0]) * i / steps
        y = p1[1] + (p2[1] - p1[1]) * i / steps
        ellipse(x, y, width / 2, width / 2, color)


def polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        line(a, b, width, color)


def arc(cx, cy, rx, ry, start, end, width, color):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev, p, width, color)
        prev = p


def fluff_ball(cx, cy, r):
    """One cloud of cushion stuffing: shaded rim, bright top."""
    ellipse(cx, cy + r * 0.18, r, r * 0.82, FLUFF_SHADE)
    ellipse(cx - r * 0.45, cy, r * 0.62, r * 0.55, FLUFF)
    ellipse(cx + r * 0.45, cy, r * 0.62, r * 0.55, FLUFF)
    ellipse(cx, cy - r * 0.35, r * 0.7, r * 0.6, FLUFF)
    ellipse(cx, cy + r * 0.1, r * 0.85, r * 0.62, FLUFF)


def fluff_drift(cx, cy, scale):
    for dx, dy, r in [(-150, 26, 62), (-70, 6, 78), (20, -8, 92),
                      (105, 8, 76), (175, 30, 56), (-15, 34, 84),
                      (80, 40, 66), (-110, 44, 58)]:
        fluff_ball(cx + dx * scale, cy + dy * scale, r * scale)


def room():
    rect(0, 0, W - 1, 700, WALL)
    rect(0, 700, W - 1, H - 1, FLOOR)
    rect(0, 688, W - 1, 706, WALL_LOW)
    for x in range(60, W, 150):                    # floorboards
        line((x, 712), (x - 70, H), 4, (178, 124, 82))
    ellipse(512, 905, 470, 105, RUG_RING)          # rug
    ellipse(512, 905, 432, 90, RUG)
    ellipse(512, 905, 300, 58, (182, 90, 78))
    # crooked picture frame, knocked askew by the blast
    frame = [(96, 120), (300, 92), (322, 268), (118, 296)]
    polygon(frame, INK)
    polygon([(112, 132), (288, 108), (306, 254), (130, 278)], (214, 232, 230))
    ellipse(205, 190, 42, 42, (244, 197, 92))      # sun in the picture
    polygon([(118, 276), (200, 196), (262, 252), (306, 222), (308, 256),
             (132, 280)], (120, 168, 116))
    # wall clock, hands at the moment of the incident
    outlined_ellipse(838, 176, 74, 74, FLUFF, 6)
    for a in range(12):
        t = a * math.pi / 6
        line((838 + 58 * math.cos(t), 176 + 58 * math.sin(t)),
             (838 + 66 * math.cos(t), 176 + 66 * math.sin(t)), 5, INK)
    line((838, 176), (838, 128), 8, INK)
    line((838, 176), (878, 196), 8, INK)
    ellipse(838, 176, 8, 8, INK)


def sofa():
    # backrest
    outlined_ellipse(512, 470, 430, 215, SOFA, 6)
    rect(82, 470, 942, 700, SOFA)
    line((82, 470), (82, 700), 10, INK)
    line((942, 470), (942, 700), 10, INK)
    # back cushions: left intact, right behind the crime scene
    outlined_ellipse(300, 500, 168, 128, SOFA_LIGHT, 5)
    outlined_ellipse(712, 500, 168, 128, SOFA_LIGHT, 5)
    for cx in (300, 712):                          # tufting buttons
        for dx, dy in [(-70, -40), (0, -55), (70, -40), (-70, 35),
                       (0, 20), (70, 35)]:
            ellipse(cx + dx, 500 + dy, 9, 9, SOFA_DARK)
    # arms
    outlined_ellipse(118, 640, 78, 150, SOFA_DARK, 6)
    outlined_ellipse(906, 640, 78, 150, SOFA_DARK, 6)
    ellipse(118, 545, 66, 42, SOFA_LIGHT)
    ellipse(906, 545, 66, 42, SOFA_LIGHT)
    # seat base and the one surviving cushion
    rect(150, 690, 874, 800, SOFA_DARK)
    line((150, 800), (874, 800), 10, INK)
    outlined_ellipse(322, 688, 176, 52, SOFA_LIGHT, 5)
    # legs
    for x in (205, 795):
        polygon([(x, 800), (x + 42, 800), (x + 34, 862), (x + 8, 862)], INK)


def exploded_cushion():
    """The right seat cushion: a torn crater with fluff erupting."""
    outlined_ellipse(700, 692, 186, 56, (24, 66, 68), 5)   # crater
    # torn fabric flaps around the rim
    for pts in [[(545, 680), (600, 640), (615, 692)],
                [(640, 648), (700, 618), (712, 668)],
                [(760, 636), (825, 652), (800, 700)],
                [(838, 688), (886, 716), (828, 724)],
                [(560, 716), (612, 742), (566, 748)]]:
        polygon(pts, SOFA)
        polyline(pts + [pts[0]], 5, INK)
    fluff_drift(700, 668, 1.0)
    # one escaped spring, still boinging
    spring = [(772, 656), (808, 632), (780, 614), (816, 590),
              (788, 572), (822, 548)]
    polyline(spring, 7, (120, 124, 130))
    fluff_ball(832, 536, 30)


def dog():
    """The suspect, seated proudly in the crater, denying everything."""
    cx = 672
    # tail sweeping out of the fluff, tip wagging, fluff stuck to it
    arc(cx + 128, 668, 150, 66, -0.4, 1.15, 44, GOLD_DARK)
    arc(cx + 128, 668, 150, 66, -0.4, 1.15, 30, GOLD)
    fluff_ball(cx + 268, 612, 34)
    # haunches spread wide in the crater
    outlined_ellipse(cx - 118, 668, 86, 66, GOLD, 5)
    outlined_ellipse(cx + 118, 668, 86, 66, GOLD, 5)
    # body, chest out
    outlined_ellipse(cx, 548, 128, 152, GOLD, 6)
    ellipse(cx, 580, 82, 112, CREAM)               # chest bib
    for dy in (500, 548, 596):                     # chest fluff scallops
        arc(cx, dy, 58, 34, 0.25, math.pi - 0.25, 6, GOLD_DARK)
    # front legs planted straight, paws side by side: a good boy pose
    for dx in (-58, 58):
        outlined_ellipse(cx + dx, 668, 34, 78, GOLD, 5)
        outlined_ellipse(cx + dx, 738, 46, 26, CREAM, 5)
        for toe in (-16, 0, 16):
            line((cx + dx + toe, 726), (cx + dx + toe, 744), 5, GOLD_DARK)
    # head held high
    hy = 330
    outlined_ellipse(cx - 108, hy + 66, 46, 104, GOLD_DARK, 5)   # ears
    outlined_ellipse(cx + 108, hy + 66, 46, 104, GOLD_DARK, 5)
    outlined_ellipse(cx, hy, 118, 108, GOLD, 6)
    ellipse(cx, hy - 62, 74, 46, (240, 188, 104))  # forehead light
    # snout
    outlined_ellipse(cx, hy + 58, 62, 46, CREAM, 5)
    outlined_ellipse(cx, hy + 34, 27, 19, NOSE, 4)
    ellipse(cx - 9, hy + 28, 8, 5, (140, 112, 100))
    line((cx, hy + 52), (cx, hy + 70), 6, INK)     # mouth: a flat,
    arc(cx - 24, hy + 62, 24, 14, 0.15, 1.5, 6, INK)   # unbothered line
    arc(cx + 24, hy + 62, 24, 14, 1.65, 3.0, 6, INK)
    # eyes glancing sideways at the fluff — who, me?
    for dx in (-52, 52):
        outlined_ellipse(cx + dx, hy - 18, 21, 24, FLUFF, 4)
        ellipse(cx + dx + 10, hy - 14, 10, 12, NOSE)     # pupils aside
        ellipse(cx + dx + 13, hy - 19, 3.5, 4, FLUFF)
        arc(cx + dx, hy - 52, 26, 15, math.pi * 1.12, math.pi * 1.88,
            8, GOLD_DARK)                                # raised brows
    ellipse(cx - 88, hy + 44, 20, 13, PINK)        # innocent blush
    ellipse(cx + 88, hy + 44, 20, 13, PINK)
    fluff_ball(cx + 34, hy - 112, 40)              # evidence, on his head
    fluff_ball(cx - 96, hy + 128, 26)              # and on one ear


def fallout():
    """Fluff absolutely everywhere else, too."""
    for cx, cy, r in [(210, 640, 44), (150, 712, 52), (330, 742, 40),
                      (452, 700, 34), (905, 742, 48), (958, 640, 36),
                      (120, 470, 30), (420, 372, 26), (905, 420, 30),
                      (250, 852, 54), (520, 878, 62), (790, 856, 52),
                      (150, 905, 42), (905, 905, 46), (640, 812, 38)]:
        fluff_ball(cx, cy, r)
    # drifting single puffs still in the air
    for cx, cy, r in [(300, 300, 17), (470, 220, 13), (620, 150, 15),
                      (770, 262, 12), (180, 420, 12), (880, 330, 14),
                      (540, 320, 10), (390, 140, 11)]:
        fluff_ball(cx, cy, r)
    # a lone cushion button, rolled away from the scene
    outlined_ellipse(428, 828, 17, 17, SOFA_DARK, 4)
    for dx, dy in [(-6, -6), (6, -6), (-6, 6), (6, 6)]:
        ellipse(428 + dx, 828 + dy, 2.6, 2.6, INK)


def draw():
    room()
    sofa()
    exploded_cushion()
    dog()
    fluff_drift(672, 748, 0.85)   # foreground fluff spilling off the crater
    for dx in (-58, 58):          # paws planted on top of the evidence
        outlined_ellipse(672 + dx, 736, 46, 26, CREAM, 5)
        for toe in (-16, 0, 16):
            line((672 + dx + toe, 724), (672 + dx + toe, 742), 5, GOLD_DARK)
    fallout()


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += pixels[y * W * 3:(y + 1) * W * 3]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as handle:
            handle.write(data)
        os.chmod("/output/entry.png", 0o644)
    except OSError:
        pass
    print(f"drew the denial: {W}x{H} PNG, {len(data)} bytes")


if __name__ == "__main__":
    main()
    sys.exit(0)
