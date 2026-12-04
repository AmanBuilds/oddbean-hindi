"""Characters and animals as camera-facing cards driven by a timeline (everything is a pure function of t).

    ada = cast.add("ada", look=make_look(rand.fork(1), "adult", fem=True), pos=(x, z), h=1.7)
    ada.walk(t0, t1, [(x, z), ...]).face(t, "surprised").arms(t, "point").turn(t, "left").hop(t).talk(t0, t1)
    ada.hold(t0, t1, lambda p, hand, hands: p.ellipse(hand[0], hand[1] - 20, 30, 40, "#e8c25a"))
    dog = cast.animal("dog", species="dog", pos=(x, z), h=0.6).walk(...).act(t0, t1, "wag")
Walks use planted feet: foot positions come from the distance walked, so feet never slide.
"""
import math

import numpy as np

from .animals import AH, AW, ABASE, PLAN, SPECIES, design_height, draw_animal
from .core import FPS, Rand, clamp, smooth
from .frame import Prepared
from .renderer import SPRITES, _on_screen, card_geometry, draw_card_shadow, draw_contact_shadow, draw_sprite, premul
from .toon import BASE, CH, CW, PAD_TOP, T, draw_figure, make_look
from .world import NEAR, norm, v3


def poly_len(pts):
    return sum(math.dist(pts[i], pts[i - 1]) for i in range(1, len(pts)))


def point_at(pts, d):
    for i in range(1, len(pts)):
        seg = math.dist(pts[i], pts[i - 1])
        if d <= seg or i == len(pts) - 1:
            k = clamp(d / seg) if seg > 0 else 0
            return (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k)
        d -= seg
    return tuple(pts[-1])


def _last(lst, t, default):
    v = default
    for tt, x in lst:
        if tt <= t:
            v = x
    return v


def _change(lst, t, default):
    cur, prev, since = default, default, 1e9
    for tt, x in lst:
        if tt <= t:
            if x != cur:
                prev, since = cur, t - tt
            cur = x
    return cur, prev, since


class _Actor:
    def __init__(self, name, pos, h, seed, world):
        self.name, self.h, self.seed, self.W = name, h, seed, world
        self.start = tuple(pos)
        self.walks, self.looks, self.hops, self.vis = [], [], [], [(0.0, True)]
        self.faces = [(0.0, "neutral")]
        self.y = 0.0
        r = Rand(seed * 977 + 13)
        self.blinks = []
        t = r.range(0.3, 1.5)
        while t < 900:
            self.blinks.append(t)
            t += r.range(1.6, 4.2)
        self.notes = []

    # ---------------- authoring API (times in seconds)
    def walk(self, t0, t1, pts, ease=0.25):
        frm = self.pos_at(t0)
        P = [frm] + [tuple(p) for p in pts]
        L = poly_len(P)
        v = L / max(t1 - t0, 1e-3)
        lim = 1.8 * (self.h / 1.72) if isinstance(self, Character) else 3.5 * max(self.h, 0.3)
        if v > lim:
            self.W.warnings.append(f'"{self.name}" walks at {v:.1f} m/s at {t0:.2f} s (reads as running; keep 1.1-1.5 m/s or use place())')
        self.walks.append(dict(t0=t0, t1=t1, pts=P, ease=ease))
        self.walks.sort(key=lambda w: w["t0"])
        return self

    def place(self, t, pt):
        self.walks.append(dict(t0=t, t1=t, pts=[tuple(pt), tuple(pt)], ease=.25, teleport=True))
        self.walks.sort(key=lambda w: w["t0"])
        return self

    def face(self, t, expr):
        self.faces.append((t, expr))
        self.faces.sort(key=lambda a: a[0])
        return self

    def turn(self, t, d):
        self.looks.append((t, -1 if d == "left" else 1 if d == "right" else 0))
        self.looks.sort(key=lambda a: a[0])
        return self

    def hop(self, t, height=0.25):
        self.hops.append((t, height))
        return self

    def show(self, t):
        self.vis.append((t, True))
        self.vis.sort(key=lambda a: a[0])
        return self

    def hide(self, t):
        self.vis.append((t, False))
        self.vis.sort(key=lambda a: a[0])
        return self

    # ---------------- motion
    def _dist_in(self, w, t, L):
        dur = w["t1"] - w["t0"]
        u = clamp((t - w["t0"]) / max(dur, 1e-6))
        e = min(w["ease"], .45)
        vmax = 1 / (1 - e)
        if u < e:
            s = .5 * vmax * u * u / e
        elif u > 1 - e:
            q = 1 - u
            s = 1 - .5 * vmax * q * q / e
        else:
            s = .5 * vmax * e + vmax * (u - e)
        return clamp(s) * L

    def pos_at(self, t):
        p = self.start
        for w in self.walks:
            if t < w["t0"]:
                break
            if w.get("teleport"):
                p = w["pts"][0]
                continue
            L = poly_len(w["pts"])
            p = point_at(w["pts"], self._dist_in(w, t, L))
            if t < w["t1"]:
                break
        return p

    def gait(self, t):
        total, last = 0.0, None
        for w in self.walks:
            if t < w["t0"]:
                break
            if w.get("teleport"):
                last = None
                continue
            L = poly_len(w["pts"])
            if t <= w["t1"]:
                d = self._dist_in(w, t, L)
                d2 = self._dist_in(w, min(t + 1 / FPS, w["t1"]), L)
                d0 = self._dist_in(w, max(t - 1 / FPS, w["t0"]), L)
                a, b = point_at(w["pts"], max(0, d - .05)), point_at(w["pts"], min(L, d + .05))
                return dict(total=total + d, dIn=d, speed=(d2 - d0) * FPS / 2, heading=(b[0] - a[0], b[1] - a[1]), moving=True, walk=w, L=L, since=0)
            total += L
            last = dict(walk=w, L=L, since=t - w["t1"])
        if last:
            return dict(total=total, dIn=last["L"], speed=0, heading=None, moving=False, **last)
        return dict(total=0, speed=0, heading=None, moving=False, walk=None)

    def visible(self, t):
        return _last(self.vis, t, True)

    def hop_y(self, t, dur=.4):
        y = 0.0
        for th, hh in self.hops:
            u = (t - th) / dur
            if 0 < u < 1:
                y = max(y, 4 * u * (1 - u) * hh)
        return y


