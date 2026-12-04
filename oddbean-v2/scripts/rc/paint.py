"""Scene palettes (one colour family + one accent) and clean painted textures for floors, walls and props.
Textures are flat colour with drawn detail (bricks, planks, tiles, slabs, grass tufts): no noise, so they do
not shimmer and never look dirty."""
import math

import numpy as np
from PIL import Image, ImageDraw

from .core import INK, Rand, hexc, hsl, mix, rgb, shade
from .world import Tex

FAMILIES = {"teal": 180, "blue": 212, "indigo": 238, "violet": 268, "pink": 330, "red": 6, "orange": 24, "amber": 40,
            "olive": 68, "green": 118, "mint": 155}


class Palette(dict):
    __getattr__ = dict.__getitem__

    def cloth(self, i):
        H = self["hue"]
        hs = self["_hs"]
        return [hs(H + 8, .6, .48), hs(H - 10, .45, .32), hs(H + 18, .5, .62), hs(H, .15, .85), hs(H - 20, .55, .4)][i % 5]

    def pick(self, r):
        return self["list"][int(r() * len(self["list"])) % len(self["list"])]


def make_palette(rand, family=None, accent=None, saturation=1.0, **_):
    """makePalette(rand, family='teal', accent='amber'): every colour of a scene comes from here."""
    if not isinstance(rand, Rand):
        rand = Rand(int(rand))
    names = list(FAMILIES)
    fam = family if family is not None else names[int(rand() * len(names))]
    H = fam if isinstance(fam, (int, float)) else FAMILIES[fam]
    if accent is not None:
        accH = accent if isinstance(accent, (int, float)) else FAMILIES[accent]
    else:
        accH = H + (180 if rand() < .5 else 150) + (rand() - .5) * 20
    j = lambda: (rand() - .5) * 16
    hs = lambda h, s, l: hsl(h, s * saturation, l)
    P = Palette(
        family=fam, hue=H, accentHue=accH, _hs=hs,
        wall=hs(H + j(), .34, .66), wall2=hs(H + j(), .42, .52), wallDark=hs(H + j(), .38, .32),
        floor=hs(H + 14 + j(), .28, .44), floor2=hs(H + j(), .22, .62), ceiling=hs(H, .16, .8),
        trim=hs(H + j(), .35, .24), wood=hs(30 + (((H - 30 + 540) % 360) - 180) * .12, .36, .4), metal=hs(H, .12, .55),
        prop=hs(H + j(), .55, .5), prop2=hs(H + j(), .45, .38), prop3=hs(H + j(), .6, .62), propLight=hs(H + j(), .3, .8),
        fabric=hs(H + j(), .5, .42), paper=hs(H, .12, .9), dark=hs(H, .3, .16),
        accent=hs(accH, .75, .54), accentDark=hs(accH, .7, .38),
        fill=hs(H, .55, .72), fillGround=hs(H + 20, .3, .4), practical=hs(38, .9, .7), screen=hs(H + 10, .7, .62),
        skyTop=hs(H if 150 < H < 260 else 212, .55, .55), skyHorizon=hs(H if 150 < H < 260 else 205, .35, .82),
        grass=hs(95 + (H - 95) * .15, .42, .48), leaf=hs(110 + (H - 110) * .12, .45, .42),
    )
    P["list"] = [P.prop, P.prop2, P.prop3, P.fabric, P.wall2]
    return P


# ---------------------------------------------------------------- texture painters (PIL, straight alpha)
def _img(w, h, color):
    im = Image.new("RGBA", (max(2, int(w)), max(2, int(h))), tuple(rgb(color)) + (255,))
    return im, ImageDraw.Draw(im, "RGBA")


def _var(c, r, amt):
    return shade(c, (r() - .5) * 2 * amt)


def tex_flat(w, h, color, **_):
    return _img(w, h, color)[0]


