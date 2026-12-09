"""Objects of 'The Land That Nobody Wanted' (Bir Tawil, Egypt-Sudan border). Fictional art, no real logos.
Procedural sand, rock, canvas, goat-hair cloth, parchment, crops; camels, tents, jeep, well, border map, farm plot, kids' flag."""
from rc.api import *
import math
import numpy as np
import cv2
from PIL import Image
from rc import scenery as sc
from rc.world import Quad, Tex

SAND, SAND_D = "#d9b878", "#b8914f"


# ================================================================== procedural textures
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


def sand_img(N=1024, seed=1, base="#dcbb7c", dark="#b38b4a", light="#efd9a0"):
    """wind-rippled dune sand: long ripples, soft patches, a sprinkle of pebbles"""
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 3)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        rip = np.sin((xx * 46.0 + yy * 9.0 + n * 7.0) * np.pi) * 0.5 + 0.5
        rip2 = np.sin((xx * 17.0 - yy * 5.0 + n * 11.0) * np.pi) * 0.5 + 0.5
        t = np.clip(0.55 * n + 0.3 * rip + 0.15 * rip2, 0, 1)[..., None]
        b, d, l = _rgb(base), _rgb(dark), _rgb(light)
        col = np.where(t < 0.5, d * (1 - t * 2) + b * (t * 2), b * (1 - (t - 0.5) * 2) + l * ((t - 0.5) * 2))
        img = np.clip(col, 0, 255).astype(np.uint8)
        for _ in range(500):
            x, y = int(rng.integers(0, N)), int(rng.integers(0, N))
            c = int(rng.integers(120, 170))
            cv2.circle(img, (x, y), int(rng.integers(1, 3)), (c, int(c * 0.82), int(c * 0.6)), -1, cv2.LINE_AA)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("sand", N, seed, base), make)


def rock_img(N=256, seed=2, base="#8c7b66", dark="#4a3d30"):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 4)
        col = _rgb(dark) * (1 - n[..., None]) + _rgb(base) * n[..., None]
        img = np.clip(col, 0, 255).astype(np.uint8)
        for _ in range(14):
            p0 = (int(rng.integers(0, N)), int(rng.integers(0, N)))
            p1 = (p0[0] + int(rng.integers(-60, 60)), p0[1] + int(rng.integers(-60, 60)))
            cv2.line(img, p0, p1, (40, 32, 24), 1, cv2.LINE_AA)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("rock", N, seed, base), make)


def cloth_img(N=256, seed=3, stripes=("#2a2018", "#4a3826"), width=24):
    """woven goat-hair cloth in stripes"""
    def make():
        rng = np.random.default_rng(seed)
        img = np.zeros((N, N, 3), np.float32)
        a, b = _rgb(stripes[0]), _rgb(stripes[1])
        for x in range(0, N, width):
            img[:, x:x + width] = a if (x // width) % 2 == 0 else b
        weave = (np.sin(np.arange(N)[None, :] * 1.1) * np.sin(np.arange(N)[:, None] * 1.1) * 0.5 + 0.5)[..., None]
        n = _fbm(N, rng, 3, 5)[..., None]
        img = img * (0.8 + 0.25 * weave) * (0.88 + 0.2 * n)
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("cloth", N, seed, stripes, width), make)


def canvas_img(N=256, seed=4, base="#e9e0c8"):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 4, 6)[..., None]
        weave = (np.sin(np.arange(N)[None, :] * 1.6) * np.sin(np.arange(N)[:, None] * 1.6) * 0.5 + 0.5)[..., None]
        col = _rgb(base)[None, None, :] * (0.88 + 0.14 * n) * (0.95 + 0.07 * weave)
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("canvas", N, seed, base), make)


def fur_img(N=256, seed=5, base="#b58a52"):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 4, 8)[..., None]
        fine = rng.random((N, N)).astype(np.float32)
        fine = cv2.GaussianBlur(fine, (0, 3), 1.2)[..., None] if False else cv2.GaussianBlur(fine, (3, 3), 0.8)[..., None]
        col = _rgb(base)[None, None, :] * (0.78 + 0.32 * n) * (0.92 + 0.16 * fine)
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("fur", N, seed, base), make)


def parchment_img(N=256, seed=6):
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 4)[..., None]
        col = _rgb("#e8d9b0")[None, None, :] * (0.86 + 0.2 * n)
        img = np.clip(col, 0, 255).astype(np.uint8)
        edge = np.ones((N, N), np.float32)
        cv2.rectangle(edge, (0, 0), (N - 1, N - 1), 0.0, 14)
        edge = cv2.GaussianBlur(edge, (0, 0), 10)[..., None]
        img = np.clip(img.astype(np.float32) * (0.72 + 0.28 * edge), 0, 255).astype(np.uint8)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("parch", N, seed), make)


def field_img(N=512, seed=7):
    """green farm field: crop rows with soft variation"""
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 4, 5)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        rows = np.sin(xx * 60.0 * np.pi) * 0.5 + 0.5
        t = np.clip(0.45 * rows + 0.55 * n, 0, 1)[..., None]
        col = _rgb("#2f6b2a") * (1 - t) + _rgb("#8fcf5a") * t
        return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _cached(("field", N, seed), make)


def cracked_img(N=512, seed=8):
    """dry cracked earth"""
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 4, 5)[..., None]
        col = _rgb("#c9a56a")[None, None, :] * (0.86 + 0.2 * n)
        img = np.clip(col, 0, 255).astype(np.uint8)
        pts = (rng.random((40, 2)) * N).astype(np.int32)
        for p in pts:
            q = p + rng.integers(-90, 90, 2)
            cv2.line(img, tuple(int(v) for v in p), tuple(int(v) for v in q), (110, 80, 44), 2, cv2.LINE_AA)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("cracked", N, seed), make)


