"""Animals as flat inked cards in the same style as the characters (port of animals.js).

Species: dog cat rat pig cow sheep horse bird chicken fish.  Faces: neutral happy surprised angry sleepy.
Actions: wag (tail), peck / flap (birds), sit (four-legged), eat (head down), swim (fish).
The animal faces right in design space; facing left mirrors the card.
"""
import math

from .core import INK
from .pen import Pen, ell, qbez

AW, AH, ABASE = 512, 512, 488

PLAN = {
    "dog": dict(kind="quad", body=(150, 70), legH=70, head=52, snout=(34, 22), ears="flop", tail="up", color="#c98a4a", belly="#efd8b4", h=.62),
    "cat": dict(kind="quad", body=(140, 56), legH=64, head=46, snout=(10, 8), ears="point", tail="curl", color="#e0a050", belly="#f6e2c4", h=.42, whiskers=True),
    "rat": dict(kind="quad", body=(120, 46), legH=26, head=34, snout=(28, 14), ears="round", tail="long", color="#9c938c", belly="#d8cfc6", h=.16, whiskers=True),
    "pig": dict(kind="quad", body=(160, 84), legH=46, head=52, snout=(20, 22), ears="point", tail="curl", color="#f2a9b2", belly="#f8c9cf", h=.75, nose=True),
    "cow": dict(kind="quad", body=(200, 96), legH=92, head=56, snout=(30, 30), ears="side", tail="rope", color="#f1ece2", belly="#f1ece2", h=1.45, spots="#2c2628", horns=True),
    "sheep": dict(kind="quad", body=(160, 92), legH=56, head=42, snout=(20, 18), ears="side", tail="stub", color="#f4f0e6", belly="#f4f0e6", face="#3a3236", h=.95, wool=True),
    "horse": dict(kind="quad", body=(210, 90), legH=120, head=52, snout=(56, 28), ears="point", tail="rope", color="#8a5a36", belly="#a87448", h=1.65, mane="#3a2620", neck=True),
    "bird": dict(kind="bird", body=(96, 66), legH=34, head=40, color="#9aa3b4", belly="#c7cbd6", neckBand="#6fae8f", h=.32),
    "chicken": dict(kind="bird", body=(110, 84), legH=40, head=42, color="#f3efe6", belly="#f3efe6", comb="#d9473a", h=.45),
    "fish": dict(kind="fish", body=(150, 74), color="#f0973a", belly="#f7c58a", fin="#e0702a", h=.3),
}
SPECIES = list(PLAN)


def design_height(P):
    if P["kind"] == "fish":
        return P["body"][1] * 1.6
    return P["legH"] + P["body"][1] + P["head"] * (2.2 if P.get("neck") else 1.2)


