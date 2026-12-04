"""Character drawing kit (port of the original toon.js). One fixed style, endless combinations.

Design space: card 640 x 1024 design px, soles on y = BASE, total figure height T design px.
Style: flat capsule body, egg-shaped cream head a little wider than tall (adult 3.5 head heights), thin black
stick limbs with ball hands, big round eyes, one even near-black outline. The card is drawn at the size it
has on screen, so the outline (settings.ink_px) and the limbs stay even at any distance.
"""
import math

from .core import INK, Rand, shade
from .pen import Pen, bez, ell, qbez, trap

CW, CH, BASE, T = 640, 1024, 1000, 860
PAD_TOP = 170          # room above the card for tall hats and raised arms
ORIGIN = (0.0, -PAD_TOP)

PALETTE = {
    "skin": ["#fffaf0", "#fbf3e4", "#f8ead6", "#f9e4d0", "#f5ddc4", "#fffdf8"],
    "hair": ["#2b1d1a", "#4b2f22", "#76482a", "#b8743c", "#d9a95a", "#e9cf8f", "#8e8a86", "#ece8e2"],
    "cloth": ["#d9473a", "#3b6fd2", "#e7b53a", "#4c9a52", "#2aa39f", "#7b52b3", "#e07a2e", "#df6a8f", "#8a5a36",
              "#2f3f7a", "#ece5d6", "#6f737c", "#a8323a", "#3f8a8a", "#c7a24a", "#5a6d3a"],
    "pants": ["#2f3f7a", "#3c3438", "#5a4636", "#6f737c", "#2a5a7a", "#7a5a3a", "#3a4a2a"],
}
EXPRESSIONS = ["neutral", "happy", "grin", "laugh", "surprised", "shocked", "worried", "sad", "angry", "smug",
               "confused", "thinking", "sleepy", "determined", "wink", "tongue"]
ARM_POSES = ["idle", "wave", "point", "armsUp", "shrug", "hips", "hold", "think", "cross", "reach", "clap", "facepalm"]

MOUTH_RED = "#7a2b34"
TEETH = "#fbf6ee"


class _Ctx:
    """per-draw state: the pen and widths"""
    def __init__(self, pen, limb):
        self.p = pen
        self.limb = limb


def _ink(c, pts, fill, w, closed=True):
    c.p.shape(pts, fill, w / 9.0, INK, closed)


def _line(c, pts, w, color=INK, raw=False):
    if color == INK and not raw:
        c.p.ink_line(pts, w / 9.0)
    else:
        c.p.line(pts, w, color)