def _decal(W, img, cx, cz, w, d, y=0.003, repeat=None, opacity=1.0, subdiv=(2, 2), glow=0.0):
    kw = dict(layer=3, normal=(0, 1, 0), subdiv=subdiv, opacity=opacity)
    if repeat:
        kw["repeat"] = repeat
    q = Quad((cx - w / 2, y, cz - d / 2), (w, 0, 0), (0, 0, d), Tex(img, repeat=bool(repeat)), **kw)
    q.glow = glow
    W.floor_decals.append(q)
    return q


def desert_ground(W, cx, cz, size=140.0, y=0.002, seed=1):
    _decal(W, sand_img(seed=seed), cx, cz, size, size, y=y, repeat=(int(size / 10), int(size / 10)), subdiv=(4, 4))


def _tex_front(img):
    def f(p, w, h):
        p.paste(img, 0, 0, w, h)
    return f


# ================================================================== 1. rocks and dry shrubs scattered around
def rocks(W, x, z, n=5, spread=6.0, seed=1, scale=1.0):
    rng = np.random.default_rng(seed)
    for i in range(n):
        rx, rz = x + float(rng.uniform(-spread, spread)), z + float(rng.uniform(-spread, spread))
        w, d, h = float(rng.uniform(0.6, 1.8)) * scale, float(rng.uniform(0.6, 1.6)) * scale, float(rng.uniform(0.4, 1.2)) * scale
        kit.box(W, rx, 0.0, rz, w, h, d, color="#8c7b66", kind="stone", ry=float(rng.uniform(0, 90)),
                front=_tex_front(rock_img(seed=int(rng.integers(1, 6)))), top="#9a8872")
        if rng.random() > 0.5:
            kit.box(W, rx + w * 0.2, h, rz, w * 0.6, h * 0.55, d * 0.6, color="#7d6d58", kind="stone", ry=float(rng.uniform(0, 90)),
                    front=_tex_front(rock_img(seed=int(rng.integers(1, 6)))), top="#8f7e69")


def shrubs(W, x, z, n=6, spread=8.0, seed=2):
    rng = np.random.default_rng(seed)
    def shrub(p, w, h):
        for k in range(22):
            ang = -math.pi / 2 + (k - 11) * 0.12
            ln = h * float(rng.uniform(0.5, 0.95))
            p.line([(w / 2, h), (w / 2 + math.cos(ang) * ln * 0.7, h - abs(math.sin(ang)) * ln)], 3, "#6b5a2c" if k % 3 else "#8a7a3c")
        for k in range(10):
            p.circle(w * float(rng.uniform(0.2, 0.8)), h * float(rng.uniform(0.25, 0.7)), 4, "#7d8a3a", 0.0)
    for i in range(n):
        kit.card(W, (x + float(rng.uniform(-spread, spread)), 0.0, z + float(rng.uniform(-spread, spread))), (1.0, 0.8), shrub,
                 name=f"shrub{i}", shadow=False, ink=0.4)


# ================================================================== 2. camel (standing or kneeling)
def camel(W, x, z, ry=0.0, scale=1.0, kneel=False, blanket="#9a2f2f"):
    def blanket_front(p, w, h):
        p.rect(0, 0, w, h, blanket, 1.0)
        p.rect(0, 0, w, h * 0.14, "#e0b84a", 0.8)
        p.rect(0, h * 0.86, w, h * 0.14, "#e0b84a", 0.8)
        for i in range(5):
            p.shape([(w * (0.1 + i * 0.18), h * 0.5), (w * (0.19 + i * 0.18), h * 0.22), (w * (0.28 + i * 0.18), h * 0.5), (w * (0.19 + i * 0.18), h * 0.78)], "#f4ead2", 0.8)
    fur = _tex_front(fur_img())
    lh = 0.5 if kneel else 1.3     # leg height
    parts = [
        dict(b=(0, lh, 0, 2.0, 0.9, 0.76), color="#b58a52", kind="plaster", front=fur, top="#b58a52"),                # body
        dict(b=(0.1, lh + 0.9, 0, 0.5, 0.55, 0.5), color="#b58a52", kind="plaster", front=fur),                           # hump
        dict(b=(0.1, lh + 0.62, 0, 1.0, 0.4, 0.86), color=blanket, kind="plaster", front=blanket_front),                  # blanket
        dict(b=(1.05, lh + 0.5, 0, 0.5, 0.35, 0.34), color="#b58a52", kind="plaster", front=fur),                         # neck base
        dict(b=(1.28, lh + 0.85, 0, 0.3, 0.8, 0.3), color="#b58a52", kind="plaster", front=fur),                           # neck
        dict(b=(1.5, lh + 1.5, 0, 0.62, 0.28, 0.32), color="#b58a52", kind="plaster", front=fur),                          # head
        dict(b=(1.82, lh + 1.4, 0, 0.3, 0.2, 0.26), color="#8a6a3c", kind="plaster"),                                      # muzzle
        dict(b=(1.45, lh + 1.7, 0.12, 0.08, 0.14, 0.08), color="#8a6a3c", kind="plaster"),                                 # ears
        dict(b=(1.45, lh + 1.7, -0.12, 0.08, 0.14, 0.08), color="#8a6a3c", kind="plaster"),
        dict(b=(-1.06, lh + 0.3, 0, 0.1, 0.7, 0.1), color="#8a6a3c", kind="plaster"),                                      # tail
    ]
    if kneel:
        for (lx, lz) in ((0.7, -0.3), (0.7, 0.3), (-0.7, -0.3), (-0.7, 0.3)):
            parts.append(dict(b=(lx, 0.0, lz, 0.5, 0.2, 0.18), color="#a77c46", kind="plaster"))
            parts.append(dict(b=(lx, 0.2, lz, 0.18, 0.3, 0.16), color="#a77c46", kind="plaster"))
    else:
        for (lx, lz) in ((0.7, -0.26), (0.7, 0.26), (-0.7, -0.26), (-0.7, 0.26)):
            parts.append(dict(b=(lx, 0.0, lz, 0.16, 1.3, 0.16), color="#a77c46", kind="plaster"))
            parts.append(dict(b=(lx, 0.0, lz, 0.26, 0.1, 0.24), color="#6a4a2a", kind="plaster"))
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 1.6 * scale, z)


