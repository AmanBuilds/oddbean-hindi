"""Props: prop.<name>(W, pal=pal, x=..., z=..., y=0, ry=0, ...). Furniture is built from inked boxes with painted
fronts (drawers, doors, labels); round or detailed things are camera-facing painted cards; wall items are painted
panels (pass on=wall, or they stand alone). Most return an object with .top = height of the top surface."""
import math

import numpy as np

from .core import INK, Rand, mix, shade
from .kit import box, card, painted_tex, panel
from .pen import bez, ell, qbez, rrect, star
from .world import Quad, rot_y, v3


class _P:
    def __init__(self, objs, top=0.0):
        self.objs, self.top = objs, top


def _pal(pal, key, default):
    try:
        return pal[key] if pal is not None else default
    except Exception:
        return default


def _off(x, z, ry, dx, dz):
    p = rot_y(ry) @ np.array([dx, 0, dz])
    return x + p[0], z + p[2]


def _legs(W, x, y, z, w, d, h, ry, color, t=0.05):
    out = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            lx, lz = _off(x, z, ry, sx * (w / 2 - t), sz * (d / 2 - t))
            out.append(box(W, lx, y, lz, t, h, t, color, "flat", ry=ry, shadow=False, collide=False, ink=0.7))
    return out


# ================================================================ furniture
def table(W, pal=None, x=0, z=0, y=0, ry=0, w=1.4, d=0.8, h=0.76, color=None, cloth=None):
    c = color or _pal(pal, "wood", "#a8784e")
    top = box(W, x, y + h - .05, z, w, .05, d, cloth or c, "flat" if cloth else "wood", ry=ry, top=cloth or shade(c, .08))
    legs = _legs(W, x, y, z, w, d, h - .05, ry, shade(c, -.15))
    if cloth:
        def paint(p, wc, hc):
            p.rect(0, 0, wc, hc * .7, cloth, 0)
            for k in range(int(wc / 14)):
                p.shape(ell(k * 14 + 7, hc * .7, 7, 6, 0, 180), cloth, 0)
            p.ink_line([(0, 0), (0, hc * .7)], .8); p.ink_line([(wc, 0), (wc, hc * .7)], .8)
        f = rot_y(ry) @ np.array([0, 0, d / 2 + .004])
        panel(W, (x + f[0], y + h - .25, z + f[2]), (w, .45), paint, ry=ry)
    return _P([top] + legs, y + h)


def desk(W, pal=None, x=0, z=0, y=0, ry=0, w=1.4, d=0.7, h=0.76, color=None):
    c = color or _pal(pal, "wood", "#a8784e")
    top = box(W, x, y + h - .05, z, w, .05, d, c, "wood", ry=ry, top=shade(c, .1))

    def drawers(p, wc, hc):
        for k in range(3):
            p.rect(6, 6 + k * hc / 3, wc - 12, hc / 3 - 10, shade(c, .06), 0.6, r=3)
            p.rect(wc / 2 - 10, 6 + k * hc / 3 + hc / 6 - 8, 20, 6, "#e2c47a", 0.4, r=2)
    px, pz = _off(x, z, ry, w / 2 - .25, 0)
    ped = box(W, px, y, pz, .46, h - .05, d * .92, c, "wood", ry=ry, front=drawers)
    lx, lz = _off(x, z, ry, -w / 2 + .05, 0)
    leg = box(W, lx, y, lz, .05, h - .05, d * .9, shade(c, -.1), "flat", ry=ry, shadow=False)
    return _P([top, ped, leg], y + h)


def round_table(W, pal=None, x=0, z=0, y=0, ry=0, r=0.5, h=0.75, color=None):
    c = color or _pal(pal, "wood", "#a8784e")

    def paint(p, wc, hc):
        p.rect(wc / 2 - 5, hc * .2, 10, hc * .76, shade(c, -.2), 0.8)
        p.ellipse(wc / 2, hc - 6, wc * .25, 6, shade(c, -.2), 0.8)
        p.ellipse(wc / 2, hc * .16, wc / 2 - 4, hc * .1, c, 1.0)
        p.ellipse(wc / 2, hc * .2, wc / 2 - 4, hc * .06, shade(c, -.15), 0)
        p.ellipse(wc / 2, hc * .14, wc / 2 - 6, hc * .085, shade(c, .08), 0)
        p.ellipse(wc / 2, hc * .16, wc / 2 - 4, hc * .1, None, 1.0)
    return _P([card(W, (x, y, z), (2 * r, h + .1), paint)], y + h)


