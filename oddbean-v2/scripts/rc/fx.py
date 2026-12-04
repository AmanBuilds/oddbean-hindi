"""Effects in the flat inked style.
    fx.add(kind, t0, t1, (x, y, z), size=0.6, color="#ffd84a")   pop-in sticker: burst stars sweat question exclaim
                                                                  notes dust heart anger zzz idea money
    fx.emit(kind, t0, t1, (x, y, z), **opts)                      steam smoke dust splash sparkle ring crowd flames
        opts: size, color, count, rise, spread, area=(w, d) and colors=[...] for crowd, glow for ring/sparkle/flames
Every particle is a pure function of t (seeded)."""
import math

import numpy as np

from .core import INK, Rand, clamp, smooth
from .frame import Prepared
from .pen import Pen, bez, ell, qbez, star
from .renderer import SPRITES, card_geometry, draw_sprite, premul
from .world import NEAR, v3

DEF = {"steam": (10, .5), "smoke": (9, .9), "dust": (8, .6), "splash": (14, .18), "sparkle": (10, .28),
       "ring": (1, 1.6), "crowd": (40, .32), "flames": (9, .45)}


def _paint_particle(kind, color, px, ink):
    p = Pen(px, px, scale=px / 128.0, ink_px=ink, ss=2)
    if kind in ("steam", "smoke", "dust"):
        fill = color or {"steam": "#f4f1ec", "smoke": "#8d8792", "dust": "#e3d4b8"}[kind]
        for x, y, r in ((50, 74, 30), (78, 70, 32), (64, 50, 30)):
            p.circle(x, y, r, None, 1.0)
        for x, y, r in ((50, 74, 30), (78, 70, 32), (64, 50, 30)):
            p.circle(x, y, r, fill, 0)
        p.circle(56, 46, 9, "#ffffff70", 0)
    elif kind == "splash":
        pts = [(64, 12)] + qbez((64, 12), (108, 78), (64, 112))[1:] + qbez((64, 112), (20, 78), (64, 12))[1:]
        p.shape(pts, color or "#7cc7f2", 1.0)
        p.ellipse(54, 70, 8, 14, "#ffffffa0", 0)
    elif kind == "sparkle":
        p.shape(star(64, 64, 58, 16, 4), color or "#ffe27a", 0.8)
    elif kind == "flames":
        pts = bez((64, 8), (100, 50), (110, 90), (64, 120)) + bez((64, 120), (18, 90), (28, 50), (64, 8))[1:]
        p.shape(pts, color or "#ff8a2a", 1.0)
        pts = bez((64, 46), (84, 72), (88, 96), (64, 112)) + bez((64, 112), (40, 96), (44, 72), (64, 46))[1:]
        p.shape(pts, "#ffd84a", 0)
    elif kind == "ring":
        p.radial(64, 64, 62, "#ffffff00", "#ffffff00")
        p.circle(64, 64, 50, None, 0)
        p.line(ell(64, 64, 48, 48), 9, (255, 255, 255, 255))
        p.line(ell(64, 64, 48, 48), 3, color or "#fff3b0")
    elif kind == "crowd":
        p.circle(64, 40, 22, "#f6e9d6", 1.0)
        pts = ell(64, 96, 30, 30, 180, 360) + [(94, 124), (34, 124)]
        p.shape(pts, color or "#3d7bd9", 1.0)
    return p.image()


