"""Tongue-Out Latte Heart — original programmatic illustration, stdlib only.

Renders at 2x supersampling with a small scanline rasterizer, box-downsamples
to 1024x1024, and writes a PNG with struct+zlib. No third-party imports, so
it runs in a bare grader environment.
"""
import math
import os
import random
import struct
import zlib

SS = 2
W = 1024 * SS
OUT = 1024
px = bytearray(W * W * 3)


def C(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def span(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    r, g, b, a = col
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    if a >= 255:
        px[i:i + n * 3] = bytes((r, g, b)) * n
    else:
        ia = 255 - a
        for k in range(i, i + n * 3, 3):
            px[k] = (r * a + px[k] * ia) // 255
            px[k + 1] = (g * a + px[k + 1] * ia) // 255
            px[k + 2] = (b * a + px[k + 2] * ia) // 255


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, x0 * SS, x1 * SS, col)


def rrect(x0, y0, x1, y1, rad, col, outline=None, width=0):
    if outline is not None:
        rrect(x0, y0, x1, y1, rad, outline)
        rrect(x0 + width, y0 + width, x1 - width, y1 - width,
              max(0, rad - width), col)
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        dy = min(y - y0, y1 - y)
        inset = 0.0
        if dy < rad:
            inset = rad - math.sqrt(max(0.0, rad * rad - (rad - dy) ** 2))
        span(yy, (x0 + inset) * SS, (x1 - inset) * SS, col)


def ellipse(x0, y0, x1, y1, col, outline=None, width=0):
    if outline is not None:
        ellipse(x0, y0, x1, y1, outline)
        ellipse(x0 + width, y0 + width, x1 - width, y1 - width, col)
        return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, col)


def polygon(pts, col, outline=None):
    if outline is not None:
        polygon(pts, outline)
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        inner = [(cx + (x - cx) * 0.985, cy + (y - cy) * 0.985)
                 for x, y in pts]
        polygon(inner, col)
        return
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * SS, xs[i + 1] * SS, col)


def line(x1, y1, x2, y2, col, width=1):
    r = width / 2
    lo_x, hi_x = min(x1, x2) - r - 1, max(x1, x2) + r + 1
    lo_y, hi_y = min(y1, y2) - r - 1, max(y1, y2) + r + 1
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int(lo_y * SS), int(hi_y * SS) + 1):
        y = yy / SS
        # x-range of the capsule on this scanline, sampled coarsely then filled
        xa = xb = None
        steps = max(2, int((hi_x - lo_x) * SS))
        for s in range(steps + 1):
            x = lo_x + (hi_x - lo_x) * s / steps
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx = x - (x1 + t * dx)
            ddy = y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                if xa is None:
                    xa = x
                xb = x
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def polyline(pts, col, width=1):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], col, width)