def chair(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    c = color or _pal(pal, "wood", "#a8784e")
    seat = box(W, x, y + .43, z, .44, .05, .42, c, "wood", ry=ry)
    legs = _legs(W, x, y, z, .44, .42, .43, ry, shade(c, -.15), .04)
    bx, bz = _off(x, z, ry, 0, -.19)
    back = box(W, bx, y + .48, bz, .44, .45, .04, c, "wood", ry=ry,
               front=lambda p, wc, hc: (p.rect(6, 6, wc - 12, hc * .4, shade(c, .08), .5, r=4)))
    return _P([seat, back] + legs, y + .48)


def stool(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    c = color or _pal(pal, "prop", "#c0503a")

    def paint(p, wc, hc):
        for s in (-1, 1):
            p.ink_line([(wc / 2 + s * 6, hc * .15), (wc / 2 + s * wc * .38, hc)], .9)
            p.line([(wc / 2 + s * 6, hc * .15), (wc / 2 + s * wc * .38, hc)], 4, shade(c, -.3))
        p.line([(wc * .22, hc * .7), (wc * .78, hc * .7)], 3, shade(c, -.3))
        p.ellipse(wc / 2, hc * .1, wc * .42, hc * .08, c, 1.0)
    return _P([card(W, (x, y, z), (.42, .65), paint)], y + .62)


def bench(W, pal=None, x=0, z=0, y=0, ry=0, w=1.6, color=None):
    c = color or _pal(pal, "wood", "#a8784e")
    seat = box(W, x, y + .42, z, w, .06, .38, c, "planks", ry=ry)
    legs = _legs(W, x, y, z, w * .9, .34, .42, ry, shade(c, -.25), .06)
    return _P([seat] + legs, y + .48)


def sofa(W, pal=None, x=0, z=0, y=0, ry=0, w=2.0, color=None):
    c = color or _pal(pal, "fabric", "#7b52b3")
    base = box(W, x, y, z, w, .45, .85, c, "flat", ry=ry)
    bx, bz = _off(x, z, ry, 0, -.32)
    back = box(W, bx, y + .45, bz, w, .45, .22, shade(c, -.05), "flat", ry=ry)
    arms = []
    for s in (-1, 1):
        ax, az = _off(x, z, ry, s * (w / 2 - .1), 0)
        arms.append(box(W, ax, y + .45, az, .2, .22, .85, shade(c, -.08), "flat", ry=ry))
    for s in (-1, 1):
        cx, cz = _off(x, z, ry, s * w * .22, .05)
        arms.append(box(W, cx, y + .45, cz, w * .4, .1, .55, shade(c, .08), "flat", ry=ry, shadow=False))
    return _P([base, back] + arms, y + .55)


def armchair(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    return sofa(W, pal, x, z, y, ry, w=1.0, color=color)


def bed(W, pal=None, x=0, z=0, y=0, ry=0, color=None, sheet="#f4efe6"):
    c = color or _pal(pal, "wood", "#a8784e")
    frame = box(W, x, y, z, 1.4, .4, 2.0, c, "wood", ry=ry)
    mat_ = box(W, x, y + .4, z, 1.34, .16, 1.94, sheet, "flat", ry=ry, shadow=False)
    hx, hz = _off(x, z, ry, 0, -.97)
    head = box(W, hx, y, hz, 1.4, 1.0, .08, c, "wood", ry=ry)
    px, pz = _off(x, z, ry, 0, -.7)
    pil = box(W, px, y + .56, pz, .9, .12, .34, "#ffffff", "flat", ry=ry, shadow=False)
    bx, bz = _off(x, z, ry, 0, .35)
    blanket = box(W, bx, y + .56, bz, 1.38, .06, 1.25, _pal(pal, "fabric", "#3b6fd2"), "flat", ry=ry, shadow=False)
    return _P([frame, mat_, head, pil, blanket], y + .6)


def bookshelf(W, pal=None, x=0, z=0, y=0, ry=0, w=1.0, h=1.9, d=0.32, color=None, seed=3):
    c = color or _pal(pal, "wood", "#a8784e")
    r = Rand(seed)
    cols = [_pal(pal, "prop", "#d9473a"), _pal(pal, "prop2", "#3b6fd2"), _pal(pal, "prop3", "#e7b53a"), _pal(pal, "accent", "#4c9a52"), _pal(pal, "propLight", "#ece5d6")]

    def paint(p, wc, hc):
        p.rect(0, 0, wc, hc, shade(c, -.35), 0)
        n = 5
        for k in range(n):
            y0 = 6 + k * (hc - 12) / n
            sh = (hc - 12) / n
            x = 8
            while x < wc - 14:
                bw = r.range(5, 10)
                bh = sh * r.range(.6, .88)
                if r() < .12:
                    x += bw
                    continue
                col = r.pick(cols)
                if r() < .15:
                    p.shape([(x, y0 + sh - 4), (x + bw, y0 + sh - 4 - bh), (x + bw + 6, y0 + sh - 4 - bh + 3), (x + 6, y0 + sh - 2)], col, .5)
                else:
                    p.rect(x, y0 + sh - 4 - bh, bw, bh, col, .5)
                    p.line([(x + 1.5, y0 + sh - bh * .7), (x + bw - 1.5, y0 + sh - bh * .7)], 1, shade(col, .4))
                x += bw + .6
            p.rect(0, y0 + sh - 4, wc, 6, c, .6)
        p.rect(0, 0, 6, hc, c, .6)
        p.rect(wc - 6, 0, 6, hc, c, .6)
        p.rect(0, 0, wc, 6, c, .6)
    b = box(W, x, y, z, w, h, d, c, "wood", ry=ry, front=paint)
    return _P([b], y + h)


def shelf(W, pal=None, x=0, z=0, y=0, ry=0, w=1.2, h=1.6, d=0.4, color=None, seed=4, goods=None):
    c = color or _pal(pal, "metal", "#9aa0a8")
    r = Rand(seed)
    goods = goods or [_pal(pal, "prop", "#d9473a"), _pal(pal, "prop3", "#e7b53a"), _pal(pal, "propLight", "#ece5d6"), _pal(pal, "accent", "#3b6fd2")]

    def paint(p, wc, hc):
        p.rect(0, 0, wc, hc, shade(c, -.4), 0)
        for k in range(4):
            y0 = k * hc / 4
            x = 6
            while x < wc - 20:
                kind = r()
                gw = r.range(12, 22)
                gh = hc / 4 * r.range(.45, .75)
                col = r.pick(goods)
                if kind < .4:
                    p.rect(x, y0 + hc / 4 - 6 - gh, gw, gh, col, .6, r=2)
                    p.rect(x + 2, y0 + hc / 4 - 6 - gh * .6, gw - 4, gh * .3, "#f6f1e6", 0)
                elif kind < .7:
                    p.rect(x + gw * .3, y0 + hc / 4 - 6 - gh, gw * .4, gh * .2, shade(col, -.3), .5)
                    p.rect(x, y0 + hc / 4 - 6 - gh * .82, gw, gh * .82, col, .6, r=gw * .3)
                else:
                    p.ellipse(x + gw / 2, y0 + hc / 4 - 6 - gh * .4, gw / 2, gh * .4, col, .6)
                x += gw + 3
            p.rect(0, y0 + hc / 4 - 6, wc, 6, c, .6)
    b = box(W, x, y, z, w, h, d, c, "metal", ry=ry, front=paint)
    return _P([b], y + h)


shop_shelf = shelf


def cabinet(W, pal=None, x=0, z=0, y=0, ry=0, w=0.9, h=0.9, d=0.5, color=None, doors=2):
    c = color or _pal(pal, "prop2", "#5a6d3a")

    def paint(p, wc, hc):
        for k in range(doors):
            x0 = 6 + k * (wc - 12) / doors
            p.rect(x0 + 2, 6, (wc - 12) / doors - 4, hc - 12, shade(c, .06), .6, r=3)
            p.rect(x0 + ((wc - 12) / doors - 4) * (.85 if k == 0 else .1), hc * .45, 5, 18, "#e2c47a", .4, r=2)
    b = box(W, x, y, z, w, h, d, c, "wood", ry=ry, front=paint, top=shade(c, .1))
    return _P([b], y + h)


def filing_cabinet(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    c = color or _pal(pal, "metal", "#9aa0a8")

    def paint(p, wc, hc):
        for k in range(4):
            y0 = 6 + k * (hc - 12) / 4
            p.rect(6, y0, wc - 12, (hc - 12) / 4 - 6, shade(c, .08), .6, r=2)
            p.rect(wc / 2 - 9, y0 + 10, 18, 6, "#5d6168", .4, r=2)
            p.rect(wc / 2 - 7, y0 + 3, 14, 6, "#f6f1e6", .3)
    b = box(W, x, y, z, .48, 1.32, .6, c, "metal", ry=ry, front=paint)
    return _P([b], y + 1.32)


def locker(W, pal=None, x=0, z=0, y=0, ry=0, n=3, color=None):
    c = color or _pal(pal, "prop2", "#3b6fd2")

    def paint(p, wc, hc):
        for k in range(n):
            x0 = k * wc / n
            p.rect(x0 + 4, 4, wc / n - 8, hc - 8, shade(c, .05), .6, r=2)
            for v in range(4):
                p.line([(x0 + 12, 20 + v * 9), (x0 + wc / n - 12, 20 + v * 9)], 2.2, shade(c, -.35))
            p.rect(x0 + wc / n - 16, hc * .5, 5, 16, "#d6d9de", .4)
            p.text(x0 + wc / n / 2, hc * .3, str(k + 1), 10, "Montserrat-ExtraBold", "#f6f1e6", "mm")
    b = box(W, x, y, z, .4 * n, 1.8, .45, c, "metal", ry=ry, front=paint)
    return _P([b], y + 1.8)


def counter(W, pal=None, x=0, z=0, y=0, ry=0, w=2.4, h=1.0, d=0.6, color=None, top=None):
    c = color or _pal(pal, "prop2", "#8a5a36")

    def paint(p, wc, hc):
        n = max(1, int(wc / 60))
        for k in range(n):
            p.rect(k * wc / n + 6, 14, wc / n - 12, hc - 26, shade(c, .07), .6, r=3)
        p.rect(0, 0, wc, 10, shade(c, -.2), 0)
    b = box(W, x, y, z, w, h, d, c, "wood", ry=ry, front=paint, top=top or _pal(pal, "propLight", "#e8e0d0"))
    return _P([b], y + h)


def fridge(W, pal=None, x=0, z=0, y=0, ry=0, color="#eef2f4"):
    def paint(p, wc, hc):
        p.rect(4, 4, wc - 8, hc * .34, shade(color, -.03), .6, r=4)
        p.rect(4, hc * .36, wc - 8, hc * .62, shade(color, -.03), .6, r=4)
        p.rect(wc - 16, hc * .2, 5, hc * .12, "#b9bec8", .4, r=2)
        p.rect(wc - 16, hc * .42, 5, hc * .18, "#b9bec8", .4, r=2)
        p.rect(14, hc * .5, 14, 18, "#e7b53a", .3, r=2)
        p.circle(40, hc * .48, 5, "#d9473a", .3)
    b = box(W, x, y, z, .7, 1.8, .65, color, "flat", ry=ry, front=paint)
    return _P([b], y + 1.8)


def stove(W, pal=None, x=0, z=0, y=0, ry=0, color="#e9ecef"):
    def paint(p, wc, hc):
        p.rect(6, 6, wc - 12, 12, "#3a3640", .4)
        for k in range(4):
            p.circle(14 + k * (wc - 28) / 3, 12, 3, "#d6d9de", .3)
        p.rect(8, 26, wc - 16, hc - 34, "#3a3640", .6, r=4)
        p.rect(14, 32, wc - 28, hc * .32, "#5a5260", .4, r=3)
        p.rect(wc / 2 - 20, 22, 40, 5, "#b9bec8", .4, r=2)

    def topp(p, wc, hc):
        for sx in (.28, .72):
            for sz in (.3, .72):
                p.circle(wc * sx, hc * sz, wc * .14, "#2a2730", .5)
                p.circle(wc * sx, hc * sz, wc * .07, "#4a4550", .3)
    b = box(W, x, y, z, .7, .9, .62, color, "flat", ry=ry, front=paint)
    q = b.quads[[qq.side for qq in b.quads].index("top")]
    q.tex = painted_tex(.7, .62, topp, base=color)
    return _P([b], y + .9)


def sink(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    c = color or _pal(pal, "propLight", "#e8e0d0")
    base = counter(W, pal, x, z, y, ry, w=1.0, h=.9, d=.6, color=shade(c, -.1), top=c)
    bx, bz = _off(x, z, ry, 0, -.25)

    def tap(p, wc, hc):
        p.line([(wc * .5, hc), (wc * .5, hc * .3), (wc * .85, hc * .3), (wc * .85, hc * .45)], 6, "#c6ccd4")
        p.ink_line([(wc * .5, hc), (wc * .5, hc * .3), (wc * .85, hc * .3), (wc * .85, hc * .45)], .5)
        p.circle(wc * .5, hc * .25, 6, "#c6ccd4", .5)
    t = card(W, (bx, y + .9, bz), (.3, .32), tap, shadow=False)
    return _P(base.objs + [t], y + .9)


def vending_machine(W, pal=None, x=0, z=0, y=0, ry=0, color=None):
    c = color or _pal(pal, "accent", "#d9473a")

    def paint(p, wc, hc):
        p.rect(8, 10, wc * .66, hc * .62, "#cfe6f2", .7, r=4)
        cols = ["#e7b53a", "#3b6fd2", "#4c9a52", "#df6a8f", "#e07a2e"]
        for j in range(5):
            for i in range(4):
                p.rect(14 + i * wc * .155, 16 + j * hc * .115, wc * .11, hc * .08, cols[(i + j) % 5], .4, r=2)
        p.rect(wc * .76, 30, wc * .18, hc * .22, "#2a2730", .5, r=3)
        p.rect(wc * .79, 40, wc * .12, 8, "#7fe08a", 0)
        p.rect(14, hc * .78, wc * .6, hc * .12, "#2a2730", .6, r=3)
        p.text(wc * .4, hc * .7 + 4, "SNACKS", 9, "Bungee-Regular", "#ffffff", "mm")
    b = box(W, x, y, z, .9, 1.85, .8, c, "flat", ry=ry, front=paint)
    sc = b.quads[0]
    sc.glow = 0.25
    return _P([b], y + 1.85)


def water_cooler(W, pal=None, x=0, z=0, y=0, ry=0):
    def paint(p, wc, hc):
        p.rect(wc * .15, hc * .42, wc * .7, hc * .58, "#eef2f4", .9, r=4)
        p.rect(wc * .3, hc * .52, 6, 8, "#3b6fd2", .3)
        p.rect(wc * .6, hc * .52, 6, 8, "#d9473a", .3)
        p.rect(wc * .22, hc * .05, wc * .56, hc * .38, "#9fd4f2", .9, r=wc * .25)
        p.rect(wc * .3, hc * .12, wc * .1, hc * .26, "#ffffff80", 0, r=3)
        p.rect(wc * .38, hc * .0, wc * .24, hc * .06, "#3b6fd2", .6, r=2)
    return _P([card(W, (x, y, z), (.42, 1.3), paint)], y + 1.3)


def monitor(W, pal=None, x=0, z=0, y=0.76, ry=0, w=0.55, paint=None, color="#2a2730"):
    """a computer screen on a stand; paint(p, w_cm, h_cm) draws the picture"""
    h = w * .62

    def pp(p, wc, hc):
        p.rect(wc / 2 - 4, hc * .78, 8, hc * .18, color, .6)
        p.rect(wc * .3, hc * .94, wc * .4, hc * .06, color, .6, r=2)
        p.rect(0, 0, wc, hc * .8, color, 1.0, r=3)
        p.rect(4, 4, wc - 8, hc * .8 - 8, "#7fc8e8", 0, r=2)
        if paint:
            with p.clip(rrect(4, 4, wc - 8, hc * .8 - 8, 2)):
                ox, oy = p.ox, p.oy
                p.ox, p.oy = ox - 4, oy - 4
                paint(p, wc - 8, hc * .8 - 8)
                p.ox, p.oy = ox, oy
        else:
            for k in range(4):
                p.rect(10, 10 + k * 8, (wc - 30) * (.9 - k * .15), 4, "#e6f4fb", 0, r=1)
        p.shape([(wc - 30, 6), (wc - 8, 6), (wc - 40, hc * .8 - 8), (wc - 60, hc * .8 - 8)], "#ffffff30", 0)
    c = card(W, (x, y, z), (w, h * 1.3), pp, glow=0.35)
    c.glow_color = "#7fc8e8"
    return _P([c], y + h)


computer = monitor


def printer(W, pal=None, x=0, z=0, y=0.76, ry=0):
    def paint(p, wc, hc):
        p.rect(4, hc * .3, wc - 8, hc * .68, "#e4e6ea", 1.0, r=4)
        p.rect(wc * .2, hc * .05, wc * .6, hc * .3, "#ffffff", .7)
        p.rect(wc * .15, hc * .62, wc * .7, 6, "#3a3640", .4)
        p.circle(wc * .82, hc * .45, 3, "#5fd36a", .3)
    return _P([card(W, (x, y, z), (.5, .32), paint)], y + .3)


def lab_bench(W, pal=None, x=0, z=0, y=0, ry=0, w=2.2, color=None):
    c = color or _pal(pal, "prop2", "#2a6a8a")
    base = counter(W, pal, x, z, y, ry, w=w, h=.92, d=.7, color=c, top="#3a3f48")
    items = []
    cols = ["#5fd36a", "#3b9fe2", "#e85fa0", "#f0b93a"]
    for k in range(3):
        fx, fz = _off(x, z, ry, -w * .3 + k * w * .3, -.1)
        items.append(flask(W, pal, fx, fz, y + .92, liquid=cols[k % 4], kind=["round", "cone", "tube"][k]))
    return _P(base.objs + items, y + .92)


def flask(W, pal=None, x=0, z=0, y=0, ry=0, liquid="#5fd36a", kind="cone", s=1.0):
    def paint(p, wc, hc):
        glass = "#e6f6fb90"
        if kind == "round":
            body = ell(wc / 2, hc * .66, wc * .42, hc * .32)
            neck = rrect(wc * .38, hc * .05, wc * .24, hc * .35, 2)
        elif kind == "tube":
            body = rrect(wc * .34, hc * .05, wc * .32, hc * .92, wc * .16)
            neck = None
        else:
            body = [(wc * .38, hc * .3), (wc * .62, hc * .3), (wc * .92, hc * .97), (wc * .08, hc * .97)]
            neck = rrect(wc * .38, hc * .05, wc * .24, hc * .3, 2)
        with p.clip(body):
            p.rect(0, hc * .55, wc, hc, liquid, 0)
            p.rect(0, hc * .55, wc, 3, shade(liquid, .4), 0)
        p.shape(body, glass, 1.0)
        if neck:
            p.shape(neck, glass, 1.0)
        p.rect(wc * .42, hc * .3, wc * .06, hc * .4, "#ffffffa0", 0, r=2)
    c = card(W, (x, y, z), (.16 * s, .26 * s), paint, shadow=False, glow=0.25)
    c.glow_color = liquid
    return c


def whiteboard(W, pal=None, x=0, y=1.5, z=0, ry=0, w=1.8, h=1.0, on=None, paint=None):
    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, "#b9bec8", 1.0, r=2)
        p.rect(4, 4, wc - 8, hc - 12, "#fbfbf8", .5)
        if paint:
            paint(p, wc, hc)
        else:
            p.ink_line([(20, hc * .7), (wc * .35, hc * .35), (wc * .55, hc * .5), (wc * .85, hc * .2)], .8, "#3b6fd2")
            p.text(wc * .3, hc * .2, "PLAN", 14, "Montserrat-ExtraBold", "#d9473a", "mm")
        p.rect(wc * .3, hc - 8, wc * .4, 6, "#8a8f98", .4)
    return panel(W, (x, y, z), (w, h), pp, ry=ry, on=on, text=True)


def poster(W, pal=None, x=0, y=1.6, z=0, ry=0, w=0.6, h=0.85, on=None, title="", paint=None, seed=2):
    r = Rand(seed)
    bg = _pal(pal, "prop3", "#e7b53a")
    fg = _pal(pal, "accent", "#d9473a")

    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, bg, 1.0)
        if paint:
            paint(p, wc, hc)
        else:
            p.circle(wc / 2, hc * .45, wc * .28, fg, .8)
            p.shape(star(wc / 2, hc * .45, wc * .16, wc * .07, 5), "#fff6d8", .5)
            if title:
                p.text(wc / 2, hc * .85, title, wc * .14, "Bungee-Regular", INK, "mm", max_w=wc * .9)
        p.circle(6, 6, 2.5, "#d9473a", .3)
        p.circle(wc - 6, 6, 2.5, "#d9473a", .3)
    return panel(W, (x, y, z), (w, h), pp, ry=ry, on=on, text=bool(title))


def frame(W, pal=None, x=0, y=1.6, z=0, ry=0, w=0.6, h=0.45, on=None, paint=None, color="#8a5a36"):
    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, color, 1.0, r=2)
        p.rect(5, 5, wc - 10, hc - 10, "#bfe0f0", .6)
        if paint:
            with p.clip(rrect(5, 5, wc - 10, hc - 10, 0)):
                paint(p, wc, hc)
        else:
            p.shape([(5, hc - 5), (wc * .35, hc * .4), (wc * .55, hc * .65), (wc * .75, hc * .35), (wc - 5, hc - 5)], "#7cae5a", .5)
            p.circle(wc * .75, hc * .25, 5, "#ffe27a", .4)
    return panel(W, (x, y, z), (w, h), pp, ry=ry, on=on)


def clock(W, pal=None, x=0, y=2.2, z=0, ry=0, r=0.18, on=None, time=(10, 10)):
    def pp(p, wc, hc):
        p.circle(wc / 2, hc / 2, wc / 2 - 2, "#2a2730", 1.0)
        p.circle(wc / 2, hc / 2, wc / 2 - 6, "#fbf7ee", .5)
        for k in range(12):
            a = math.radians(k * 30)
            p.ink_line([(wc / 2 + math.sin(a) * wc * .36, hc / 2 - math.cos(a) * hc * .36), (wc / 2 + math.sin(a) * wc * .41, hc / 2 - math.cos(a) * hc * .41)], .4)
        hh, mm = time
        for ang, L, wdt in ((math.radians((hh % 12 + mm / 60) * 30), .22, .8), (math.radians(mm * 6), .33, .5)):
            p.ink_line([(wc / 2, hc / 2), (wc / 2 + math.sin(ang) * wc * L, hc / 2 - math.cos(ang) * hc * L)], wdt)
        p.circle(wc / 2, hc / 2, 2, "#d9473a", 0)
    return panel(W, (x, y, z), (2 * r, 2 * r), pp, ry=ry, on=on)


def notice_board(W, pal=None, x=0, y=1.5, z=0, ry=0, w=1.0, h=0.7, on=None, seed=5):
    r = Rand(seed)

    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, "#8a5a36", 1.0, r=2)
        p.rect(5, 5, wc - 10, hc - 10, "#c99a62", 0)
        for k in range(6):
            x0, y0 = r.range(8, wc - 30), r.range(8, hc - 26)
            col = r.pick(["#fbf7ee", "#fff1a8", "#cfe6f2", "#f6d0d8"])
            p.rect(x0, y0, r.range(16, 26), r.range(14, 20), col, .4)
            for j in range(3):
                p.line([(x0 + 3, y0 + 4 + j * 4), (x0 + 13, y0 + 4 + j * 4)], .8, "#7a7480")
            p.circle(x0 + 8, y0 + 1, 1.8, r.pick(["#d9473a", "#3b6fd2", "#4c9a52"]), .2)
    return panel(W, (x, y, z), (w, h), pp, ry=ry, on=on)


def calendar(W, pal=None, x=0, y=1.6, z=0, ry=0, on=None, month="MAY", day=None):
    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, "#fbf7ee", 1.0, r=2)
        p.rect(0, 0, wc, hc * .25, "#d9473a", 1.0, r=2)
        p.text(wc / 2, hc * .13, month, hc * .14, "Montserrat-ExtraBold", "#ffffff", "mm")
        for j in range(4):
            for i in range(5):
                x0, y0 = 4 + i * (wc - 8) / 5, hc * .3 + j * hc * .17
                p.rect(x0 + 1, y0, (wc - 8) / 5 - 2, hc * .14, "#efe8da", 0)
                if day is not None and j * 5 + i + 1 <= day:
                    p.ink_line([(x0 + 2, y0 + 1), (x0 + (wc - 8) / 5 - 3, y0 + hc * .13)], .5, "#d9473a")
    return panel(W, (x, y, z), (.36, .46), pp, ry=ry, on=on, text=True)