def _paint_sticker(kind, color, px, ink):
    p = Pen(px, px, scale=px / 256.0, ink_px=ink, ss=2)
    c = color or "#ffd84a"
    if kind == "burst":
        p.shape(star(128, 128, 118, 62, 10), c, 1.0)
    elif kind == "stars":
        for x, y, s in ((70, 80, 40), (180, 110, 30), (120, 190, 26)):
            p.shape(star(x, y, s, s * .44, 5), c, 1.0)
    elif kind == "sweat":
        pts = [(128, 30)] + qbez((128, 30), (200, 150), (128, 200))[1:] + qbez((128, 200), (56, 150), (128, 30))[1:]
        p.shape(pts, "#8fd0ff", 1.0)
    elif kind in ("question", "exclaim"):
        p.text(128, 136, "?" if kind == "question" else "!", 210, "Montserrat-ExtraBold", c, "mm", ink=1.6)
    elif kind == "notes":
        for x, y in ((80, 170), (170, 140)):
            p.ellipse(x, y, 26, 20, INK, 0, rot=-23)
            p.fill([(x + 18, y - 110), (x + 27, y - 110), (x + 27, y), (x + 18, y)], INK)
        p.fill([(98, 40), (197, 30), (197, 44), (98, 54)], INK)
    elif kind == "dust":
        for x, y, r in ((90, 160, 52), (160, 150, 60), (128, 110, 48)):
            p.circle(x, y, r, None, 1.0)
        for x, y, r in ((90, 160, 52), (160, 150, 60), (128, 110, 48)):
            p.circle(x, y, r, "#efe6d6", 0)
    elif kind == "heart":
        pts = [(128, 210)] + bez((128, 210), (20, 140), (40, 40), (128, 90))[1:] + bez((128, 90), (216, 40), (236, 140), (128, 210))[1:]
        p.shape(pts, "#e8505b", 1.0)
    elif kind == "anger":
        for a in (0, 90, 180, 270):
            r = math.radians(a + 45)
            cx, cy = 128 + math.cos(r) * 46, 128 + math.sin(r) * 46
            p.shape(qbez((cx + math.cos(r + 1.2) * 40, cy + math.sin(r + 1.2) * 40), (128, 128), (cx + math.cos(r - 1.2) * 40, cy + math.sin(r - 1.2) * 40)), None, 1.6, color=c if color else "#e2412f", closed=False)
    elif kind == "zzz":
        for i, (x, y, s) in enumerate(((90, 190, 70), (150, 130, 54), (196, 80, 40))):
            p.text(x, y, "z", s, "Montserrat-ExtraBold", "#ffffff", "mm", ink=1.2)
    elif kind == "idea":
        p.circle(128, 110, 70, "#ffe36a", 1.0)
        p.rect(98, 176, 60, 40, "#b9bec8", 1.0, r=6)
        p.ink_line([(110, 150), (128, 120), (146, 150)], 0.6)
    elif kind == "money":
        p.text(128, 130, "$", 220, "Montserrat-ExtraBold", "#5fd36a", "mm", ink=1.6)
    else:
        p.shape(star(128, 128, 100, 50, 8), c, 1.0)
    return p.image()


class _Sticker:
    def __init__(self, kind, t0, t1, pos, size, color):
        self.kind, self.t0, self.t1, self.pos, self.size, self.color = kind, t0, t1, v3(pos), size, color


class _Emitter:
    def __init__(self, kind, t0, t1, pos, o):
        D = DEF.get(kind)
        if D is None:
            raise SystemExit(f'unknown effect "{kind}". Use one of: {", ".join(DEF)}')
        self.kind, self.t0, self.t1, self.pos, self.o = kind, t0, t1, v3(pos), o
        self.count = int(o.get("count", D[0]))
        self.size = float(o.get("size", D[1]))
        r = Rand(int(t0 * 1000) + self.count * 7 + len(kind))
        self.parts = [dict(seed=r(), a=r.range(0, 2 * math.pi), v=r.range(.6, 1.0), dx=r.range(-1, 1), dz=r.range(-1, 1)) for _ in range(self.count)]


