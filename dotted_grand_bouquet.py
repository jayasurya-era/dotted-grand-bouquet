"""
Grand Dotted/Pointillist Paper Rocket -> Love Letter -> Pink Morph -> Rose -> 15-Rose Luxury Bouquet
Pure Python 60 FPS Cinema Edition (100% Dot-Matrix / Stippled Art Aesthetic)

Controls:
    Click / R  -> Replay from start
    Space      -> Pause / Resume
    Esc        -> Close
"""

import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pygame

# ── Window Settings ─────────────────────────────────────────────────────────
W, H = 640, 960
FPS = 60
DURATION = 24.5

# ── Exact Requested Content ─────────────────────────────────────────────────
INTRO_TEXT = "a little letter flying straight to you."
LETTER_LINES = [
    "In a world full of people,",
    "my heart chooses you.",
    "Always you, my love.",
]
OUTRO_TEXT = "always you, my love."

# ── Palette ─────────────────────────────────────────────────────────────────
GOLD = (246, 206, 122)
GOLD_LIGHT = (255, 240, 188)
CREAM = (250, 240, 224)
BLUSH = (255, 196, 218)
ROSE_GLOW = (246, 86, 142)

# Rich Florist Rose Palettes (deep_core, mid_body, petal_edge, specular_rim)
ROSE_PALETTES = [
    ((50, 2, 18),   (218, 16, 66),  (255, 118, 158), (255, 228, 220)), # 0: Deep Crimson Hero
    ((94, 12, 46),  (246, 84, 138), (255, 198, 222), (255, 246, 250)), # 1: Blush Pink
    ((60, 4, 24),   (188, 14, 58),  (250, 102, 144), (255, 218, 218)), # 2: Velvet Ruby
    ((118, 46, 68), (246, 174, 184),(255, 230, 228), (255, 252, 246)), # 3: Champagne Pearl Pink
    ((78, 8, 36),   (226, 38, 96),  (255, 156, 190), (255, 238, 238)), # 4: Royal Rose
    ((106, 28, 46), (242, 112, 132),(255, 208, 202), (255, 248, 234)), # 5: Warm Peach Rose
    ((70, 6, 38),   (208, 28, 94),  (255, 144, 196), (255, 236, 246)), # 6: Berry Magenta
]


# ── Helpers ─────────────────────────────────────────────────────────────────
def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    x = clamp(t)
    return x * x * (3.0 - 2.0 * x)


def ease_out_cubic(t):
    return 1.0 - (1.0 - clamp(t)) ** 3


def ease_in_out_cubic(t):
    x = clamp(t)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(t):
    x = clamp(t)
    c1 = 1.70158
    return 1.0 + (c1 + 1.0) * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def mix_rgb(c1, c2, t):
    u = clamp(t)
    return (
        int(c1[0] + (c2[0] - c1[0]) * u),
        int(c1[1] + (c2[1] - c1[1]) * u),
        int(c1[2] + (c2[2] - c1[2]) * u),
    )


def bezier_pt(p0, p1, p2, p3, u):
    om = 1.0 - u
    return (
        om**3 * p0[0] + 3 * om**2 * u * p1[0] + 3 * om * u**2 * p2[0] + u**3 * p3[0],
        om**3 * p0[1] + 3 * om**2 * u * p1[1] + 3 * om * u**2 * p2[1] + u**3 * p3[1],
    )


def pil_to_pygame(im: Image.Image) -> pygame.Surface:
    return pygame.image.fromstring(im.tobytes(), im.size, im.mode).convert_alpha()


def add_bloom(im: Image.Image, radius=5.0, strength=0.48) -> Image.Image:
    glow = im.filter(ImageFilter.GaussianBlur(radius=radius))
    ga = np.asarray(glow, dtype=np.float32).copy()
    ga[:, :, 3] *= strength
    return Image.alpha_composite(Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8), mode="RGBA"), im)


# ── Soft Radial Glow Sprite ─────────────────────────────────────────────────
def generate_glow(color, size=128, power=2.5, alpha_max=190) -> pygame.Surface:
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2.0
    d = np.sqrt((x - c) ** 2 + (y - c) ** 2) / c
    falloff = np.clip(1.0 - d, 0.0, 1.0) ** power
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = color
    arr[:, :, 3] = np.clip(falloff * alpha_max, 0, 255).astype(np.uint8)
    return pil_to_pygame(Image.fromarray(arr, mode="RGBA"))


# ── Dotted 3D Origami Paper Rocket Sprite ───────────────────────────────────
def generate_dotted_rocket_sprite(w=150, h=100) -> pygame.Surface:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1012)
    cx, cy = w * 0.52, h * 0.50

    def stipple_tri(p0, p1, p2, col_a, col_b, count, dot=1.6):
        for _ in range(count):
            u, v = float(rng.random()), float(rng.random())
            if u + v > 1.0:
                u, v = 1.0 - u, 1.0 - v
            x = p0[0] + u * (p1[0] - p0[0]) + v * (p2[0] - p0[0])
            y = p0[1] + u * (p1[1] - p0[1]) + v * (p2[1] - p0[1])
            c = mix_rgb(col_a, col_b, u)
            d.rectangle([x, y, x + dot, y + dot], fill=c + (225,))

    def dot_line(p0, p1, col, step=2.8, dot=1.9):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(dist / step))
        for i in range(n + 1):
            u = i / n
            x = lerp(p0[0], p1[0], u)
            y = lerp(p0[1], p1[1], u)
            d.rectangle([x, y, x + dot, y + dot], fill=col + (245,))

    nose = (cx + 56, cy)
    top_tail = (cx - 42, cy - 32)
    mid_fold = (cx - 22, cy - 4)
    keel_back = (cx - 28, cy + 12)
    bot_tail = (cx - 34, cy + 32)

    stipple_tri(nose, top_tail, mid_fold, (255, 248, 240), (246, 206, 148), 520)
    stipple_tri(nose, mid_fold, keel_back, (255, 186, 210), (198, 92, 128), 320)
    stipple_tri(nose, keel_back, bot_tail, (252, 224, 216), (240, 178, 168), 460)

    dot_line(nose, top_tail, GOLD_LIGHT)
    dot_line(top_tail, mid_fold, GOLD)
    dot_line(nose, mid_fold, GOLD_LIGHT)
    dot_line(nose, bot_tail, GOLD)
    dot_line(keel_back, bot_tail, GOLD)
    # Bright glowing nose tip
    d.ellipse([nose[0] - 4, nose[1] - 4, nose[0] + 4, nose[1] + 4], fill=(255, 252, 232, 245))

    return pil_to_pygame(add_bloom(im, radius=3.5, strength=0.65))