def vent(W, pal=None, x=0, y=2.6, z=0, ry=0, on=None):
    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, "#c6ccd4", 1.0, r=2)
        for k in range(5):
            p.rect(5, 5 + k * (hc - 10) / 5, wc - 10, 3, "#7a808a", 0)
    return panel(W, (x, y, z), (.5, .3), pp, ry=ry, on=on)


def radiator(W, pal=None, x=0, z=0, y=0.15, ry=0, color="#e9ecef"):
    def paint(p, wc, hc):
        n = 9
        for k in range(n):
            p.rect(k * wc / n + 2, 0, wc / n - 4, hc, color, .7, r=4)
    b = box(W, x, y, z, 1.0, .6, .12, color, "flat", ry=ry, front=paint, shadow=False)
    return _P([b], y + .6)


def pipe(W, a, b, r=0.06, color="#9aa0a8"):
    a, b = v3(a), v3(b)
    L = np.linalg.norm(b - a)
    mid = (a + b) / 2
    horizontal = abs(b[1] - a[1]) < 1e-3
    if horizontal:
        ry = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])) + 90
        return box(W, mid[0], mid[1] - r, mid[2], L, 2 * r, 2 * r, color, "metal", ry=ry, shadow=False)
    return box(W, mid[0], min(a[1], b[1]), mid[2], 2 * r, L, 2 * r, color, "metal", shadow=False)


