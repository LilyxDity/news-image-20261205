#!/usr/bin/env python3
"""
THE WORLD TODAY - Saturday 5 December 2026
Programmatic front page for make.fun news-image-20261205.

Draws a bold 3-panel newspaper front page with PIL vector shapes only
(no external images). Rendered at 2048x2048 and downscaled to 1024x1024
for smooth edges. Fully deterministic: fixed seed, no timestamps,
PNG saved without metadata chunks.

Usage: python3 render.py [output.png]
"""

import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --------------------------------------------------------------------------
# Canvas / scale. All layout numbers below are in "page" units (1024 wide);
# S multiplies them up to the 2048 render surface.
# --------------------------------------------------------------------------
S = 2
W = 1024 * S
H = 1024 * S

random.seed(20261205)

# --------------------------------------------------------------------------
# Fonts (Noto family ships with the system; DejaVu is the fallback)
# --------------------------------------------------------------------------
F_SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
F_COND_BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBlack.ttf"
F_COND_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
F_SANS_BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
F_DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size_page):
    return ImageFont.truetype(path, int(round(size_page * S)))


def text_w(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def fit_font(draw, text, path, max_w_page, start_page, min_page=10):
    """Largest font size (page units) whose text fits max_w_page."""
    size = start_page
    while size > min_page:
        fnt = font(path, size)
        if text_w(draw, text, fnt) <= max_w_page * S:
            return fnt, size
        size -= 2
    return font(path, min_page), min_page


def center_text(draw, cx, cy, text, fnt, fill, stroke_w=0, stroke_fill=None):
    draw.text((cx * S, cy * S), text, font=fnt, fill=fill, anchor="mm",
              stroke_width=int(stroke_w * S), stroke_fill=stroke_fill)


def wrap_lines(draw, text, fnt, max_w_page):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, fnt) <= max_w_page * S or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
PAPER = (246, 241, 230)
INK = (18, 18, 20)
RED = (200, 30, 32)
DARK_RED = (140, 18, 24)
GOLD = (255, 193, 60)
ORANGE = (247, 147, 26)
NAVY_TOP = (9, 22, 52)
NAVY_BOT = (18, 42, 92)


def vgrad(draw, x0, y0, x1, y1, top, bot):
    """Vertical gradient, coordinates in page units."""
    steps = max(2, int((y1 - y0) * S))
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        y = y0 * S + i
        draw.line([(x0 * S, y), (x1 * S, y)], fill=c)


def glow_layer(size_wh):
    return Image.new("RGBA", size_wh, (0, 0, 0, 0))