# ================================================================== 3. Bedouin tent: goat-hair cloth, poles, rug, fire
def bedouin_tent(W, x, z, ry=0.0):
    cl = _tex_front(cloth_img())
    def rug(p, w, h):
        p.rect(0, 0, w, h, "#7d1f2a", 1.0)
        p.rect(w * 0.05, h * 0.1, w * 0.9, h * 0.8, None, 1.0, color="#e0b84a")
        for i in range(4):
            p.shape([(w * (0.15 + i * 0.2), h * 0.5), (w * (0.25 + i * 0.2), h * 0.25), (w * (0.35 + i * 0.2), h * 0.5), (w * (0.25 + i * 0.2), h * 0.75)], "#1f3a5a", 0.8)
    parts = [
        dict(b=(0, 2.0, 0, 6.4, 0.18, 4.4), color="#2a2018", kind="plaster", front=cl, top="#3a2c20"),
        dict(b=(0, 2.18, 0, 5.8, 0.12, 3.8), color="#3a2c20", kind="plaster", front=cl),
        dict(b=(0, 0.0, -2.1, 6.2, 2.0, 0.1), color="#2a2018", kind="plaster", front=cl),             # back wall
        dict(b=(-3.1, 0.0, 0, 0.1, 2.0, 4.2), color="#2a2018", kind="plaster", front=cl),             # side wall
        dict(b=(-3.0, 0.0, -2.0, 0.12, 2.2, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(3.0, 0.0, -2.0, 0.12, 2.2, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(-3.0, 0.0, 2.0, 0.12, 2.0, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(3.0, 0.0, 2.0, 0.12, 2.0, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(0, 0.01, -0.2, 3.6, 0.03, 2.4), color="#7d1f2a", kind="flat", front=rug, collide=False),
        # tea fire
        dict(b=(1.5, 0.0, 1.0, 0.5, 0.12, 0.5), color="#4a3a2a", kind="stone"),
        dict(b=(1.5, 0.12, 1.0, 0.22, 0.2, 0.22), color="#ff8a2a", kind="flat", glow=0.9, collide=False),
        dict(b=(1.5, 0.32, 1.0, 0.24, 0.26, 0.24), color="#c9a23a", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    return (x, 1.0, z)


# ================================================================== 4. surveyors' camp (1899): canvas tent, map table, theodolite, lamp, rolled maps
def _survey_map(p, w, h):
    p.paste(parchment_img(), 0, 0, w, h)
    p.line([(w * 0.04, h * 0.5), (w * 0.96, h * 0.5)], 4, "#a8321f")
    for i in range(10):
        p.line([(w * (0.08 + i * 0.09), h * 0.5 - 6), (w * (0.08 + i * 0.09), h * 0.5 + 6)], 2, "#5a3a1a")
    p.text(w * 0.5, h * 0.3, "EGYPT", 14, fill="#5a3a1a", ink=0.0)
    p.text(w * 0.5, h * 0.74, "SUDAN", 14, fill="#5a3a1a", ink=0.0)
    for k in range(7):
        p.line([(w * (0.06 + k * 0.14), h * 0.08), (w * (0.1 + k * 0.14), h * 0.18)], 1, "#a69470")
    p.rect(w * 0.03, h * 0.04, w * 0.94, h * 0.92, None, 1.0, color="#7a5a2a")


def surveyor_camp(W, x, z, ry=0.0):
    can = _tex_front(canvas_img())
    def table_top(p, w, h):
        p.paste(canvas_img(base="#8a6a3a"), 0, 0, w, h)
    parts = [
        # canvas tent at the back
        dict(b=(0, 0.0, -3.4, 5.2, 2.4, 3.0), color="#e9e0c8", kind="plaster", front=can),
        dict(b=(0, 2.4, -3.4, 5.6, 0.2, 3.4), color="#d8cdb0", kind="plaster", front=can),
        dict(b=(-1.2, 0.0, -1.88, 1.6, 2.0, 0.06), color="#3a2c20", kind="flat", collide=False),          # open flap, dark inside
        # folding table with the big map
        dict(b=(0, 0.0, 1.0, 2.2, 0.9, 1.4), color="#6a4a2a", kind="wood", top="#6a4a2a"),
        dict(b=(0, 0.9, 1.0, 2.0, 0.025, 1.2), color="#e8d9b0", kind="flat", front=_survey_map, top="#e8d9b0"),
        # brass compass and ink
        dict(b=(0.7, 0.93, 0.7, 0.26, 0.07, 0.26), color="#c9a23a", kind="metal"),
        dict(b=(-0.7, 0.93, 1.3, 0.14, 0.14, 0.14), color="#1d1d22", kind="metal"),
        # rolled maps
        dict(b=(-0.4, 0.93, 0.5, 0.7, 0.11, 0.11), color="#efe3c0", kind="flat", ry=18),
        dict(b=(-0.2, 1.04, 0.4, 0.7, 0.11, 0.11), color="#e8d9b0", kind="flat", ry=-12),
        # oil lamp, glowing
        dict(b=(0.9, 0.93, 1.4, 0.16, 0.26, 0.16), color="#ffd27a", kind="flat", glow=0.9),
        dict(b=(0.9, 0.93, 1.4, 0.2, 0.05, 0.2), color="#c9a23a", kind="metal"),
        # chairs
        dict(b=(-1.7, 0.0, 1.0, 0.6, 0.5, 0.6), color="#8a6a3a", kind="wood"),
        dict(b=(-1.7, 0.5, 1.28, 0.6, 0.6, 0.06), color="#8a6a3a", kind="wood"),
        dict(b=(1.8, 0.0, 1.0, 0.6, 0.5, 0.6), color="#8a6a3a", kind="wood"),
        dict(b=(1.8, 0.5, 1.28, 0.6, 0.6, 0.06), color="#8a6a3a", kind="wood"),
        # theodolite on a tripod to the right
        dict(b=(3.2, 0.0, 0.4, 0.07, 1.4, 0.07), color="#6a4a2a", kind="wood", ry=0),
        dict(b=(3.0, 0.0, 0.2, 0.07, 1.4, 0.07), color="#6a4a2a", kind="wood"),
        dict(b=(3.4, 0.0, 0.2, 0.07, 1.4, 0.07), color="#6a4a2a", kind="wood"),
        dict(b=(3.2, 1.35, 0.3, 0.32, 0.12, 0.32), color="#c9a23a", kind="metal"),
        dict(b=(3.2, 1.47, 0.3, 0.2, 0.3, 0.2), color="#2a2f38", kind="metal"),
        dict(b=(3.2, 1.7, 0.3, 0.5, 0.1, 0.1), color="#c9a23a", kind="metal"),
        # crates
        dict(b=(-3.0, 0.0, 0.6, 0.9, 0.7, 0.9), color="#8a6a3a", kind="wood"),
        dict(b=(-3.0, 0.7, 0.6, 0.7, 0.5, 0.7), color="#7a5a2a", kind="wood", ry=14),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    return (x, 1.0, z)


# ================================================================== 5. big border map board with animated lines and labels
def border_map_paint(p, w, h, t=0.0, t_line1899=1e9, t_line1902=1e9, t_swap=1e9, t_names=1e9, t_claim=1e9, t_fight=1e9, t_x=1e9, t_weak=1e9):
    """Egypt above, Sudan below, Red Sea at the right, Nile at the left. Red straight line (1899), blue wavy line (1902),
    Hala'ib (green) and Bir Tawil (sand) swap sides when the second line appears."""
    p.rect(0, 0, w, h, "#e6d6a2", 1.0, r=8)
    p.rect(0, h * 0.5, w, h * 0.5, "#d9c27a", 0.0)
    p.rect(w * 0.82, 0, w * 0.18, h, "#3f86b5", 0.0)                       # Red Sea
    p.shape([(w * 0.82, 0), (w * 0.8, h * 0.2), (w * 0.84, h * 0.4), (w * 0.8, h * 0.6), (w * 0.84, h * 0.8), (w * 0.82, h)], "#3f86b5", 1.0)
    pts = [(w * 0.16, 0)]
    for i in range(1, 13):
        pts.append((w * (0.16 + 0.03 * math.sin(i * 0.9)), h * i / 12))
    for a_, b_ in zip(pts, pts[1:]):                                          # Nile
        p.line([a_, b_], 6, "#4a9a6a")
    for k in range(6):
        p.line([(w * 0.04, h * (0.1 + 0.16 * k)), (w * 0.12, h * (0.12 + 0.16 * k))], 1, "#c9b176")
    ly = h * 0.5
    bt = (w * 0.46, ly - h * 0.09, w * 0.2, h * 0.09)                         # Bir Tawil box in the 1902 sense: just north of the line
    ha = [(w * 0.62, ly), (w * 0.82, ly), (w * 0.82, ly - h * 0.16)]           # Hala'ib wedge north of the line
    if t >= t_swap:
        k = min(1.0, (t - t_swap) / 0.8)
        p.shape([(w * 0.62, ly), (w * 0.82, ly), (w * 0.82, ly + h * 0.14)], "#4fa75a", 1.0)
        p.rect(w * 0.46, ly, w * 0.2, h * 0.1 * k, "#cfae6a", 1.0)
    else:
        p.shape(ha, "#4fa75a", 1.0)
        p.rect(w * 0.46, ly, w * 0.2, h * 0.1, "#cfae6a", 1.0)
    if t >= t_line1899:
        k = min(1.0, (t - t_line1899) / 0.9)
        p.line([(w * 0.06, ly), (w * (0.06 + 0.78 * k), ly)], 6, "#c8352b")
    if t >= t_line1902:
        k = min(1.0, (t - t_line1902) / 1.1)
        seg = [(w * 0.06, ly), (w * 0.3, ly), (w * 0.3, ly + h * 0.1), (w * 0.46, ly + h * 0.1), (w * 0.46, ly), (w * 0.62, ly),
               (w * 0.82, ly + h * 0.14)]
        n = max(2, int(len(seg) * k + 0.999))
        p.line(seg[:n], 6, "#1f5fd0")
    if t >= t_names:
        p.text(w * 0.7, ly - h * 0.1, "HALA'IB", 11, fill="#134a1f", ink=0.0)
        p.text(w * 0.56, ly + h * 0.15, "BIR TAWIL", 11, fill="#6a4a14", ink=0.0)
    p.text(w * 0.45, h * 0.16, "EGYPT", 16, fill="#7a5a2a", ink=0.0)
    p.text(w * 0.45, h * 0.84, "SUDAN", 16, fill="#7a5a2a", ink=0.0)
    def arrow(x0, y0, x1, y1, col, k, wd=7, dashed=False):
        k = max(0.0, min(1.0, k))
        ex, ey = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        if dashed:
            for i in range(8):
                a, b = i / 8, (i + 0.55) / 8
                if b <= k:
                    p.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], wd, col)
        else:
            p.line([(x0, y0), (ex, ey)], wd, col)
        if k > 0.95:
            ang = math.atan2(y1 - y0, x1 - x0)
            p.shape([(x1, y1), (x1 - math.cos(ang - 0.45) * 22, y1 - math.sin(ang - 0.45) * 22), (x1 - math.cos(ang + 0.45) * 22, y1 - math.sin(ang + 0.45) * 22)], col, 1.0)
    hx, hy = w * 0.72, ly + h * 0.05
    bx, by = w * 0.56, ly + h * 0.05
    if t >= t_claim:
        k = (t - t_claim) / 0.7
        arrow(w * 0.7, h * 0.28, hx, hy - h * 0.07, "#c8352b", k)
        arrow(w * 0.7, h * 0.72, hx, hy + h * 0.07, "#1f5fd0", k)
        if k > 1.0:
            p.text(w * 0.9, h * 0.2, "EG", 10, fill="#c8352b", ink=0.0)
            p.text(w * 0.9, h * 0.8, "SD", 10, fill="#1f5fd0", ink=0.0)
    if t >= t_fight:
        k = (t - t_fight) / 0.8
        arrow(w * 0.5, h * 0.3, bx, by - h * 0.08, "#c8352b", k, dashed=True)
        arrow(w * 0.5, h * 0.7, bx, by + h * 0.12, "#1f5fd0", k, dashed=True)
    if t >= t_x:
        k = min(1.0, (t - t_x) / 0.5)
        r = h * 0.1 * k
        p.line([(bx - r, by - r), (bx + r, by + r)], 10, "#d02020")
        p.line([(bx - r, by + r), (bx + r, by - r)], 10, "#d02020")
    if t >= t_weak:
        k = min(1.0, (t - t_weak) / 0.6)
        p.rect(w * 0.06, h * 0.03, w * 0.88 * k, h * 0.07, "#fff3c0", 1.0, r=6)
        if k > 0.9:
            p.text(w * 0.5, h * 0.065, "Hala'ib claim weaker", 11, fill="#8a1f1f", ink=0.0)


def border_map_board(W, x, z, ry=0.0, paint=None):
    kit.box(W, x - 1.35, 0.0, z, 0.14, 3.4, 0.14, color="#6a4a30", kind="wood", ry=ry)
    kit.box(W, x + 1.35, 0.0, z, 0.14, 3.4, 0.14, color="#6a4a30", kind="wood", ry=ry)
    kit.box(W, x, 3.4, z, 2.9, 0.16, 0.2, color="#6a4a30", kind="wood", ry=ry)
    paint = paint or (lambda p, w, h, t=0.0: border_map_paint(p, w, h, t, 0.5, 1.8, 3.0, 4.2))
    kit.card(W, (x, 0.35, z + 0.18), (2.4, 2.9), paint, anim=True, name="border_map", shadow=False)
    return (x, 1.8, z)


# ================================================================== 6. kids' flag on a stick (crayon style)
def kids_flag_paint(p, w, h):
    p.rect(0, 0, w, h, "#2f7de0", 1.0)
    p.rect(0, h * 0.62, w, h * 0.38, "#f0c040", 0.0)
    p.circle(w * 0.5, h * 0.36, h * 0.22, "#ff6a2a", 1.0)
    for k in range(10):
        a = k * math.pi / 5
        p.line([(w * 0.5 + math.cos(a) * h * 0.26, h * 0.36 + math.sin(a) * h * 0.26), (w * 0.5 + math.cos(a) * h * 0.36, h * 0.36 + math.sin(a) * h * 0.36)], 3, "#ff6a2a")
    for sx, sy in ((0.14, 0.2), (0.86, 0.2), (0.2, 0.78), (0.8, 0.8)):
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = h * (0.08 if k % 2 == 0 else 0.035)
            pts.append((w * sx + math.cos(a) * r, h * sy + math.sin(a) * r))
        p.shape(pts, "#ffffff", 1.0)
    p.rect(0, 0, w, h, None, 1.0, color="#1d1d22")


def dixit_flag_paint(p, w, h):
    p.rect(0, 0, w, h, "#0f2a5a", 1.0)
    p.circle(w * 0.5, h * 0.5, h * 0.26, "#f4c020", 1.0)
    for k in range(12):
        a = k * math.pi / 6
        p.line([(w * 0.5 + math.cos(a) * h * 0.3, h * 0.5 + math.sin(a) * h * 0.3), (w * 0.5 + math.cos(a) * h * 0.44, h * 0.5 + math.sin(a) * h * 0.44)], 4, "#f4c020")
    p.circle(w * 0.5, h * 0.5, h * 0.1, "#6a3a10", 1.0)
    p.rect(0, 0, w, h, None, 1.0, color="#1d1d22")


def kids_flag(W, x, z, ry=0.0, height=3.2, visible=None, which="kids"):
    """pole on a little sand mound; the flag is a camera-facing card so it can appear at the moment it is planted"""
    paint_ = kids_flag_paint if which == "kids" else dixit_flag_paint
    def pole(p, w, h, t=0.0):
        p.line([(w * 0.1, h), (w * 0.1, h * 0.02)], 6, "#7a5a2a")
        class _S:
            def __init__(s, ox, oy): s.ox, s.oy = ox, oy
            def rect(s, x_, y_, ww, hh, fill, ink=1.0, r=0, color=None):
                if color: p.rect(s.ox + x_, s.oy + y_, ww, hh, fill, ink, r=r, color=color)
                else: p.rect(s.ox + x_, s.oy + y_, ww, hh, fill, ink, r=r)
            def circle(s, x_, y_, rr, fill, ink=1.0): p.circle(s.ox + x_, s.oy + y_, rr, fill, ink)
            def line(s, pts, wd, col): p.line([(s.ox + a_, s.oy + b_) for a_, b_ in pts], wd, col)
            def shape(s, pts, fill, ink=1.0): p.shape([(s.ox + a_, s.oy + b_) for a_, b_ in pts], fill, ink)
        sway = math.sin(t * 2.2) * 3
        paint_(_S(w * 0.1 + 3 + sway * 0.4, h * 0.03), w * 0.8, h * 0.3)
    kit.card(W, (x, 0.0, z), (1.8, height + 0.4), pole, anim=True, name="flag_" + which, anchor=(0.5, 1.0), shadow=True, visible=visible)
    return (x, height * 0.85, z)


# ================================================================== 7. 4x4 jeep (dusty), roof rack, spare wheel
def jeep(W, x, z, ry=0.0, scale=1.0):
    def side(p, w, h):
        p.rect(0, 0, w, h, "#e9e2cc", 1.0)
        p.rect(0, h * 0.64, w, h * 0.36, "#b8a272", 0.5)                  # dust band
        for i, (a, b) in enumerate(((0.1, 0.34), (0.38, 0.62), (0.66, 0.9))):
            p.rect(w * a, h * 0.12, w * (b - a), h * 0.36, "#3f5a6a", 1.0, r=3)
            p.rect(w * a, h * 0.12, w * (b - a) * 0.4, h * 0.36, "#7fa0b4", 0.0)
        p.rect(w * 0.0, h * 0.5, w * 1.0, h * 0.02, "#8a8470", 0.6)
        for xx in (0.34, 0.62):
            p.line([(w * xx, h * 0.5), (w * xx, h * 0.98)], 2, "#8a8470")
    def wheel(p, w, h):
        p.circle(w / 2, h / 2, w * 0.48, "#1d1d22", 1.0)
        p.circle(w / 2, h / 2, w * 0.28, "#9aa0a8", 1.0)
        p.circle(w / 2, h / 2, w * 0.08, "#4a4f56", 0.0)
    parts = [
        dict(b=(0, 0.55, 0, 4.4, 0.55, 1.9), color="#e9e2cc", kind="metal", front=side),
        dict(b=(-0.2, 1.1, 0, 2.7, 0.8, 1.78), color="#e9e2cc", kind="metal", front=side),
        dict(b=(1.95, 0.7, 0, 0.5, 0.35, 1.7), color="#d8d0b8", kind="metal"),
        dict(b=(2.22, 0.55, 0, 0.1, 0.2, 1.7), color="#2a2f38", kind="metal"),
        dict(b=(1.2, 1.7, 0, 0.1, 0.1, 1.7), color="#2a2f38", kind="metal", collide=False),
        dict(b=(-0.4, 1.92, 0, 2.5, 0.08, 1.6), color="#6a6a6a", kind="metal", collide=False),
        dict(b=(-0.4, 2.0, -0.5, 2.5, 0.08, 0.08), color="#6a6a6a", kind="metal", collide=False),
        dict(b=(-0.4, 2.0, 0.5, 2.5, 0.08, 0.08), color="#6a6a6a", kind="metal", collide=False),
        dict(b=(-2.3, 0.55, 0, 0.3, 0.9, 0.9), color="#1d1d22", kind="metal"),
        dict(b=(-0.6, 2.08, 0, 1.0, 0.5, 0.8), color="#8a6a3a", kind="plaster"),
        dict(b=(0.6, 2.08, 0.2, 0.7, 0.4, 0.6), color="#2f5a8a", kind="plaster", ry=12),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    for (wx, wz) in ((1.4, 0.98), (-1.4, 0.98), (1.4, -1.02), (-1.4, -1.02)):
        kit.card(W, (x + wx * scale, 0.0, z + wz * scale), (0.9 * scale, 0.9 * scale), wheel, name="wheel", shadow=False, ink=0.8)
    return (x, 1.0 * scale, z)


# ================================================================== 8. a well and a wooden signpost (Bir Tawil means "deep well")
def well(W, x, z, ry=0.0):
    def stones(p, w, h):
        p.paste(rock_img(seed=3, base="#a8957a", dark="#6a5a46"), 0, 0, w, h)
        for r in range(4):
            for c in range(8):
                p.rect(w * (c / 8 + (0.06 if r % 2 else 0)), h * (r / 4), w * 0.11, h * 0.2, None, 0.5, color="#4a3d30")
    parts = [
        dict(b=(0, 0.0, 0, 2.0, 1.0, 2.0), color="#a8957a", kind="stone", front=stones, top="#a8957a"),
        dict(b=(0, 1.0, 0, 1.4, 0.05, 1.4), color="#1d1d22", kind="flat", collide=False),
        dict(b=(-0.95, 1.0, 0, 0.12, 1.6, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(0.95, 1.0, 0, 0.12, 1.6, 0.12), color="#6a4a2a", kind="wood"),
        dict(b=(0, 2.5, 0, 2.2, 0.12, 0.14), color="#6a4a2a", kind="wood"),
        dict(b=(0, 1.35, 0, 0.03, 1.15, 0.03), color="#c9b88a", kind="flat", collide=False),
        dict(b=(0, 1.2, 0, 0.3, 0.24, 0.3), color="#7a5a2a", kind="wood"),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    return (x, 1.2, z)


def signpost(W, x, z, ry=0.0, text="BIR TAWIL"):
    def board(p, w, h):
        p.paste(canvas_img(base="#8a6a3a"), 0, 0, w, h)
        p.rect(w * 0.04, h * 0.1, w * 0.92, h * 0.8, None, 1.0, color="#3a2414")
        p.text(w / 2, h * 0.55, text, 16, fill="#2a1a0a", ink=0.0)
    kit.box(W, x, 0.0, z, 0.14, 2.2, 0.14, color="#6a4a2a", kind="wood", ry=ry)
    kit.box(W, x, 1.5, z + 0.08, 1.6, 0.6, 0.06, color="#8a6a3a", kind="wood", ry=ry, front=board)
    return (x, 1.6, z)


# ================================================================== 9. farm plot: green field next to a dry patch (the 'two brothers' picture)
def farm_plot(W, x, z, ry=0.0):
    _decal(W, field_img(), x - 4.2, z - 1.0, 7.0, 6.0, y=0.004, repeat=(4, 4))
    _decal(W, cracked_img(), x + 4.2, z - 1.0, 7.0, 6.0, y=0.004, repeat=(3, 3))
    parts = []
    for i in range(-7, 8):
        parts.append(dict(b=(i * 1.2, 0.0, 2.2, 0.08, 0.9, 0.08), color="#7a5a2a", kind="wood", collide=False))
    parts.append(dict(b=(0, 0.35, 2.2, 17.0, 0.05, 0.05), color="#7a5a2a", kind="wood", collide=False))
    parts.append(dict(b=(0, 0.7, 2.2, 17.0, 0.05, 0.05), color="#7a5a2a", kind="wood", collide=False))
    sc.assemble(W, parts, x, z, ry, 1.0)
    def tree(p, w, h):
        p.line([(w / 2, h), (w / 2, h * 0.5)], 6, "#5a3a1a")
        p.circle(w / 2, h * 0.32, w * 0.34, "#3f8a3a", 1.0)
        p.circle(w * 0.36, h * 0.38, w * 0.2, "#4a9a44", 0.0)
    kit.card(W, (x - 6.5, 0.0, z - 3.0), (2.2, 2.6), tree, name="farm_tree", shadow=True, ink=0.8)
    def stalk(p, w, h):
        for k in range(5):
            xx = w * (0.15 + k * 0.17)
            p.line([(xx, h), (xx + (k - 2) * 3, h * 0.2)], 3, "#2f7a2a")
            p.circle(xx + (k - 2) * 3, h * 0.2, 6, "#e6c14a", 1.0)
    for i in range(10):
        kit.card(W, (x - 6.6 + (i % 5) * 1.4, 0.0, z - 3.0 + (i // 5) * 1.6), (0.8, 0.9), stalk, name=f"crop{i}", shadow=False, ink=0.5)
    return (x, 1.0, z)


# ================================================================== 10. home corner for the 'can I be a real princess?' scene (Virginia living room)
def home_corner(W, x, z):
    def couch_front(p, w, h):
        p.paste(cloth_img(stripes=("#3a5a8a", "#456a9a"), width=20), 0, 0, w, h)
        for i in range(3):
            p.rect(w * (0.06 + i * 0.31), h * 0.1, w * 0.28, h * 0.6, None, 1.0, r=8, color="#243a5a")
    def rug(p, w, h):
        p.rect(0, 0, w, h, "#d8b24a", 1.0)
        p.rect(w * 0.06, h * 0.08, w * 0.88, h * 0.84, "#b8323a", 1.0)
        for i in range(6):
            p.circle(w * (0.14 + i * 0.145), h * 0.5, h * 0.12, "#f4ead2", 0.5)
    parts = [
        dict(b=(-2.4, 0.0, -1.6, 3.2, 0.9, 1.1), color="#3a5a8a", kind="plaster", front=couch_front),
        dict(b=(-2.4, 0.9, -2.0, 3.2, 0.9, 0.3), color="#3a5a8a", kind="plaster"),
        dict(b=(2.0, 0.0, -2.0, 2.6, 0.9, 0.9), color="#c9a56a", kind="wood"),            # dresser
        dict(b=(0, 0.01, 0.4, 3.4, 0.03, 2.4), color="#b8323a", kind="flat", front=rug, collide=False),
        # toy castle on the dresser
        dict(b=(1.5, 0.9, -2.0, 0.9, 0.5, 0.5), color="#e8dcc0", kind="plaster"),
        dict(b=(1.3, 1.4, -2.0, 0.28, 0.4, 0.28), color="#e8dcc0", kind="plaster"),
        dict(b=(1.7, 1.4, -2.0, 0.28, 0.4, 0.28), color="#e8dcc0", kind="plaster"),
        dict(b=(1.3, 1.8, -2.0, 0.34, 0.16, 0.34), color="#c0394b", kind="plaster"),
        dict(b=(1.7, 1.8, -2.0, 0.34, 0.16, 0.34), color="#c0394b", kind="plaster"),
    ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    def tiara(p, w, h):
        p.shape([(w * 0.05, h * 0.9), (w * 0.2, h * 0.3), (w * 0.35, h * 0.6), (w * 0.5, h * 0.05), (w * 0.65, h * 0.6), (w * 0.8, h * 0.3), (w * 0.95, h * 0.9)], "#e8c14a", 1.0)
        for xx in (0.2, 0.5, 0.8):
            p.circle(w * xx, h * (0.28 if xx != 0.5 else 0.1), w * 0.05, "#ff5a8a", 1.0)
    kit.card(W, (x + 0.0, 0.05, z + 0.6), (0.55, 0.4), tiara, name="tiara", shadow=True, ink=0.8)
    return (x, 1.0, z)


# ================================================================== held props
def held_seed_packet():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 26, hand[1] - 56, 52, 66, "#f0c040", 1.0, r=4)
        pen.circle(hand[0], hand[1] - 34, 14, "#ff9a1a", 1.0)
        pen.circle(hand[0], hand[1] - 34, 6, "#5a3a1a", 0.0)
        for k in range(8):
            a = k * math.pi / 4
            pen.line([(hand[0] + math.cos(a) * 14, hand[1] - 34 + math.sin(a) * 14), (hand[0] + math.cos(a) * 22, hand[1] - 34 + math.sin(a) * 22)], 3, "#ff9a1a")
        pen.rect(hand[0] - 20, hand[1] - 8, 40, 8, "#2f7a2a", 0.6, r=2)
    return paint


def held_phone():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 20, hand[1] - 60, 40, 70, "#1d1d22", 1.0, r=6)
        pen.rect(hand[0] - 16, hand[1] - 54, 32, 58, "#f4f6fa", 0.0, r=3)
        pen.rect(hand[0] - 16, hand[1] - 54, 32, 10, "#2f6de0", 0.0, r=2)
        for k in range(4):
            pen.line([(hand[0] - 12, hand[1] - 36 + k * 8), (hand[0] + 12, hand[1] - 36 + k * 8)], 2, "#9aa5b5")
    return paint


def held_flag():
    def paint(pen, hand, hands):
        pen.line([(hand[0], hand[1] + 40), (hand[0], hand[1] - 190)], 6, "#7a5a2a")
        class _S:
            def __init__(s, ox, oy): s.ox, s.oy = ox, oy
            def rect(s, x, y, w, h, fill, ink=1.0, r=0, color=None): pen.rect(s.ox + x, s.oy + y, w, h, fill, ink, r=r, color=color) if color else pen.rect(s.ox + x, s.oy + y, w, h, fill, ink, r=r)
            def circle(s, x, y, rr, fill, ink=1.0): pen.circle(s.ox + x, s.oy + y, rr, fill, ink)
            def line(s, pts, wd, col): pen.line([(s.ox + a, s.oy + b) for a, b in pts], wd, col)
            def shape(s, pts, fill, ink=1.0): pen.shape([(s.ox + a, s.oy + b) for a, b in pts], fill, ink)
        kids_flag_paint(_S(hand[0] + 4, hand[1] - 190), 110, 70)
    return paint


OBJECTS = {
    "camel": lambda W, x, z: camel(W, x, z),
    "camel_kneel": lambda W, x, z: camel(W, x, z, kneel=True, blanket="#1f5a8a"),
    "bedouin_tent": lambda W, x, z: bedouin_tent(W, x, z),
    "surveyor_camp": lambda W, x, z: surveyor_camp(W, x, z),
    "border_map_board": lambda W, x, z: border_map_board(W, x, z),
    "kids_flag": lambda W, x, z: kids_flag(W, x, z),
    "jeep": lambda W, x, z: jeep(W, x, z),
    "well": lambda W, x, z: well(W, x, z),
    "signpost": lambda W, x, z: signpost(W, x, z),
    "farm_plot": lambda W, x, z: farm_plot(W, x, z),
    "home_corner": lambda W, x, z: home_corner(W, x, z),
}

CAM = {
    "camel": {"look": (0.3, 1.5, 0), "dist": 8.5, "yaw": -30, "height": 1.6},
    "camel_kneel": {"look": (0.3, 1.2, 0), "dist": 8.0, "yaw": -30, "height": 1.4},
    "bedouin_tent": {"look": (0, 1.0, 0), "dist": 12.0, "yaw": -20, "height": 1.8},
    "surveyor_camp": {"look": (0, 1.2, -1), "dist": 13.0, "yaw": -20, "height": 1.8},
    "border_map_board": {"look": (0, 1.8, 0), "dist": 8.0, "yaw": -10, "height": 1.6},
    "kids_flag": {"look": (0.6, 2.0, 0), "dist": 7.0, "yaw": -18, "height": 1.8},
    "jeep": {"look": (0, 1.0, 0), "dist": 11.0, "yaw": -30, "height": 1.8},
    "well": {"look": (0, 1.2, 0), "dist": 7.5, "yaw": -22, "height": 1.6},
    "signpost": {"look": (0, 1.4, 0), "dist": 6.0, "yaw": -16, "height": 1.5},
    "farm_plot": {"look": (0, 0.8, -1), "dist": 16.0, "yaw": -16, "height": 3.0},
    "home_corner": {"look": (0, 1.0, -1), "dist": 10.0, "yaw": -12, "height": 1.8},
}