def curtain(W, pal=None, x=0, y=1.8, z=0, ry=0, w=1.6, h=1.8, on=None, color=None):
    c = color or _pal(pal, "fabric", "#a8323a")

    def pp(p, wc, hc):
        for s in (0, 1):
            x0 = 0 if s == 0 else wc * .72
            for k in range(5):
                p.rect(x0 + k * wc * .056, 6, wc * .056, hc - 6, shade(c, .06 if k % 2 else -.06), 0)
            p.rect(x0, 6, wc * .28, hc - 6, None, .8)
        p.rect(0, 0, wc, 8, "#6a4630", .7, r=3)
    return panel(W, (x, y, z), (w, h), pp, ry=ry, on=on)


def rug(W, pal=None, x=0, z=0, w=2.2, d=1.5, ry=0, color=None):
    c = color or _pal(pal, "accent", "#a8323a")

    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, c, .8, r=6)
        p.rect(wc * .08, hc * .1, wc * .84, hc * .8, None, .5, r=4)
        p.rect(wc * .14, hc * .2, wc * .72, hc * .6, shade(c, .15), .4, r=4)
        p.shape(star(wc / 2, hc / 2, hc * .2, hc * .09, 4), shade(c, -.2), .3)
    tex = painted_tex(w, d, pp, alpha=True, res=900)
    from .world import quad_from_rect
    q = quad_from_rect((x, 0.004, z), w, d, ry=ry, tex=tex, axis="h", layer=3)
    W.floor_decals.append(q)
    return q