def tex_plaster(w, h, color, seed=1, **_):
    """painted plaster: very soft large patches (smooth value noise, no rings) and a few tiny flecks"""
    import cv2
    im, d = _img(w, h, color)
    r = Rand(seed)
    gw, gh = max(3, int(w / 160) + 2), max(3, int(h / 160) + 2)
    g = np.array([[r() for _ in range(gw)] for _ in range(gh)], np.float32)
    n = cv2.resize(g, (w if isinstance(w, int) else int(w), int(h)), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(n, (0, 0), max(w, h) * 0.04)
    n = (n - n.min()) / max(1e-6, n.max() - n.min()) - 0.5
    base = np.asarray(im, np.float32)
    k = 1 + n[..., None] * 0.045                       # at most about 2 % brighter or darker
    base[..., :3] = np.clip(base[..., :3] * k, 0, 255)
    out = Image.fromarray(base.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(out, "RGBA")
    for _ in range(int(w * h / 14000)):
        x, y = r() * w, r() * h
        d.point((x, y), fill=tuple(rgb(shade(color, -.07))) + (110,))
    return out


def tex_brick(w, h, color, mortar=None, seed=1, ppm=200, **_):
    im, d = _img(w, h, mortar or shade(color, .35))
    r = Rand(seed)
    bh, bw = .075 * ppm, .22 * ppm
    g = max(1, int(.012 * ppm))
    y, row = 0.0, 0
    while y < h:
        off = (bw / 2) if row % 2 else 0
        x = -off
        while x < w:
            c = _var(color, r, .07)
            d.rounded_rectangle((x + g, y + g, x + bw - g, y + bh - g), radius=max(1, g), fill=tuple(rgb(c)) + (255,))
            d.line((x + g + 1, y + bh - g, x + bw - g, y + bh - g), fill=tuple(rgb(shade(c, -.18))) + (255,), width=max(1, g // 2))
            x += bw
        y += bh
        row += 1
    return im


def tex_planks(w, h, color, seed=1, ppm=200, vertical=False, **_):
    im, d = _img(w, h, color)
    r = Rand(seed)
    pw = .16 * ppm
    seam = tuple(rgb(shade(color, -.35))) + (255,)
    L = w if vertical else h
    n = int(L / pw) + 1
    for i in range(n):
        c = _var(color, r, .06)
        a = i * pw
        if vertical:
            d.rectangle((a, 0, a + pw, h), fill=tuple(rgb(c)) + (255,))
            d.line((a, 0, a, h), fill=seam, width=max(1, int(.008 * ppm)))
            # board ends
            y = r() * h
            d.line((a, y, a + pw, y), fill=seam, width=max(1, int(.006 * ppm)))
        else:
            d.rectangle((0, a, w, a + pw), fill=tuple(rgb(c)) + (255,))
            d.line((0, a, w, a), fill=seam, width=max(1, int(.008 * ppm)))
            x = r() * w
            while x < w:
                d.line((x, a, x, a + pw), fill=seam, width=max(1, int(.006 * ppm)))
                for k in (.25, .75):
                    d.ellipse((x + 4, a + pw * k - 2, x + 8, a + pw * k + 2), fill=seam)
                x += r.range(1.2, 2.4) * ppm
            # a couple of grain strokes
            for _ in range(2):
                gx, gy = r() * w, a + r.range(.2, .8) * pw
                d.line((gx, gy, gx + r.range(.2, .5) * ppm, gy), fill=tuple(rgb(shade(c, -.1))) + (160,), width=max(1, int(.003 * ppm)))
    return im


def tex_tiles(w, h, color, color2=None, check=None, seed=1, ppm=200, size=.4, **_):
    grout = shade(color, -.28) if not check else shade(color, -.2)
    im, d = _img(w, h, grout)
    r = Rand(seed)
    s = size * ppm
    g = max(1, int(.008 * ppm))
    ny, nx = int(h / s) + 1, int(w / s) + 1
    for j in range(ny):
        for i in range(nx):
            c = (check if (i + j) % 2 else color) if check else _var(color, r, .035)
            d.rectangle((i * s + g, j * s + g, (i + 1) * s - g, (j + 1) * s - g), fill=tuple(rgb(c)) + (255,))
            # a soft highlight on each tile
            d.line((i * s + g * 2, j * s + g * 2, (i + 1) * s - g * 3, j * s + g * 2), fill=tuple(rgb(shade(c, .12))) + (200,), width=g)
    return im


def tex_slabs(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, shade(color, -.3))
    r = Rand(seed)
    g = max(1, int(.012 * ppm))
    y = 0.0
    while y < h:
        rh = r.range(.35, .6) * ppm
        x = -r() * .4 * ppm
        while x < w:
            rw = r.range(.4, .9) * ppm
            c = _var(color, r, .06)
            d.rounded_rectangle((x + g, y + g, x + rw - g, y + rh - g), radius=int(.04 * ppm), fill=tuple(rgb(c)) + (255,))
            x += rw
        y += rh
    return im


def tex_stone(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, shade(color, -.32))
    r = Rand(seed)
    g = max(1, int(.014 * ppm))
    y = 0.0
    while y < h:
        rh = r.range(.22, .36) * ppm
        x = -r() * .3 * ppm
        while x < w:
            rw = r.range(.3, .6) * ppm
            c = _var(color, r, .08)
            d.rounded_rectangle((x + g, y + g, x + rw - g, y + rh - g), radius=int(.07 * ppm), fill=tuple(rgb(c)) + (255,))
            d.arc((x + g * 2, y + g * 2, x + rw - g * 2, y + rh - g * 2), 200, 290, fill=tuple(rgb(shade(c, .15))) + (220,), width=max(1, g // 2))
            x += rw
        y += rh
    return im


def tex_grass(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, color)
    r = Rand(seed)
    dark = tuple(rgb(shade(color, -.22))) + (255,)
    lite = tuple(rgb(shade(color, .14))) + (255,)
    n = int(w * h / (ppm * ppm) * 9)
    lw = max(1, int(.008 * ppm))
    for _ in range(n):
        x, y, s = r() * w, r() * h, r.range(.03, .06) * ppm
        col = dark if r() < .7 else lite
        d.line((x - s * .5, y - s, x, y), fill=col, width=lw)
        d.line((x + s * .5, y - s * 1.1, x, y), fill=col, width=lw)
    for _ in range(int(n / 12)):
        x, y = r() * w, r() * h
        d.ellipse((x - .015 * ppm, y - .015 * ppm, x + .015 * ppm, y + .015 * ppm), fill=tuple(rgb(r.pick(["#f6e27a", "#ffffff", "#f29ab0"]))) + (255,))
    return im


def tex_dirt(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, color)
    r = Rand(seed)
    for _ in range(int(w * h / (ppm * ppm) * 6)):
        x, y, s = r() * w, r() * h, r.range(.01, .035) * ppm
        d.ellipse((x - s, y - s * .6, x + s, y + s * .6), fill=tuple(rgb(shade(color, r.range(-.2, .15)))) + (255,))
    return im


def tex_water(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, color)
    r = Rand(seed)
    lite = tuple(rgb(shade(color, .3))) + (230,)
    for _ in range(int(w * h / (ppm * ppm) * 3)):
        x, y, s = r() * w, r() * h, r.range(.15, .4) * ppm
        d.arc((x - s, y - s * .25, x + s, y + s * .25), 200, 340, fill=lite, width=max(1, int(.01 * ppm)))
    return im


def tex_roof(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, shade(color, -.3))
    r = Rand(seed)
    th, tw = .16 * ppm, .2 * ppm
    y, row = 0.0, 0
    while y < h + th:
        x = -(tw / 2 if row % 2 else 0)
        while x < w:
            c = _var(color, r, .06)
            d.rounded_rectangle((x + 1, y - th * .2, x + tw - 1, y + th), radius=int(tw * .45), fill=tuple(rgb(c)) + (255,))
            x += tw
        y += th * .8
        row += 1
    return im


def tex_wood(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, color)
    r = Rand(seed)
    for _ in range(max(2, int(h / (.05 * ppm)))):
        y = r() * h
        x = r() * w
        d.line((x, y, x + r.range(.2, .6) * ppm, y + r.range(-.01, .01) * ppm), fill=tuple(rgb(shade(color, -.12))) + (170,), width=max(1, int(.004 * ppm)))
    return im


def tex_metal(w, h, color, seed=1, ppm=200, **_):
    im, d = _img(w, h, color)
    hi = tuple(rgb(shade(color, .25))) + (120,)
    d.line((w * .1, h * .12, w * .9, h * .12), fill=hi, width=max(1, int(.01 * ppm)))
    return im


PAINTERS = {"flat": tex_flat, "plaster": tex_plaster, "brick": tex_brick, "planks": tex_planks, "tiles": tex_tiles,
            "slabs": tex_slabs, "stone": tex_stone, "grass": tex_grass, "dirt": tex_dirt, "water": tex_water,
            "roof": tex_roof, "tiles_roof": tex_roof, "wood": tex_wood, "metal": tex_metal, "check": tex_tiles}

_TEX_CACHE = {}


def mat(kind="flat", color="#cccccc", w_m=1.0, h_m=1.0, seed=1, ppm=None, repeat=False, **kw):
    """painted texture for a w_m x h_m metre surface -> Tex. kind: flat plaster brick planks tiles slabs stone grass
    dirt water roof wood metal (tiles: color2/check=hex for checker floors)."""
    if ppm is None:
        ppm = 220 if max(w_m, h_m) < 3 else 160 if max(w_m, h_m) < 8 else 110
    ppm = min(ppm, 2048 / max(w_m, h_m, 1e-3))
    W, H = max(4, int(w_m * ppm)), max(4, int(h_m * ppm))
    if repeat:   # tiles keep an exact period on every mip level
        W, H = max(64, int(round(W / 64)) * 64), max(64, int(round(H / 64)) * 64)
    key = (kind, hexc(color), W, H, seed, repeat, tuple(sorted((k, str(v)) for k, v in kw.items())))
    t = _TEX_CACHE.get(key)
    if t is None:
        f = PAINTERS.get(kind, tex_flat)
        img = f(W, H, color, seed=seed, ppm=ppm, **kw)
        t = Tex(img, opaque=True, repeat=repeat)
        _TEX_CACHE[key] = t
    return t