# --------------------------------------------------------------------------
# Scene A - cracked Bitcoin over a plunging chart
# --------------------------------------------------------------------------
def scene_bitcoin(img, draw, x0, y0, x1, y1):
    vgrad(draw, x0, y0, x1, y1, NAVY_TOP, NAVY_BOT)
    pw, ph = x1 - x0, y1 - y0

    # faint chart grid
    grid = (70, 110, 190)
    for gx in range(1, 6):
        x = x0 + pw * gx / 6
        draw.line([(x * S, y0 * S), (x * S, y1 * S)], fill=grid, width=max(1, S // 2))
    for gy in range(1, 6):
        y = y0 + ph * gy / 6
        draw.line([(x0 * S, y * S), (x1 * S, y * S)], fill=grid, width=max(1, S // 2))

    # plunging red line: high left, cliff, jagged fall to bottom right
    pts_rel = [(0.02, 0.16), (0.16, 0.20), (0.28, 0.14), (0.40, 0.30),
               (0.50, 0.26), (0.60, 0.48), (0.68, 0.44), (0.78, 0.66),
               (0.86, 0.62), (0.98, 0.86)]
    pts = [((x0 + pw * a) * S, (y0 + ph * b) * S) for a, b in pts_rel]

    # soft red glow under the line (separate layer, blurred, composited)
    gl = glow_layer(img.size)
    gd = ImageDraw.Draw(gl)
    gd.line(pts, fill=(255, 40, 40, 160), width=26 * S, joint="curve")
    gl = gl.filter(ImageFilter.GaussianBlur(10 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    # area fill below the line
    area = pts + [((x1) * S, y1 * S), (x0 * S, y1 * S)]
    overlay = glow_layer(img.size)
    od = ImageDraw.Draw(overlay)
    od.polygon(area, fill=(200, 30, 32, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    draw.line(pts, fill=(255, 60, 55), width=7 * S, joint="curve")
    for px, py in pts[::2]:
        r = 5 * S
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(255, 120, 110))

    # arrow head at the end of the fall
    ax, ay = pts[-1]
    draw.polygon([(ax, ay), (ax - 26 * S, ay - 4 * S), (ax - 6 * S, ay - 22 * S)],
                 fill=(255, 60, 55))

    # ---- cracked coin, big and centre-left ----
    cx, cy = x0 + pw * 0.37, y0 + ph * 0.44
    r = pw * 0.265
    # drop shadow
    sh = glow_layer(img.size)
    sd = ImageDraw.Draw(sh)
    sd.ellipse([(cx - r) * S, (cy - r + 10) * S, (cx + r) * S, (cy + r + 10) * S],
               fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(8 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    # coin body: layered discs for a minted-metal feel
    draw.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                 fill=(214, 116, 10))
    r2 = r * 0.92
    draw.ellipse([(cx - r2) * S, (cy - r2) * S, (cx + r2) * S, (cy + r2) * S],
                 fill=ORANGE)
    r3 = r * 0.78
    draw.ellipse([(cx - r3) * S, (cy - r3) * S, (cx + r3) * S, (cy + r3) * S],
                 fill=(255, 170, 45), outline=(255, 214, 120), width=3 * S)

    # bitcoin B with the double vertical stroke, drawn by hand
    bf, _ = fit_font(draw, "B", F_DEJAVU_BOLD, r * 1.05, 150)
    center_text(draw, cx, cy + 2, "B", bf, (255, 255, 255))
    bw = text_w(draw, "B", bf) / S
    bar_h = r * 1.28
    for off in (-bw * 0.16, bw * 0.10):
        bx = cx + off
        draw.rectangle([(bx - 3.2) * S, (cy - bar_h / 2) * S,
                        (bx + 3.2) * S, (cy + bar_h / 2) * S], fill=(255, 255, 255))

    # crack: jagged dark fault across the coin plus two branch cracks
    crack_rel = [(-0.95, -0.55), (-0.55, -0.28), (-0.30, -0.44), (-0.05, -0.10),
                 (0.12, 0.16), (0.34, 0.08), (0.58, 0.34), (0.92, 0.55)]
    crack = [((cx + r * a) * S, (cy + r * b) * S) for a, b in crack_rel]
    draw.line(crack, fill=(70, 32, 4), width=6 * S, joint="curve")
    draw.line([(c[0] + 2 * S, c[1] + 3 * S) for c in crack],
              fill=(255, 220, 150), width=2 * S, joint="curve")
    branch1 = [((cx + r * a) * S, (cy + r * b) * S)
               for a, b in [(0.12, 0.16), (0.02, 0.44), (0.16, 0.70)]]
    branch2 = [((cx + r * a) * S, (cy + r * b) * S)
               for a, b in [(-0.30, -0.44), (-0.44, -0.68), (-0.36, -0.90)]]
    draw.line(branch1, fill=(70, 32, 4), width=4 * S, joint="curve")
    draw.line(branch2, fill=(70, 32, 4), width=4 * S, joint="curve")

    # fear badge, top right of the panel
    bx0, by0, bx1, by1 = x1 - 118, y0 + 14, x1 - 12, y0 + 66
    draw.rounded_rectangle([bx0 * S, by0 * S, bx1 * S, by1 * S], radius=8 * S,
                           fill=RED)
    bf2, _ = fit_font(draw, "-14%", F_COND_BLACK, 96, 34)
    center_text(draw, (bx0 + bx1) / 2, (by0 + by1) / 2 + 1, "-14%", bf2, (255, 255, 255))
    return draw


# --------------------------------------------------------------------------
# Scene B - missile strike on a Kyiv mall at dusk
# --------------------------------------------------------------------------
def scene_kyiv(img, draw, x0, y0, x1, y1):
    vgrad(draw, x0, y0, x1, y1, (38, 20, 58), (196, 84, 32))
    pw, ph = x1 - x0, y1 - y0
    horizon = y0 + ph * 0.78

    # low sun glow
    gl = glow_layer(img.size)
    gd = ImageDraw.Draw(gl)
    sx, sy = x0 + pw * 0.72, y0 + ph * 0.55
    gd.ellipse([(sx - 90) * S, (sy - 90) * S, (sx + 90) * S, (sy + 90) * S],
               fill=(255, 150, 60, 120))
    gl = gl.filter(ImageFilter.GaussianBlur(22 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    # skyline silhouettes with lit windows (seeded, deterministic)
    rng = random.Random(77)
    bx = x0 + 4
    while bx < x1 - 20:
        bw = rng.uniform(24, 46)
        bh = rng.uniform(ph * 0.22, ph * 0.46)
        top = horizon - bh
        draw.rectangle([bx * S, top * S, (bx + bw) * S, horizon * S], fill=(24, 16, 34))
        # tidy window grid, only some lit
        wy = top + 7
        while wy < horizon - 9:
            wx = bx + 5
            while wx < bx + bw - 7:
                if rng.random() < 0.42:
                    draw.rectangle([wx * S, wy * S, (wx + 4) * S, (wy + 5.5) * S],
                                   fill=(255, 205, 110))
                wx += 9
            wy += 11
        bx += bw + rng.uniform(2, 7)

    # the mall: wide block in the foreground with a glass front
    mx0, mx1 = x0 + pw * 0.10, x0 + pw * 0.92
    my0, my1 = y0 + ph * 0.58, y1 - 6
    draw.rectangle([mx0 * S, my0 * S, mx1 * S, my1 * S], fill=(52, 40, 52))
    draw.rectangle([mx0 * S, my0 * S, mx1 * S, (my0 + 16) * S], fill=(30, 22, 34))
    # glass panes: dusk blue with a few warm-lit ones
    cols = 8
    rng3 = random.Random(31)
    for i in range(cols):
        px0 = mx0 + (mx1 - mx0) * i / cols + 4
        px1 = mx0 + (mx1 - mx0) * (i + 1) / cols - 4
        pane = (255, 190, 100) if rng3.random() < 0.3 else (96, 128, 168)
        draw.rectangle([px0 * S, (my0 + 26) * S, px1 * S, (my1 - 12) * S],
                       fill=pane)
        draw.line([(px0 * S, (my0 + 26) * S), (px1 * S, (my1 - 12) * S)],
                  fill=(190, 214, 238), width=2 * S)
    sf, _ = fit_font(draw, "MALL", F_COND_BLACK, 90, 26)
    draw.text(((mx0 + 14) * S, (my0 + 9) * S), "MALL", font=sf, fill=GOLD, anchor="lm")

    # missile arc: dotted smoke trail from top-left down to the mall roof
    ix, iy = mx0 + (mx1 - mx0) * 0.62, my0 + 4
    start = (x0 + pw * 0.06, y0 + ph * 0.06)
    ctrl = (x0 + pw * 0.55, y0 + ph * 0.02)
    trail = []
    for i in range(41):
        t = i / 40
        px = (1 - t) ** 2 * start[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * ix
        py = (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * iy
        trail.append((px, py))
    # smoke trail behind the missile only (the missile is still inbound)
    m_idx = 25
    for i, (px, py) in enumerate(trail[:m_idx:2]):
        rr = 2.5 + i * 0.75
        draw.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S],
                     fill=(232, 226, 220))
    # missile body mid-arc, angled along the trail, big enough to read
    ang = math.radians(52)
    mx, my = trail[m_idx]
    L, Wd = 72, 15
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    nose = (mx + ux * L / 2, my + uy * L / 2)
    tail = (mx - ux * L / 2, my - uy * L / 2)
    body = [(tail[0] + vx * Wd / 2, tail[1] + vy * Wd / 2),
            (nose[0] - ux * 10 + vx * Wd / 2, nose[1] - uy * 10 + vy * Wd / 2),
            nose,
            (nose[0] - ux * 10 - vx * Wd / 2, nose[1] - uy * 10 - vy * Wd / 2),
            (tail[0] - vx * Wd / 2, tail[1] - vy * Wd / 2)]
    draw.polygon([(a * S, b * S) for a, b in body], fill=(228, 228, 232),
                 outline=(90, 90, 100))
    fin = [(tail[0], tail[1]),
           (tail[0] - ux * 14 + vx * 14, tail[1] - uy * 14 + vy * 14),
           (tail[0] + vx * 4, tail[1] + vy * 4)]
    draw.polygon([(a * S, b * S) for a, b in fin], fill=RED)
    flame = [(tail[0] - vx * 5, tail[1] - vy * 5),
             (tail[0] - ux * 30, tail[1] - uy * 30),
             (tail[0] + vx * 5, tail[1] + vy * 5)]
    draw.polygon([(a * S, b * S) for a, b in flame], fill=(255, 150, 40))

    # explosion starburst at the roof
    gl = glow_layer(img.size)
    gd = ImageDraw.Draw(gl)
    gd.ellipse([(ix - 85) * S, (iy - 85) * S, (ix + 85) * S, (iy + 85) * S],
               fill=(255, 170, 50, 170))
    gl = gl.filter(ImageFilter.GaussianBlur(14 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)
    # dark smoke puff behind the blast so the core does not read as a sun
    draw.ellipse([(ix - 44) * S, (iy - 52) * S, (ix + 40) * S, (iy + 6) * S],
                 fill=(44, 36, 40))
    star = []
    rng4 = random.Random(8)
    for i in range(24):
        a = math.pi * i / 12
        rr = rng4.uniform(40, 64) if i % 2 == 0 else rng4.uniform(15, 27)
        star.append(((ix + rr * math.cos(a)) * S, (iy + rr * math.sin(a) * 0.72) * S))
    draw.polygon(star, fill=(232, 84, 16))
    draw.ellipse([(ix - 17) * S, (iy - 13) * S, (ix + 17) * S, (iy + 13) * S],
                 fill=(255, 190, 80))
    draw.ellipse([(ix - 8) * S, (iy - 6) * S, (ix + 8) * S, (iy + 6) * S],
                 fill=(255, 250, 225))

    # smoke plume rising from the strike
    smoke = glow_layer(img.size)
    smd = ImageDraw.Draw(smoke)
    rng2 = random.Random(41)
    for i in range(16):
        t = i / 15
        px = ix + t * 46 + rng2.uniform(-8, 8)
        py = iy - 26 - t * ph * 0.34
        rr = 16 + t * 30
        smd.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S],
                    fill=(60, 55, 60, 120))
    smoke = smoke.filter(ImageFilter.GaussianBlur(7 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), smoke).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)
    return draw


# --------------------------------------------------------------------------
# Scene C - tunnel mouth with flames pouring out
# --------------------------------------------------------------------------
def scene_tunnel(img, draw, x0, y0, x1, y1):
    vgrad(draw, x0, y0, x1, y1, (16, 14, 20), (38, 30, 30))
    pw, ph = x1 - x0, y1 - y0

    # rock face
    rock = [(x0, y1), (x0, y0 + ph * 0.30), (x0 + pw * 0.18, y0 + ph * 0.14),
            (x0 + pw * 0.5, y0 + ph * 0.06), (x0 + pw * 0.82, y0 + ph * 0.14),
            (x1, y0 + ph * 0.30), (x1, y1)]
    draw.polygon([(a * S, b * S) for a, b in rock], fill=(74, 66, 62))
    rng = random.Random(9)
    for _ in range(26):
        px = rng.uniform(x0 + 8, x1 - 8)
        py = rng.uniform(y0 + ph * 0.10, y1 - 30)
        rr = rng.uniform(4, 12)
        draw.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S],
                     fill=(60, 54, 50))

    # tunnel arch: stone rim, then black mouth (base lifted so the road shows)
    cx = x0 + pw / 2
    base = y1 - ph * 0.17
    aw, ah = pw * 0.68, ph * 0.62
    top = base - ah
    draw.pieslice([(cx - aw / 2) * S, top * S, (cx + aw / 2) * S, (top + aw) * S],
                  180, 360, fill=(128, 118, 108))
    draw.rectangle([(cx - aw / 2) * S, (top + aw / 2) * S, (cx + aw / 2) * S, base * S],
                   fill=(128, 118, 108))
    iw, ih = aw * 0.82, ah * 0.88
    itop = base - ih
    draw.pieslice([(cx - iw / 2) * S, itop * S, (cx + iw / 2) * S, (itop + iw) * S],
                  180, 360, fill=(8, 6, 6))
    draw.rectangle([(cx - iw / 2) * S, (itop + iw / 2) * S, (cx + iw / 2) * S, base * S],
                   fill=(8, 6, 6))

    # road spilling toward the viewer
    road = [(cx - iw * 0.34, base), (cx + iw * 0.34, base),
            (cx + pw * 0.48, y1), (cx - pw * 0.48, y1)]
    draw.polygon([(a * S, b * S) for a, b in road], fill=(72, 72, 82))
    draw.line([(road[0][0] * S, road[0][1] * S), (road[3][0] * S, road[3][1] * S)],
              fill=(200, 200, 205), width=3 * S)
    draw.line([(road[1][0] * S, road[1][1] * S), (road[2][0] * S, road[2][1] * S)],
              fill=(200, 200, 205), width=3 * S)
    for i, t in enumerate((0.10, 0.42, 0.74)):
        wy = base + (y1 - base) * t
        ww = 3 + i * 2.4
        draw.rectangle([(cx - ww) * S, wy * S, (cx + ww) * S, (wy + 5 + i * 3.4) * S],
                       fill=(240, 230, 180))

    # flames: many irregular tongues pouring from the mouth
    def tongue(cx_f, base_y, height, width, colour, phase):
        pts = []
        steps = 14
        for i in range(steps + 1):
            t = i / steps
            wob = math.sin(t * 7.0 + phase) * width * 0.16 * t
            lean = math.sin(phase) * width * 0.35 * t * t
            px = cx_f - width / 2 * (1 - t * 0.82) + wob + lean
            py = base_y - height * t
            pts.append((px, py))
        for i in range(steps, -1, -1):
            t = i / steps
            wob = math.sin(t * 7.0 + phase + 1.1) * width * 0.16 * t
            lean = math.sin(phase) * width * 0.35 * t * t
            px = cx_f + width / 2 * (1 - t * 0.82) + wob + lean
            py = base_y - height * t
            pts.append((px, py))
        draw.polygon([(a * S, b * S) for a, b in pts], fill=colour)

    gl = glow_layer(img.size)
    gd = ImageDraw.Draw(gl)
    gd.ellipse([(cx - iw * 0.58) * S, (base - ih * 0.80) * S,
                (cx + iw * 0.58) * S, (base + 12) * S], fill=(255, 120, 30, 160))
    gl = gl.filter(ImageFilter.GaussianBlur(16 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    rngf = random.Random(17)
    # back layer: tall deep-orange tongues across the mouth
    for i in range(7):
        fx = cx - iw * 0.36 + iw * 0.72 * i / 6
        tongue(fx, base + 2, ih * rngf.uniform(0.55, 0.82), iw * 0.20,
               (214, 70, 12), rngf.uniform(0, 6.28))
    # mid layer: brighter, shorter
    for i in range(6):
        fx = cx - iw * 0.30 + iw * 0.60 * i / 5
        tongue(fx, base + 2, ih * rngf.uniform(0.38, 0.60), iw * 0.17,
               (255, 140, 26), rngf.uniform(0, 6.28))
    # core: pale yellow tongues low in the mouth
    for i in range(5):
        fx = cx - iw * 0.22 + iw * 0.44 * i / 4
        tongue(fx, base + 2, ih * rngf.uniform(0.24, 0.40), iw * 0.15,
               (255, 208, 100), rngf.uniform(0, 6.28))
    # flame spill licking across the road at the mouth
    for i in range(6):
        fx = cx - iw * 0.38 + iw * 0.76 * i / 5
        tongue(fx, base + 12, ih * rngf.uniform(0.10, 0.20), iw * 0.18,
               (255, 150, 40), rngf.uniform(0, 6.28))

    # burning truck silhouette in front of the fire, low in the mouth
    tw, th = iw * 0.56, ih * 0.26
    tx0, ty1 = cx - tw / 2, base + 2
    draw.rectangle([tx0 * S, (ty1 - th) * S, (tx0 + tw * 0.70) * S, ty1 * S],
                   fill=(16, 14, 16))
    draw.rectangle([(tx0 + tw * 0.72) * S, (ty1 - th * 0.72) * S,
                    (tx0 + tw) * S, ty1 * S], fill=(16, 14, 16))
    for wx in (tx0 + tw * 0.14, tx0 + tw * 0.56, tx0 + tw * 0.86):
        draw.ellipse([(wx - 7) * S, (ty1 - 7) * S, (wx + 7) * S, (ty1 + 7) * S],
                     fill=(16, 14, 16))
    # flames licking over the truck roof
    tongue(tx0 + tw * 0.30, ty1 - th + 6, ih * 0.30, iw * 0.16, (255, 160, 40), 2.2)
    tongue(tx0 + tw * 0.58, ty1 - th + 6, ih * 0.22, iw * 0.13, (255, 200, 90), 4.1)

    # smoke rolling up over the rock face (light enough to read on dark rock)
    smoke = glow_layer(img.size)
    smd = ImageDraw.Draw(smoke)
    rng2 = random.Random(23)
    for i in range(26):
        t = i / 25
        px = cx + (t - 0.5) * pw * 0.40 + rng2.uniform(-14, 14)
        py = itop + 18 - t * ph * 0.30
        rr = 13 + t * 26
        smd.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S],
                    fill=(112, 108, 112, 105))
    smoke = smoke.filter(ImageFilter.GaussianBlur(5 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), smoke).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    # sparks
    rng3 = random.Random(5)
    for _ in range(30):
        px = cx + rng3.uniform(-iw * 0.4, iw * 0.4)
        py = base - rng3.uniform(0, ih * 0.85)
        rr = rng3.uniform(1.4, 3.0)
        draw.ellipse([(px - rr) * S, (py - rr) * S, (px + rr) * S, (py + rr) * S],
                     fill=(255, 200, 90))
    return draw


# --------------------------------------------------------------------------
# Panel assembly: scene on top, kicker + headline + subline below
# --------------------------------------------------------------------------
def panel(img, draw, x0, y0, x1, y1, scene_fn, kicker, kicker_bg,
          headline_lines, red_line_idx, subline, factline):
    pw = x1 - x0
    scene_h = (y1 - y0) * 0.425
    sy1 = y0 + scene_h

    # scene with a thin ink frame
    draw.rectangle([x0 * S, y0 * S, x1 * S, sy1 * S], fill=(0, 0, 0))
    draw = scene_fn(img, draw, x0 + 3, y0 + 3, x1 - 3, sy1 - 3)

    # headline zone on paper
    draw.rectangle([x0 * S, sy1 * S, x1 * S, y1 * S], fill=PAPER)
    draw.line([(x0 * S, sy1 * S), (x1 * S, sy1 * S)], fill=INK, width=3 * S)

    pad = 16
    ty = sy1 + 12

    # kicker pill
    kf = font(F_COND_BLACK, 21)
    kw = text_w(draw, kicker, kf) / S
    draw.rounded_rectangle([(x0 + pad) * S, ty * S, (x0 + pad + kw + 22) * S,
                            (ty + 30) * S], radius=5 * S, fill=kicker_bg)
    draw.text(((x0 + pad + 11) * S, (ty + 16) * S), kicker, font=kf,
              fill=(255, 255, 255), anchor="lm")
    ty += 40

    # headline: size fits BOTH the panel width and the height left above
    # the subline reserve, so nothing ever spills past the panel frame
    max_w = pw - pad * 2
    sub_reserve = 124  # rule + two subline rows + fact line at the panel foot
    avail_h = (y1 - 10) - ty - sub_reserve
    n = len(headline_lines)
    size = 96
    while size > 30:
        hf = font(F_COND_BLACK, size)
        wide_ok = all(text_w(draw, ln, hf) <= max_w * S for ln in headline_lines)
        tall_ok = size * 1.04 * n <= avail_h
        if wide_ok and tall_ok:
            break
        size -= 3
    hf = font(F_COND_BLACK, size)
    line_h = size * 1.04
    for i, ln in enumerate(headline_lines):
        colour = RED if i == red_line_idx else INK
        draw.text(((x0 + pad) * S, ty * S), ln, font=hf, fill=colour, anchor="la")
        ty += line_h
    ty += 14

    # rule + subline (wrapped to at most two rows inside the reserve)
    draw.line([((x0 + pad) * S, ty * S), ((x0 + pad + 54) * S, ty * S)],
              fill=kicker_bg, width=4 * S)
    ty += 12
    sf = font(F_COND_BOLD, 26)
    lines = wrap_lines(draw, subline, sf, max_w)
    if len(lines) > 2:
        sf = font(F_COND_BOLD, 23)
        lines = wrap_lines(draw, subline, sf, max_w)
    for ln in lines[:2]:
        draw.text(((x0 + pad) * S, ty * S), ln, font=sf,
                  fill=(52, 52, 56), anchor="la")
        ty += 31

    # fact line pinned to the panel foot: one more specific detail of the day
    fy = y1 - 36
    draw.line([((x0 + pad) * S, fy * S), ((x1 - pad) * S, fy * S)],
              fill=(190, 182, 168), width=2 * S)
    ff2, _ = fit_font(draw, factline, F_COND_BOLD, max_w, 20)
    draw.text(((x0 + pad) * S, (fy + 8) * S), factline, font=ff2,
              fill=(110, 102, 92), anchor="la")
    return draw


# --------------------------------------------------------------------------
# Page
# --------------------------------------------------------------------------
def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- masthead ----
    draw.rectangle([0, 0, W, 118 * S], fill=PAPER)
    title_f, _ = fit_font(draw, "THE WORLD TODAY", F_SERIF_BLACK, 900, 96)
    center_text(draw, 512, 56, "THE WORLD TODAY", title_f, INK)
    draw.line([(24 * S, 104 * S), (1000 * S, 104 * S)], fill=INK, width=3 * S)
    draw.line([(24 * S, 110 * S), (1000 * S, 110 * S)], fill=RED, width=2 * S)

    # ---- date strip: the day, big ----
    draw.rectangle([0, 118 * S, W, 176 * S], fill=INK)
    date_f, _ = fit_font(draw, "SATURDAY 5 DECEMBER 2026", F_COND_BLACK, 610, 52)
    center_text(draw, 512, 148, "SATURDAY 5 DECEMBER 2026", date_f, (255, 255, 255))
    side_f = font(F_COND_BOLD, 18)
    draw.text((28 * S, 148 * S), "WORLD EDITION", font=side_f, fill=GOLD, anchor="lm")
    draw.text((996 * S, 148 * S), "ONE DAY · ONE PAGE", font=side_f, fill=GOLD, anchor="rm")

    # ---- three panels ----
    top, bottom = 190, 872
    gutter = 10
    margin = 14
    total_w = 1024 - margin * 2 - gutter * 2
    w1 = int(total_w * 0.375)
    w2 = int(total_w * 0.3125)
    w3 = total_w - w1 - w2
    x1a, x1b = margin, margin + w1
    x2a, x2b = x1b + gutter, x1b + gutter + w2
    x3a, x3b = x2b + gutter, x2b + gutter + w3

    draw = panel(img, draw, x1a, top, x1b, bottom, scene_bitcoin,
                 "MARKETS · TECH", RED,
                 ["BITCOIN", "BREAKS", "$50,000"], 2,
                 "QUANTUM FEARS + AI SELLOFF · US LOSES 6,000 JOBS",
                 "FEAR INDEX 4/100 · $1B+ LIQUIDATED")
    draw = panel(img, draw, x2a, top, x2b, bottom, scene_kyiv,
                 "EUROPE · WAR", DARK_RED,
                 ["MISSILE", "HITS KYIV", "MALL"], -1,
                 "4 DEAD · 1.6M CASUALTIES FOR 0.3% OF LAND",
                 "OASIS MALL STRUCK · MI6 AT DOHA")
    draw = panel(img, draw, x3a, top, x3b, bottom, scene_tunnel,
                 "ASIA · DISASTER", (196, 96, 10),
                 ["26 DIE IN", "TUNNEL", "FIRE"], 0,
                 "TRUCK BLAZE IN CHINA'S FUJIAN",
                 "EXPRESSWAY TUNNEL · DRIVER HELD")

    # outer frame around the panel block
    draw.rectangle([margin * S, top * S, (1024 - margin) * S, bottom * S],
                   outline=INK, width=3 * S)

    # ---- footer strip ----
    fy0 = 886
    draw.rectangle([0, fy0 * S, W, H], fill=(10, 10, 12))
    draw.line([(0, fy0 * S), (W, fy0 * S)], fill=RED, width=4 * S)
    label_f = font(F_COND_BLACK, 19)
    center_text(draw, 512, fy0 + 22, "— ALSO TODAY —", label_f, GOLD)
    # two balanced lines at a fixed readable size (never shrunk to one line)
    lines = ["F-16 DOWN NEAR HORMUZ — PILOT RESCUED · HOSTAGES AT PAKISTAN GOLD MINE",
             "ASTEROID SAMPLED · $40 HIV SHIELD REACHES ZAMBIA"]
    ff, _ = fit_font(draw, lines[0], F_COND_BOLD, 960, 34)
    ly = fy0 + 60
    for ln in lines:
        center_text(draw, 512, ly, ln, ff, (255, 255, 255))
        ly += 38

    # ---- downscale + save clean ----
    out = img.resize((1024, 1024), Image.LANCZOS)
    out.save(out_path, format="PNG", optimize=True)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "pil-v1.png")