def plant(W, pal=None, x=0, z=0, y=0, ry=0, s=1.0, pot=None, leaf=None):
    pot = pot or _pal(pal, "prop", "#c0503a")
    leaf = leaf or _pal(pal, "leaf", "#4c9a52")

    def paint(p, wc, hc):
        for k, a in enumerate((-60, -35, -10, 15, 40, 65, -80, 85)):
            ra = math.radians(a - 90)
            L = hc * (.55 + .1 * (k % 3))
            tip = (wc / 2 + math.cos(ra) * L * .6, hc * .62 + math.sin(ra) * L)
            pts = qbez((wc / 2, hc * .62), ((wc / 2 + tip[0]) / 2 - 10, (hc * .62 + tip[1]) / 2), tip) + qbez(tip, ((wc / 2 + tip[0]) / 2 + 10, (hc * .62 + tip[1]) / 2), (wc / 2, hc * .62))[1:]
            p.shape(pts, shade(leaf, -.08 if k % 2 else .06), .8)
        p.shape([(wc * .28, hc * .6), (wc * .72, hc * .6), (wc * .66, hc), (wc * .34, hc)], pot, 1.0)
        p.rect(wc * .25, hc * .58, wc * .5, hc * .07, shade(pot, .1), .8, r=2)
    return _P([card(W, (x, y, z), (.6 * s, 1.0 * s), paint)], y + .5 * s)


