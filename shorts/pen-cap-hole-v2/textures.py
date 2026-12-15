"""textures.py: procedural textures and decals for Nazariya shorts (Dec 2026, from the Sealand, Jacob Diamond and Bir Tawil shorts).

Copy this file into the short folder (SHORT/textures.py) and use it from objects.py:
    from textures import *
and in story.py `_load()` add the short folder to the path first:
    import sys; sys.path.insert(0, str(S.dir))
Everything here is numpy / OpenCV / PIL; nothing is downloaded. Textures are cached, so calling a function twice is free.

Painters (front=, top= of kit.box, kit.card paint) use them with   p.paste(IMG, 0, 0, w, h)   (Pen.paste resizes to the design size).
Floor decals use   decal(W, IMG, cx, cz, w, d, y=0.003, repeat=(nx, nz))   (draws above the ground; later decals draw over earlier ones).

Materials: marble_img, wood_img, velvet_img, leather_img, carpet_img (Persian runner), jali_img (pierced stone lattice), tile_img (Mughal paving),
pool_img (turquoise water), gem_image (brilliant cushion cut, transparent corners), sand_img (wind ripples), rock_img, cloth_img (striped goat hair),
canvas_img, fur_img, parchment_img, field_img (crop rows), cracked_img (dry earth).
Sea: ocean(W) (one big wave-textured quad to the horizon), foam_decal (white fringe round a hull or pillar), wake_decal (boat wake).
Desert: desert_ground(W, cx, cz, size).
"""
import math
import numpy as np
import cv2
from PIL import Image
from rc.world import Quad, Tex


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


def decal(W, img, cx, cz, w, d, y=0.003, repeat=None, opacity=1.0, subdiv=(2, 2), glow=0.0):
    """flat textured quad on the ground. repeat=(nx, nz) tiles the image; omit it to stretch the image once."""
    kw = dict(layer=3, normal=(0, 1, 0), subdiv=subdiv, opacity=opacity)
    rep = repeat if repeat and repeat != (1, 1) else None
    if rep:
        kw["repeat"] = rep
    q = Quad((cx - w / 2, y, cz - d / 2), (w, 0, 0), (0, 0, d), Tex(img, repeat=bool(rep)), **kw)
    q.glow = glow
    W.floor_decals.append(q)
    return q


_decal = decal


def tex_front(img):
    """painter for kit.box(front=...) / (top=...): paste an image over the whole face"""
    def f(p, w, h):
        p.paste(img, 0, 0, w, h)
    return f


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


def desert_ground(W, cx, cz, size=140.0, y=0.002, seed=1):
    _decal(W, sand_img(seed=seed), cx, cz, size, size, y=y, repeat=(int(size / 10), int(size / 10)), subdiv=(4, 4))


