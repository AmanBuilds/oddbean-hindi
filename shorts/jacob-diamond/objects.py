"""Objects of 'The Diamond That Became a Paperweight' (Jacob Diamond, Hyderabad Nizams).
Detailed set: procedural marble, wood grain, Persian carpet, jali lattice, tiles, velvet, brilliant-cut gem. Fictional art."""
from rc.api import *
import math
import numpy as np
import cv2
from PIL import Image
from rc import scenery as sc
from rc.world import Quad, Tex

GOLD, GOLD_D, MARBLE, CREAM = "#d8b24a", "#a9822a", "#efe6d2", "#e9d9a8"
VELVET, WOOD, WOOD_D = "#8e1c2c", "#6a4528", "#4a2f1a"


# ================================================================== procedural textures (numpy / cv2)
def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def _fbm(N, rng, octaves=5, base=4):
    out = np.zeros((N, N), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = max(2, base * (2 ** o))
        g = rng.random((n, n)).astype(np.float32)
        out += amp * cv2.resize(g, (N, N), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.5
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


_CACHE = {}


def _cached(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]


def marble_img(N=512, seed=1, base="#efe9dc", vein="#8d877c", warm=0.0):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 3)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        v = np.abs(np.sin((xx * 5.0 + yy * 2.0 + n * 3.2) * np.pi))
        v = np.clip(1.0 - v * 9.0, 0, 1) ** 1.4
        v2 = np.abs(np.sin((yy * 7.0 - xx * 3.0 + n * 4.6) * np.pi))
        v2 = np.clip(1.0 - v2 * 14.0, 0, 1) ** 1.6 * 0.6
        m = np.clip(v + v2, 0, 1)[..., None]
        b, vc = _rgb(base), _rgb(vein)
        cloud = (0.94 + 0.1 * n)[..., None]
        col = b * cloud * (1 - 0.55 * m) + vc * 0.55 * m
        col[..., 0] += warm * 6
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("marble", N, seed, base, vein, warm), make)


def wood_img(N=512, seed=2, base="#5a3420", dark="#2a170c", stretch=1.0):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 4, 3)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        g = np.sin((xx * 38.0 * stretch + n * 9.0) * np.pi * 2) * 0.5 + 0.5
        g = g * 0.6 + n * 0.4
        b, d = _rgb(base), _rgb(dark)
        col = b * (1 - g[..., None] * 0.55) + d * (g[..., None] * 0.55)
        pores = (rng.random((N, N)) > 0.985).astype(np.float32)
        col = col * (1 - 0.25 * cv2.GaussianBlur(pores, (0, 0), 0.8)[..., None])
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("wood", N, seed, base, dark, stretch), make)


def velvet_img(N=256, seed=3, base="#8e1c2c"):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 3, 4)
        fine = rng.random((N, N)).astype(np.float32)
        col = _rgb(base)[None, None, :] * (0.82 + 0.3 * n[..., None] + 0.12 * fine[..., None])
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("velvet", N, seed, base), make)


def leather_img(N=256, seed=4, base="#2c4a3a"):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 8)
        col = _rgb(base)[None, None, :] * (0.78 + 0.4 * n[..., None])
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("leather", N, seed, base), make)