# ── Dotted 3D Heart Wax Seal Sprite ─────────────────────────────────────────
def generate_dotted_heart_seal(size=120) -> pygame.Surface:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7788)
    cx, cy = size / 2, size / 2
    r = size * 0.34

    # Stippled round wax disc
    for _ in range(1200):
        a = float(rng.uniform(0, math.tau))
        rr = math.sqrt(float(rng.random())) * r
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        lum = clamp(0.65 - (px - cx) / r * 0.25 - (py - cy) / r * 0.35, 0.15, 1.0)
        col = mix_rgb((104, 8, 34), (238, 42, 92), lum)
        d.rectangle([px, py, px + 1.8, py + 1.8], fill=col + (235,))

    # Stippled glowing embossed heart in center
    for _ in range(750):
        a = float(rng.uniform(0, math.tau))
        rr = math.sqrt(float(rng.random())) * (r / 31.0)
        px = cx + 16 * (math.sin(a) ** 3) * rr
        py = cy + 2 - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * rr
        d.rectangle([px, py, px + 1.6, py + 1.6], fill=(255, 212, 226, 240))

    # Crisp dotted rim ring
    for i in range(44):
        a = (i / 44) * math.tau
        px, py = cx + math.cos(a) * (r * 0.96), cy + math.sin(a) * (r * 0.96)
        d.rectangle([px, py, px + 1.8, py + 1.8], fill=GOLD_LIGHT + (210,))

    return pil_to_pygame(add_bloom(im, radius=4.0, strength=0.58))