class Fx:
    def __init__(self, world):
        self.W = world
        self.stickers, self.emitters = [], []
        world.add(self)

    def add(self, kind, t0, t1, pos, size=.6, color="#ffd84a"):
        self.stickers.append(_Sticker(kind, t0, t1, pos, size, color))
        return self

    def emit(self, kind, t0, t1, pos, **o):
        self.emitters.append(_Emitter(kind, t0, t1, pos, o))
        return self

    def times(self):
        return [(s.kind, s.t0) for s in self.stickers] + [(e.kind, e.t0) for e in self.emitters]

    # ------------------------------------------------------------ frame
    def frame(self, t, ctx):
        out = []
        for s in self.stickers:
            if not (s.t0 <= t < s.t1):
                continue
            f = round((t - s.t0) * 30)
            pop = .6 + f * .35 if f < 2 else 1.12 - (f - 2) * .06 if f < 4 else 1.0
            out_f = round((s.t1 - t) * 30)
            if out_f < 3:
                pop *= .55 + .15 * out_f
            rise = (t - s.t0) * .25 if s.kind in ("notes", "zzz") else -(t - s.t0) * .25 if s.kind == "sweat" else 0
            P = s.pos + np.array([0, rise, 0])
            self._card(out, ctx, ("st", s.kind, s.color), lambda px, ink, s=s: _paint_sticker(s.kind, s.color, px, ink), P, s.size * pop, center=True)
        for e in self.emitters:
            self._emitter(out, ctx, e, t)
        return out

    def _card(self, out, ctx, key0, painter, P, size, center=True, blend="normal", opacity=1.0, glow=0.0, glow_color=None):
        cam = ctx.cam
        if size <= 1e-3:
            return
        d = cam.depth(P)
        if d < .3:
            return
        ppm = cam.f / d
        px = size * ppm
        if px < 3:
            return
        px = min(px, 1.5 * ctx.H)
        b = 2 ** (round(math.log2(max(px, 4)) * 8) / 8)
        ink = min(ctx.world.ink_px * ctx.S, b * .07)
        key = key0 + (round(b), round(ink * 4))
        spr = SPRITES.get(key, lambda: premul(painter(int(b), ink)))
        base = P - np.array([0, size / 2, 0]) if center else P
        g = card_geometry(ctx, base, size, spr.shape[1], spr.shape[0], (.5, 1.0))
        if g is None:
            return
        M, _, dd = g

        def draw(frame, c2):
            draw_sprite(frame, c2, spr, M, blend, opacity, None, 0.0, glow, glow_color)
        out.append(Prepared(P, d - .02, draw, None, "fx"))

    def _emitter(self, out, ctx, e, t):
        kind, t0, t1, o, n = e.kind, e.t0, e.t1, e.o, e.count
        col = o.get("color")
        for i, p in enumerate(e.parts):
            vis, x, y, z, sc = False, 0.0, 0.0, 0.0, e.size
            opacity = 1.0
            if kind in ("steam", "smoke", "dust", "flames"):
                L = {"smoke": 2.2, "dust": .9, "steam": 1.6, "flames": .7}[kind]
                born = t0 + (i / n) * L
                age = t - born
                if age >= 0 and t < t1 + L:
                    u = (age % L) / L
                    gen = math.floor(age / L)
                    if born + gen * L < t1:
                        vis = True
                        rise = o.get("rise", .35 if kind == "dust" else .8 if kind == "flames" else 1.1) * u
                        spread = o.get("spread", .9 if kind == "dust" else .12 if kind == "flames" else .25)
                        x = p["dx"] * spread * u + math.sin(u * 5 + p["a"]) * .05
                        y = rise
                        z = p["dz"] * spread * u * .4
                        if kind == "flames":
                            sc = e.size * (1.0 - .7 * u)
                        else:
                            sc = e.size * (.45 + 1.1 * u) * (1 - smooth(clamp((u - .78) / .22)))
                        if kind == "steam":
                            opacity = .9 * (1 - smooth(clamp((u - .6) / .4)))
            elif kind == "splash":
                age = t - t0
                if 0 <= age < .8 and t < t1:
                    sp, up = o.get("spread", 2.2) * p["v"], 3.2 * p["v"]
                    x, z = math.cos(p["a"]) * sp * age, math.sin(p["a"]) * sp * age * .5
                    y = up * age - 4.9 * age * age
                    vis = y > -.05
                    sc = e.size * (1 - age * .6)
            elif kind == "sparkle":
                if t0 <= t < t1:
                    tw = max(0.0, math.sin((t - t0) * 3.2 + p["seed"] * 6.28))
                    vis = tw > .08
                    rr = o.get("spread", .7) * math.sqrt(p["seed"])
                    x, y = math.cos(p["a"]) * rr, math.sin(p["a"]) * rr * .9
                    sc = e.size * (.4 + .8 * tw)
            elif kind == "ring":
                age = t - t0
                if age >= 0 and t < t1:
                    u = clamp(age / .5)
                    vis = True
                    sc = e.size * (.15 + .85 * (1 - (1 - u) ** 3))
                    opacity = 1 - smooth(clamp((t - (t1 - .25)) / .25))
            elif kind == "crowd":
                if t0 <= t < t1:
                    aw, ad = o.get("area", (6, 3))
                    cols = math.ceil(math.sqrt(n * aw / ad))
                    row, cc = i // cols, i % cols
                    x = (cc / max(1, cols - 1) - .5) * aw + p["dx"] * .12
                    z = (row / max(1, math.ceil(n / cols) - 1) - .5) * ad + p["dz"] * .1
                    y = e.size * .5 + abs(math.sin((t - t0) * (3 + p["v"] * 2) + p["a"])) * e.size * .12
                    vis = True
                    cl = o.get("colors") or ["#e2574c", "#3d7bd9", "#f0b93a", "#4f9d5d", "#8a5bc4", "#ece4d4"]
                    col = cl[i % len(cl)]
            if not vis or sc <= 1e-3:
                continue
            P = e.pos + np.array([x, y, z])
            glow = 0.0
            if kind in ("ring", "sparkle", "flames"):
                glow = 1.0 * float(np.mean(o.get("glow", (2.2, 1.9, 1.2)))) / 2
            blend = "screen" if kind == "ring" else "normal"
            self._card(out, ctx, ("pt", kind, col), lambda px, ink, kind=kind, col=col: _paint_particle(kind, col, px, ink), P, sc,
                       True, blend, opacity, glow, (255, 230, 160) if glow else None)