def carpet_img(W_=512, H_=1024, seed=5):
    """Persian runner: crimson field, navy and gold borders, a row of medallions, small lozenges, tassel fringe"""
    def make():
        rng = np.random.default_rng(seed)
        img = np.zeros((H_, W_, 3), np.uint8)
        img[:] = (125, 21, 34)
        n = _fbm(max(W_, H_), rng, 4, 6)[:H_, :W_]
        img = np.clip(img.astype(np.float32) * (0.85 + 0.3 * n[..., None]), 0, 255).astype(np.uint8)
        gold, navy, cream, teal = (216, 178, 74), (24, 38, 78), (236, 224, 190), (36, 110, 118)
        b = int(W_ * 0.07)
        cv2.rectangle(img, (0, 0), (W_ - 1, H_ - 1), navy, b)
        cv2.rectangle(img, (b, b), (W_ - 1 - b, H_ - 1 - b), gold, max(2, b // 6))
        cv2.rectangle(img, (b + b // 3, b + b // 3), (W_ - 1 - b - b // 3, H_ - 1 - b - b // 3), cream, max(1, b // 12))
        for yy in range(int(b * 0.3), H_, int(b * 0.9)):
            cv2.circle(img, (b // 2, yy), b // 4, gold, -1)
            cv2.circle(img, (W_ - b // 2, yy), b // 4, gold, -1)
        cx = W_ // 2
        for k, cy in enumerate(range(int(H_ * 0.12), H_, int(H_ * 0.26))):
            r = int(W_ * 0.27)
            pts = np.array([[cx, cy - r * 1.25], [cx + r, cy], [cx, cy + r * 1.25], [cx - r, cy]], np.int32)
            cv2.fillPoly(img, [pts], navy)
            cv2.polylines(img, [pts], True, gold, 4, cv2.LINE_AA)
            r2 = int(r * 0.62)
            pts2 = np.array([[cx, cy - r2 * 1.25], [cx + r2, cy], [cx, cy + r2 * 1.25], [cx - r2, cy]], np.int32)
            cv2.fillPoly(img, [pts2], teal if k % 2 == 0 else (150, 38, 52))
            cv2.polylines(img, [pts2], True, cream, 3, cv2.LINE_AA)
            cv2.circle(img, (cx, cy), int(r * 0.2), gold, -1, cv2.LINE_AA)
            for dx in (-1, 1):
                cv2.circle(img, (cx + dx * int(r * 1.35), cy), int(r * 0.16), gold, -1, cv2.LINE_AA)
        for y in range(int(H_ * 0.06), H_, 38):
            for x in (int(W_ * 0.23), int(W_ * 0.77)):
                cv2.drawMarker(img, (x, y), (200, 150, 70), cv2.MARKER_DIAMOND, 12, 2, cv2.LINE_AA)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("carpet", W_, H_, seed), make)


def jali_img(N=256, seed=6, stone="#efe3c4", glow="#bfe0f0"):
    """pierced stone lattice: eight point stars on a grid, bright sky shows through the holes"""
    def make():
        st, gl = _rgb(stone), _rgb(glow)
        img = np.zeros((N, N, 3), np.float32)
        img[:] = st
        cells = 4
        s = N // cells
        mask = np.zeros((N, N), np.uint8)
        for i in range(cells):
            for j in range(cells):
                cx, cy = i * s + s // 2, j * s + s // 2
                pts = []
                for k in range(16):
                    a = k * math.pi / 8
                    r = s * (0.42 if k % 2 == 0 else 0.22)
                    pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
                cv2.fillPoly(mask, [np.array(pts, np.int32)], 255)
                cv2.circle(mask, (cx + s // 2, cy + s // 2), s // 8, 255, -1)
        m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
        img = img * (1 - m) + gl * m
        edge = cv2.Canny(mask, 50, 150).astype(np.float32)[..., None] / 255
        img = img * (1 - 0.45 * edge)
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("jali", N, seed, stone, glow), make)


def tile_img(N=256, seed=7):
    """Mughal paving: turquoise and cream star tiles"""
    def make():
        img = np.zeros((N, N, 3), np.uint8)
        img[:] = (236, 224, 190)
        for i in range(2):
            for j in range(2):
                cx, cy = i * N // 2 + N // 4, j * N // 2 + N // 4
                pts = []
                for k in range(16):
                    a = k * math.pi / 8
                    r = N * (0.2 if k % 2 == 0 else 0.1)
                    pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
                cv2.fillPoly(img, [np.array(pts, np.int32)], (31, 128, 160))
                cv2.circle(img, (cx, cy), N // 18, (236, 224, 190), -1, cv2.LINE_AA)
        cv2.rectangle(img, (0, 0), (N - 1, N - 1), (176, 150, 96), 2)
        cv2.line(img, (N // 2, 0), (N // 2, N - 1), (176, 150, 96), 1)
        cv2.line(img, (0, N // 2), (N - 1, N // 2), (176, 150, 96), 1)
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 3, 4)
        img = np.clip(img.astype(np.float32) * (0.93 + 0.12 * n[..., None]), 0, 255).astype(np.uint8)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("tile", N, seed), make)


def pool_img(N=512, seed=8):
    def make():
        rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        n = _fbm(N, rng, 4, 5)
        w = np.sin((xx * 14 + n * 4) * np.pi) * 0.5 + 0.5
        top, deep = _rgb("#7fd2e6"), _rgb("#117fa6")
        col = deep * (1 - (0.55 * w[..., None] + 0.2 * n[..., None])) + top * (0.55 * w[..., None] + 0.2 * n[..., None])
        sky = np.clip(1.0 - yy * 1.2, 0, 1)[..., None]
        col = col * (1 - 0.25 * sky) + _rgb("#e9d9a8") * 0.25 * sky
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("pool", N, seed), make)


def gem_image(N=512):
    """brilliant cushion cut seen from above: faceted rings, cool whites, fire flecks, soft glow, transparent corners"""
    def make():
        rng = np.random.default_rng(11)
        S = 4
        M = N * S
        img = np.zeros((M, M, 4), np.uint8)
        cx = cy = M // 2
        def oct_pts(r, rot=0.0):
            pts = []
            for k in range(8):
                a = rot + k * math.pi / 4 + math.pi / 8
                rr = r / math.cos(math.pi / 8) * 0.96
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            return pts
        R = [0.47 * M, 0.37 * M, 0.25 * M, 0.14 * M]
        rings = [oct_pts(R[0]), oct_pts(R[1], 0.0), oct_pts(R[2], 0.0), oct_pts(R[3], 0.0)]
        light = -2.2
        base = np.array([208, 230, 242], np.float32)
        def shade(a, bias):
            f = 0.62 + 0.38 * math.cos(a - light)
            tint = np.array([math.sin(a * 3) * 10, math.sin(a * 5 + 1) * 8, 12], np.float32)
            return np.clip(base * (f * bias) + tint, 0, 255)
        for ri in range(3):
            o, i = rings[ri], rings[ri + 1]
            for k in range(8):
                k2 = (k + 1) % 8
                a = (k + 0.5) * math.pi / 4 + math.pi / 8
                quad = np.array([o[k], o[k2], i[k2], i[k]], np.int32)
                cv2.fillConvexPoly(img, quad, tuple(int(v) for v in shade(a, 1.0 - 0.07 * ri)) + (255,), cv2.LINE_AA)
                mid = np.array([[(o[k][0] + o[k2][0]) / 2, (o[k][1] + o[k2][1]) / 2], i[k], i[k2]], np.int32)
                cv2.fillConvexPoly(img, mid, tuple(int(v) for v in shade(a + 0.5, 1.05 - 0.05 * ri)) + (255,), cv2.LINE_AA)
        cv2.fillConvexPoly(img, np.array(rings[3], np.int32), (244, 250, 255, 255), cv2.LINE_AA)
        for ring in rings:
            cv2.polylines(img, [np.array(ring, np.int32)], True, (120, 170, 200, 255), 3, cv2.LINE_AA)
        for k in range(8):
            for ri in range(3):
                cv2.line(img, tuple(int(v) for v in rings[ri][k]), tuple(int(v) for v in rings[ri + 1][k]), (130, 180, 205, 255), 2, cv2.LINE_AA)
        tbl = rings[3]
        cv2.fillConvexPoly(img, np.array([tbl[5], tbl[6], tbl[7], tbl[0]], np.int32), (255, 255, 255, 255), cv2.LINE_AA)
        for _ in range(26):
            k = int(rng.integers(0, 8)); ri = int(rng.integers(0, 3))
            p0, p1 = rings[ri][k], rings[ri + 1][k]
            t = rng.random()
            px, py = int(p0[0] * (1 - t) + p1[0] * t), int(p0[1] * (1 - t) + p1[1] * t)
            col = [(255, 120, 150), (255, 220, 120), (120, 200, 255), (150, 255, 190)][int(rng.integers(0, 4))]
            cv2.circle(img, (px, py), int(M * 0.008), col + (255,), -1, cv2.LINE_AA)
        out = Image.fromarray(img, "RGBA").resize((N, N), Image.LANCZOS)
        a = np.array(out)
        glow = cv2.GaussianBlur(a[..., 3].astype(np.float32), (0, 0), N * 0.05)
        gl = np.zeros((N, N, 4), np.uint8)
        gl[..., :3] = (210, 236, 250)
        gl[..., 3] = np.clip(glow * 0.35, 0, 255).astype(np.uint8)
        res = Image.alpha_composite(Image.fromarray(gl, "RGBA"), out)
        return res
    return _cached(("gem", N), make)


def _paste_tex(img):
    def f(p, w, h):
        p.paste(img, 0, 0, w, h)
    return f


def _decal(W, img, cx, cz, w, d, y=0.003, repeat=(1, 1), opacity=1.0, subdiv=(2, 2), glow=0.0):
    rep = repeat if repeat != (1, 1) else None
    kw = dict(layer=3, normal=(0, 1, 0), subdiv=subdiv, opacity=opacity)
    if rep:
        kw["repeat"] = rep
    q = Quad((cx - w / 2, y, cz - d / 2), (w, 0, 0), (0, 0, d), Tex(img, repeat=bool(rep)), **kw)
    q.glow = glow
    W.floor_decals.append(q)
    return q


# ================================================================== the gem
def gem_paint(p, w, h, t=0.0):
    p.paste(gem_image(), 0, 0, w, h)
    cx, cy = w / 2, h / 2
    r = min(w, h) * 0.46
    k = (t * 0.5) % 1.0
    for j, (ox, oy, ph) in enumerate(((-0.35, -0.38, 0.0), (0.28, 0.1, 0.4), (-0.1, 0.3, 0.7))):
        q = (k + ph) % 1.0
        s = r * 0.22 * max(0.0, math.sin(q * math.pi)) ** 2
        if s > 0.5:
            gx, gy = cx + ox * r * 2, cy + oy * r * 2
            p.line([(gx - s, gy), (gx + s, gy)], 3, "#ffffff")
            p.line([(gx, gy - s), (gx, gy + s)], 3, "#ffffff")
            p.line([(gx - s * 0.55, gy - s * 0.55), (gx + s * 0.55, gy + s * 0.55)], 2, "#ffffff")
            p.line([(gx - s * 0.55, gy + s * 0.55), (gx + s * 0.55, gy - s * 0.55)], 2, "#ffffff")
            p.circle(gx, gy, s * 0.3, "#ffffff", 0.0)


def diamond(W, x, y, z, size=0.5, name="jacob_diamond", glow=0.15, visible=None):
    kit.card(W, (x, y, z), (size, size), gem_paint, anim=True, name=name, shadow=False, glow=glow, ink=0.0, visible=visible)
    return (x, y + size / 2, z)


# ================================================================== 1. silver tray with red velvet, the stone, loupe and tweezers
def velvet_tray(W, x, z, ry=0.0, scale=1.0, y0=0.0):
    def rim(p, w, h):
        p.rect(0, 0, w, h, "#d6dae2", 1.0)
        for i in range(24):
            p.circle(w * (i + 0.5) / 24, h * 0.5, h * 0.22, "#aeb4bf", 0.0)
    def cushion(p, w, h):
        p.paste(velvet_img(), 0, 0, w, h)
        p.rect(w * 0.02, h * 0.04, w * 0.96, h * 0.92, None, 1.0, r=10, color="#d8b24a")
    parts = [
        dict(b=(0, 0.0, 0, 1.6, 0.06, 1.1), color="#cfd3da", kind="metal"),
        dict(b=(0, 0.06, -0.53, 1.6, 0.1, 0.06), color="#e6e9ee", kind="metal", front=rim),
        dict(b=(0, 0.06, 0.53, 1.6, 0.1, 0.06), color="#e6e9ee", kind="metal", front=rim),
        dict(b=(-0.77, 0.06, 0, 0.06, 0.1, 1.1), color="#e6e9ee", kind="metal"),
        dict(b=(0.77, 0.06, 0, 0.06, 0.1, 1.1), color="#e6e9ee", kind="metal"),
        dict(b=(0, 0.06, 0, 1.44, 0.07, 0.96), color=VELVET, kind="flat", top=VELVET),
        dict(b=(-0.52, 0.13, 0.2, 0.26, 0.012, 0.2), color="#f1e9d4", kind="flat", ry=12),               # cloth
        dict(b=(0.5, 0.13, 0.22, 0.34, 0.01, 0.015), color="#c9ced6", kind="metal", ry=-24),             # tweezers
        dict(b=(0.52, 0.13, 0.26, 0.34, 0.01, 0.015), color="#c9ced6", kind="metal", ry=-14),
    ]
    for pr in parts:
        b = list(pr['b']); b[1] += y0 / scale; pr['b'] = tuple(b)
    sc.assemble(W, parts, x, z, ry, scale)
    diamond(W, x, 0.13 * scale + y0, z, size=0.62 * scale, name="tray_gem", glow=0.15)
    return (x, 0.5 * scale + y0, z)


# ================================================================== 2. the jooti: embroidered shoe, curled toe, red sole, hides the stone
def jooti(W, x, z, ry=0.0, scale=1.0, gem=True, gem_visible=None):
    def upper(p, w, h):
        p.paste(velvet_img(base="#7a1f2b"), 0, 0, w, h)
        p.line([(0, h * 0.1), (w, h * 0.1)], 4, "#d8b24a")
        p.line([(0, h * 0.9), (w, h * 0.9)], 4, "#d8b24a")
        n = 7
        for i in range(n):
            cx_ = w * (i + 0.5) / n
            for a in range(8):
                ang = a * math.pi / 4
                p.line([(cx_, h * 0.5), (cx_ + math.cos(ang) * h * 0.26, h * 0.5 + math.sin(ang) * h * 0.26)], 2, "#d8b24a")
            p.circle(cx_, h * 0.5, h * 0.1, "#d8b24a", 0.0)
            p.circle(cx_, h * 0.5, h * 0.04, "#7a1f2b", 0.0)
    def sole(p, w, h):
        p.rect(0, 0, w, h, "#2a1810", 1.0)
        p.rect(0, 0, w, h * 0.35, "#a8321f", 0.0)
    parts = [
        dict(b=(0, 0.0, 0, 1.0, 0.05, 0.34), color="#2a1810", kind="wood", front=sole),
        dict(b=(0, 0.05, 0, 1.0, 0.025, 0.34), color="#a8321f", kind="flat"),
        dict(b=(-0.12, 0.075, 0, 0.66, 0.24, 0.33), color="#7a1f2b", kind="flat", front=upper),
        dict(b=(0.40, 0.075, 0, 0.3, 0.16, 0.28), color="#7a1f2b", kind="flat", front=upper),
        dict(b=(0.58, 0.075, 0, 0.16, 0.22, 0.22), color="#7a1f2b", kind="flat"),
        dict(b=(0.68, 0.12, 0, 0.1, 0.3, 0.18), color="#7a1f2b", kind="flat"),
        dict(b=(0.74, 0.28, 0, 0.1, 0.22, 0.14), color="#7a1f2b", kind="flat"),
        dict(b=(0.79, 0.44, 0, 0.07, 0.1, 0.1), color=GOLD, kind="metal"),
        dict(b=(-0.5, 0.0, 0, 0.12, 0.2, 0.36), color="#2a1810", kind="wood"),
        dict(b=(-0.22, 0.315, 0, 0.36, 0.02, 0.24), color="#150c08", kind="flat", collide=False),
        dict(b=(-0.22, 0.30, 0, 0.34, 0.06, 0.22), color="#efe2c2", kind="plaster"),
        dict(b=(-0.3, 0.30, 0.04, 0.14, 0.05, 0.12), color="#e0d2ae", kind="plaster", ry=20),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    if gem:
        diamond(W, x - 0.22 * scale, 0.32 * scale, z + 0.06, size=0.2 * scale, name="shoe_gem", glow=0.1, visible=gem_visible)
    return (x, 0.3 * scale, z)


# ================================================================== 3. bookshelf
def bookshelf(W, x, z, ry=0.0, scale=1.0, w=3.2, h=2.6):
    def shelves(p, ww, hh):
        p.paste(wood_img(seed=21), 0, 0, ww, hh)
        rows = 4
        rng = np.random.default_rng(3)
        cols = ["#7a1f2b", "#1f3a5a", "#2e5a3a", "#8a6a2a", "#4a2f5a", "#a8321f", "#c9b78a", "#2a3a4a"]
        for r_ in range(rows):
            y0 = hh * (0.06 + r_ * 0.235)
            p.rect(ww * 0.03, y0 + hh * 0.2, ww * 0.94, hh * 0.018, "#3a2314", 1.0)
            x0 = ww * 0.05
            while x0 < ww * 0.93:
                bw = ww * float(rng.uniform(0.018, 0.04))
                bh = hh * float(rng.uniform(0.13, 0.195))
                p.rect(x0, y0 + hh * 0.2 - bh, bw, bh, cols[int(rng.integers(0, len(cols)))], 0.6)
                p.line([(x0 + bw * 0.5, y0 + hh * 0.2 - bh * 0.8), (x0 + bw * 0.5, y0 + hh * 0.2 - bh * 0.4)], 2, "#d8b24a")
                x0 += bw
    parts = [
        dict(b=(0, 0.0, 0, w, h, 0.45), color="#4a2f1a", kind="wood", front=shelves),
        dict(b=(0, h, 0, w + 0.2, 0.12, 0.55), color="#3a2314", kind="wood"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, h * 0.5, z)


# ================================================================== 4. the desk: rosewood, leather inset, brass lamp, ink stand, papers, gold-claw paperweight
def nizam_desk(W, x, z, ry=0.0, scale=1.0, gem=True, gem_visible=None):
    def carved(p, w, h):
        p.paste(wood_img(seed=31, base="#4e2a18", dark="#2a150a"), 0, 0, w, h)
        p.rect(w * 0.03, h * 0.12, w * 0.43, h * 0.76, None, 1.0, r=4, color="#1a0d06")
        p.rect(w * 0.54, h * 0.12, w * 0.43, h * 0.76, None, 1.0, r=4, color="#1a0d06")
        for k in range(2):
            ox = w * (0.03 + k * 0.51)
            p.circle(ox + w * 0.215, h * 0.5, h * 0.11, "#c9a23a", 1.0)
            p.circle(ox + w * 0.215, h * 0.5, h * 0.045, "#7a5a1a", 0.0)
            for a in range(8):
                ang = a * math.pi / 4
                p.line([(ox + w * 0.215 + math.cos(ang) * h * 0.14, h * 0.5 + math.sin(ang) * h * 0.14),
                        (ox + w * 0.215 + math.cos(ang) * h * 0.24, h * 0.5 + math.sin(ang) * h * 0.24)], 2, "#c9a23a")
    def top(p, w, h):
        p.paste(wood_img(seed=32, base="#4e2a18", dark="#2a150a"), 0, 0, w, h)
        p.rect(w * 0.04, h * 0.06, w * 0.92, h * 0.88, "#26412f", 1.0, r=3)
        p.paste(leather_img(seed=33, base="#27432f"), w * 0.04, h * 0.06, w * 0.92, h * 0.88)
        p.rect(w * 0.04, h * 0.06, w * 0.92, h * 0.88, None, 1.0, r=3, color="#c9a23a")
    def papers(p, w, h):
        p.rect(0, 0, w, h, "#f2ecda", 1.0)
        for i in range(9):
            y = h * (0.1 + i * 0.1)
            x0 = w * 0.1
            while x0 < w * 0.86:
                seg = w * float(np.random.default_rng(int(y * 100 + x0)).uniform(0.04, 0.12))
                p.line([(x0, y), (min(w * 0.9, x0 + seg), y + h * 0.008)], 2, "#2a3a5a")
                x0 += seg + w * 0.03
        p.circle(w * 0.82, h * 0.86, h * 0.07, "#a8321f", 1.0)
    parts = [
        dict(b=(0, 0.0, 0, 3.0, 0.8, 1.5), color="#4e2a18", kind="flat", front=carved),
        dict(b=(0, 0.8, 0, 3.2, 0.1, 1.7), color="#3d2314", kind="flat", top="#3d2314"),
        dict(b=(0.3, 0.9, 0.1, 1.0, 0.012, 1.1), color="#f2ecda", kind="flat", ry=6, front=papers),
        dict(b=(-0.25, 0.9, 0.2, 0.9, 0.012, 1.0), color="#ece4cc", kind="flat", ry=-9, front=papers),
        dict(b=(-1.2, 0.9, -0.4, 0.34, 0.06, 0.26), color="#1d1d22", kind="metal"),               # ink stand
        dict(b=(-1.28, 0.96, -0.4, 0.09, 0.07, 0.09), color="#c9a23a", kind="metal"),
        dict(b=(-1.12, 0.96, -0.4, 0.09, 0.07, 0.09), color="#c9a23a", kind="metal"),
        dict(b=(-1.2, 0.96, -0.32, 0.03, 0.42, 0.03), color="#f4f1ea", kind="flat", ry=14, collide=False),
        dict(b=(-1.1, 0.9, 0.3, 0.5, 0.18, 0.38), color="#1f3a5a", kind="flat"),                  # book stack
        dict(b=(-1.1, 1.08, 0.3, 0.46, 0.14, 0.34), color="#7a1f2b", kind="flat", ry=6),
        dict(b=(-1.1, 1.22, 0.3, 0.4, 0.1, 0.3), color="#2e5a3a", kind="flat", ry=-5),
        dict(b=(1.25, 0.9, -0.45, 0.16, 0.78, 0.16), color=GOLD_D, kind="metal"),                # lamp stem
        dict(b=(1.25, 0.9, -0.45, 0.38, 0.06, 0.38), color=GOLD_D, kind="metal"),
        dict(b=(1.25, 1.68, -0.45, 0.58, 0.3, 0.58), color="#2f8a5a", kind="flat", glow=0.55),   # green glass shade
        dict(b=(1.25, 1.98, -0.45, 0.62, 0.05, 0.62), color=GOLD_D, kind="metal"),
        dict(b=(0.3, 0.9, 0.15, 0.46, 0.05, 0.46), color=GOLD, kind="metal"),                    # gold claw base
        dict(b=(0.3, 0.95, 0.15, 0.36, 0.06, 0.36), color="#e0bf5a", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    kit.box(W, x, 0.9 * scale, z, 3.0 * scale, 0.012, 1.5 * scale, color="#27432f", kind="flat", top="#27432f",
            front=None, collide=False)
    # chair behind the desk
    def chair_back(p, w, h):
        p.paste(velvet_img(base="#5a1520"), 0, 0, w, h)
        for i in range(4):
            for j in range(5):
                p.circle(w * (0.15 + i * 0.23), h * (0.12 + j * 0.19), 3, "#d8b24a", 0.0)
    sc.assemble(W, [
        dict(b=(0, 0.0, -1.5, 1.2, 0.5, 0.9), color="#5a1520", kind="flat", top="#6a1a28"),
        dict(b=(0, 0.5, -1.9, 1.2, 1.4, 0.15), color="#5a1520", kind="flat", front=chair_back),
        dict(b=(-0.62, 0.0, -1.5, 0.12, 1.4, 0.9), color="#3d2314", kind="wood"),
        dict(b=(0.62, 0.0, -1.5, 0.12, 1.4, 0.9), color="#3d2314", kind="wood"),
    ], x, z, ry, scale)
    if gem:
        diamond(W, x + 0.3 * scale, 1.0 * scale, z + 0.15 * scale, size=0.44 * scale, name="desk_gem", glow=0.1, visible=gem_visible)
    return (x, 1.0 * scale, z)


# ================================================================== 5. palace hall dressing: marble floor + carpet + fluted pillars + cusped arches + jali + divan + chandelier
def _cusp_arch(p, ww, hh, fill="#1f5560", trim="#d8b24a"):
    pts = []
    n = 9
    for i in range(n + 1):
        a = math.pi * (1 - i / n)
        pts.append((ww * 0.5 + math.cos(a) * ww * 0.36, hh * 0.46 - math.sin(a) * hh * 0.34))
    # scalloped edge: small bumps outward
    sc_pts = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        sc_pts.append((x0, y0))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = (y1 - y0), -(x1 - x0)
        ln = math.hypot(nx, ny) or 1
        sc_pts.append((mx + nx / ln * ww * 0.035, my + ny / ln * ww * 0.035))
    sc_pts.append(pts[-1])
    poly = [(ww * 0.14, hh)] + [(ww * 0.14, hh * 0.46)] + sc_pts + [(ww * 0.86, hh * 0.46), (ww * 0.86, hh)]
    p.shape(poly, fill, 1.0)
    p.grad(poly, "#2f7f8c", "#10303a", (ww * 0.5, hh * 0.2), (ww * 0.5, hh))
    p.line(poly[1:-1], 5, trim)
    inner = [(ww * 0.22, hh), (ww * 0.22, hh * 0.5), (ww * 0.5, hh * 0.22), (ww * 0.78, hh * 0.5), (ww * 0.78, hh)]
    p.shape(inner, None, 0.6, color="#e9d9a8")
    for i in range(5):
        p.circle(ww * (0.3 + i * 0.1), hh * 0.8, ww * 0.012, trim, 0.0)
    for r_ in (0.1, 0.2, 0.3):
        p.line([(ww * 0.28, hh * (0.62 + r_)), (ww * 0.72, hh * (0.62 + r_))], 2, "#c9a23a")


def palace_hall(W, x, z, w=18.0, d=11.0):
    """call after build_set creates the walls. everything stands on a marble floor with a Persian runner"""
    _decal(W, marble_img(seed=41), x, z, w, d, y=0.003, repeat=(int(w / 2.2), int(d / 2.2)), subdiv=(3, 3))
    _decal(W, marble_img(seed=42, base="#2d4a3a", vein="#d9d2a0"), x, z, w - 0.6, 0.8, y=0.0035)  # decorative border strip
    _decal(W, carpet_img(), x, z, 3.2, d, y=0.004)
    def pillar_front(p, ww, hh):
        p.paste(marble_img(seed=43), 0, 0, ww, hh)
        for i in range(7):
            xx = ww * (0.1 + i * 0.13)
            p.line([(xx, hh * 0.1), (xx, hh * 0.9)], 2, "#bdb5a2")
        p.rect(0, 0, ww, hh * 0.06, "#d8b24a", 0.8)
        p.rect(0, hh * 0.94, ww, hh * 0.06, "#d8b24a", 0.8)
    def arch_front(p, ww, hh):
        p.paste(marble_img(seed=44, base="#f1e8d2"), 0, 0, ww, hh)
        _cusp_arch(p, ww, hh)
    def jali_front(p, ww, hh):
        p.paste(jali_img(), 0, 0, ww, hh)
        p.rect(0, 0, ww, hh, None, 1.0, color="#a9822a")
    parts = []
    for i in range(4):
        zz = -d / 2 + 1.4 + i * 2.7
        for sx in (-1, 1):
            xx = sx * (w / 2 - 1.2)
            parts.append(dict(b=(xx, 0.0, zz, 0.9, 4.4, 0.9), color=MARBLE, kind="stone", front=pillar_front))
            parts.append(dict(b=(xx, 4.4, zz, 1.25, 0.34, 1.25), color=GOLD, kind="metal"))
            parts.append(dict(b=(xx, 0.0, zz, 1.15, 0.34, 1.15), color=GOLD_D, kind="metal"))
            parts.append(dict(b=(xx, 4.74, zz, 1.05, 0.2, 1.05), color=GOLD_D, kind="metal"))
    for i in range(4):
        parts.append(dict(b=(-w / 2 + 2.6 + i * (w - 5.2) / 3.0, 0.0, -d / 2 + 0.3, 3.2, 5.0, 0.3), color=CREAM, kind="stone", front=arch_front))
    parts.append(dict(b=(0, 5.0, -d / 2 + 0.3, w, 0.5, 0.4), color=GOLD_D, kind="metal"))
    # jali windows on the side walls (stone lattice lit from outside)
    for sx in (-1, 1):
        for i in range(3):
            parts.append(dict(b=(sx * (w / 2 - 0.12), 1.2, -d / 2 + 2.6 + i * 3.4, 0.14, 2.6, 1.8), color=CREAM, kind="stone", front=jali_front, sides=CREAM))
    # divan on a dais with a canopy
    parts += [
        dict(b=(0, 0.0, -d / 2 + 2.2, 5.0, 0.35, 2.6), color="#d9cfae", kind="stone"),
        dict(b=(0, 0.35, -d / 2 + 2.2, 3.4, 0.5, 1.5), color=GOLD, kind="metal"),
        dict(b=(0, 0.85, -d / 2 + 2.2, 3.2, 0.18, 1.3), color="#7a1f2b", kind="flat", top="#7a1f2b"),
        dict(b=(0, 1.0, -d / 2 + 2.85, 3.2, 1.4, 0.2), color="#7a1f2b", kind="flat"),
        dict(b=(0, 2.4, -d / 2 + 2.85, 3.5, 0.18, 0.28), color=GOLD, kind="metal"),
        dict(b=(-1.4, 1.0, -d / 2 + 2.2, 0.5, 0.34, 0.34), color="#a8321f", kind="flat", ry=20),   # bolsters
        dict(b=(1.4, 1.0, -d / 2 + 2.2, 0.5, 0.34, 0.34), color="#a8321f", kind="flat", ry=-20),
    ]
    # chandelier with crystal glints
    parts.append(dict(b=(0, 4.2, 0, 0.1, 1.6, 0.1), color="#c9ced6", kind="metal", collide=False))
    parts.append(dict(b=(0, 4.1, 0, 1.8, 0.1, 1.8), color=GOLD, kind="metal", collide=False))
    parts.append(dict(b=(0, 3.9, 0, 1.2, 0.08, 1.2), color=GOLD, kind="metal", collide=False))
    for k in range(10):
        a = k / 10 * 2 * math.pi
        parts.append(dict(b=(math.cos(a) * 0.82, 4.2, math.sin(a) * 0.82, 0.12, 0.2, 0.12), color="#fff1c0", kind="flat", glow=1.0, collide=False))
        parts.append(dict(b=(math.cos(a) * 0.82, 3.62, math.sin(a) * 0.82, 0.04, 0.4, 0.04), color="#e6f4fb", kind="flat", glow=0.5, collide=False))
    # brass standing lamps and side tables
    for sx in (-1, 1):
        parts += [
            dict(b=(sx * 4.6, 0.0, -d / 2 + 1.4, 0.4, 0.12, 0.4), color=GOLD_D, kind="metal"),
            dict(b=(sx * 4.6, 0.12, -d / 2 + 1.4, 0.08, 1.5, 0.08), color=GOLD, kind="metal"),
            dict(b=(sx * 4.6, 1.62, -d / 2 + 1.4, 0.42, 0.32, 0.42), color="#ffe7a8", kind="flat", glow=0.8),
        ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    return (x, 1.0, z)


# ================================================================== 6. courtyard: tiled paving, long pool with jets, arcaded palace, chhatris, gardens
def courtyard(W, x, z, w=30.0, d=22.0):
    _decal(W, tile_img(), x, z, w, d, y=0.003, repeat=(int(w / 1.6), int(d / 1.6)), subdiv=(3, 3))
    _decal(W, marble_img(seed=51), x, z, 5.4, d * 0.78, y=0.0035, repeat=(2, 6))
    _decal(W, pool_img(), x, z, 3.8, d * 0.74, y=0.004, repeat=(1, 4), subdiv=(3, 6))
    def arcade(p, ww, hh):
        p.paste(marble_img(seed=52, base="#efe3c0", vein="#b9a77a"), 0, 0, ww, hh)
        n = 8
        for i in range(n):
            ax = ww * (i + 0.5) / n
            aw = ww / n * 0.74
            pts = []
            for k in range(13):
                a = math.pi * (1 - k / 12)
                pts.append((ax + math.cos(a) * aw / 2, hh * 0.46 - math.sin(a) * aw * 0.55))
            poly = [(ax - aw / 2, hh * 0.62)] + pts + [(ax + aw / 2, hh * 0.62)]
            p.shape(poly, "#1d4e5a", 1.0)
            p.grad(poly, "#2c7783", "#0d2a33", (ax, hh * 0.2), (ax, hh * 0.62))
            p.line(poly[1:-1], 4, "#d8b24a")
            p.rect(ax - aw * 0.1, hh * 0.46, aw * 0.2, hh * 0.16, "#0a1e26", 0.6)
            # upper windows with a little balcony
            p.rect(ax - aw * 0.22, hh * 0.72, aw * 0.44, hh * 0.18, "#1d4e5a", 1.0, r=4)
            p.rect(ax - aw * 0.3, hh * 0.89, aw * 0.6, hh * 0.035, "#d8b24a", 0.8)
        p.rect(0, hh * 0.62, ww, hh * 0.035, "#d8b24a", 0.0)
        p.rect(0, hh * 0.965, ww, hh * 0.035, "#a9822a", 0.0)
    parts = [
        dict(b=(0, 0.0, -d / 2 + 1.0, w, 8.0, 1.8), color="#efe3c0", kind="stone", front=arcade),
        dict(b=(0, 8.0, -d / 2 + 1.0, w + 0.6, 0.4, 2.1), color=GOLD_D, kind="metal"),
    ]
    for sx in (-1, 1):
        cx = sx * (w / 2 - 3.0)
        parts += [
            dict(b=(cx, 8.4, -d / 2 + 1.0, 3.0, 0.2, 3.0), color="#e8dbb4", kind="stone"),
            dict(b=(cx - 1.2, 8.6, -d / 2 + 1.0 - 1.2, 0.3, 2.2, 0.3), color="#e8dbb4", kind="stone"),
            dict(b=(cx + 1.2, 8.6, -d / 2 + 1.0 - 1.2, 0.3, 2.2, 0.3), color="#e8dbb4", kind="stone"),
            dict(b=(cx - 1.2, 8.6, -d / 2 + 1.0 + 1.2, 0.3, 2.2, 0.3), color="#e8dbb4", kind="stone"),
            dict(b=(cx + 1.2, 8.6, -d / 2 + 1.0 + 1.2, 0.3, 2.2, 0.3), color="#e8dbb4", kind="stone"),
            dict(b=(cx, 10.8, -d / 2 + 1.0, 3.2, 0.3, 3.2), color="#f1e8d2", kind="stone"),
            dict(b=(cx, 11.1, -d / 2 + 1.0, 2.2, 0.5, 2.2), color="#f1e8d2", kind="stone"),
            dict(b=(cx, 11.6, -d / 2 + 1.0, 1.2, 0.5, 1.2), color="#f1e8d2", kind="stone"),
            dict(b=(cx, 12.1, -d / 2 + 1.0, 0.12, 0.9, 0.12), color=GOLD, kind="metal"),
        ]
    # marble pool coping
    parts += [
        dict(b=(-2.1, 0.0, 0, 0.3, 0.18, d * 0.74), color="#f1e8d2", kind="stone"),
        dict(b=(2.1, 0.0, 0, 0.3, 0.18, d * 0.74), color="#f1e8d2", kind="stone"),
        dict(b=(0, 0.0, -d * 0.37, 4.4, 0.18, 0.3), color="#f1e8d2", kind="stone"),
        dict(b=(0, 0.0, d * 0.37, 4.4, 0.18, 0.3), color="#f1e8d2", kind="stone"),
    ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    # fountain jets: animated arcs of water
    def jet(p, ww, hh, t=0.0):
        for k in range(5):
            ph = (t * 0.9 + k * 0.2) % 1.0
            h_ = hh * (0.35 + 0.55 * math.sin(ph * math.pi))
            p.line([(ww / 2, hh), (ww / 2 + (k - 2) * ww * 0.12, hh - h_)], 3, "#e8f6fb")
            p.circle(ww / 2 + (k - 2) * ww * 0.12, hh - h_, ww * 0.02, "#ffffff", 0.0)
    for zz in (-6.0, 0.0, 6.0):
        kit.card(W, (x, 0.18, z + zz), (1.4, 1.8), jet, anim=True, name="jet", shadow=False, glow=0.2, ink=0.0)
    for sx in (-1, 1):
        for zz in (-6.0, 0.0, 6.0):
            kit.tree(W, x=x + sx * 5.6, z=z + zz, s=1.6)
    return (x, 1.0, z)


# ================================================================== 7. display case in a museum: dark marble, glass, spotlight, plaque
def display_case(W, x, z, ry=0.0, scale=1.0):
    _decal(W, marble_img(seed=61, base="#2d3138", vein="#8a8f9a"), x, z, 9.0, 9.0, y=0.003, repeat=(3, 3))
    def plaque(p, w, h):
        p.rect(0, 0, w, h, "#d8b24a", 1.0, r=3)
        p.text(w / 2, h * 0.38, "JACOB", 14, fill="#3a2a0a", ink=0.0)
        p.text(w / 2, h * 0.72, "DIAMOND", 11, fill="#3a2a0a", ink=0.0)
    parts = [
        dict(b=(0, 0.0, 0, 1.4, 1.0, 1.4), color="#2a2f3a", kind="stone", front=plaque and None),
        dict(b=(0, 0.0, 0.71, 0.7, 0.2, 0.02), color="#d8b24a", kind="metal", front=plaque),
        dict(b=(0, 1.0, 0, 1.5, 0.06, 1.5), color="#c9ced6", kind="metal"),
        dict(b=(-0.7, 1.06, -0.7, 0.05, 1.3, 0.05), color="#cfe6f2", kind="metal", collide=False),
        dict(b=(0.7, 1.06, -0.7, 0.05, 1.3, 0.05), color="#cfe6f2", kind="metal", collide=False),
        dict(b=(-0.7, 1.06, 0.7, 0.05, 1.3, 0.05), color="#cfe6f2", kind="metal", collide=False),
        dict(b=(0.7, 1.06, 0.7, 0.05, 1.3, 0.05), color="#cfe6f2", kind="metal", collide=False),
        dict(b=(0, 2.36, 0, 1.5, 0.05, 1.5), color="#cfe6f2", kind="metal", collide=False),
        dict(b=(0, 1.06, 0, 0.6, 0.16, 0.6), color=VELVET, kind="flat", top=VELVET),
        dict(b=(0, 3.0, 0, 0.1, 0.6, 0.1), color="#2a2f38", kind="metal", collide=False),
        dict(b=(0, 2.9, 0, 0.34, 0.16, 0.34), color="#fff3c8", kind="flat", glow=1.0, collide=False),
        # rope stanchions
        dict(b=(-1.8, 0.0, 1.6, 0.08, 0.9, 0.08), color=GOLD, kind="metal"),
        dict(b=(1.8, 0.0, 1.6, 0.08, 0.9, 0.08), color=GOLD, kind="metal"),
        dict(b=(0, 0.75, 1.6, 3.6, 0.04, 0.04), color="#8e1c2c", kind="flat", collide=False),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    diamond(W, x, 1.3 * scale, z, size=0.5 * scale, name="case_gem", glow=0.2)
    return (x, 1.5 * scale, z)


# ================================================================== held props
def held_case():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 40, hand[1] - 10, 80, 56, "#6a3a20", 1.0, r=5)
        pen.rect(hand[0] - 40, hand[1] - 10, 80, 12, "#8a4a2a", 0.9, r=3)
        pen.rect(hand[0] - 6, hand[1] + 6, 12, 10, "#d8b24a", 0.9, r=2)
        pen.line([(hand[0] - 14, hand[1] - 10), (hand[0] - 14, hand[1] - 24), (hand[0] + 14, hand[1] - 24), (hand[0] + 14, hand[1] - 10)], 5, "#3a2416")
    return paint


def held_charge_sheet():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 46, hand[1] - 96, 92, 90, "#fbfaf2", 1.0, r=3)
        pen.text(hand[0], hand[1] - 70, "CASE", 9, fill="#8a1f1f", ink=0.0)
        for k in range(4):
            pen.line([(hand[0] - 32, hand[1] - 52 + k * 11), (hand[0] + 32, hand[1] - 52 + k * 11)], 2, "#999999")
    return paint


# ================================================================== 8. courtroom (wood panelling with grain)
def courtroom(W, x, z, ry=0.0):
    def bench_front(p, w, h):
        p.paste(wood_img(seed=71, base="#6a4528", dark="#2c180c"), 0, 0, w, h)
        for i in range(4):
            p.rect(w * (0.06 + i * 0.235), h * 0.14, w * 0.2, h * 0.72, None, 1.0, r=3, color="#2c180c")
    def panel(p, w, h):
        p.paste(wood_img(seed=72, base="#7a5030", dark="#3a2010", stretch=0.6), 0, 0, w, h)
        for i in range(6):
            p.rect(w * (0.03 + i * 0.16), h * 0.1, w * 0.13, h * 0.8, None, 1.0, r=4, color="#2c180c")
    def seal(p, w, h):
        p.circle(w / 2, h / 2, w * 0.46, fill="#d8b24a", ink=1.0)
        p.circle(w / 2, h / 2, w * 0.34, fill="#f1d77a", ink=0.8)
        p.line([(w * 0.5, h * 0.25), (w * 0.5, h * 0.75)], 3, "#5a4a30")
        p.line([(w * 0.3, h * 0.32), (w * 0.7, h * 0.32)], 3, "#5a4a30")
        p.circle(w * 0.32, h * 0.52, w * 0.07, fill="#d8b24a", ink=0.8)
        p.circle(w * 0.68, h * 0.52, w * 0.07, fill="#d8b24a", ink=0.8)
    parts = [
        dict(b=(0, 0.0, -3.4, 12.0, 4.4, 0.3), color="#8d5f3a", kind="wood", front=panel),
        dict(b=(0, 0.0, -2.4, 6.0, 0.85, 1.4), color="#6a4528", kind="wood", front=bench_front),
        dict(b=(0, 0.85, -2.4, 6.4, 0.12, 1.7), color="#2c180c", kind="wood"),
        dict(b=(0, 0.0, -2.9, 1.6, 0.3, 1.0), color="#2c180c", kind="wood"),
        dict(b=(4.6, 0.0, -0.8, 2.4, 1.1, 1.6), color="#6a4528", kind="wood", front=bench_front),
        dict(b=(4.6, 1.1, -0.8, 2.6, 0.12, 1.8), color="#2c180c", kind="wood"),
        dict(b=(-4.6, 0.0, 0.2, 3.0, 0.9, 1.0), color="#6a4528", kind="wood", front=bench_front),
        dict(b=(1.6, 0.97, -1.9, 0.5, 0.1, 0.28), color="#3a2414", kind="wood"),
        dict(b=(1.6, 1.07, -1.9, 0.1, 0.4, 0.1), color="#8d5f3a", kind="wood", ry=35),
        dict(b=(1.8, 1.4, -1.9, 0.4, 0.17, 0.17), color="#5a3a22", kind="wood", ry=35),
        # ceiling fan blades hint
        dict(b=(0, 4.0, 0, 0.1, 0.5, 0.1), color="#2a2f38", kind="metal", collide=False),
        dict(b=(0, 3.9, 0, 2.6, 0.04, 0.3), color="#6a4528", kind="wood", collide=False),
        dict(b=(0, 3.9, 0, 0.3, 0.04, 2.6), color="#6a4528", kind="wood", collide=False),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x, 1.9, z - 3.22), (1.7, 1.7), seal, name="court_seal", shadow=False)
    return (x, 1.0, z - 2.4)


# ================================================================== small extras
def side_table(W, x, z, ry=0.0, scale=1.0):
    def top(p, w, h):
        p.paste(marble_img(seed=81, base="#f1e8d2"), 0, 0, w, h)
    parts = [
        dict(b=(0, 0.74, 0, 1.5, 0.06, 0.9), color="#f1e8d2", kind="stone", top="#efe6d2"),
        dict(b=(0, 0.68, 0, 1.4, 0.06, 0.8), color=GOLD, kind="metal"),
        dict(b=(-0.65, 0.0, -0.34, 0.08, 0.68, 0.08), color=GOLD, kind="metal"),
        dict(b=(0.65, 0.0, -0.34, 0.08, 0.68, 0.08), color=GOLD, kind="metal"),
        dict(b=(-0.65, 0.0, 0.34, 0.08, 0.68, 0.08), color=GOLD, kind="metal"),
        dict(b=(0.65, 0.0, 0.34, 0.08, 0.68, 0.08), color=GOLD, kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 0.8 * scale, z)


def tijori(W, x, z, ry=0.0, scale=1.0):
    """iron safe with a big dial and brass rivets"""
    def door(p, w, h):
        p.rect(0, 0, w, h, "#2f3a45", 1.0)
        p.rect(w * 0.06, h * 0.05, w * 0.88, h * 0.9, "#3a4753", 1.0, r=6)
        for i in range(9):
            for yy in (0.08, 0.92):
                p.circle(w * (0.09 + i * 0.105), h * yy, 3, "#c9a23a", 0.5)
        p.circle(w * 0.5, h * 0.45, w * 0.2, "#c9a23a", 1.0)
        p.circle(w * 0.5, h * 0.45, w * 0.16, "#2a2f38", 1.0)
        for a in range(24):
            ang = a * math.pi / 12
            p.line([(w * 0.5 + math.cos(ang) * w * 0.14, h * 0.45 + math.sin(ang) * w * 0.14),
                    (w * 0.5 + math.cos(ang) * w * 0.16, h * 0.45 + math.sin(ang) * w * 0.16)], 2, "#e8d9a0")
        p.line([(w * 0.5, h * 0.45), (w * 0.5 + w * 0.1, h * 0.45 - w * 0.08)], 5, "#e0bf5a")
        p.rect(w * 0.72, h * 0.75, w * 0.16, h * 0.04, "#c9a23a", 0.8)
        p.rect(w * 0.32, h * 0.08, w * 0.36, h * 0.07, "#c9a23a", 0.8, r=2)
    parts = [
        dict(b=(0, 0.1, 0, 1.4, 1.8, 1.0), color="#2f3a45", kind="metal", front=door),
        dict(b=(-0.6, 0.0, -0.4, 0.14, 0.1, 0.14), color="#1d1d22", kind="metal"),
        dict(b=(0.6, 0.0, -0.4, 0.14, 0.1, 0.14), color="#1d1d22", kind="metal"),
        dict(b=(-0.6, 0.0, 0.4, 0.14, 0.1, 0.14), color="#1d1d22", kind="metal"),
        dict(b=(0.6, 0.0, 0.4, 0.14, 0.1, 0.14), color="#1d1d22", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 1.0 * scale, z)


def shutter_window(W, x, z, ry=0.0):
    """a wall with a window, an open wooden shutter, and a gold necklace wedged under it as a doorstop"""
    def wall(p, w, h):
        p.paste(marble_img(seed=91, base="#e8dcc0", vein="#b9a77a"), 0, 0, w, h)
        p.rect(w * 0.18, h * 0.12, w * 0.5, h * 0.7, "#c9a23a", 1.0, r=4)
        p.rect(w * 0.2, h * 0.14, w * 0.46, h * 0.66, None, 1.0, r=3)
        p.grad([(w * 0.2, h * 0.14), (w * 0.66, h * 0.14), (w * 0.66, h * 0.8), (w * 0.2, h * 0.8)], "#7fb4e8", "#e6f1fa", (w * 0.4, h * 0.14), (w * 0.4, h * 0.8))
        p.line([(w * 0.43, h * 0.14), (w * 0.43, h * 0.8)], 4, "#c9a23a")
        p.line([(w * 0.2, h * 0.47), (w * 0.66, h * 0.47)], 4, "#c9a23a")
    def louvre(p, w, h):
        p.paste(wood_img(seed=92, base="#6a4528", dark="#2c180c"), 0, 0, w, h)
        for i in range(10):
            p.line([(w * 0.1, h * (0.08 + i * 0.09)), (w * 0.9, h * (0.08 + i * 0.09))], 3, "#2c180c")
    parts = [
        dict(b=(0, 0.0, 0, 4.4, 3.4, 0.3), color="#e8dcc0", kind="stone", front=wall),
        dict(b=(-1.4, 0.0, 0.5, 1.3, 2.3, 0.08), color="#6a4528", kind="wood", ry=-62, front=louvre),
        dict(b=(0, -0.0, 0.6, 5.2, 0.05, 1.6), color="#d9cfae", kind="stone"),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    def necklace(p, w, h):
        pts = []
        for i in range(21):
            a = math.pi * i / 20
            pts.append((w * 0.1 + i / 20 * w * 0.8, h * 0.18 + math.sin(a) * h * 0.45))
        for a_, b_ in zip(pts, pts[1:]):
            p.line([a_, b_], 4, "#e0bf5a")
        for (px, py) in pts[::2]:
            p.circle(px, py, w * 0.018, "#fff0b0", 0.0)
        p.paste(gem_image(), w * 0.5 - w * 0.09, h * 0.62, w * 0.18, w * 0.18)
    kit.card(W, (x - 1.55, 0.02, z + 0.95), (0.7, 0.45), necklace, name="necklace", shadow=True, ink=0.6)
    return (x, 1.3, z)


def held_gem():
    def paint(pen, hand, hands):
        pen.paste(gem_image(), hand[0] - 22, hand[1] - 54, 44, 44)
    return paint


OBJECTS = {
    "velvet_tray": lambda W, x, z: velvet_tray(W, x, z),
    "jooti": lambda W, x, z: jooti(W, x, z, scale=2.4),
    "nizam_desk": lambda W, x, z: nizam_desk(W, x, z),
    "palace_hall": lambda W, x, z: palace_hall(W, x, z),
    "courtyard": lambda W, x, z: courtyard(W, x, z),
    "display_case": lambda W, x, z: display_case(W, x, z),
    "bookshelf": lambda W, x, z: bookshelf(W, x, z),
    "courtroom": lambda W, x, z: courtroom(W, x, z),
    "tijori": lambda W, x, z: tijori(W, x, z),
    "shutter_window": lambda W, x, z: shutter_window(W, x, z),
    "side_table": lambda W, x, z: side_table(W, x, z),
}

CAM = {
    "velvet_tray": {"look": (0, 0.45, 0), "dist": 4.2, "yaw": -18, "height": 0.9},
    "jooti": {"look": (0.2, 0.5, 0), "dist": 7.5, "yaw": -34, "height": 1.4},
    "nizam_desk": {"look": (0, 1.3, 0), "dist": 7.5, "yaw": -22, "height": 1.8},
    "palace_hall": {"look": (0, 2.0, -2), "dist": 15, "yaw": -14, "height": 2.2},
    "courtyard": {"look": (0, 3.0, -4), "dist": 34, "yaw": -12, "height": 3.0},
    "display_case": {"look": (0, 1.6, 0), "dist": 7.0, "yaw": -20, "height": 1.6},
    "bookshelf": {"look": (0, 1.3, 0), "dist": 7.0, "yaw": -14, "height": 1.4},
    "courtroom": {"look": (0, 1.6, -2), "dist": 27, "yaw": -12, "height": 2.6},
    "tijori": {"look": (0, 1.0, 0), "dist": 7.5, "yaw": -18, "height": 1.3},
    "shutter_window": {"look": (0, 1.4, 0), "dist": 9.0, "yaw": -20, "height": 1.5},
    "side_table": {"look": (0, 0.8, 0), "dist": 5.0, "yaw": -18, "height": 1.2},
}