# ── High-Resolution Dotted 3D Rose Sprite ───────────────────────────────────
def generate_rose_sprite(palette, size=250, seed=1, tilt_deg=0.0, pitch=0.58) -> pygame.Surface:
    rng = np.random.default_rng(seed)
    core, mid, edge, rim = [np.array(c, dtype=np.float32) for c in palette]
    canvas = np.zeros((size, size, 4), dtype=np.float32)
    cx, cy = size * 0.50, size * 0.49
    max_r = size * 0.40

    # Deep velvet shadow backing so 15 clustered roses separate crisply!
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        [cx - max_r * 1.04, cy - max_r * 0.88, cx + max_r * 1.04, cy + max_r * 0.92],
        fill=(int(core[0] * 0.30), int(core[1] * 0.22), int(core[2] * 0.28), 215),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=7))

    golden_angle = 2.399963229728653
    rings = [
        (5,  0.10, 0.20, 0.96, 0.08, -0.07),
        (6,  0.18, 0.32, 0.90, 0.16, -0.05),
        (7,  0.28, 0.44, 0.84, 0.25, -0.02),
        (8,  0.39, 0.56, 0.78, 0.35,  0.01),
        (9,  0.50, 0.68, 0.72, 0.46,  0.04),
        (10, 0.62, 0.80, 0.66, 0.56,  0.07),
        (11, 0.74, 0.92, 0.58, 0.68,  0.10),
        (9,  0.86, 1.04, 0.50, 0.76,  0.13),
    ]
    tilt_rad = math.radians(tilt_deg)
    all_z, all_x, all_y, all_col, all_a = [], [], [], [], []

    for ri, (p_cnt, r_in, r_out, cup, curl_amp, y_drop) in enumerate(rings):
        ln = ri / (len(rings) - 1)
        for p in range(p_cnt):
            az_base = p * golden_angle + ri * 0.62 + rng.uniform(-0.07, 0.07)
            n_pts = 440 + ri * 110
            u = rng.random(n_pts) ** 0.76
            v = rng.uniform(-1.0, 1.0, n_pts)
            half_ang = (0.50 + 0.18 * ln) * (np.sin(u * math.pi * 0.94) ** 0.52)
            lip_wave = 0.045 * np.sin(v * math.pi * 2.0 + p) * (u ** 2.0)
            az = az_base + v * half_ang
            r_base = r_in + (r_out - r_in) * (u ** 0.90) + lip_wave
            curl = (u ** 2.8) * curl_amp * 0.30
            radial = (r_base + curl) * max_r * (1.0 - 0.10 * (v ** 2))
            z_local = (1.0 - np.cos(u * math.pi * 0.68)) * cup * max_r * 0.44 - (u ** 3.2) * curl_amp * max_r * 0.24 + y_drop * max_r
            x3, y3 = np.cos(az) * radial, np.sin(az) * radial
            px = cx + x3 * math.cos(tilt_rad) - y3 * math.sin(tilt_rad) * 0.08
            py = cy + y3 * math.sin(pitch) - z_local * math.cos(pitch) + ln * max_r * 0.06
            pz = y3 * math.cos(pitch) + z_local * math.sin(pitch) + ri * 10.0

            edge_prox = np.clip((np.abs(v) - 0.52) / 0.48, 0.0, 1.0)
            lip_prox = np.clip((u - 0.54) / 0.46, 0.0, 1.0)
            key_light = np.clip((np.cos(az + 0.85) * 0.5 + 0.5) * 0.65 + (np.sin(az - 0.5) * 0.5 + 0.5) * 0.35, 0.0, 1.0)
            ao = 0.30 + 0.70 * (u ** 0.70) * (0.38 + 0.62 * ln)

            col = core[None, :] * (1.0 - u[:, None]) + mid[None, :] * u[:, None]
            col = col * (1.0 - lip_prox[:, None] * 0.82) + edge[None, :] * (lip_prox[:, None] * 0.82)
            rim_f = np.clip(lip_prox * 0.62 + edge_prox * 0.38, 0.0, 1.0) ** 1.25
            col = col * (1.0 - rim_f[:, None] * 0.58) + rim[None, :] * (rim_f[:, None] * 0.58)
            col *= (ao * (0.68 + 0.68 * key_light))[:, None]
            alpha = np.clip(0.46 + 0.54 * (lip_prox * 0.55 + edge_prox * 0.25 + key_light * 0.24), 0.28, 0.99)
            all_z.append(pz)
            all_x.append(px)
            all_y.append(py)
            all_col.append(np.clip(col, 0, 255))
            all_a.append(alpha)

    pz = np.concatenate(all_z)
    px = np.concatenate(all_x).astype(np.int32)
    py = np.concatenate(all_y).astype(np.int32)
    cols = np.concatenate(all_col)
    alphas = np.concatenate(all_a)
    order = np.argsort(pz)
    px, py, cols, alphas = px[order], py[order], cols[order], alphas[order]
    valid = (px >= 1) & (px < size - 2) & (py >= 1) & (py < size - 2)
    px, py, cols, alphas = px[valid], py[valid], cols[valid], alphas[valid]

    for i in range(len(px)):
        x, y, a = px[i], py[i], alphas[i]
        canvas[y, x, :3] = canvas[y, x, :3] * (1.0 - a) + cols[i] * a
        canvas[y, x, 3] = min(255.0, canvas[y, x, 3] + a * 230.0)
        if (i & 1) == 0:
            a2 = a * 0.48
            canvas[y, x + 1, :3] = canvas[y, x + 1, :3] * (1.0 - a2) + cols[i] * a2
            canvas[y, x + 1, 3] = min(255.0, canvas[y, x + 1, 3] + a2 * 165.0)

    rose_im = add_bloom(Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGBA"), radius=4.5, strength=0.45)
    return pil_to_pygame(Image.alpha_composite(shadow, rose_im))


# ── Stippled Long Stem & Leaves (for Single Rose Phase) ─────────────────────
def generate_stippled_stem_sprite(w=260, h=460) -> pygame.Surface:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(31415)
    cx = w / 2
    for _ in range(1050):
        s = float(rng.random())
        sy = lerp(h - 24, 18, s)
        sx = cx + math.sin(s * math.pi * 0.95) * -14.0 + float(rng.normal(0, 2.2))
        br = 0.55 + 0.45 * math.sin(s * math.pi)
        d.rectangle([sx, sy, sx + 1.8, sy + 1.8], fill=(int(28 * br), int(152 * br), int(86 * br), int(195 + 55 * br)))
    for s_pos, side, length, wid, ang in [(0.32, -1, 96, 36, -0.44), (0.49, 1, 102, 38, 0.38), (0.68, -1, 86, 32, -0.32)]:
        ay = lerp(h - 24, 18, s_pos)
        ax = cx + math.sin(s_pos * math.pi * 0.95) * -14.0
        ca, sa = math.cos(ang), math.sin(ang)
        for _ in range(950):
            u = float(rng.random())
            v = float(rng.uniform(-1, 1)) * math.sin((u ** 0.72) * math.pi)
            lx, ly = side * u * length, v * wid - (u ** 1.7) * 18.0
            px, py = ax + lx * ca - ly * sa, ay + lx * sa + ly * ca
            if abs(v) < 0.08:
                col = (130, 232, 160, 225)
            else:
                br = 0.45 + 0.55 * (1.0 - abs(v) * 0.5) * (0.4 + 0.6 * u)
                col = (int(24 * br), int(136 * br), int(78 * br), int(170 + 70 * u))
            d.rectangle([px, py, px + 1.6, py + 1.6], fill=col)
    return pil_to_pygame(add_bloom(im, radius=3.0, strength=0.38))


# ── GRAND 100% DOT-MATRIX / STIPPLED LUXURY BOUQUET WRAP + BOW + FOLIAGE ────
def generate_dotted_bouquet_wrap(w=600, h=590) -> pygame.Surface:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(55123)
    cx = w / 2
    top_y = 192
    waist_y = 408
    bot_y = 548

    # 1. Lush stippled emerald eucalyptus & fern foliage fanning wide around crown!
    leaf_angles = [-2.76, -2.50, -2.24, -1.96, -1.68, -1.42, -1.16, -0.88, -0.60, -0.34, -0.06, 3.22]
    for ang in leaf_angles:
        length = float(rng.uniform(148, 212))
        wid = float(rng.uniform(28, 44))
        ox = cx + math.cos(ang) * 44
        oy = top_y - 12 + math.sin(ang) * 18
        ca, sa = math.cos(ang), math.sin(ang)
        for _ in range(850):
            u = float(rng.random())
            v = float(rng.uniform(-1, 1)) * math.sin((u ** 0.72) * math.pi)
            lx, ly = u * length, v * wid
            px, py = ox + lx * ca - ly * sa, oy + lx * sa + ly * ca
            if abs(v) < 0.08:
                col = (128, 228, 160, 220)
            else:
                br = 0.45 + 0.55 * u
                col = (int(22 * br), int(122 * br), int(72 * br), int(155 + 75 * u))
            d.rectangle([px, py, px + 1.6, py + 1.6], fill=col)

    # 2. Delicate Baby's Breath (gypsophila) glowing pearl-dot clusters tucked around the crown!
    bb_spots = [
        (-198, -28), (-168, -76), (-126, -112), (-74, -138), (-18, -148),
        (36, -144), (88, -130), (138, -104), (176, -68), (202, -20),
        (-182, 18), (186, 22), (-148, 44), (150, 44),
    ]
    for bx, by in bb_spots:
        for _ in range(11):
            ox = cx + bx + float(rng.uniform(-22, 22))
            oy = top_y + by + float(rng.uniform(-18, 18))
            rr = float(rng.uniform(1.6, 3.6))
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=(255, 250, 242, int(rng.uniform(175, 245))))

    # 3. Dotted Ruffled Blush Tissue Paper Wings behind bouquet (NO solid flat polygons!)
    for side in (-1, 1):
        for _ in range(3600):
            u = float(rng.random())
            v = float(rng.random())
            p0 = (cx, top_y - 26)
            p1 = (cx + side * 96, top_y - 118)
            p2 = (cx + side * 238, top_y - 68)
            p3 = (cx + side * 226, top_y + 42)
            ox, oy = bezier_pt(p0, p1, p2, p3, u)
            tx, ty = lerp(cx + side * 12, ox, v), lerp(waist_y - 36, oy, v)
            br = 0.45 + 0.55 * v
            col = mix_rgb((138, 66, 88), (255, 212, 228), v)
            d.rectangle([tx, ty, tx + 1.5, ty + 1.5], fill=col + (int(85 + 115 * br),))
        # Crisp dotted glowing edge along tissue ruffle
        for i in range(68):
            u = i / 67.0
            ox, oy = bezier_pt((cx, top_y - 26), (cx + side * 96, top_y - 118), (cx + side * 238, top_y - 68), (cx + side * 226, top_y + 42), u)
            d.rectangle([ox, oy, ox + 2.0, oy + 2.0], fill=(255, 232, 238, 220))

    # 4. Grand Stippled/Dot-Matrix Layered Origami Bouquet Cone!
    # Left & Right overlapping curved champagne-blush wraps rendered PURELY out of micro-dots!
    for _ in range(11000):
        u = float(rng.random())  # 0 top -> 1 bottom
        s = float(rng.uniform(-1, 1))
        ry = lerp(top_y + 12, bot_y, u)
        if ry <= waist_y:
            v = (ry - top_y - 12) / max(1, waist_y - top_y - 12)
            hw = lerp(218, 36, v ** 0.92)
        else:
            v = (ry - waist_y) / max(1, bot_y - waist_y)
            hw = lerp(36, 82, v ** 0.88)
        rx = cx + s * hw
        # Diagonal wrap fold lighting
        fold_wave = math.sin((s * 2.8 + u * 2.2) * math.pi) * 0.5 + 0.5
        edge_dist = abs(s)
        is_rim = edge_dist > 0.94
        if is_rim:
            col = GOLD_LIGHT
            al = 235
        else:
            base = mix_rgb((72, 34, 48), (222, 168, 174), 0.25 + 0.55 * (1.0 - edge_dist * 0.6) * fold_wave)
            col = mix_rgb(base, (248, 218, 206), 0.35 if (s < 0.15 and ry < waist_y) else 0.08)
            al = int(110 + 115 * (0.4 + 0.6 * fold_wave))
        d.rectangle([rx, ry, rx + 1.5, ry + 1.5], fill=col + (al,))

    # Crisp dotted golden wrap seam lines
    for side in (-1, 1):
        for i in range(62):
            u = i / 61.0
            p = bezier_pt((cx + side * 216, top_y + 14), (cx + side * 124, top_y + 118), (cx + side * 44, waist_y - 36), (cx - side * 16, waist_y), u)
            d.rectangle([p[0], p[1], p[0] + 2.0, p[1] + 2.0], fill=GOLD_LIGHT + (225,))
        for i in range(44):
            u = i / 43.0
            p = bezier_pt((cx + side * 36, waist_y), (cx + side * 56, waist_y + 48), (cx + side * 74, bot_y - 26), (cx + side * 82, bot_y), u)
            d.rectangle([p[0], p[1], p[0] + 2.0, p[1] + 2.0], fill=GOLD + (210,))

    # 5. Shimmering Stippled Golden Satin Ribbon Bow & Flowing Dotted Tails!
    # Waist wrap band
    for _ in range(900):
        rx = cx + float(rng.uniform(-44, 44))
        ry = waist_y + float(rng.uniform(-11, 11))
        col = mix_rgb((178, 122, 46), GOLD_LIGHT, 1.0 - abs(ry - waist_y) / 12.0)
        d.rectangle([rx, ry, rx + 1.7, ry + 1.7], fill=col + (240,))

    # Flowing curved dotted ribbon tails
    for side in (-1, 1):
        for _ in range(1800):
            u = float(rng.random())
            v = float(rng.uniform(-1, 1))
            ox, oy = bezier_pt(
                (cx + side * 6, waist_y + 8),
                (cx + side * 26, waist_y + 52),
                (cx + side * 52, waist_y + 92),
                (cx + side * 64, waist_y + 136),
                u,
            )
            px = ox + v * lerp(9, 17, u)
            py = oy
            col = mix_rgb((184, 128, 48), GOLD_LIGHT, 1.0 - abs(v) * 0.72)
            d.rectangle([px, py, px + 1.7, py + 1.7], fill=col + (235,))

    # Sculpted curved dotted bow loops
    for side in (-1, 1):
        for _ in range(2400):
            a = float(rng.uniform(0, math.tau))
            rad = math.sqrt(float(rng.random()))
            lx = side * (54 + math.cos(a) * 46 * rad)
            ly = -6 + math.sin(a) * 26 * rad
            px, py = cx + lx, waist_y + ly
            lum = clamp(0.65 - abs(ly) / 28.0 + 0.3 * math.sin(a), 0.15, 1.0)
            col = mix_rgb((162, 108, 38), GOLD_LIGHT, lum)
            d.rectangle([px, py, px + 1.7, py + 1.7], fill=col + (235,))

    # Glowing dotted center knot
    for _ in range(420):
        a = float(rng.uniform(0, math.tau))
        rr = math.sqrt(float(rng.random())) * 16.0
        px, py = cx + math.cos(a) * rr, waist_y + math.sin(a) * rr
        col = mix_rgb(GOLD, (255, 252, 232), 1.0 - rr / 18.0)
        d.rectangle([px, py, px + 1.8, py + 1.8], fill=col + (245,))

    return pil_to_pygame(add_bloom(im, radius=3.5, strength=0.45))