def ocean_tex(seed=3, N=1024, deep="#031f38", mid="#0f5b8f", hi="#9fd4ec", swell=1.0):
    """seamless tile: layered wave bands (mostly along x), bright crests, foam flecks and sun glints"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    u, v = xx / N * 2 * np.pi, yy / N * 2 * np.pi
    h = np.zeros((N, N), np.float32)
    for i in range(9):
        kx = int(rng.integers(2, 12)); ky = int(rng.integers(-3, 4))
        amp = 1.0 / (1.0 + 0.35 * np.hypot(kx, ky))
        h += amp * np.sin(kx * u + ky * v + rng.uniform(0, 6.28) + 0.7 * np.sin(2 * v + i))
    h = (h - h.min()) / (h.max() - h.min())
    def c(hexs): return np.array([int(hexs[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    d, m, hl = c(deep), c(mid), c(hi)
    t = np.clip(h * 1.05, 0, 1)[..., None] ** 1.25
    col = d * (1 - t) + m * t
    crest = np.clip((h - 0.7) / 0.3, 0, 1)[..., None] ** 1.3
    col = col * (1 - 0.65 * crest) + hl * 0.65 * crest
    blot = cv2.GaussianBlur(rng.random((N, N)).astype(np.float32), (0, 0), N / 14)
    blot = (blot - blot.min()) / (blot.max() - blot.min())
    col = col * (0.86 + 0.28 * blot[..., None])
    fl = rng.random((N, N)) > 0.9992
    fl = cv2.GaussianBlur(fl.astype(np.float32), (0, 0), 3.0) * 26.0
    fl = np.clip(fl * (h > 0.55), 0, 1)[..., None]
    col = col * (1 - 0.8 * fl) + 250 * 0.8 * fl
    img = np.clip(col, 0, 255).astype(np.uint8)
    for _ in range(int(380 * swell)):
        x, y = int(rng.integers(0, N)), int(rng.integers(0, N))
        if h[y, x] > 0.62:
            cv2.circle(img, (x, y), int(rng.integers(1, 3)), (255, 255, 245), -1, cv2.LINE_AA)
    return Image.fromarray(img)


_OCEAN = {}


def _ocean_quad(W, cx, cz, size, tile, y, opacity=1.0, seed=3, rot=0.0):
    key = seed
    if key not in _OCEAN:
        _OCEAN[key] = Tex(ocean_tex(seed), repeat=True)
    n = max(1, int(round(size / tile)))
    q = Quad((cx - size / 2, y, cz - size / 2), (size, 0, 0), (0, 0, size), _OCEAN[key], layer=3, normal=(0, 1, 0),
             repeat=(n, n), subdiv=(6, 6) if size > 200 else (3, 3), opacity=opacity)
    q.glow = 0.0
    W.floor_decals.append(q)
    return q


def ocean(W, x0=-30.0, x1=900.0, z0=-470.0, z1=460.0, y=0.002):
    """big sea quad plus finer wave tiles near the places where the camera looks closely"""
    sx, sz = x1 - x0, z1 - z0
    size = max(sx, sz)
    _ocean_quad(W, (x0 + x1) / 2, (z0 + z1) / 2, size, 26.0, y, 1.0, seed=3)
    pass


def foam_decal(W, x, z, w, d, y=0.016, seed=5, soft=0.9, ring=True):
    """white foam fringe on the water around a hull or a pillar base (flat decal)"""
    N = 512
    rng = np.random.default_rng(seed)
    im = np.zeros((N, N), np.float32)
    mx, mz = N * 0.22, N * 0.22
    cv2.rectangle(im, (int(mx), int(mz)), (int(N - mx), int(N - mz)), 1.0, int(N * 0.05))
    pts = rng.random((260, 2)) * N
    for px, pz in pts:
        inside = mx - 20 < px < N - mx + 20 and mz - 20 < pz < N - mz + 20
        if inside:
            cv2.circle(im, (int(px), int(pz)), int(rng.integers(3, 9)), 0.9, -1)
    im = cv2.GaussianBlur(im, (0, 0), 3.0 + 6 * (1 - soft))
    inner = np.zeros_like(im)
    cv2.rectangle(inner, (int(mx + N * 0.04), int(mz + N * 0.04)), (int(N - mx - N * 0.04), int(N - mz - N * 0.04)), 1.0, -1)
    im = im * (1 - 0.0 * inner)
    a = np.clip(im * 1.4, 0, 1)
    rgba = np.dstack([np.full((N, N), 245), np.full((N, N), 250), np.full((N, N), 252), (a * 235)]).astype(np.uint8)
    q = Quad((x - w / 2, y, z - d / 2), (w, 0, 0), (0, 0, d), Tex(Image.fromarray(rgba, "RGBA")), layer=3, normal=(0, 1, 0),
             subdiv=(6, 6), haze=True)
    q.glow = 0.0
    W.floor_decals.append(q)
    return q


def wake_decal(W, x, z, length=26.0, width=7.0, y=0.016, seed=6):
    """V-shaped boat wake behind a hull (hull at the +x end, wake trails toward -x)"""
    N = 512
    rng = np.random.default_rng(seed)
    im = np.zeros((N, N), np.float32)
    cz = N // 2
    for sgn in (-1, 1):
        cv2.line(im, (N - 20, cz), (30, cz + sgn * int(N * 0.38)), 1.0, 10)
    cv2.line(im, (N - 20, cz), (40, cz), 0.8, 18)
    for _ in range(220):
        px = rng.random() * N
        spread = (N - px) / N * N * 0.38
        pz = cz + rng.uniform(-spread, spread)
        cv2.circle(im, (int(px), int(pz)), int(rng.integers(2, 7)), 0.8, -1)
    im = cv2.GaussianBlur(im, (0, 0), 4.0)
    a = np.clip(im * 1.3, 0, 1)
    rgba = np.dstack([np.full((N, N), 245), np.full((N, N), 250), np.full((N, N), 252), (a * 220)]).astype(np.uint8)
    q = Quad((x - length, y, z - width / 2), (length, 0, 0), (0, 0, width), Tex(Image.fromarray(rgba, "RGBA")), layer=3,
             normal=(0, 1, 0), subdiv=(8, 4))
    q.glow = 0.0
    W.floor_decals.append(q)
    return q