def floor_lamp(W, pal=None, x=0, z=0, y=0, on=True, color="#ffd27a"):
    def paint(p, wc, hc):
        p.rect(wc / 2 - 2, hc * .28, 4, hc * .7, "#3a3640", .6)
        p.ellipse(wc / 2, hc - 4, wc * .3, 5, "#3a3640", .7)
        p.shape([(wc * .15, hc * .3), (wc * .85, hc * .3), (wc * .7, hc * .05), (wc * .3, hc * .05)], shade(color, .35) if on else "#efe6d6", 1.0)
    c = card(W, (x, y, z), (.5, 1.6), paint, glow=.9 if on else 0)
    c.glow_color = color
    return _P([c], y + 1.6)


def lamp(W, pal=None, x=0, z=0, y=0.76, on=True, color="#ffd27a"):
    def paint(p, wc, hc):
        p.ellipse(wc / 2, hc - 4, wc * .3, 4, "#3a3640", .6)
        p.rect(wc / 2 - 2, hc * .45, 4, hc * .52, "#3a3640", .5)
        p.shape([(wc * .12, hc * .5), (wc * .88, hc * .5), (wc * .7, hc * .08), (wc * .3, hc * .08)], shade(color, .35) if on else "#efe6d6", 1.0)
    c = card(W, (x, y, z), (.36, .5), paint, glow=.8 if on else 0, shadow=False)
    c.glow_color = color
    return _P([c], y + .5)


def mug(W, pal=None, x=0, z=0, y=0.76, color=None, steam=False):
    c = color or _pal(pal, "accent", "#d9473a")

    def paint(p, wc, hc):
        p.shape(ell(wc * .78, hc * .55, wc * .16, hc * .2), None, 1.0)
        p.rect(wc * .15, hc * .25, wc * .6, hc * .72, c, 1.0, r=4)
        p.ellipse(wc * .45, hc * .27, wc * .29, hc * .07, shade(c, -.35), .5)
    return card(W, (x, y, z), (.12, .12), paint, shadow=False)


def bottle(W, pal=None, x=0, z=0, y=0.76, color="#4c9a52", label="#f6efe2", s=1.0):
    def paint(p, wc, hc):
        pts = [(wc * .4, 0), (wc * .6, 0), (wc * .6, hc * .25), (wc * .8, hc * .4), (wc * .8, hc), (wc * .2, hc), (wc * .2, hc * .4), (wc * .4, hc * .25)]
        p.shape(pts, color, 1.0)
        p.rect(wc * .2, hc * .55, wc * .6, hc * .25, label, .5)
        p.rect(wc * .3, hc * .4, wc * .08, hc * .5, "#ffffff60", 0, r=2)
    return card(W, (x, y, z), (.09 * s, .3 * s), paint, shadow=False)


def jar(W, pal=None, x=0, z=0, y=0.76, fill="#e7b53a", label=None, s=1.0, content="coins"):
    def paint(p, wc, hc):
        body = rrect(wc * .1, hc * .15, wc * .8, hc * .83, wc * .18)
        with p.clip(body):
            if content == "coins":
                for j in range(7):
                    for i in range(6):
                        p.circle(wc * (.12 + i * .16 + (j % 2) * .08), hc * (.98 - j * .09), wc * .1, fill, .4)
            else:
                p.rect(0, hc * .4, wc, hc, fill, 0)
        p.shape(body, "#e6f6fb60", 1.0)
        p.rect(wc * .14, hc * .05, wc * .72, hc * .13, "#9aa0a8", .8, r=3)
        p.rect(wc * .2, hc * .25, wc * .1, hc * .55, "#ffffffa0", 0, r=3)
        if label:
            p.rect(wc * .22, hc * .45, wc * .56, hc * .24, "#fbf7ee", .5)
            p.text(wc / 2, hc * .57, label, hc * .12, "SpecialElite-Regular", INK, "mm", max_w=wc * .5)
    return card(W, (x, y, z), (.22 * s, .3 * s), paint, shadow=False, glow=0.15 if content == "coins" else 0)


def box_small(W, pal=None, x=0, z=0, y=0, ry=0, w=0.4, h=0.3, d=0.35, color="#c9a06a", label=None):
    def paint(p, wc, hc):
        p.rect(wc * .45, 0, wc * .1, hc, shade(color, .25), 0)
        if label:
            p.text(wc / 2, hc * .6, label, hc * .22, "SpecialElite-Regular", INK, "mm", max_w=wc * .8)
    b = box(W, x, y, z, w, h, d, color, "flat", ry=ry, front=paint, top=shade(color, .1))
    return _P([b], y + h)


def crate(W, pal=None, x=0, z=0, y=0, ry=0, s=0.6, color="#b08a5a", label=None):
    def paint(p, wc, hc):
        p.rect(0, 0, wc, hc, None, 0)
        for k in range(4):
            p.line([(0, k * hc / 4 + 1), (wc, k * hc / 4 + 1)], 1.2, shade(color, -.3))
        p.rect(3, 3, wc - 6, hc - 6, None, .6)
        p.ink_line([(6, 6), (wc - 6, hc - 6)], .6)
        if label:
            p.text(wc / 2, hc / 2, label, hc * .18, "SpecialElite-Regular", "#3a2a20", "mm", max_w=wc * .8)
    b = box(W, x, y, z, s, s, s, color, "planks", ry=ry, front=paint, sides=shade(color, -.05))
    return _P([b], y + s)


def crate_stack(W, pal=None, x=0, z=0, ry=0, n=3, s=0.6, color="#b08a5a"):
    out = []
    pos = [(0, 0, 0), (s * 1.02, 0, 0.05), (s * .5, s, 0.02)][:n]
    for dx, dy, dz in pos:
        cx, cz = _off(x, z, ry, dx, dz)
        out += crate(W, pal, cx, cz, dy, ry + (7 if dy else 0), s, shade(color, (dx - .3) * .1)).objs
    return _P(out, s * (2 if n > 2 else 1))


def barrel(W, pal=None, x=0, z=0, y=0, s=1.0, color="#9a6a42"):
    def paint(p, wc, hc):
        pts = bez((wc * .12, hc * .06), (wc * -.02, hc * .5), (wc * -.02, hc * .5), (wc * .12, hc * .94))
        pts += bez((wc * .88, hc * .94), (wc * 1.02, hc * .5), (wc * 1.02, hc * .5), (wc * .88, hc * .06))
        p.shape(pts, color, 1.0)
        for k in range(1, 5):
            xx = wc * k / 5
            p.line([(xx, hc * .07), (xx + (xx - wc / 2) * .08, hc * .5), (xx, hc * .93)], 1.2, shade(color, -.25))
        for yy in (.2, .8):
            p.rect(wc * .02, hc * yy - 4, wc * .96, 8, "#6a6a72", .6, r=2)
        p.ellipse(wc / 2, hc * .06, wc * .38, hc * .05, shade(color, .12), .8)
    return _P([card(W, (x, y, z), (.6 * s, .9 * s), paint)], y + .9 * s)