class Character(_Actor):
    def __init__(self, name, look, pos=(0, 0), h=None, seed=1, world=None):
        h = h if h is not None else (1.2 if look.get("role") == "child" else 1.72)
        super().__init__(name, pos, h, seed, world)
        self.look = look
        self.armsT = [(0.0, "idle")]
        self.talks, self.holds = [], []
        self.k = T / h                       # design px per metre
        self.card_h = (CH + PAD_TOP) / self.k
        self.anchor = (.5, (BASE + PAD_TOP) / (CH + PAD_TOP))

    def arms(self, t, pose):
        self.armsT.append((t, pose))
        self.armsT.sort(key=lambda a: a[0])
        return self

    def talk(self, t0, t1):
        self.talks.append((t0, t1))
        return self

    def hold(self, t0, t1, painter):
        self.holds.append((t0, t1, painter))
        return self

    def eyes(self, t=0.0):
        x, z = self.pos_at(t)
        return (x, self.h * (1 - .5 / self.look.get("heads", 3.5)), z)

    def head(self, t=0.0):
        return self.eyes(t)

    # ---------------- one frame
    def frame(self, t, ctx):
        if not self.visible(t):
            return []
        cam = ctx.cam
        x, z = self.pos_at(t)
        G = self.gait(t)
        hop = self.hop_y(t)
        pos = np.array([x, self.y + hop, z])
        d = cam.depth(pos + np.array([0, self.h * .55, 0]))
        if d < .25:
            return []
        right = cam.right.copy(); right[1] = 0; right = norm(right)
        look = _last(self.looks, t, .35)
        if G["heading"] and math.hypot(*G["heading"]) > 1e-4:
            sx = G["heading"][0] * right[0] + G["heading"][1] * right[2]
            if abs(sx) > .02:
                look = math.copysign(.9, sx)
        k = self.k
        stride = .56 * (self.h / 1.72)
        phase = G["total"] / stride
        standX = lambda i: (1 if i else -1) * .07 * self.h
        feet = []
        for i in range(2):
            lx, lift = standX(i), 0.0
            if G.get("walk"):
                n = round((phase - i) / 2)
                c = (2 * n + i) * stride
                off = G["total"] - c
                fd = c
                if off > .6 * stride:
                    u = clamp((off - .6 * stride) / (.8 * stride))
                    fd = c + 2 * stride * smooth(u)
                    lift = math.sin(math.pi * u) * .09 * self.h
                elif off < -.6 * stride:
                    u = clamp((off + 1.4 * stride) / (.8 * stride))
                    fd = c - 2 * stride + 2 * stride * smooth(u)
                    lift = math.sin(math.pi * u) * .09 * self.h
                fw = point_at(G["walk"]["pts"], clamp(fd - (G["total"] - G["dIn"]), -50, G["L"] + 50))
                contact = (fw[0] - x) * right[0] + (fw[1] - z) * right[2] + standX(i) * .4
                settle = 0 if G["moving"] else smooth(G["since"] / .25)
                lx = contact * (1 - settle) + standX(i) * settle
                lift *= 1 - settle
            feet.append([round(CW / 2 + lx * k, 0), round(BASE - lift * k, 0)])
        ppm = cam.f / d
        spc = ppm / k                                   # screen px per design px
        S = ctx.S
        ink = clamp(ctx.world.ink_px * S, 4.5 * spc, 40.5 * spc)
        limb = clamp(16 * S, 9 * spc, 46 * spc)
        speedN = clamp(abs(G["speed"]) / (1.3 * self.h / 1.72))
        f = phase - math.floor(phase)
        if G["moving"]:
            bob = -.025 * self.h * k * math.cos(2 * math.pi * f) * speedN - .012 * self.h * k * speedN
        else:
            bob = 1.5 * S / max(spc, 1e-3) * math.sin(t * 2 * math.pi / 1.7 + self.seed)
        lean = look * (.017 + .10 * speedN) if G["moving"] else 0.0
        blink = any(b <= t < b + 4 / FPS for b in self.blinks)
        talk = 0.0
        for a, b in self.talks:
            if a <= t < b:
                talk = .5 + .5 * math.sin((t - a) * 22)
        holdp = next((hp for hp in self.holds if hp[0] <= t < hp[1]), None)
        fc = _change(self.faces, t, "neutral")
        ac = _change(self.armsT, t, "idle")
        exprU = clamp(fc[2] / (4 / FPS))
        armsU = smooth(clamp(ac[2] / (9 / FPS)))
        g0 = card_geometry(ctx, pos, self.card_h, CW, CH + PAD_TOP, self.anchor)
        if g0 is None or not _on_screen(g0[0], CW, CH + PAD_TOP, ctx.W, ctx.H):
            return []
        spc = min(spc, 2.6 * ctx.H / (CH + PAD_TOP))
        bucket = 2 ** (round(math.log2(max(spc, 1e-3)) * 24) / 24)
        pose = dict(expr=fc[0], exprU=1.0 if exprU >= 1 else round(exprU * 4) / 4, arms=ac[0], armsPrev=ac[1],
                    armsU=1.0 if armsU >= 1 else round(armsU * 12) / 12, blink=blink, look=round(look, 2), lean=round(lean, 3),
                    bob=round(bob * 2) / 2, feet=feet, talk=round(talk * 3) / 3, time=t, hold=holdp[2] if holdp else None)
        anim_t = round(t, 3) if pose["arms"] in ("wave", "clap") or (pose["armsPrev"] in ("wave", "clap") and armsU < 1) else 0
        key = ("ch", id(self), bucket, pose["expr"], pose["exprU"], pose["arms"], pose["armsPrev"] if armsU < 1 else "", pose["armsU"], blink,
               pose["look"], pose["lean"], pose["bob"], tuple(map(tuple, feet)), pose["talk"], anim_t, id(holdp) if holdp else 0,
               round(ink * 4), round(limb * 4))
        scale = bucket

        def make():
            img, _ = draw_figure(self.look, pose, scale, ink * scale / spc, limb * scale / spc)
            return premul(img)
        spr = SPRITES.get(key, make)
        g = card_geometry(ctx, pos, self.card_h, spr.shape[1], spr.shape[0], self.anchor)
        if g is None:
            return []
        M, _, dd = g
        # face position on screen for caption dodge
        ey = self.eyes(t)
        fs, fz = cam.project(np.array([[ey[0], ey[1] + hop, ey[2]]]))
        face = (float(fs[0][0]), float(fs[0][1]), self.h * .5 / self.look.get("heads", 3.5) * cam.f / max(fz[0], .1)) if fz[0] > NEAR else None
        haze = (1 - math.exp(-ctx.haze_k * dd)) if ctx.haze_k > 0 else 0.0

        def draw(frame, c2):
            draw_sprite(frame, c2, spr, M, "normal", 1.0, c2.cardf, haze)

        def shadow(frame, c2):
            draw_contact_shadow(frame, c2, (x, hop, z), .26 * self.h / 1.72 * (1 - clamp(hop / self.h)), .45)
            if hop < .05:
                draw_card_shadow(frame, c2, (x, 0, z), self.card_h, spr, None, self.anchor, c2.L.get("shadow", .35) * .75)
        return [Prepared(pos, d, draw, shadow, self.name, face)]