# ── Soft Blurred Curved Falling Petal Sprite ────────────────────────────────
def generate_petal_sprite(color, size=42, blur=2.2) -> pygame.Surface:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, r = size / 2, size / 2, size * 0.28
    pts = [
        (cx + math.cos((i / 28) * math.tau) * r * (0.95 + 0.24 * math.sin((i / 28) * math.tau - math.pi / 2) - 0.14 * math.cos(2 * (i / 28) * math.tau)) * 0.76,
         cy + math.sin((i / 28) * math.tau) * r * (0.95 + 0.24 * math.sin((i / 28) * math.tau - math.pi / 2) - 0.14 * math.cos(2 * (i / 28) * math.tau)) * 1.18)
        for i in range(28)
    ]
    d.polygon(pts, fill=color + (205,))
    if blur > 0.2:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur))
    return pil_to_pygame(im)


# ── Paper Rocket Flight Curve ───────────────────────────────────────────────
def rocket_pos(u):
    return bezier_pt((-80.0, 660.0), (110.0, 210.0), (225.0, 680.0), (W * 0.5, 520.0), u)


# ── Main Application ────────────────────────────────────────────────────────
class DottedGrandBouquetApp:
    def __init__(self, headless=False):
        if headless:
            os.environ["SDL_VIDEODRIVER"] = "dummy"
        pygame.init()
        pygame.display.set_caption("Grand Dotted Rose Bouquet")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()

        self.font_intro = pygame.font.SysFont(["georgia", "timesnewroman"], 20, italic=True)
        self.font_letter = pygame.font.SysFont(["georgia", "timesnewroman"], 22)
        self.font_orn = pygame.font.SysFont(["georgia", "timesnewroman"], 13, italic=True)
        self.font_outro = pygame.font.SysFont(["georgia", "timesnewroman"], 28, italic=True)
        self.font_hint = pygame.font.SysFont(["consolas", "couriernew"], 11)

        # Pre-baked dot-matrix cinema assets
        self.glow_crimson = generate_glow((204, 22, 72), size=500, power=2.4, alpha_max=84)
        self.glow_gold = generate_glow((248, 212, 134), size=76, power=2.6, alpha_max=185)
        self.glow_pink = generate_glow((255, 118, 168), size=380, power=2.3, alpha_max=115)
        self.rocket_sprite = generate_dotted_rocket_sprite(150, 100)
        self.wax_seal = generate_dotted_heart_seal(120)
        self.stem_sprite = generate_stippled_stem_sprite(260, 460)
        self.wrap_sprite = generate_dotted_bouquet_wrap(600, 590)

        self.rose_sprites = [
            generate_rose_sprite(pal, size=250, seed=300 + i * 47, tilt_deg=(i - 3) * 5.0)
            for i, pal in enumerate(ROSE_PALETTES)
        ]

        self.petal_sprites = [
            generate_petal_sprite((145, 14, 48), 38, blur=3.0),
            generate_petal_sprite((208, 30, 74), 42, blur=1.6),
            generate_petal_sprite((244, 78, 126), 28, blur=0.7),
        ]

        self.rng = random.Random(202655)
        self._build_particles()
        self.playing = True
        self.t = 0.0

    def _build_particles(self):
        r = self.rng
        self.stars = [
            (r.uniform(0, W), r.uniform(0, H), r.uniform(0.6, 1.7),
             r.uniform(0, math.tau), r.uniform(0.8, 2.5),
             r.choice([(255, 255, 255), (255, 226, 166), (255, 194, 216)]))
            for _ in range(120)
        ]
        self.fireflies = [
            (r.uniform(0, W), r.uniform(0, H), r.uniform(0.35, 0.78),
             r.uniform(-20, -9), r.uniform(0, math.tau), r.uniform(12, 26))
            for _ in range(32)
        ]
        self.petals = [
            (r.uniform(0, W), r.uniform(0, H), r.uniform(22, 40),
             r.uniform(-10, 20), r.uniform(0, math.tau), r.uniform(-1.4, 1.4),
             r.randint(0, 2))
            for _ in range(20)
        ]
        self.burst_sparks = [
            (math.cos(i / 56 * math.tau + r.uniform(-0.2, 0.2)) * r.uniform(55, 200),
             math.sin(i / 56 * math.tau + r.uniform(-0.2, 0.2)) * r.uniform(55, 200),
             r.uniform(1.5, 3.6), r.random() > 0.45)
            for i in range(56)
        ]
        # Dense luminous particles for the Letter -> Heart -> Rosebud seamless morph!
        self.morph_dots = []
        for i in range(420):
            # Starting point distributed across the rectangular letter card
            sx = W * 0.5 + r.uniform(-228, 228)
            sy = 437.0 + r.uniform(-138, 138)
            # Intermediate target along a glowing golden-pink heart curve!
            ha = (i / 420.0) * math.tau
            hs = 8.4 + r.uniform(-0.8, 0.8)
            hx = W * 0.5 + 16 * (math.sin(ha) ** 3) * hs
            hy = 372.0 - (13 * math.cos(ha) - 5 * math.cos(2 * ha) - 2 * math.cos(3 * ha) - math.cos(4 * ha)) * hs
            # Final target tightly inside the blooming crimson rosebud spiral!
            ra = i * 2.3999632
            rr = math.sqrt(i / 420.0) * 68.0
            rx = W * 0.5 + math.cos(ra) * rr
            ry = 368.0 + math.sin(ra) * rr * 0.65
            col = r.choice([CREAM, BLUSH, ROSE_GLOW, (226, 24, 78), GOLD_LIGHT])
            self.morph_dots.append((sx, sy, hx, hy, rx, ry, col, r.uniform(1.4, 3.0), r.uniform(0, 0.22)))
        # Legacy swirl reference kept lightweight for subtle outer fairy dust
        self.swirl = [
            (W * 0.5 + r.uniform(-180, 180), 425 + r.uniform(-95, 95),
             (i / 120) * math.tau * 6.0 + r.uniform(0, 0.4),
             r.uniform(35, 165), r.random(), r.uniform(0.75, 1.35))
            for i in range(120)
        ]
        # Twinkling fairy-light dewdrop twinkles across the bouquet crown & bow
        self.twinkles = [
            (r.uniform(-210, 210), r.uniform(-160, 120), r.uniform(0, math.tau), r.uniform(2.2, 5.2), r.random() > 0.35)
            for _ in range(38)
        ]
        # Shooting star schedule (start_offset, x0, y0, dx, dy)
        self.shoots = [
            (1.2, 40, 80, 320, 110),
            (8.6, 120, 60, 360, 125),
            (16.8, 70, 90, 340, 115),
        ]
        # GRAND 15-ROSE CASCADING DOME BOUQUET (back row -> mid row -> front row -> HERO center!)
        self.bouquet_layout = [
            # Back outer halo (6 roses)
            (-168, -28, 0.54, 0.90, 3),
            (168,  -26, 0.54, 0.98, 5),
            (-128, -92, 0.58, 0.58, 1),
            (128,  -90, 0.58, 0.66, 2),
            (-48, -118, 0.60, 0.40, 5),
            (48,  -118, 0.60, 0.48, 3),
            # Mid rich ring (5 roses)
            (-116,  14, 0.62, 0.72, 6),
            (116,   16, 0.62, 0.80, 4),
            (-68,  -46, 0.66, 0.24, 2),
            (68,   -44, 0.66, 0.32, 1),
            (0,    -72, 0.64, 0.18, 3),
            # Front lower lush collar (3 roses)
            (-58,   48, 0.68, 1.05, 4),
            (58,    50, 0.68, 1.12, 6),
            (0,     56, 0.66, 1.20, 1),
            # Center HERO deep velvet crimson rose!
            (0,     -6, 0.84, 0.00, 0),
        ]

    def _draw_tiny_heart(self, surf, cx, cy, size, color):
        pts = []
        s = size / 16.0
        for i in range(44):
            a = (i / 44) * math.tau
            pts.append((
                cx + 16 * (math.sin(a) ** 3) * s,
                cy - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * s,
            ))
        pygame.draw.polygon(surf, color, pts)

    def _draw_paper_rocket(self, t):
        if t > 3.2:
            return
        u = ease_in_out_cubic(t / 2.7)
        cx, cy = rocket_pos(u)
        fade_all = 1.0 - smooth((t - 2.55) / 0.55)
        for i in range(60):
            tu = u - (i / 60) * 0.44
            if tu < 0:
                continue
            tx, ty = rocket_pos(tu)
            f = (1.0 - i / 60) * fade_all
            if f < 0.04:
                continue
            col = mix_rgb(ROSE_GLOW, GOLD_LIGHT, 1.0 - i / 60)
            rr = max(1, int(f * 3.0))
            dot = pygame.Surface((rr * 2 + 2, rr * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(dot, col + (int(f * 215),), (rr + 1, rr + 1), rr)
            self.screen.blit(dot, (int(tx - rr), int(ty - rr)))
            if i % 3 == 0:
                pygame.draw.circle(self.screen, GOLD_LIGHT, (int(tx), int(ty + math.sin(t * 7.0 + i * 0.8) * 14.0)), 1)

        if t > 2.8:
            return
        tx2, ty2 = rocket_pos(min(1.0, u + 0.02))
        ang_deg = -math.degrees(math.atan2(ty2 - cy, tx2 - cx))
        sc = lerp(0.85, 1.25, ease_out_cubic(u))
        rs = pygame.transform.rotozoom(self.rocket_sprite, ang_deg, sc)
        self.screen.blit(rs, rs.get_rect(center=(int(cx), int(cy))))

    def _draw_dotted_envelope(self, t):
        if t < 2.55 or t > 11.4:
            return
        cx, cy = W * 0.5, 520.0
        unfold = ease_out_back(clamp((t - 2.65) / 0.85))
        diss = smooth((t - 10.45) / 0.90)
        alpha = smooth((t - 2.55) / 0.35) * (1.0 - diss)

        if 2.55 <= t <= 3.9:
            st = (t - 2.55) / 1.35
            for vx, vy, r_sz, is_gold in self.burst_sparks:
                px, py = cx + vx * st, cy + vy * st
                rr = max(1, int(r_sz * (1.0 - st * 0.5)))
                dot = pygame.Surface((rr * 2 + 2, rr * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(dot, (GOLD_LIGHT if is_gold else ROSE_GLOW) + (int((1.0 - st) * 235),), (rr + 1, rr + 1), rr)
                self.screen.blit(dot, (int(px - rr), int(py - rr)))

        if alpha <= 0.04:
            return

        ew = max(10, int(432 * clamp(unfold, 0.08, 1.05)))
        eh = max(10, int(232 * clamp(unfold, 0.08, 1.05)))
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        x0, y0, x1, y1 = int(cx - ew / 2), int(cy - eh / 2), int(cx + ew / 2), int(cy + eh / 2)

        # Pure dotted envelope body
        step = 10
        for ry in range(y0 + 6, y1 - 4, step):
            for rx in range(x0 + 6, x1 - 4, step):
                is_edge = (rx < x0 + 16 or rx > x1 - 16 or ry < y0 + 16 or ry > y1 - 16)
                col = GOLD if is_edge else (228, 206, 198)
                a_dot = int(alpha * (195 if is_edge else 72))
                surf.fill(col + (a_dot,), (rx, ry, 2, 2))

        # Dotted diagonal fold lines
        for i in range(42):
            u = i / 41.0
            surf.fill(GOLD + (int(alpha * 165),), (int(lerp(x0 + 4, cx, u)), int(lerp(y1 - 4, cy + 12, u)), 2, 2))
            surf.fill(GOLD + (int(alpha * 165),), (int(lerp(x1 - 4, cx, u)), int(lerp(y1 - 4, cy + 12, u)), 2, 2))

        # Animated dotted flap
        flap_t = smooth((t - 3.65) / 0.95)
        flap_tip = lerp(cy + 16, y0 - eh * 0.48, ease_in_out_cubic(flap_t))
        for i in range(42):
            u = i / 41.0
            surf.fill(GOLD_LIGHT + (int(alpha * 220),), (int(lerp(x0 + 4, cx, u)), int(lerp(y0 + 4, flap_tip, u)), 2, 2))
            surf.fill(GOLD_LIGHT + (int(alpha * 220),), (int(lerp(x1 - 4, cx, u)), int(lerp(y0 + 4, flap_tip, u)), 2, 2))
        self.screen.blit(surf, (0, 0))

        # Dotted 3D Heart Wax Seal (splits cleanly left/right!)
        seal_split = clamp((t - 3.35) / 0.90)
        seal_a = smooth((t - 2.95) / 0.40) * (1.0 - smooth((seal_split - 0.12) / 0.88))
        if seal_a > 0.04:
            sw, sh = self.wax_seal.get_size()
            if seal_split <= 0.02:
                ss = self.wax_seal.copy()
                ss.set_alpha(int(seal_a * 255))
                self.screen.blit(ss, ss.get_rect(center=(int(cx), int(cy + 8))))
            else:
                sep = ease_out_cubic(seal_split) * 92.0
                drop = ease_out_cubic(seal_split) * 28.0
                lh = self.wax_seal.subsurface((0, 0, sw // 2, sh)).copy()
                rh = self.wax_seal.subsurface((sw // 2, 0, sw // 2, sh)).copy()
                lh.set_alpha(int(seal_a * 255))
                rh.set_alpha(int(seal_a * 255))
                self.screen.blit(lh, (int(cx - sw // 2 - sep), int(cy + 8 - sh // 2 + drop)))
                self.screen.blit(rh, (int(cx + sep), int(cy + 8 - sh // 2 + drop)))

    def _draw_letter_card(self, t):
        slide_t = ease_out_cubic((t - 4.35) / 1.30)
        # Smooth radial blush watercolor bloom spreads outward from center heart (10.3 -> 11.7)
        pink_t = smooth((t - 10.35) / 1.35)
        # Gentle inward fold as edges dissolve into morph particles (11.15 -> 12.25)
        shrink_t = ease_in_out_cubic((t - 11.15) / 1.15)
        if slide_t <= 0.02 or shrink_t >= 0.99:
            return

        alpha = smooth(slide_t * 1.4) * (1.0 - smooth((shrink_t - 0.15) / 0.80))
        card_w = int(lerp(468, 128, shrink_t))
        card_h = int(lerp(286, 112, shrink_t))
        card_x = (W - card_w) // 2
        card_y = int(lerp(485, 294, slide_t))
        card_y = int(lerp(card_y, 316, shrink_t))

        card_rgb = mix_rgb(CREAM, BLUSH, pink_t / 0.5) if pink_t < 0.5 else mix_rgb(BLUSH, ROSE_GLOW, (pink_t - 0.5) / 0.5)
        border_rgb = mix_rgb((186, 134, 72), (255, 224, 236), pink_t)

        g_size = int(lerp(500, 380, shrink_t))
        gs = pygame.transform.smoothscale(self.glow_pink, (g_size, int(g_size * 0.85)))
        gs.set_alpha(int(alpha * (82 + 175 * pink_t)))
        self.screen.blit(gs, gs.get_rect(center=(card_x + card_w // 2, card_y + card_h // 2)))

        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        a_b = int(alpha * 255)
        rad = int(lerp(14, 56, shrink_t))
        pygame.draw.rect(card, card_rgb + (a_b,), (0, 0, card_w, card_h), border_radius=rad)
        # Expanding radial rose-blush watercolor wash from center heart outward!
        if 0.02 < pink_t < 0.98:
            wr = int(lerp(18, card_w * 0.72, ease_out_cubic(pink_t)))
            wc = mix_rgb(BLUSH, ROSE_GLOW, pink_t)
            pygame.draw.ellipse(card, wc + (int(alpha * 155 * (1.0 - pink_t * 0.35)),),
                                (card_w // 2 - wr, card_h // 2 - int(wr * 0.7), wr * 2, int(wr * 1.4)))

        pygame.draw.rect(card, border_rgb + (a_b,), (0, 0, card_w, card_h), width=2, border_radius=rad)
        if card_w > 180:
            for rx in range(16, card_w - 14, 10):
                card.fill(border_rgb + (int(a_b * 0.55),), (rx, 12, 2, 2))
                card.fill(border_rgb + (int(a_b * 0.55),), (rx, card_h - 14, 2, 2))
            for ry in range(16, card_h - 14, 10):
                card.fill(border_rgb + (int(a_b * 0.55),), (12, ry, 2, 2))
                card.fill(border_rgb + (int(a_b * 0.55),), (card_w - 14, ry, 2, 2))

        txt_a = int(alpha * (1.0 - smooth((pink_t - 0.12) / 0.52)) * 255)
        if txt_a > 8 and card_w > 260:
            orn = self.font_orn.render("a little magic for you", True, (148, 94, 58))
            orn.set_alpha(txt_a)
            card.blit(orn, orn.get_rect(center=(card_w // 2, 36)))
            pygame.draw.line(card, (206, 168, 118, txt_a), (card_w // 2 - 76, 54), (card_w // 2 + 76, 54), 1)

            type_start = 5.05
            cps = 22.0
            remaining = int(max(0.0, t - type_start) * cps)
            cursor_on = int(t * 2.5) % 2 == 0
            cursor_done = False

            for idx, line in enumerate(LETTER_LINES):
                if remaining <= 0:
                    break
                take = min(len(line), remaining)
                shown = line[:take]
                remaining -= len(line)
                is_accent = idx >= 1
                col = (182, 18, 56) if is_accent else (46, 30, 34)
                s = self.font_letter.render(shown, True, col)
                s.set_alpha(txt_a)
                rect = s.get_rect(center=(card_w // 2, 104 + idx * 46))
                card.blit(s, rect)
                if take < len(line) and not cursor_done and cursor_on:
                    pygame.draw.rect(card, col + (txt_a,), (rect.right + 3, rect.top + 2, 2, rect.height - 4))
                    cursor_done = True

            total_chars = sum(len(l) for l in LETTER_LINES)
            heart_a = smooth((t - (type_start + total_chars / cps + 0.15)) / 0.6)
            if heart_a > 0.05:
                pulse = 1.0 + 0.14 * math.sin(t * 5.0)
                self._draw_tiny_heart(card, card_w // 2, 240, 12.0 * pulse, (218, 22, 68, int(heart_a * txt_a)))

        self.screen.blit(card, (card_x, card_y))

    def _draw_butterfly(self, x, y, t, phase, scale):
        if scale < 0.08:
            return
        flap = abs(math.sin(t * 13.0 + phase))
        ww = (6.0 + flap * 15.0) * scale
        hg = pygame.transform.smoothscale(self.glow_gold, (int(ww * 4.8), int(ww * 4.8)))
        hg.set_alpha(125)
        self.screen.blit(hg, hg.get_rect(center=(int(x), int(y))))

        bs = pygame.Surface((int(ww * 3 + 20), int(34 * scale + 16)), pygame.SRCALPHA)
        bx, by = bs.get_width() // 2, bs.get_height() // 2
        pygame.draw.ellipse(bs, GOLD_LIGHT + (225,), (bx - ww * 1.25, by - 10 * scale, ww * 1.15, 13 * scale))
        pygame.draw.ellipse(bs, GOLD_LIGHT + (225,), (bx + ww * 0.1, by - 10 * scale, ww * 1.15, 13 * scale))
        pygame.draw.ellipse(bs, GOLD + (195,), (bx - ww * 0.9, by + 1 * scale, ww * 0.85, 10 * scale))
        pygame.draw.ellipse(bs, GOLD + (195,), (bx + ww * 0.05, by + 1 * scale, ww * 0.85, 10 * scale))
        pygame.draw.ellipse(bs, (255, 255, 255, 250), (bx - 1.5, by - 5 * scale, 3, 11 * scale))
        self.screen.blit(bs, bs.get_rect(center=(int(x), int(y))))

    def _draw_rose_and_bouquet(self, t):
        # SEAMLESS 3-STAGE MORPH: Letter Card -> Luminous Dotted Heart -> Blooming 3D Rosebud!
        if 10.95 <= t <= 14.1:
            fade_in = smooth((t - 10.95) / 0.55)
            fade_out = 1.0 - smooth((t - 13.05) / 0.95)
            va = fade_in * fade_out
            if va > 0.02:
                # Stage A: card dots swirl inward into a glowing pulsing Heart (10.95 -> 12.25)
                # Stage B: Heart gently collapses/unfolds into the 3D Crimson Rosebud (12.25 -> 13.55)
                morph_surf = pygame.Surface((W, H), pygame.SRCALPHA)
                for sx, sy, hx, hy, rx_d, ry_d, col, sz, delay in self.morph_dots:
                    tl = t - delay
                    if tl <= 10.95:
                        continue
                    to_heart = ease_in_out_cubic(clamp((tl - 10.95) / 1.15))
                    to_rose = ease_in_out_cubic(clamp((tl - 12.20) / 1.10))
                    # Subtle graceful swirl offset during flight
                    swirl_ang = (1.0 - abs(to_heart * 2.0 - 1.0)) * 0.55
                    if tl < 12.20:
                        px = lerp(sx, hx, to_heart) + math.sin(to_heart * math.pi) * (sy - 400.0) * 0.14 * swirl_ang
                        py = lerp(sy, hy, to_heart) - math.sin(to_heart * math.pi) * 28.0
                    else:
                        px = lerp(hx, rx_d, to_rose) + math.cos(to_rose * math.pi * 2.0) * (1.0 - to_rose) * 10.0
                        py = lerp(hy, ry_d, to_rose) + math.sin(to_rose * math.pi * 2.0) * (1.0 - to_rose) * 6.0
                    rr = max(1, int(sz))
                    pygame.draw.circle(morph_surf, col + (int(va * 235),), (int(px), int(py)), rr)
                self.screen.blit(morph_surf, (0, 0))

            # Glowing heart-core flash right at the moment the heart becomes the rosebud!
            if 11.85 <= t <= 13.45:
                fp = math.sin(clamp((t - 11.85) / 1.60) * math.pi)
                fsz = int(200 + 180 * fp)
                fg = pygame.transform.smoothscale(self.glow_pink, (fsz, fsz))
                fg.set_alpha(int(fp * 145))
                self.screen.blit(fg, fg.get_rect(center=(W // 2, 372)))

        if t < 12.0:
            return

        cx = W * 0.5
        center_y = 372.0
        sway = math.sin(t * 1.0) * 5.0
        bouq_t = smooth((t - 15.8) / 3.0)

        # Stippled emerald long-stem & veined leaves (grows softly once the heart opens into rose!)
        if bouq_t < 0.90 and t > 12.55:
            stem_grow = ease_out_cubic((t - 12.55) / 1.8)
            sw_s, sh_s = self.stem_sprite.get_size()
            crop_h = max(4, int(sh_s * stem_grow))
            part = self.stem_sprite.subsurface((0, 0, sw_s, crop_h)).copy()
            part.set_alpha(int((1.0 - bouq_t) * 255))
            self.screen.blit(part, (int(cx - sw_s // 2 + sway * 0.4), int(center_y + 18)))

        # GRAND 100% dotted bouquet wrap + foliage + baby's breath + dotted satin bow!
        wrap_t = ease_out_cubic((t - 15.8) / 2.2)
        if wrap_t > 0.02:
            bw, bh = self.wrap_sprite.get_size()
            sc_w = lerp(0.56, 1.0, wrap_t)
            base_scaled = pygame.transform.smoothscale(self.wrap_sprite, (int(bw * sc_w), int(bh * sc_w)))
            base_scaled.set_alpha(int(wrap_t * 255))
            self.screen.blit(base_scaled, base_scaled.get_rect(center=(int(cx + sway * 0.5), int(center_y + 172))))

        # Delicate glowing golden fairy-dust spiral garland around bouquet crown!
        if wrap_t > 0.35:
            gar_a = smooth((wrap_t - 0.35) / 0.55)
            for i in range(44):
                u = i / 43.0
                ang = u * math.pi * 1.18 - 0.09
                gx = cx + sway * 0.5 + math.cos(ang + math.pi) * lerp(205, 195, u)
                gy = center_y + 18 + math.sin(ang) * 78 + math.sin(t * 2.2 + i * 0.45) * 3.5
                p = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 3.6 + i * 0.8))
                sz = int(10 + 10 * p)
                fg = pygame.transform.smoothscale(self.glow_gold, (sz, sz))
                fg.set_alpha(int(gar_a * p * 195))
                self.screen.blit(fg, fg.get_rect(center=(int(gx), int(gy))))

        # Soft pulsing luminous halo behind the bouquet crown
        if bouq_t > 0.15:
            p_b = 0.90 + 0.10 * math.sin(t * 1.5)
            hsz = int(420 * p_b)
            hb = pygame.transform.smoothscale(self.glow_pink, (hsz, int(hsz * 0.72)))
            hb.set_alpha(int(bouq_t * 72))
            self.screen.blit(hb, hb.get_rect(center=(int(cx + sway * 0.4), int(center_y - 10))))

        # 15 lush distinct dotted 3D roses!
        for dx, dy, sc, delay, sprite_idx in self.bouquet_layout:
            if delay == 0.0:
                bloom = ease_out_back(clamp((t - 12.35) / 2.8))
                fade = smooth((t - 12.2) / 0.85)
                rx = cx + sway
                ry = center_y + lerp(0.0, dy, bouq_t)
                cur_sc = lerp(1.24, sc, bouq_t) * clamp(bloom, 0.12, 1.08)
                rot_deg = math.sin(t * 0.8) * 5.0
            else:
                local = (t - (15.65 + delay)) / 1.85
                if local <= 0.0:
                    continue
                bloom = ease_out_back(clamp(local))
                fade = smooth(local * 1.6)
                e = ease_out_cubic(clamp(local * 1.15))
                rx = cx + sway + dx * e
                ry = center_y + dy * e
                cur_sc = sc * clamp(bloom, 0.10, 1.08)
                rot_deg = math.sin(t * 0.7 + sprite_idx) * 4.5

            spr = self.rose_sprites[sprite_idx]
            sz = max(12, int(spr.get_width() * cur_sc))
            rs = pygame.transform.rotozoom(spr, rot_deg, sz / spr.get_width())
            rs.set_alpha(int(fade * 255))
            self.screen.blit(rs, rs.get_rect(center=(int(rx), int(ry))))

        # Sparkling dewdrop star-glints across the full bouquet!
        if bouq_t > 0.55:
            tw_a = smooth((bouq_t - 0.55) / 0.45)
            for tx, ty, ph, spd, is_white in self.twinkles:
                val = math.sin(t * spd + ph)
                if val > 0.62:
                    k = (val - 0.62) / 0.38
                    px, py = int(cx + sway * 0.5 + tx), int(center_y + ty)
                    arm = int(2 + k * 6)
                    col = (255, 252, 244) if is_white else GOLD_LIGHT
                    s_g = pygame.Surface((arm * 2 + 4, arm * 2 + 4), pygame.SRCALPHA)
                    mc = arm + 2
                    ac = int(tw_a * k * 230)
                    pygame.draw.line(s_g, col + (ac,), (mc - arm, mc), (mc + arm, mc), 1)
                    pygame.draw.line(s_g, col + (ac,), (mc, mc - arm), (mc, mc + arm), 1)
                    pygame.draw.circle(s_g, col + (ac,), (mc, mc), 1)
                    self.screen.blit(s_g, (px - mc, py - mc))

        # 3 glowing golden butterflies WITH trailing stardust sparkles!
        b_app = smooth((t - 17.5) / 1.4)
        if b_app > 0.08:
            orbits = [
                (0.0, 238, 52, -68, 0.72, 0.92),
                (2.1, 246, 46, 42, 0.64, 0.74),
                (3.7, 145, 28, -148, 0.86, 0.62),
            ]
            for ph, rx_o, ry_o, oy_o, spd, sc_b in orbits:
                for tr in range(8, 0, -1):
                    tt = t - tr * 0.08
                    tx = cx + math.cos(tt * spd + ph) * rx_o
                    ty = center_y + oy_o + math.sin(tt * spd * 2.0 + ph) * ry_o
                    tf = (1.0 - tr / 9.0) * b_app
                    sd = pygame.Surface((6, 6), pygame.SRCALPHA)
                    pygame.draw.circle(sd, GOLD_LIGHT + (int(tf * 165),), (3, 3), max(1, int(tf * 2.0)))
                    self.screen.blit(sd, (int(tx - 3), int(ty - 3)))
                bx = cx + math.cos(t * spd + ph) * rx_o
                by = center_y + oy_o + math.sin(t * spd * 2.0 + ph) * ry_o
                self._draw_butterfly(bx, by, t, ph, sc_b * b_app)

    def render(self):
        t = self.t
        self.screen.fill((0, 0, 0))

        breath = 0.88 + 0.12 * math.sin(t * 0.65)
        gs = int(580 * breath)
        amb = pygame.transform.smoothscale(self.glow_crimson, (gs, gs))
        self.screen.blit(amb, amb.get_rect(center=(W // 2, 415)))

        for sx, sy, sr, ph, spd, col in self.stars:
            tw = 0.22 + 0.78 * (0.5 + 0.5 * math.sin(t * spd + ph))
            if tw > 0.3:
                pygame.draw.circle(self.screen, (int(col[0] * tw), int(col[1] * tw), int(col[2] * tw)), (int(sx), int(sy)), max(1, int(sr)))

        # Soft shooting stars streaking across the midnight sky
        for t0_s, x0_s, y0_s, dx_s, dy_s in self.shoots:
            if t0_s <= t <= t0_s + 0.95:
                p = (t - t0_s) / 0.95
                sx, sy = x0_s + dx_s * p, y0_s + dy_s * p
                sa = math.sin(p * math.pi)
                ss = pygame.Surface((W, H), pygame.SRCALPHA)
                pygame.draw.line(ss, GOLD_LIGHT + (int(sa * 170),), (int(sx), int(sy)), (int(sx - dx_s * 0.28), int(sy - dy_s * 0.28)), 2)
                pygame.draw.circle(ss, (255, 252, 240, int(sa * 240)), (int(sx), int(sy)), 2)
                self.screen.blit(ss, (0, 0))

        # Expanding golden ripple ring when rocket transforms into envelope
        if 2.55 <= t <= 4.1:
            rp = (t - 2.55) / 1.55
            rr = int(38 + rp * 255)
            rs_surf = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.circle(rs_surf, GOLD_LIGHT + (int((1.0 - rp) * 140),), (W // 2, 520), rr, 2)
            self.screen.blit(rs_surf, (0, 0))

        # Soft ground reflection light pool beneath bouquet
        if t > 15.8:
            gp_a = smooth((t - 15.8) / 2.2)
            gp = pygame.transform.smoothscale(self.glow_crimson, (380, 90))
            gp.set_alpha(int(gp_a * 115))
            self.screen.blit(gp, gp.get_rect(center=(W // 2, 742)))

        for px0, py0, pvy, pvx, tumb, vrot, p_idx in self.petals:
            py = (py0 + t * pvy) % (H + 50) - 25
            px = (px0 + t * pvx + math.sin(t * 0.75 + tumb) * 26) % (W + 50) - 25
            ps = self.petal_sprites[p_idx]
            pr = pygame.transform.rotate(ps, math.degrees(t * vrot * 0.7 + tumb))
            pr.set_alpha(158)
            self.screen.blit(pr, pr.get_rect(center=(int(px), int(py))))

        self._draw_paper_rocket(t)
        self._draw_dotted_envelope(t)
        self._draw_rose_and_bouquet(t)
        self._draw_letter_card(t)

        for fx0, fy0, sc_f, fvy, fph, famp in self.fireflies:
            fy = (fy0 + t * fvy) % H
            fx = (fx0 + math.sin(t * 0.9 + fph) * famp) % W
            pulse = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * 2.5 + fph))
            sz = int(20 * sc_f)
            fg = pygame.transform.smoothscale(self.glow_gold, (sz, sz))
            fg.set_alpha(int(pulse * 215))
            self.screen.blit(fg, fg.get_rect(center=(int(fx), int(fy))))

        intro_a = smooth(t / 0.85) * (1.0 - smooth((t - 4.2) / 0.85))
        if intro_a > 0.04:
            s = self.font_intro.render(INTRO_TEXT, True, (244, 240, 236))
            s.set_alpha(int(intro_a * 238))
            self.screen.blit(s, s.get_rect(center=(W // 2, 104)))

        outro_a = smooth((t - 18.0) / 1.4)
        if outro_a > 0.04:
            s = self.font_outro.render(OUTRO_TEXT, True, GOLD_LIGHT)
            s.set_alpha(int(outro_a * 255))
            self.screen.blit(s, s.get_rect(center=(W // 2, 104)))

        hint = self.font_hint.render("Click / R: replay  •  Space: pause  •  Esc: close", True, (86, 94, 108))
        self.screen.blit(hint, hint.get_rect(center=(W // 2, H - 24)))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    running = False
                elif ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        running = False
                    elif ev.key == pygame.K_SPACE:
                        self.playing = not self.playing
                    elif ev.key == pygame.K_r:
                        self.t = 0.0
                        self.playing = True
                elif ev.type == pygame.MOUSEBUTTONDOWN:
                    self.t = 0.0
                    self.playing = True

            if self.playing:
                self.t = (self.t + dt) % DURATION
            self.render()
        pygame.quit()


if __name__ == "__main__":
    DottedGrandBouquetApp().run()