def arc(x0, y0, x1, y1, start, end, col, width=1):
    """PIL-style arc: degrees from 3 o'clock, clockwise, width grows inward."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    irx, iry = max(1.0, rx - width), max(1.0, ry - width)
    sweep = (end - start) % 360 or 360
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        xa = xb = None
        steps = max(2, int((x1 - x0) * SS))
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s / steps
            ox, oy = (x - cx) / rx, (y - cy) / ry
            ix, iy = (x - cx) / irx, (y - cy) / iry
            ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
            inside = (ox * ox + oy * oy <= 1 and ix * ix + iy * iy >= 1
                      and (ang - start) % 360 <= sweep)
            if inside:
                if xa is None:
                    xa = x
                xb = x
            elif xa is not None:
                span(yy, xa * SS, xb * SS, col)
                xa = xb = None
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def write_png(path):
    raw = bytearray()
    for y in range(OUT):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2)
            raw.append((px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2)
            raw.append((px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    random.seed(7)
    rect(0, 0, 1024, 1024, C("#f7e3c3"))
    # cafe wall, window, lamps, shelves
    rect(0, 0, 1024, 700, C("#ffe9c9"))
    rrect(60, 70, 430, 470, 40, C("#bfe3e0"), outline=C("#7a4a2b"), width=14)
    line(245, 70, 245, 470, C("#7a4a2b"), 10)
    line(60, 270, 430, 270, C("#7a4a2b"), 10)
    ellipse(120, 110, 210, 200, C("#fff3a6"))
    for x in (620, 820):
        line(x, 0, x, 110, C("#5b3a24"), 6)
        polygon([(x - 70, 190), (x + 70, 190), (x + 35, 105), (x - 35, 105)],
                C("#2f6f6a"))
        ellipse(x - 28, 175, x + 28, 225, (255, 214, 120, 220))
    rrect(590, 300, 970, 470, 24, C("#3d2b23"))
    for i, y in enumerate((340, 385, 430)):
        rrect(625, y, 900 - i * 55, y + 16, 8, C("#f4d8a8"))
    # counter
    rect(0, 720, 1024, 1024, C("#8a5632"))
    rect(0, 700, 1024, 745, C("#5f3a22"))
    for x in range(0, 1024, 128):
        line(x, 745, x, 1024, C("#744628"), 5)
    # Shiba body + apron (behind counter)
    ellipse(300, 430, 700, 800, C("#d98a3d"))
    polygon([(390, 560), (610, 560), (660, 760), (340, 760)], C("#2f6f6a"))
    rect(390, 540, 610, 590, C("#245a56"))
    ellipse(455, 640, 545, 720, C("#f7e3c3"))  # apron pocket badge
    ellipse(485, 660, 515, 695, C("#8a5632"))
    # ears
    polygon([(330, 300), (380, 120), (480, 240)], C("#c9742e"),
            outline=C("#7a4a2b"))
    polygon([(670, 300), (620, 120), (520, 240)], C("#c9742e"),
            outline=C("#7a4a2b"))
    polygon([(365, 270), (395, 175), (450, 240)], C("#f2b8a0"))
    polygon([(635, 270), (605, 175), (550, 240)], C("#f2b8a0"))
    # head
    ellipse(300, 190, 700, 590, C("#e39a4a"))
    ellipse(360, 360, 640, 590, C("#fff1dc"))  # cream cheeks/muzzle
    ellipse(430, 430, 570, 560, C("#fff8ec"))
    # focused eyes looking down-right, brows, nose, tongue of concentration
    for cx in (425, 575):
        ellipse(cx - 42, 350, cx + 42, 425, C("#2b1c14"))
        ellipse(cx + 8, 375, cx + 30, 400, (255, 255, 255, 255))
        arc(cx - 55, 300, cx + 55, 370, 200, 340, C("#7a4a2b"), 11)
    ellipse(465, 465, 535, 515, C("#2b1c14"))
    arc(450, 490, 550, 565, 15, 165, C("#7a4a2b"), 8)
    rrect(540, 525, 590, 585, 20, C("#f28ba8"), outline=C("#c95f7d"), width=4)
    for cx in (365, 635):
        ellipse(cx - 45, 445, cx + 45, 500, (244, 150, 130, 130))
    # left paw steadying saucer, right paw + pitcher pouring
    ellipse(250, 690, 390, 790, C("#e39a4a"), outline=C("#b96f2c"), width=5)
    # cup foreground right-center
    ellipse(470, 800, 820, 875, C("#e8e2d6"))  # saucer
    rrect(520, 720, 780, 855, 45, C("#ffffff"), outline=C("#cbb99f"), width=6)
    arc(740, 745, 845, 835, -75, 85, C("#ffffff"), 28)
    ellipse(535, 725, 765, 790, C("#b97845"))  # coffee surface
    # latte art heart + rosetta leaves
    ellipse(600, 735, 650, 775, C("#fff3dc"))
    ellipse(650, 735, 700, 775, C("#fff3dc"))
    polygon([(605, 760), (695, 760), (650, 800)], C("#fff3dc"))
    # right arm connecting body to the gripping paw (pitcher drawn over it)
    ellipse(600, 590, 855, 690, C("#e39a4a"), outline=C("#b96f2c"), width=5)
    # steam curls rising from the cup, drawn before the pitcher
    for x in (568, 608):
        pts = [(x + 14 * math.sin(t / 14), 712 - t) for t in range(0, 88, 6)]
        polyline(pts, (255, 255, 255, 205), 9)
    # pastry plate filling the empty counter foreground
    ellipse(105, 862, 350, 942, C("#e8e2d6"))
    ellipse(140, 798, 315, 918, C("#e0a458"))
    ellipse(158, 812, 297, 904, C("#f28ba8"))
    ellipse(205, 842, 250, 876, C("#e8e2d6"))
    for _ in range(22):
        x, y = random.randint(175, 280), random.randint(828, 892)
        if 198 < x < 258 and 835 < y < 884:
            continue
        line(x, y, x + 11, y + 4,
             random.choice([C("#fff3dc"), C("#7fc8e8"), C("#f2b544")]), 5)
    # pitcher tilted above cup, paw gripping
    polygon([(700, 500), (860, 545), (815, 690), (675, 640)], C("#c9d4d8"),
            outline=C("#7d929c"))
    line(702, 503, 858, 548, C("#eef4f6"), 15)  # pitcher rim/opening
    polygon([(675, 640), (620, 665), (700, 690)], C("#aebfc6"))  # spout
    arc(790, 530, 905, 660, -80, 95, C("#7d929c"), 20)
    ellipse(790, 585, 900, 685, C("#e39a4a"), outline=C("#b96f2c"), width=5)
    for i in range(3):
        arc(815 + i * 24, 610, 850 + i * 24, 665, 0, 180, C("#b96f2c"), 5)
    # milk stream spout -> heart
    line(635, 670, 650, 745, C("#fff8ec"), 13)
    ellipse(638, 735, 662, 758, C("#fff8ec"))
    # concentration sweat drop, beans + sparkles
    polygon([(655, 300), (680, 345), (630, 345)], C("#7fc8e8"))
    ellipse(630, 330, 680, 375, C("#7fc8e8"))
    for _ in range(26):
        x, y = random.randint(40, 980), random.randint(900, 990)
        ellipse(x, y, x + 26, y + 17, C("#5b3a24"))
        arc(x, y, x + 26, y + 17, 20, 160, C("#2e1d12"), 3)
    for x, y in [(250, 600), (900, 250), (150, 560), (930, 720)]:
        polygon([(x, y - 28), (x + 8, y - 8), (x + 28, y), (x + 8, y + 8),
                 (x, y + 28), (x - 8, y + 8), (x - 28, y), (x - 8, y - 8)],
                C("#f2b544"))
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