class Animal(_Actor):
    def __init__(self, name, species="dog", pos=(0, 0), h=None, color=None, belly=None, y=None, seed=1, world=None):
        if species not in PLAN:
            raise SystemExit(f'unknown animal "{species}". Use one of: {", ".join(SPECIES)}')
        P = dict(PLAN[species])
        if color:
            P["color"] = color
        if belly:
            P["belly"] = belly
        h = h if h is not None else P["h"]
        super().__init__(name, pos, h, seed, world)
        self.species, self.P = species, P
        self.y = y if y is not None else (.6 if P["kind"] == "fish" else 0.0)
        self.acts = []
        dh = design_height(P)
        self.k = dh / h
        self.card_h = AH / self.k
        self.anchor = (.5, .5) if P["kind"] == "fish" else (.5, ABASE / AH)

    def act(self, t0, t1, kind):
        self.acts.append((t0, t1, kind))
        return self

    def eyes(self, t=0.0):
        x, z = self.pos_at(t)
        return (x, self.y + self.h * .8, z)

    def frame(self, t, ctx):
        if not self.visible(t):
            return []
        cam = ctx.cam
        x, z = self.pos_at(t)
        G = self.gait(t)
        hop = self.hop_y(t, .35)
        fish = self.P["kind"] == "fish"
        y = self.y + hop + (math.sin(t * 2 + self.seed) * .03 if fish else 0)
        pos = np.array([x, y, z])
        d = cam.depth(pos + np.array([0, self.h * .5, 0]))
        if d < .25:
            return []
        right = cam.right.copy(); right[1] = 0; right = norm(right)
        dr = _last(self.looks, t, 1)
        if G["heading"]:
            sx = G["heading"][0] * right[0] + G["heading"][1] * right[2]
            if abs(sx) > .01:
                dr = 1 if sx > 0 else -1
        ppm = cam.f / d
        spc = ppm / self.k
        S = ctx.S
        ink = clamp(ctx.world.ink_px * S, 4.5 * spc, 40.5 * spc)
        leg = clamp(12 * S, 6 * spc, 30 * spc)
        step = .45 * self.h
        act = next((a for a in self.acts if a[0] <= t < a[1]), None)
        kind = act[2] if act else ""
        st = dict(t=t, phase=G["total"] / step, moving=G["moving"], face=_last(self.faces, t, "neutral"),
                  blink=any(b <= t < b + 4 / FPS for b in self.blinks),
                  bob=(-abs(math.sin(G["total"] / step * math.pi * 2)) * 6 if G["moving"] else math.sin(t * 3.6 + self.seed) * 1.5 * S / max(spc, 1e-3)),
                  wag=kind == "wag", peck=kind == "peck", sit=kind == "sit", eat=kind == "eat", swim=kind == "swim" or G["moving"], flap=kind == "flap")
        g0 = card_geometry(ctx, pos, self.card_h, AW, AH, self.anchor)
        if g0 is None or not _on_screen(g0[0], AW, AH, ctx.W, ctx.H):
            return []
        spc = min(spc, 2.6 * ctx.H / AH)
        bucket = 2 ** (round(math.log2(max(spc, 1e-3)) * 24) / 24)
        tq = round(t, 3) if kind or fish else 0
        key = ("an", id(self), bucket, round(st["phase"], 2), st["moving"], st["face"], st["blink"], round(st["bob"], 1), kind, tq, dr, round(ink * 4), round(leg * 4))

        def make():
            img = draw_animal(self.P, st, bucket, ink * bucket / spc, leg * bucket / spc)
            a = premul(img)
            return a[:, ::-1].copy() if dr < 0 else a
        spr = SPRITES.get(key, make)
        g = card_geometry(ctx, pos, self.card_h, spr.shape[1], spr.shape[0], self.anchor)
        if g is None:
            return []
        M, _, dd = g
        haze = (1 - math.exp(-ctx.haze_k * dd)) if ctx.haze_k > 0 else 0.0

        def draw(frame, c2):
            draw_sprite(frame, c2, spr, M, "normal", 1.0, c2.cardf, haze)

        def shadow(frame, c2):
            if not fish:
                draw_contact_shadow(frame, c2, (x, hop, z), .45 * self.h, .4)
        return [Prepared(pos, d, draw, shadow, self.name)]


class Cast:
    def __init__(self, world, rand):
        self.W, self.rand = world, rand
        self.members = {}

    def add(self, name, look=None, pos=(0, 0), h=None, seed=None, **look_opts):
        if look is None:
            look = make_look(self.rand.fork(len(self.members) + 11), look_opts.pop("role", "adult"), **look_opts)
        c = Character(name, look, pos, h, seed if seed is not None else len(self.members) + 1, self.W)
        self.members[name] = c
        self.W.add(c)
        return c

    def animal(self, name, species="dog", pos=(0, 0), h=None, color=None, belly=None, y=None, seed=None):
        a = Animal(name, species, pos, h, color, belly, y, seed if seed is not None else len(self.members) + 1, self.W)
        self.members[name] = a
        self.W.add(a)
        return a

    def __getitem__(self, k):
        return self.members[k]