# ---------------------------------------------------------------- hair
def _hair_short(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = bez((cx - w * .52, cy + h * .02), (cx - w * .6, cy - h * .62), (cx + w * .6, cy - h * .72), (cx + w * .52, cy))
    pts += bez((cx + w * .52, cy), (cx + w * .4, cy - h * .22), (cx + w * .1, cy - h * .3), (cx - w * .15, cy - h * .2))[1:]
    pts += bez((cx - w * .15, cy - h * .2), (cx - w * .3, cy - h * .15), (cx - w * .45, cy - h * .1), (cx - w * .52, cy + h * .02))[1:]
    _ink(c, pts, col, 8)


def _hair_spiky(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = [(cx - w * .52, cy - h * .02)]
    n = 6
    for i in range(n + 1):
        a = math.pi + (i / n) * math.pi
        pts.append((cx + math.cos(a - .12) * w * .55, cy + math.sin(a - .12) * h * .55 - h * .1))
        if i < n:
            pts.append((cx + math.cos(a + math.pi / n / 2) * w * .78 * .75, cy + math.sin(a + math.pi / n / 2) * h * .78 - h * .12))
    pts.append((cx + w * .52, cy - h * .02))
    pts += bez((cx + w * .52, cy - h * .02), (cx + w * .2, cy - h * .3), (cx - w * .2, cy - h * .3), (cx - w * .52, cy - h * .02))[1:]
    _ink(c, pts, col, 8)


def _hair_bob(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = bez((cx - w * .6, cy + h * .45), (cx - w * .72, cy - h * .8), (cx + w * .72, cy - h * .8), (cx + w * .6, cy + h * .45))
    pts += [(cx + w * .42, cy + h * .45)]
    pts += bez((cx + w * .42, cy + h * .45), (cx + w * .45, cy - h * .1), (cx + w * .2, cy - h * .28), (cx - w * .1, cy - h * .22))[1:]
    pts += bez((cx - w * .1, cy - h * .22), (cx - w * .35, cy - h * .1), (cx - w * .42, cy + h * .1), (cx - w * .42, cy + h * .45))[1:]
    _ink(c, pts, col, 8)


def _hair_long(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = bez((cx - w * .58, cy + h * .95), (cx - w * .75, cy - h * .85), (cx + w * .75, cy - h * .85), (cx + w * .58, cy + h * .95))
    pts += [(cx + w * .44, cy + h * .95)]
    pts += bez((cx + w * .44, cy + h * .95), (cx + w * .46, cy - h * .1), (cx + w * .2, cy - h * .3), (cx - w * .05, cy - h * .26))[1:]
    pts += bez((cx - w * .05, cy - h * .26), (cx - w * .35, cy - h * .12), (cx - w * .44, cy + h * .2), (cx - w * .44, cy + h * .95))[1:]
    _ink(c, pts, col, 8)


def _hair_bun(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    _ink(c, ell(cx + w * .05, cy - h * .6, w * .2, h * .17), col, 8)
    _hair_short(c, col, L)


def _hair_curly(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = []
    n = 11
    for i in range(n + 1):
        a = math.pi * .95 + (i / n) * math.pi * 1.1
        x, y = cx + math.cos(a) * w * .5, cy - h * .06 + math.sin(a) * h * .52
        pts += ell(x, y, w * .1, w * .1, math.degrees(a) - 92, math.degrees(a) + 92, n=8)
    pts += bez(pts[-1], (cx + w * .3, cy - h * .18), (cx - w * .3, cy - h * .18), (cx - w * .5, cy + h * .08))[1:]
    _ink(c, pts, col, 8)


def _hair_side(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    pts = bez((cx - w * .52, cy + h * .1), (cx - w * .62, cy - h * .7), (cx + w * .62, cy - h * .72), (cx + w * .53, cy + h * .05))
    pts += bez((cx + w * .53, cy + h * .05), (cx + w * .3, cy - h * .12), (cx + w * .05, cy - h * .42), (cx - w * .2, cy - h * .3))[1:]
    pts += bez((cx - w * .2, cy - h * .3), (cx - w * .4, cy - h * .2), (cx - w * .48, cy - h * .05), (cx - w * .52, cy + h * .1))[1:]
    _ink(c, pts, col, 8)


def _hair_ponytail(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    _ink(c, ell(cx + w * .6, cy + h * .05, w * .13, h * .32, rot=-17), col, 8)
    _hair_short(c, col, L)


def _hair_bald(c, col, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    for s in (-1, 1):
        _ink(c, ell(cx + s * w * .47, cy - h * .02, w * .08, h * .16), col, 7)


HAIR = {"none": lambda c, col, L: None, "short": _hair_short, "spiky": _hair_spiky, "bob": _hair_bob, "long": _hair_long,
        "bun": _hair_bun, "curly": _hair_curly, "side": _hair_side, "ponytail": _hair_ponytail, "bald": _hair_bald}


# ---------------------------------------------------------------- hats
def _hat(c, kind, col, L, band=None):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    p = c.p
    if kind == "cap":
        _ink(c, bez((cx - w * .5, cy - h * .12), (cx - w * .5, cy - h * .78), (cx + w * .5, cy - h * .78), (cx + w * .5, cy - h * .12)), col, 8)
        _ink(c, [(cx + w * .2, cy - h * .14)] + qbez((cx + w * .2, cy - h * .14), (cx + w * .75, cy - h * .18), (cx + w * .82, cy - h * .06))[1:] + [(cx + w * .2, cy - h * .06)], shade(col, -.2), 7)
        p.dot(cx, cy - h * .6, w * .035, shade(col, -.35))
    elif kind == "tophat":
        _ink(c, [(cx - w * .3, cy - h * 1.25), (cx + w * .3, cy - h * 1.25), (cx + w * .3, cy - h * .45), (cx - w * .3, cy - h * .45)], col, 8)
        p.fill([(cx - w * .3 + 3, cy - h * .62), (cx + w * .3 - 3, cy - h * .62), (cx + w * .3 - 3, cy - h * .54), (cx - w * .3 + 3, cy - h * .54)], band or shade(col, .35))
        _ink(c, ell(cx, cy - h * .45, w * .55, h * .08), col, 8)
    elif kind == "bowler":
        _ink(c, bez((cx - w * .36, cy - h * .38), (cx - w * .36, cy - h * .98), (cx + w * .36, cy - h * .98), (cx + w * .36, cy - h * .38)), col, 8)
        p.fill([(cx - w * .35, cy - h * .5), (cx + w * .35, cy - h * .5), (cx + w * .35, cy - h * .42), (cx - w * .35, cy - h * .42)], band or shade(col, -.3))
        _ink(c, ell(cx, cy - h * .38, w * .56, h * .07), col, 8)
    elif kind == "beret":
        _ink(c, ell(cx - w * .06, cy - h * .44, w * .52, h * .2, rot=-8.6), col, 8)
        p.dot(cx - w * .06, cy - h * .64, w * .03, shade(col, -.3))
    elif kind == "hardhat":
        _ink(c, bez((cx - w * .5, cy - h * .26), (cx - w * .5, cy - h * .95), (cx + w * .5, cy - h * .95), (cx + w * .5, cy - h * .26)), col, 8)
        _ink(c, [(cx - w * .62, cy - h * .3), (cx + w * .62, cy - h * .3), (cx + w * .62, cy - h * .21), (cx - w * .62, cy - h * .21)], col, 8)
        _line(c, [(cx, cy - h * .9), (cx, cy - h * .32)], 5)
    elif kind == "straw":
        _ink(c, ell(cx, cy - h * .36, w * .82, h * .1), col, 8)
        _ink(c, bez((cx - w * .36, cy - h * .38), (cx - w * .36, cy - h * .85), (cx + w * .36, cy - h * .85), (cx + w * .36, cy - h * .38)), col, 8)
        p.fill([(cx - w * .35, cy - h * .5), (cx + w * .35, cy - h * .5), (cx + w * .35, cy - h * .42), (cx - w * .35, cy - h * .42)], band or "#b8473a")
    elif kind == "helmet":
        _ink(c, bez((cx - w * .62, cy - h * .2), (cx - w * .55, cy - h * 1.0), (cx + w * .55, cy - h * 1.0), (cx + w * .62, cy - h * .2)), col, 8)
    elif kind == "chef":
        _ink(c, [(cx - w * .32, cy - h * .7), (cx + w * .32, cy - h * .7), (cx + w * .32, cy - h * .38), (cx - w * .32, cy - h * .38)], col, 8)
        for s in (-.22, .22, 0):
            _ink(c, ell(cx + s * w, cy - h * .85, w * .2, h * .2), col, 8)
    elif kind == "scarf":
        pts = bez((cx - w * .6, cy + h * .3), (cx - w * .72, cy - h * .9), (cx + w * .72, cy - h * .9), (cx + w * .6, cy + h * .3))
        pts += bez((cx + w * .6, cy + h * .3), (cx + w * .4, cy - h * .3), (cx - w * .4, cy - h * .3), (cx - w * .6, cy + h * .3))[1:]
        _ink(c, pts, col, 8)
    elif kind == "uniform":  # peaked cap with a badge
        _ink(c, bez((cx - w * .48, cy - h * .3), (cx - w * .56, cy - h * .9), (cx + w * .56, cy - h * .9), (cx + w * .48, cy - h * .3)), col, 8)
        _ink(c, [(cx - w * .42, cy - h * .34), (cx + w * .52, cy - h * .34)] + qbez((cx + w * .52, cy - h * .34), (cx + w * .55, cy - h * .18), (cx + w * .1, cy - h * .2))[1:], shade(col, -.45), 6)
        _ink(c, ell(cx, cy - h * .58, w * .07, w * .07), band or "#e7c24a", 4)
    elif kind == "bonnet":
        pts = bez((cx - w * .62, cy + h * .25), (cx - w * .75, cy - h * .95), (cx + w * .75, cy - h * .95), (cx + w * .62, cy + h * .25))
        pts += bez((cx + w * .62, cy + h * .25), (cx + w * .45, cy - h * .2), (cx - w * .45, cy - h * .2), (cx - w * .62, cy + h * .25))[1:]
        _ink(c, pts, col, 8)
        _line(c, [(cx - w * .5, cy + h * .25), (cx - w * .2, cy + h * .55)], 7, band or shade(col, -.3))
    elif kind == "crown":
        pts = [(cx - w * .34, cy - h * .38), (cx - w * .38, cy - h * .82), (cx - w * .18, cy - h * .62), (cx, cy - h * .9), (cx + w * .18, cy - h * .62), (cx + w * .38, cy - h * .82), (cx + w * .34, cy - h * .38)]
        _ink(c, pts, col, 8)
        for s in (-.2, 0, .2):
            p.dot(cx + s * w, cy - h * .48, w * .035, band or "#d9473a")
    elif kind == "turban":
        _ink(c, ell(cx, cy - h * .42, w * .56, h * .32), col, 8)
        _line(c, qbez((cx - w * .45, cy - h * .3), (cx, cy - h * .7), (cx + w * .45, cy - h * .45)), 5)
        p.dot(cx, cy - h * .5, w * .045, band or "#d9473a")
    elif kind == "pirate":
        pts = [(cx - w * .62, cy - h * .32)] + qbez((cx - w * .62, cy - h * .32), (cx - w * .3, cy - h * 1.05), (cx, cy - h * .72))[1:]
        pts += qbez((cx, cy - h * .72), (cx + w * .3, cy - h * 1.05), (cx + w * .62, cy - h * .32))[1:]
        pts += qbez((cx + w * .62, cy - h * .32), (cx, cy - h * .48), (cx - w * .62, cy - h * .32))[1:]
        _ink(c, pts, col, 8)
        p.text(cx, cy - h * .62, "x", h * .2, "Nunito-Black", band or "#fbf6ee")
    elif kind == "cowboy":
        _ink(c, ell(cx, cy - h * .36, w * .86, h * .11), col, 8)
        pts = bez((cx - w * .36, cy - h * .38), (cx - w * .4, cy - h * .95), (cx - w * .05, cy - h * .78), (cx, cy - h * .9))
        pts += bez((cx, cy - h * .9), (cx + w * .05, cy - h * .78), (cx + w * .4, cy - h * .95), (cx + w * .36, cy - h * .38))[1:]
        _ink(c, pts, col, 8)
        p.fill([(cx - w * .36, cy - h * .5), (cx + w * .36, cy - h * .5), (cx + w * .36, cy - h * .42), (cx - w * .36, cy - h * .42)], band or shade(col, -.35))


HATS = ["none", "cap", "tophat", "bowler", "beret", "hardhat", "straw", "helmet", "chef", "scarf", "uniform", "bonnet",
        "crown", "turban", "pirate", "cowboy"]


# ---------------------------------------------------------------- face
def _eyes(c, L, kind, look, open_=1.0, skin="#fffaf0"):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    p = c.p
    ex, ey, off = w * .17, cy - h * .04, look * w * .07
    P = [(cx - ex + off, ey), (cx + ex + off, ey)]
    r = w * .135 * (1.15 if kind == "big" else 1.32 if kind == "wide" else 1)
    if kind == "closed" or open_ < .15:
        for x, y in P:
            _line(c, [(x - r * .9, y + r * .1), (x + r * .9, y + r * .1)], 6)
        return
    if kind == "happy":
        for x, y in P:
            _line(c, ell(x, y + r * .45, r * .85, r * .85, 202, 338), 6)
        return
    if kind == "wink":
        x, y = P[0]
        _line(c, ell(x, y + r * .45, r * .85, r * .85, 202, 338), 6)
        P = P[1:]
    ry = r * open_
    for x, y in P:
        _ink(c, ell(x, y, r * .86, ry), "#fbf7f0", 5)
        if kind == "spiral":
            pts = [(x + math.cos(a) * a * r * .07, y + math.sin(a) * a * r * .07) for a in [i * .3 for i in range(34)]]
            _line(c, pts, 3)
            continue
        pr = r * (.28 if kind == "wide" else .4)
        p.dot(x + look * r * .32, y + (ry * .25 if kind == "half" else 0), min(pr, ry * .9))
        p.dot(x + look * r * .32 - pr * .35, y - pr * .35 + (ry * .25 if kind == "half" else 0), pr * .28, "#ffffff")
        if kind == "half":
            with p.clip(ell(x, y, r * .86 + 1, ry + 1)):
                p.fill([(x - r, y - ry - 3), (x + r, y - ry - 3), (x + r, y + ry * .05), (x - r, y + ry * .05)], skin)
            _line(c, [(x - r * .84, y + ry * .05), (x + r * .84, y + ry * .05)], 5)


def _brows(c, L, kind, look):
    if not kind:
        return
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    ex, y, l, off = w * .17, cy - h * .25, w * .085, look * w * .07
    tilt = {"worried": .45, "sad": .35, "angry": -.5, "determined": -.32, "up": 0}.get(kind, 0)
    for s in (-1, 1):
        a = tilt * s
        yy = y - (h * .06 if kind == "up" else 0)
        if kind == "confused":
            a = .3 if s < 0 else -.1
            yy = y - (0 if s < 0 else h * .06)
        x = cx + s * ex + off
        _line(c, [(x - l * math.cos(a), yy + l * math.sin(a) * s), (x + l * math.cos(a), yy - l * math.sin(a) * s)], 7)


def _mouth(c, L, kind, look, open_=0.0):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    p = c.p
    mx, my, mw = cx + look * w * .07, cy + h * .23, w * .12

    def arc(r, a0, a1, yy):
        _line(c, ell(mx, yy, r, r, a0, a1), 6)

    def fill_shape(pts):
        _ink(c, pts, MOUTH_RED, 5)

    if kind == "smile":
        arc(mw * .8, 27, 153, my - mw * .45)
    elif kind == "grin":
        pts = [(mx - mw, my - 4)] + qbez((mx - mw, my - 4), (mx, my + mw * 1.3), (mx + mw, my - 4))[1:]
        fill_shape(pts)
        with p.clip(pts):
            p.fill([(mx - mw, my - 6), (mx + mw, my - 6), (mx + mw, my + mw * .22), (mx - mw, my + mw * .22)], TEETH)
        _ink(c, pts, None, 5)
    elif kind == "laugh":
        pts = [(mx - mw * 1.1, my - 6)] + qbez((mx - mw * 1.1, my - 6), (mx, my + mw * 1.8), (mx + mw * 1.1, my - 6))[1:]
        fill_shape(pts)
        with p.clip(pts):
            p.ellipse(mx, my + mw * .9, mw * .55, mw * .35, "#d9606e", 0)
    elif kind == "tongue":
        arc(mw * .8, 27, 153, my - mw * .45)
        _ink(c, ell(mx + mw * .2, my + mw * .45, mw * .32, mw * .42), "#e0707e", 4)
    elif kind == "o":
        fill_shape(ell(mx, my + 4, mw * .35, mw * .5))
    elif kind == "O":
        fill_shape(ell(mx, my + 8, mw * .55, mw * .85))
    elif kind == "frown":
        arc(mw * .8, 207, 333, my + mw * .75)
    elif kind == "wavy":
        _line(c, [(mx - mw + (i / 8) * mw * 2, my + math.sin(i * 1.6) * 4) for i in range(9)], 5)
    elif kind == "smirk":
        _line(c, qbez((mx - mw * .7, my + 2), (mx + mw * .2, my + 8), (mx + mw * .8, my - 8)), 6)
    elif kind == "flat":
        _line(c, [(mx - mw * .6, my), (mx + mw * .6, my)], 6)
    elif kind == "gritted":
        box = [(mx - mw * .8, my - mw * .25), (mx + mw * .8, my - mw * .25), (mx + mw * .8, my + mw * .25), (mx - mw * .8, my + mw * .25)]
        fill_shape(box)
        p.fill([(mx - mw * .7, my - mw * .18), (mx + mw * .7, my - mw * .18), (mx + mw * .7, my + mw * .18), (mx - mw * .7, my + mw * .18)], TEETH)
        _line(c, [(mx - mw * .7, my), (mx + mw * .7, my)], 3)
        for k in (-.35, 0, .35):
            _line(c, [(mx + mw * k, my - mw * .18), (mx + mw * k, my + mw * .18)], 2.5)
    elif kind == "small":
        _line(c, [(mx - mw * .3, my), (mx + mw * .3, my)], 5)
    else:
        arc(mw * .7, 36, 144, my - mw * .4)
    if open_ > 0 and kind in ("smile", "flat", "small", "smirk", "frown", "wavy", "tongue"):
        fill_shape(ell(mx, my + 3, mw * .4, mw * .3 * open_ + 3))


FACE = {
    "neutral": ("dot", None, "small"), "happy": ("dot", "up", "smile"), "grin": ("dot", "up", "grin"),
    "laugh": ("happy", "up", "laugh"), "surprised": ("big", "up", "o"), "shocked": ("wide", "up", "O"),
    "worried": ("dot", "worried", "wavy"), "sad": ("dot", "sad", "frown"), "angry": ("dot", "angry", "gritted"),
    "smug": ("half", "confused", "smirk"), "confused": ("dot", "confused", "wavy"), "thinking": ("dot", "confused", "flat"),
    "sleepy": ("half", None, "small"), "determined": ("dot", "determined", "flat"), "wink": ("wink", "up", "smile"),
    "tongue": ("dot", "up", "tongue"), "dizzy": ("spiral", None, "wavy"),
}


def _accessories(c, L, look, acc):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    p = c.p
    off = look * w * .06
    if acc.get("glasses"):
        kind = acc.get("glasses")
        for s in (-1, 1):
            if kind == "square":
                x0 = cx + s * w * .17 + off
                _ink(c, [(x0 - w * .14, cy - h * .13), (x0 + w * .14, cy - h * .13), (x0 + w * .14, cy + h * .05), (x0 - w * .14, cy + h * .05)], None, 5)
            else:
                _line(c, ell(cx + s * w * .17 + off, cy - h * .04, w * .15, w * .15), 5)
        _line(c, [(cx - w * .02 + off, cy - h * .05), (cx + w * .02 + off, cy - h * .05)], 4)
    if acc.get("mustache"):
        mx, my = cx + look * w * .07, cy + h * .16
        pts = qbez((mx, my), (mx - w * .12, my - 8), (mx - w * .17, my + 10)) + qbez((mx - w * .17, my + 10), (mx - w * .08, my + 6), (mx, my + 4))[1:]
        pts += qbez((mx, my + 4), (mx + w * .08, my + 6), (mx + w * .17, my + 10))[1:] + qbez((mx + w * .17, my + 10), (mx + w * .12, my - 8), (mx, my))[1:]
        _ink(c, pts, acc["hairColor"], 4)
    if acc.get("beard"):
        pts = qbez((cx - w * .36, cy + h * .12), (cx - w * .3, cy + h * .62), (cx + w * .04, cy + h * .62))
        pts += qbez((cx + w * .04, cy + h * .62), (cx + w * .36, cy + h * .6), (cx + w * .38, cy + h * .12))[1:]
        pts += qbez((cx + w * .38, cy + h * .12), (cx, cy + h * .34), (cx - w * .36, cy + h * .12))[1:]
        _ink(c, pts, acc["hairColor"], 6)
    if acc.get("eyepatch"):
        x, y = cx + w * .17 + off, cy - h * .04
        _line(c, [(cx - w * .48, cy - h * .3), (cx + w * .5, cy + h * .02)], 4)
        _ink(c, ell(x, y, w * .13, w * .12), "#1d1a22", 5)


def _cheeks(c, L, look):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    for s in (-1, 1):
        c.p.ellipse(cx + s * w * .3 + look * w * .05, cy + h * .12, w * .075, w * .045, "#f29aa4", 0, alpha=150)


def _sweat(c, L):
    cx, cy, w, h = L["cx"], L["cy"], L["w"], L["h"]
    x, y = cx + w * .52, cy - h * .25
    pts = [(x, y - w * .12)] + qbez((x, y - w * .12), (x + w * .09, y + w * .02), (x, y + w * .06))[1:] + qbez((x, y + w * .06), (x - w * .09, y + w * .02), (x, y - w * .12))[1:]
    _ink(c, pts, "#8fd3f2", 4)


# ---------------------------------------------------------------- outfits
def _collar(c, B, col):
    for s in (-1, 1):
        _ink(c, [(B["cx"], B["y0"] + 6), (B["cx"] + s * 44, B["y0"] + 2), (B["cx"] + s * 26, B["y0"] + 42)], shade(col, .25), 5)


def _buttons(c, B, n, start=50):
    for i in range(n):
        c.p.dot(B["cx"], B["y0"] + start + i * 44, 6)


def _outfit(c, kind, B, look):
    top, acc = look["top"], look.get("accent") or "#f1ece0"
    cx, y0, y1, s, b = B["cx"], B["y0"], B["y1"], B["s"], B["b"]
    p = c.p
    if kind in ("tee", "shirt", "apron", "overalls", "stripes", "vest", "sash"):
        body = trap(cx, y0, y1, s, b * .95, 26)
        _ink(c, body, top, 9)
        if kind == "shirt":
            _collar(c, B, top); _buttons(c, B, 4)
        elif kind == "apron":
            _ink(c, trap(cx, y0 + 50, y1 + 70, s * .62, b * .8, 12), acc, 6)
            _line(c, [(cx - s * .5, y0 + 50), (cx - s * .2, y0 + 8)], 4)
            _line(c, [(cx + s * .5, y0 + 50), (cx + s * .2, y0 + 8)], 4)
            _ink(c, [(cx - 34, y0 + 120), (cx + 34, y0 + 120), (cx + 34, y0 + 160), (cx - 34, y0 + 160)], shade(acc, -.12), 4)
        elif kind == "overalls":
            col = look.get("accent") or "#3b5f9a"
            _ink(c, trap(cx, y0 + 70, y1 + 10, s * .6, b * .95, 10), col, 6)
            for k in (-1, 1):
                _line(c, [(cx + k * s * .5, y0 + 6), (cx + k * s * .42, y0 + 72)], 10, col)
                p.dot(cx + k * s * .42, y0 + 76, 6, "#e7c24a")
        elif kind == "stripes":
            with p.clip(body):
                y = y0 + 30
                while y < y1:
                    p.fill([(0, y), (CW, y), (CW, y + 18), (0, y + 18)], acc)
                    y += 46
            _ink(c, body, None, 9)
        elif kind == "vest":
            _collar(c, B, top)
            vest = acc if acc != top else shade(top, -.3)
            for k in (-1, 1):
                _ink(c, [(cx + k * 8, y0 + 40), (cx + k * s * .95, y0 + 14), (cx + k * b * .9, y1 - 8), (cx + k * 8, y1 - 8)], vest, 6)
            _buttons(c, B, 3, 70)
            # watch chain
            _line(c, qbez((cx + 10, y0 + 120), (cx + s * .45, y0 + 160), (cx + s * .7, y0 + 118)), 3, "#e2b84a")
        elif kind == "sash":
            _ink(c, [(cx - s * .8, y0 + 10), (cx - s * .45, y0 + 4), (cx + b * .85, y1 - 30), (cx + b * .5, y1 - 4)], acc, 6)
    elif kind == "coat":
        _ink(c, trap(cx, y0, y1 + 60, s * 1.04, b * 1.18, 24), top, 9)
        _line(c, [(cx, y0 + 30), (cx, y1 + 55)], 5)
        _collar(c, B, shade(top, -.15))
        _buttons(c, B, 3, 14 + 50)
        for k in (-1, 1):
            _line(c, [(cx + k * s * .45, y1 - 10), (cx + k * s * .85, y1 - 10)], 4)
    elif kind == "suit":
        _ink(c, trap(cx, y0, y1 + 10, s, b, 22), top, 9)
        _ink(c, [(cx - 26, y0 + 4), (cx, y0 + 110), (cx + 26, y0 + 4)], "#f3eee4", 5)
        tie = look.get("tie") or acc or "#b8323a"
        if look.get("bowtie"):
            _ink(c, [(cx - 30, y0 + 6), (cx, y0 + 18), (cx + 30, y0 + 6), (cx + 30, y0 + 32), (cx, y0 + 20), (cx - 30, y0 + 32)], tie, 4)
        else:
            _ink(c, [(cx - 9, y0 + 14), (cx + 9, y0 + 14), (cx + 6, y0 + 95), (cx, y0 + 108), (cx - 6, y0 + 95)], tie, 4)
        for k in (-1, 1):
            _line(c, [(cx + k * 30, y0 + 8), (cx + k * 46, y0 + 70), (cx + k * 26, y0 + 110)], 3)
    elif kind == "dress":
        pts = [(cx - s, y0 + 22)] + qbez((cx - s, y0 + 22), (cx - s, y0), (cx - s + 30, y0))[1:] + [(cx + s - 30, y0)]
        pts += qbez((cx + s - 30, y0), (cx + s, y0), (cx + s, y0 + 22))[1:] + [(cx + b * 1.55, y1 + 120)]
        pts += qbez((cx + b * 1.55, y1 + 120), (cx, y1 + 140), (cx - b * 1.55, y1 + 120))[1:]
        _ink(c, pts, top, 9)
        yy = y0 + (y1 - y0) * .45
        _line(c, [(cx - s * .98, yy), (cx + s * .98, yy)], 7, shade(top, -.3))
        for k in (-1, 0, 1):
            p.dot(cx + k * 40, y1 + 60, 7, acc)
    elif kind == "uniform":
        _outfit(c, "coat", B, look)
        for k in (-1, 1):
            p.fill([(cx + k * (s - 34) - 22, y0 + 4), (cx + k * (s - 34) + 22, y0 + 4), (cx + k * (s - 34) + 22, y0 + 16), (cx + k * (s - 34) - 22, y0 + 16)], acc)
        _line(c, [(cx - s + 18, y1 - 30), (cx + s - 18, y1 - 30)], 12, shade(top, -.35))
        _ink(c, [(cx - 12, y1 - 38), (cx + 12, y1 - 38), (cx + 12, y1 - 22), (cx - 12, y1 - 22)], "#e7c24a", 3)
        _ink(c, ell(cx - s * .45, y0 + 60, 12, 12), "#e7c24a", 3)
    elif kind == "robe":
        _ink(c, trap(cx, y0, y1 + 200, s, b * 1.35, 24), top, 9)
        _line(c, [(cx - 30, y0 + 10), (cx + 20, y1 + 180)], 5)
        _line(c, [(cx - s * .9, y1 - 10), (cx + b * 1.05, y1 - 10)], 10, acc)
    elif kind == "lab":
        _ink(c, trap(cx, y0, y1 + 90, s * 1.05, b * 1.22, 24), "#f4f2ee", 9)
        _ink(c, [(cx - 22, y0 + 4), (cx, y0 + 80), (cx + 22, y0 + 4)], top, 4)
        _line(c, [(cx, y0 + 80), (cx, y1 + 80)], 4)
        _ink(c, [(cx - s * .75, y0 + 70), (cx - s * .35, y0 + 70), (cx - s * .35, y0 + 104), (cx - s * .75, y0 + 104)], "#f4f2ee", 4)
        _line(c, [(cx - s * .66, y0 + 66), (cx - s * .66, y0 + 92)], 4, "#3b6fd2")
    elif kind == "armor":
        _ink(c, trap(cx, y0, y1 + 20, s * 1.05, b * 1.0, 22), "#b9bec8", 9)
        _line(c, [(cx, y0 + 20), (cx, y1)], 4)
        for yy in (y0 + 80, y0 + 140):
            _line(c, [(cx - s * .8, yy), (cx + s * .8, yy)], 3)
        _ink(c, [(cx - s * .7, y1 - 20), (cx + s * .7, y1 - 20), (cx + s * .7, y1 + 6), (cx - s * .7, y1 + 6)], acc, 4)
    else:
        _ink(c, trap(cx, y0, y1, s, b * .95, 26), top, 9)
    if look.get("belt") and kind not in ("dress", "robe"):
        _line(c, [(cx - s * .98, y1 - 16), (cx + b * .98, y1 - 16)], 12, shade(top, -.45))
        _ink(c, [(cx - 14, y1 - 27), (cx + 14, y1 - 27), (cx + 14, y1 - 5), (cx - 14, y1 - 5)], None, 4, )
        c.p.fill([(cx - 11, y1 - 24), (cx + 11, y1 - 24), (cx + 11, y1 - 8), (cx - 11, y1 - 8)], "#e2b84a")
    if look.get("pocket") and kind in ("shirt", "tee", "coat", "suit", "uniform"):
        _ink(c, [(cx + s * .3, y0 + 64), (cx + s * .7, y0 + 64), (cx + s * .7, y0 + 100), (cx + s * .3, y0 + 100)], shade(top, -.1), 4)


OUTFITS = ["tee", "shirt", "coat", "suit", "dress", "apron", "overalls", "uniform", "robe", "stripes", "vest", "sash", "lab", "armor"]


# ---------------------------------------------------------------- arms
def arm_angles(pose, s, t, look):
    a1, a2, front = 14, 6, 0
    me = s == (1 if look >= 0 else -1)
    if pose == "wave":
        if me:
            a1, a2 = 150, 160 + 22 * math.sin(t * 14)
    elif pose == "point":
        if me:
            a1, a2 = 92, 90
    elif pose == "armsUp":
        a1, a2 = 155, 168
    elif pose == "shrug":
        a1, a2 = 58, -30
    elif pose == "hips":
        a1, a2 = 48, -62
    elif pose == "hold":
        a1, a2, front = 30, -55, 1
    elif pose == "think":
        if me:
            a1, a2, front = 20, -150, 1
    elif pose == "cross":
        a1, a2, front = 22, -120, 1
    elif pose == "reach":
        if me:
            a1, a2 = 112, 108
    elif pose == "clap":
        a1, a2, front = 26, -78 + 18 * abs(math.sin(t * 12)), 1
    elif pose == "facepalm":
        if me:
            a1, a2 = 30, -165
    else:
        a1, a2 = 24 + 2 * math.sin(t * 1.3 + s), 6
    return a1, a2, front


def arm_pts(pose, s, B, t, look, prev=None, u=1.0):
    sx, sy = B["cx"] + s * (B["s"] - 6), B["y0"] + 34
    L1, L2 = B["arm"], B["arm"] * .95
    a1, a2, front = arm_angles(pose, s, t, look)
    if prev and prev != pose and u < 1:
        b1, b2, _ = arm_angles(prev, s, t, look)
        a1, a2 = b1 + (a1 - b1) * u, b2 + (a2 - b2) * u
    d = math.radians
    e = (sx + s * math.sin(d(a1)) * L1, sy + math.cos(d(a1)) * L1)
    h = (e[0] + s * math.sin(d(a2)) * L2, e[1] + math.cos(d(a2)) * L2)
    margin = 40
    over = 1.0
    if h[0] < margin:
        over = (sx - margin) / max(1, sx - h[0])
    elif h[0] > CW - margin:
        over = (CW - margin - sx) / max(1, h[0] - sx)
    if over < 1:
        e = (sx + (e[0] - sx) * over, sy + (e[1] - sy) * over)
        h = (sx + (h[0] - sx) * over, sy + (h[1] - sy) * over)
    return [(sx, sy), e, h], front


# ---------------------------------------------------------------- full figure
def draw_figure(look, pose, scale, ink_px, limb_px):
    """-> PIL RGBA card image (CW x (CH + PAD_TOP) design px times scale). pose keys:
    expr, exprU, blink, arms, armsPrev, armsU, look (-1..1), lean (rad), bob (design px), feet [[x,y],[x,y]],
    talk (0..1), time, hold (fn(pen, hand, hands)), sweat, blush"""
    pen = Pen(CW * scale, (CH + PAD_TOP) * scale, scale=scale, ink_px=ink_px, ss=2, origin=ORIGIN)
    c = _Ctx(pen, limb_px / max(scale, 1e-6))
    heads = look.get("heads", 3.5)
    HH = T / heads
    hw = HH * 1.04
    bob = pose.get("bob", 0.0)
    top = BASE - T + bob
    leg = HH * (1.25 if heads >= 3.3 else 1.05)
    hip_y = BASE - leg + bob
    cx = CW / 2
    build = look.get("build", 1.0)
    bw = hw * .36 * build
    B = {"cx": cx, "y0": top + HH * .98, "y1": hip_y + 14, "s": bw, "b": bw * 1.04, "arm": (hip_y - top - HH) * .52}
    lk = pose.get("look", 0.0)
    lean = pose.get("lean", 0.0)
    LIMB = c.limb

    # legs (planted feet, knees bend toward the facing side)
    feet = pose.get("feet") or [[cx - 30, BASE], [cx + 30, BASE]]
    pants = look.get("pants")
    for i, (fx, fy) in enumerate(feet):
        hip = (cx + (1 if i else -1) * B["b"] * .42, hip_y)
        dx, dy = fx - hip[0], fy - hip[1]
        dist = math.hypot(dx, dy) or 1.0
        half = leg / 2
        if dist >= leg * .995:
            knee = (hip[0] + dx / 2, hip[1] + dy / 2)
        else:
            k = math.sqrt(max(0.0, half * half - (dist / 2) ** 2))
            nx, ny = -dy / dist, dx / dist
            fwd = 1 if lk >= 0 else -1
            if nx * fwd < 0:
                nx, ny = -nx, -ny
            knee = (hip[0] + dx / 2 + nx * k * .6, hip[1] + dy / 2 + ny * k * .6)
        pen.line([hip, knee, (fx, fy)], LIMB, INK)
        if look.get("skirt") is False and pants and look.get("trousers", False):
            pen.line([hip, knee], LIMB * 2.2, pants)
        sh = ell(fx + (8 if lk >= 0 else -8), fy - LIMB * .45, LIMB * 1.15, LIMB * .62)
        _ink(c, sh, look.get("shoes") or INK, 5)

    # upper body leans around the hips: rotate all following points
    if abs(lean) > 1e-4:
        ca, sa = math.cos(lean), math.sin(lean)
        P0 = pen.P

        def P_lean(p, ca=ca, sa=sa):
            x, y = p[0] - cx, p[1] - hip_y
            return P0((cx + x * ca - y * sa, hip_y + x * sa + y * ca))
        pen.P = P_lean
        pen.Ps = lambda pts: [P_lean(q) for q in pts]
    t = pose.get("time", 0.0)
    arms = []
    for s in (-1, 1):
        pts, front = arm_pts(pose.get("arms", "idle"), s, B, t, lk, pose.get("armsPrev"), pose.get("armsU", 1.0))
        arms.append((s, pts, front))
    _outfit(c, look.get("outfit", "tee"), B, look)
    sleeve = look.get("sleeves")
    for s, pts, _ in arms:
        if sleeve:
            pen.line(pts[:2], LIMB * 2.0, INK)
            pen.line(pts[:2], LIMB * 2.0 - 2 * ink_px / scale * .5, sleeve)
        pen.line(pts, LIMB, INK)
        pen.dot(pts[2][0], pts[2][1], LIMB * 1.15)

    # head
    L = {"cx": cx + lk * hw * .04, "cy": top + HH * .5, "w": hw, "h": HH}
    hs = look.get("hairStyle", "short")
    if hs in ("long", "bob"):
        HAIR[hs](c, look.get("hair", "#2b1d1a"), {**L, "cy": L["cy"] + 2})
    head = ell(L["cx"], L["cy"], L["w"] / 2, L["h"] / 2)
    skin = look.get("skin", "#fffaf0")
    _ink(c, head, skin, 9)
    with pen.clip(head):
        pen.grad(head, "#786eaa00", "#786eaa4c", (L["cx"] + L["w"] * .05, L["cy"] - L["h"] * .05), (L["cx"] + L["w"] * .45, L["cy"] + L["h"] * .5))
        pen.ellipse(L["cx"] - L["w"] * .12, L["cy"] - L["h"] * .4, L["w"] * .3, L["h"] * .07, "#ffffff8c", 0, rot=-14)
    _ink(c, head, None, 9)
    expr = pose.get("expr", "neutral")
    eyes_k, brows_k, mouth_k = FACE.get(expr, FACE["neutral"])
    lkf = lk * .8
    if hs not in ("long", "bob"):
        HAIR.get(hs, HAIR["none"])(c, look.get("hair", "#2b1d1a"), L)
    else:
        _hair_short(c, look.get("hair", "#2b1d1a"), L)
    if pose.get("blush") or look.get("blush"):
        _cheeks(c, L, lkf)
    eu = pose.get("exprU", 1.0)
    open_ = 1.0 if eu >= 1 else .35 + .65 * eu
    _eyes(c, L, "closed" if pose.get("blink") else eyes_k, lkf + (.2 if expr == "thinking" else 0), open_, skin)
    _brows(c, L, brows_k, lkf)
    _mouth(c, L, mouth_k, lkf, pose.get("talk", 0.0))
    _accessories(c, L, lkf, {"glasses": look.get("glasses"), "mustache": look.get("mustache"), "beard": look.get("beard"),
                             "hairColor": look.get("hair", "#2b1d1a"), "eyepatch": look.get("eyepatch")})
    if pose.get("sweat") or expr in ("worried",):
        _sweat(c, L)
    hat = look.get("hat", "none")
    if hat and hat != "none":
        _hat(c, hat, look.get("hatColor", "#3a3a46"), L, look.get("hatBand"))
    hold = pose.get("hold")
    if hold:
        hand = [a[1][2] for a in arms if a[0] == (1 if lk >= 0 else -1)][0]
        hold(pen, hand, [a[1][2] for a in arms])
    face_pt = (L["cx"], L["cy"])
    return pen.image(), face_pt


# ---------------------------------------------------------------- look generator
def make_look(r, role="adult", **opts):
    """New design for every story, same style. role: adult | child | elder. Options override anything:
    skin hair hairStyle hat hatColor hatBand outfit top accent pants shoes glasses mustache beard build belt pocket
    bowtie tie sleeves blush eyepatch fem"""
    if not isinstance(r, Rand):
        r = Rand(int(r))
    fem = opts.get("fem", r.chance(.5))
    heads = 2.8 if role == "child" else 3.3 if role == "elder" else 3.5
    hair_styles = ["bob", "long", "bun", "ponytail", "curly", "short"] if fem else ["short", "spiky", "side", "curly", "bald", "short"]
    outfits = (["tee", "stripes", "overalls", "dress"] if role == "child" else
               ["dress", "shirt", "coat", "apron", "tee", "suit", "vest"] if fem else
               ["shirt", "coat", "suit", "tee", "overalls", "apron", "stripes", "vest"])
    top = r.pick(PALETTE["cloth"])
    look = {
        "role": role, "heads": heads, "fem": fem,
        "skin": r.pick(PALETTE["skin"]),
        "hair": r.pick(["#8e8a86", "#ece8e2", "#b9b4ae"]) if role == "elder" else r.pick(PALETTE["hair"][:6]),
        "hairStyle": "bald" if (role == "elder" and not fem and r.chance(.5)) else r.pick(hair_styles),
        "hat": r.pick(["cap", "straw"] if role == "child" else ["cap", "bowler", "beret", "straw", "tophat"]) if r.chance(.3) else "none",
        "hatColor": r.pick(PALETTE["cloth"]),
        "outfit": r.pick(outfits),
        "top": top, "accent": r.pick([c for c in PALETTE["cloth"] if c != top]),
        "pants": r.pick(PALETTE["pants"]),
        "shoes": r.pick(["#26172a", "#4a2e22", "#3a3436"]),
        "glasses": r.chance(.5 if role == "elder" else .12),
        "mustache": (not fem) and role != "child" and r.chance(.25),
        "beard": (not fem) and role != "child" and r.chance(.12),
        "build": r.range(.88, 1.15),
        "belt": r.chance(.3), "pocket": r.chance(.3),
        "skirt": False,
    }
    look.update(opts)
    return fix_look(look)


def fix_look(look):
    if look.get("hat") not in (None, "none") and look.get("hairStyle") in ("spiky", "curly", "bun", "ponytail", "side", "bald"):
        look["hairStyle"] = "short"
    if look.get("outfit") == "dress":
        look["skirt"] = True
    return look