def _dark(c, k=.78):
    h = c.lstrip("#")
    return "#" + "".join("%02x" % int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


class _A:
    def __init__(self, pen, leg):
        self.p, self.leg = pen, leg

    def ink(self, pts, fill, w=9):
        self.p.shape(pts, fill, w / 9.0)

    def stick(self, pts, w=None):
        self.p.line(pts, w if w is not None else self.leg, INK)

    def iline(self, pts, w):
        self.p.ink_line(pts, w / 9.0)


def _eye(a, x, y, r, face, blink):
    if blink or face == "sleepy":
        a.iline([(x - r * .8, y), (x + r * .8, y)], 5)
        return
    if face == "happy":
        a.iline(ell(x, y + r * .4, r * .8, r * .8, 198, 342), 5)
        return
    rr = r * 1.3 if face == "surprised" else r
    a.ink(ell(x, y, rr * .9, rr), "#fbf7f0", 4)
    a.p.dot(x + rr * .25, y, rr * (.32 if face == "surprised" else .45))
    a.p.dot(x + rr * .12, y - rr * .2, rr * .13, "#ffffff")
    if face == "angry":
        a.iline([(x - rr, y - rr * 1.2), (x + rr, y - rr * .7)], 5)


def _quad(a, P, st):
    bw, bh = P["body"]
    legH = P["legH"]
    cx = AW / 2 - 10
    by = ABASE - legH - bh / 2 + st["bob"] + (legH * .45 if st.get("sit") else 0)
    for i, hx in enumerate((cx - bw * .34, cx + bw * .32)):
        for side in (0, 1):
            ph = st["phase"] + (.5 if i else 0) + side * .5
            sw = math.sin(ph * math.pi * 2) * .42 if st["moving"] else 0
            top = (hx + (8 if side else -8), by + bh * .3)
            foot = (top[0] + math.sin(sw) * legH, ABASE - max(0, math.cos(ph * math.pi * 2)) * (legH * .12 if st["moving"] else 0))
            if st.get("sit") and i == 0:
                foot = (top[0] + legH * .5, ABASE)
            a.stick([top, (top[0] + (foot[0] - top[0]) * .5 + (4 if i else -4), (top[1] + foot[1]) / 2), foot])
    tx, ty = cx - bw / 2, by - bh * .1
    wag = math.sin(st["t"] * 18) * .5 if st.get("wag") else 0
    tail = P["tail"]
    if tail == "up":
        a.stick([(tx + 6, ty), (tx - 26, ty - 34 - 10 * wag), (tx - 30 + 12 * wag, ty - 62)], a.leg * 1.1)
    elif tail == "curl":
        a.stick(ell(tx - 16, ty - 18, 18, 18, math.degrees(.3 + wag), math.degrees(math.pi * 1.6 + wag)))
    elif tail == "long":
        a.stick([(tx + 4, ty + 6), (tx - 40, ty + 20 + 10 * wag), (tx - 90, ty + 4)], a.leg * .7)
    elif tail == "rope":
        a.stick([(tx + 4, ty - 6), (tx - 14, ty + 40 + 6 * wag), (tx - 18, ty + 70)], a.leg * .8)
        a.ink(ell(tx - 18, ty + 78, 9, 14), P.get("mane", INK), 5)
    elif tail == "stub":
        a.ink(ell(tx + 2, ty - 6, 14, 14), P["color"], 7)
    body = ell(cx, by, bw / 2, bh / 2)
    if P.get("wool"):
        for k in range(9):
            ang = k / 9 * math.pi * 2
            a.ink(ell(cx + math.cos(ang) * bw * .42, by + math.sin(ang) * bh * .42, 22, 22), P["color"], 7)
        a.p.ellipse(cx, by, bw * .45, bh * .45, P["color"], 0)
    else:
        a.ink(body, P["color"])
    if P.get("spots"):
        with a.p.clip(ell(cx, by, bw / 2 - 4, bh / 2 - 4)):
            for sx, sy, sr in ((-30, -10, 22), (26, 8, 18), (-2, 24, 12)):
                a.p.dot(cx + sx, by + sy, sr, P["spots"])
    down = bh * .9 if st.get("eat") else 0
    hx = cx + bw / 2 - 6 + (24 if P.get("neck") else 0)
    hy = by - bh * (.85 if P.get("neck") else .35) + down
    if P.get("neck"):
        a.ink([(cx + bw * .3, by - bh * .3), (hx - 10, hy - 18), (hx + 18, hy + 6), (cx + bw * .46, by + bh * .1)], P["color"])
        if P.get("mane"):
            a.ink([(cx + bw * .28, by - bh * .34), (hx - 14, hy - 24), (hx - 24, hy - 4)], P["mane"], 6)
    hr = P["head"]
    if P["ears"] == "point":
        for s in (-1, 1):
            a.ink([(hx + s * hr * .5 - 8, hy - hr * .6), (hx + s * hr * .35, hy - hr * 1.35), (hx + s * hr * .1 + 6, hy - hr * .75)], P["color"], 7)
    if P["ears"] == "round":
        for s in (-1, 1):
            a.ink(ell(hx + s * hr * .5, hy - hr * .75, hr * .42, hr * .42), P["belly"], 6)
    if P.get("horns"):
        for s in (-1, 1):
            pts = [(hx + s * hr * .3, hy - hr * .8)] + qbez((hx + s * hr * .3, hy - hr * .8), (hx + s * hr * .9, hy - hr * 1.2), (hx + s * hr * .7, hy - hr * 1.5))[1:] + [(hx + s * hr * .5, hy - hr * .85)]
            a.ink(pts, "#efe2c0", 5)
    a.ink(ell(hx, hy, hr, hr * .92), P.get("face", P["color"]))
    if P["ears"] in ("flop", "side"):
        for s in (-1, 1):
            a.ink(ell(hx + s * hr * .85, hy - hr * .2, hr * .28, hr * .55, rot=s * 23), _dark(P["color"]) if P["ears"] == "flop" else P["color"], 6)
    snw, snh = P["snout"]
    if snw:
        a.ink(ell(hx + hr * .78, hy + hr * .3, snw, snh), P["belly"], 7)
    a.p.dot(hx + hr * .78 + snw * .75, hy + hr * .3 - snh * .3, max(5, snh * .32))
    if P.get("nose"):
        a.p.dot(hx + hr * .78 + 4, hy + hr * .3, 4, "#7a3a44")
        a.p.dot(hx + hr * .78 + 14, hy + hr * .3, 4, "#7a3a44")
    if P.get("whiskers"):
        for k in (-1, 1):
            a.iline([(hx + hr * .9, hy + hr * .35), (hx + hr * 1.5, hy + hr * .35 + k * 10)], 3)
    _eye(a, hx + hr * .28, hy - hr * .15, hr * .32, st["face"], st["blink"])


def _bird(a, P, st):
    bw, bh = P["body"]
    legH = P["legH"]
    cx, by = AW / 2 - 10, ABASE - legH - bh / 2 + st["bob"]
    for side in (0, 1):
        ph = st["phase"] + side * .5
        sw = math.sin(ph * math.pi * 2) * .5 if st["moving"] else 0
        top = (cx + 6 + side * 10, by + bh * .38)
        foot = (top[0] + math.sin(sw) * legH, ABASE - (max(0, math.cos(ph * math.pi * 2)) * legH * .25 if st["moving"] else 0))
        a.stick([top, foot], a.leg * .8)
        a.stick([(foot[0] - 10, foot[1]), (foot[0] + 14, foot[1])], a.leg * .7)
    a.ink([(cx - bw * .3, by - 4), (cx - bw * .95, by - 22), (cx - bw * .9, by + 14)], _dark(P["color"]), 7)
    a.ink(ell(cx, by, bw / 2, bh / 2, rot=-7), P["color"])
    flap = math.sin(st["t"] * 30) * .6 if st.get("flap") else 0
    a.ink(ell(cx - 10, by - 2, bw * .32, bh * .26, rot=math.degrees(-.25 + flap)), _dark(P["color"]), 7)
    bobx = max(0, math.sin(st["phase"] * math.pi * 2)) * 18 - 6 if st["moving"] else 0
    peck = max(0, math.sin(st["t"] * 10)) if st.get("peck") else 0
    hr = P["head"]
    hx, hy = cx + bw * .42 + bobx + peck * 20, by - bh * .55 + peck * (bh * .9 + legH * .7)
    if P.get("neckBand"):
        a.ink(ell(cx + bw * .3 + bobx * .5, by - bh * .32 + peck * bh * .4, hr * .7, hr * .55, rot=23), P["neckBand"], 6)
    a.ink(ell(hx, hy, hr, hr), P["color"])
    if P.get("comb"):
        for k in range(3):
            a.ink(ell(hx - 14 + k * 14, hy - hr * .95, 9, 9), P["comb"], 5)
    a.ink([(hx + hr * .85, hy - 8), (hx + hr * 1.55, hy + 2), (hx + hr * .85, hy + 10)], "#f0c060", 6)
    _eye(a, hx + hr * .3, hy - hr * .15, hr * .36, st["face"], st["blink"])


def _fish(a, P, st):
    bw, bh = P["body"]
    cx, cy = AW / 2, AH / 2
    w = math.sin(st["t"] * (9 if st.get("swim") else 4)) * .18
    a.ink([(cx - bw * .42, cy), (cx - bw * .85, cy - bh * .5 + w * 40), (cx - bw * .82, cy + bh * .5 + w * 40)], P["fin"])
    a.ink(ell(cx, cy, bw / 2, bh / 2, rot=math.degrees(w * .3)), P["color"])
    a.ink([(cx - 10, cy - bh * .42)] + qbez((cx - 10, cy - bh * .42), (cx + 10, cy - bh * .9), (cx + 30, cy - bh * .44))[1:], P["fin"], 6)
    _eye(a, cx + bw * .28, cy - bh * .1, bh * .2, st["face"], st["blink"])
    a.iline(ell(cx + bw * .42, cy + bh * .12, 8, 8, 11, 144), 4)


def draw_animal(P, st, scale, ink_px, leg_px):
    """-> PIL RGBA (AW x AH design px times scale), facing right."""
    pen = Pen(AW * scale, AH * scale, scale=scale, ink_px=ink_px, ss=2)
    a = _A(pen, leg_px / max(scale, 1e-6))
    {"quad": _quad, "bird": _bird, "fish": _fish}[P["kind"]](a, P, st)
    return pen.image()