def sacks(W, pal=None, x=0, z=0, y=0, n=3, color="#d8c39a"):
    def paint(p, wc, hc):
        for k, (sx, sy) in enumerate(((.25, .55), (.62, .58), (.44, .2))[:n]):
            cx, cy = wc * sx, hc * sy
            pts = bez((cx - wc * .2, cy + hc * .4), (cx - wc * .26, cy), (cx - wc * .1, cy - hc * .02), (cx, cy - hc * .02))
            pts += bez((cx, cy - hc * .02), (cx + wc * .1, cy - hc * .02), (cx + wc * .26, cy), (cx + wc * .2, cy + hc * .4))[1:]
            p.shape(pts, shade(color, (k - 1) * .05), 1.0)
            p.ink_line([(cx - 6, cy + 2), (cx + 6, cy + 2)], .6)
    return _P([card(W, (x, y, z), (1.1, .8), paint)], y + .8)


def book_pile(W, pal=None, x=0, z=0, y=0.76, n=4, seed=6):
    r = Rand(seed)
    cols = ["#d9473a", "#3b6fd2", "#e7b53a", "#4c9a52", "#7b52b3"]

    def paint(p, wc, hc):
        for k in range(n):
            bw = wc * r.range(.7, .95)
            x0 = (wc - bw) / 2 + r.range(-4, 4)
            y0 = hc - (k + 1) * hc / n
            c = r.pick(cols)
            p.rect(x0, y0, bw, hc / n - 1, c, .6, r=1.5)
            p.rect(x0 + bw - 6, y0 + 2, 4, hc / n - 5, "#f6efe2", 0)
    return card(W, (x, y, z), (.3, .06 * n), paint, shadow=False)


def phone(W, pal=None, x=0, z=0, y=0.76, color="#2a2730"):
    def paint(p, wc, hc):
        p.rect(wc * .1, hc * .4, wc * .8, hc * .6, color, 1.0, r=4)
        p.rect(wc * .05, hc * .15, wc * .9, hc * .3, color, 1.0, r=6)
        for i in range(3):
            for j in range(2):
                p.rect(wc * (.22 + i * .2), hc * (.55 + j * .18), wc * .12, hc * .1, "#d6d9de", .2, r=1)
    return card(W, (x, y, z), (.22, .14), paint, shadow=False)


def bin(W, pal=None, x=0, z=0, y=0, color=None):
    c = color or _pal(pal, "metal", "#9aa0a8")

    def paint(p, wc, hc):
        p.shape([(wc * .1, hc * .12), (wc * .9, hc * .12), (wc * .8, hc), (wc * .2, hc)], c, 1.0)
        for k in range(1, 4):
            p.line([(wc * (.1 + k * .2), hc * .2), (wc * (.18 + k * .16), hc * .92)], 1.2, shade(c, -.25))
        p.rect(wc * .04, hc * .04, wc * .92, hc * .1, shade(c, .1), .8, r=2)
        p.shape([(wc * .3, hc * .05), (wc * .45, -hc * .02), (wc * .55, hc * .05)], "#fbf7ee", .5)
    return card(W, (x, y, z), (.36, .45), paint)


trash_can = bin


def coat_rack(W, pal=None, x=0, z=0, color="#6a4630", coat=None):
    def paint(p, wc, hc):
        p.rect(wc / 2 - 3, hc * .05, 6, hc * .93, color, .7)
        for s in (-1, 1):
            p.ink_line([(wc / 2, hc - 3), (wc / 2 + s * wc * .3, hc)], .9)
            p.ink_line([(wc / 2, hc * .1), (wc / 2 + s * wc * .25, hc * .04)], .7)
        if coat:
            p.shape([(wc / 2 - 4, hc * .1), (wc * .2, hc * .25), (wc * .22, hc * .62), (wc * .78, hc * .62), (wc * .8, hc * .25), (wc / 2 + 4, hc * .1)], coat, .9)
    return card(W, (x, 0, z), (.6, 1.8), paint)


def extinguisher(W, pal=None, x=0, z=0, y=0):
    def paint(p, wc, hc):
        p.rect(wc * .25, hc * .22, wc * .5, hc * .76, "#d9473a", 1.0, r=wc * .2)
        p.rect(wc * .38, hc * .08, wc * .24, hc * .16, "#3a3640", .7)
        p.line([(wc * .62, hc * .12), (wc * .9, hc * .2), (wc * .88, hc * .6)], 3, "#2a2730")
        p.rect(wc * .3, hc * .5, wc * .4, hc * .18, "#fbf7ee", .4)
    return card(W, (x, y, z), (.22, .55), paint)


def ladder(W, pal=None, x=0, z=0, h=2.2, color="#b08a5a"):
    def paint(p, wc, hc):
        p.rect(4, 0, 6, hc, color, .7)
        p.rect(wc - 10, 0, 6, hc, color, .7)
        for k in range(1, int(hc / 30) + 1):
            p.rect(8, k * 30 - 3, wc - 16, 5, shade(color, -.1), .6)
    return card(W, (x, 0, z), (.5, h), paint)


def workbench(W, pal=None, x=0, z=0, y=0, ry=0, w=2.0, color="#a8784e"):
    t = table(W, pal, x, z, y, ry, w=w, d=.75, h=.9, color=color)
    tx, tz = _off(x, z, ry, -w * .3, 0)
    items = [card(W, (tx, y + .9, tz), (.35, .16), lambda p, wc, hc: (p.rect(0, hc * .3, wc * .7, hc * .4, "#9aa0a8", .8), p.rect(wc * .65, 0, wc * .35, hc, "#d9473a", .8, r=3)), shadow=False)]
    return _P(t.objs + items, y + .9)


def tool_board(W, pal=None, x=0, y=1.5, z=0, ry=0, on=None):
    def pp(p, wc, hc):
        p.rect(0, 0, wc, hc, "#c99a62", 1.0)
        for i in range(8):
            for j in range(5):
                p.circle(8 + i * (wc - 16) / 7, 8 + j * (hc - 16) / 4, 1.2, "#8a6a42", 0)
        p.rect(14, 14, 8, 40, "#d9473a", .6, r=2); p.rect(10, 10, 16, 8, "#9aa0a8", .6)
        p.line([(46, 12), (46, 50)], 3, "#9aa0a8"); p.ink_line([(46, 12), (46, 50)], .3)
        p.shape(ell(46, 52, 7, 4), "#3b6fd2", .5)
        p.line([(74, 14), (70, 52)], 3, "#e7b53a")
        p.circle(100, 30, 12, None, .8); p.line(ell(100, 30, 12, 12), 2.5, "#3a3640")
    return panel(W, (x, y, z), (1.2, .7), pp, ry=ry, on=on)


def wall_shelf(W, pal=None, x=0, y=1.6, z=0, ry=0, w=1.0, seed=7):
    c = _pal(pal, "wood", "#a8784e")
    b = box(W, x, y, z, w, .04, .25, c, "wood", ry=ry, shadow=False, collide=False)
    r = Rand(seed)
    items = []
    for k in range(3):
        ix, iz = _off(x, z, ry, -w * .32 + k * w * .32, 0)
        kind = r.pick(["jar", "book", "plant", "bottle"])
        if kind == "jar":
            items.append(jar(W, pal, ix, iz, y + .04, fill=r.pick(["#e7b53a", "#d9473a", "#4c9a52"]), s=.7, content="liquid"))
        elif kind == "book":
            items.append(book_pile(W, pal, ix, iz, y + .04, n=3, seed=seed + k))
        elif kind == "plant":
            items += plant(W, pal, ix, iz, y + .04, s=.35).objs
        else:
            items.append(bottle(W, pal, ix, iz, y + .04, color=r.pick(["#4c9a52", "#3b6fd2", "#8a5a36"])))
    return _P([b] + items, y + .04)


def hydrant(W, pal=None, x=0, z=0, color="#d9473a"):
    def paint(p, wc, hc):
        p.rect(wc * .25, hc * .2, wc * .5, hc * .75, color, 1.0, r=6)
        p.ellipse(wc / 2, hc * .2, wc * .3, hc * .12, color, 1.0)
        p.circle(wc / 2, hc * .1, wc * .1, shade(color, -.2), .7)
        for s in (-1, 1):
            p.rect(wc / 2 + s * wc * .3 - wc * .1, hc * .42, wc * .2, hc * .12, shade(color, -.15), .7, r=3)
        p.rect(wc * .15, hc * .92, wc * .7, hc * .08, shade(color, -.3), .7)
    return card(W, (x, 0, z), (.4, .75), paint)


def mailbox(W, pal=None, x=0, z=0, color="#3b6fd2"):
    def paint(p, wc, hc):
        p.rect(wc * .44, hc * .4, wc * .12, hc * .6, "#6a4630", .7)
        p.rect(wc * .1, hc * .05, wc * .8, hc * .4, color, 1.0, r=wc * .3)
        p.rect(wc * .82, hc * .1, 5, hc * .2, "#d9473a", .5)
    return card(W, (x, 0, z), (.5, 1.2), paint)


def cone(W, pal=None, x=0, z=0, s=1.0):
    def paint(p, wc, hc):
        p.shape([(wc * .42, 0), (wc * .58, 0), (wc * .8, hc * .85), (wc * .2, hc * .85)], "#f07a2a", 1.0)
        p.shape([(wc * .33, hc * .35), (wc * .67, hc * .35), (wc * .72, hc * .55), (wc * .28, hc * .55)], "#fbf7ee", 0)
        p.rect(wc * .05, hc * .85, wc * .9, hc * .15, "#f07a2a", 1.0, r=2)
    return card(W, (x, 0, z), (.4 * s, .55 * s), paint)


def car(W, pal=None, x=0, z=0, ry=0, color=None, w=4.0):
    """a car built from boxes with proper proportions: body, cabin, wheels, windows, lights"""
    c = color or _pal(pal, "accent", "#d9473a")
    objs = []
    objs.append(box(W, x, .3, z, w, .55, 1.7, c, "flat", ry=ry,
                    front=lambda p, wc, hc: (p.rect(wc * .05, hc * .25, wc * .9, 6, shade(c, .25), 0),
                                             p.rect(wc * .1, hc * .5, wc * .8, 3, shade(c, -.3), 0))))
    cx, cz = _off(x, z, ry, -w * .05, 0)

    def cabin(p, wc, hc):
        p.rect(wc * .06, hc * .15, wc * .4, hc * .7, "#9fd4f2", .7, r=4)
        p.rect(wc * .54, hc * .15, wc * .4, hc * .7, "#9fd4f2", .7, r=4)
        p.shape([(wc * .1, hc * .8), (wc * .3, hc * .2), (wc * .36, hc * .2), (wc * .16, hc * .8)], "#ffffff70", 0)
    objs.append(box(W, cx, .85, cz, w * .55, .55, 1.55, shade(c, .05), "flat", ry=ry, front=cabin, sides=shade(c, -.02)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            wx, wz = _off(x, z, ry, sx * w * .32, sz * .86)

            def wheel(p, wc, hc):
                p.circle(wc / 2, hc / 2, wc / 2 - 2, "#2a2730", 1.0)
                p.circle(wc / 2, hc / 2, wc * .22, "#c6ccd4", .6)
                p.circle(wc / 2, hc / 2, wc * .06, "#2a2730", 0)
            objs.append(card(W, (wx, 0, wz), (.7, .7), wheel, shadow=False))
    for sx in (-1, 1):
        lx, lz = _off(x, z, ry, sx * w * .5, .55)
        g = card(W, (lx, .55, lz), (.22, .16), lambda p, wc, hc: p.ellipse(wc / 2, hc / 2, wc / 2 - 2, hc / 2 - 2, "#fff4c0", .7), shadow=False, glow=.6)
        g.glow_color = "#fff2b0"
        objs.append(g)
    return _P(objs, 1.4)


def bunting(W, a, b, sag=0.35, colors=("#d9473a", "#e7b53a", "#3b6fd2", "#4c9a52", "#f6efe2")):
    """a string of little flags between two points (x, y, z)"""
    a, b = v3(a), v3(b)
    n = max(4, int(np.linalg.norm(b - a) / .45))
    L = np.linalg.norm(b - a)

    def pp(p, wc, hc):
        pts = [(wc * k / 40, 6 + math.sin(math.pi * k / 40) * (hc * .45)) for k in range(41)]
        p.ink_line(pts, .4)
        for k in range(n):
            u = (k + .5) / n
            x = wc * u
            y = 6 + math.sin(math.pi * u) * (hc * .45)
            p.shape([(x - wc / n * .4, y), (x + wc / n * .4, y), (x, y + hc * .42)], colors[k % len(colors)], .6)
    c = (a + b) / 2
    ry = -math.degrees(math.atan2(b[2] - a[2], b[0] - a[0]))
    return panel(W, (c[0], c[1] - sag * .5, c[2]), (L, sag + .3), pp, ry=ry, two_sided=True)


def cell_bars(W, pal=None, x=0, z=0, w=3.0, h=2.6, ry=0, color="#4a4650", door_at=None):
    """prison bars as a see-through plane"""
    def pp(p, wc, hc):
        n = int(wc / 14)
        for k in range(n + 1):
            p.rect(k * wc / n - 2, 0, 4, hc, color, .6)
        for yy in (8, hc * .5, hc - 10):
            p.rect(0, yy - 3, wc, 6, color, .6)
        if door_at is not None:
            dx = wc / 2 + door_at * 100
            p.rect(dx - 40, hc * .45, 12, 16, "#e2b84a", .5)
    return panel(W, (x, h / 2, z), (w, h), pp, ry=ry, two_sided=True, res=1400)


def street_lamp(W, pal=None, x=0, z=0, on=True):
    from .kit import street_lamp as sl
    return sl(W, x, z, on)
