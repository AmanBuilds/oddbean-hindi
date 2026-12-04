"""World kit. All functions take the world W first; units are metres, y is up, ground y = 0, front faces +z
before ry (degrees). Primitives for custom hero props:
    kit.box(W, x, y, z, w, h, d, color, kind="wood", ry=0, top=None, front=paint_fn)    solid with ink edges
    kit.card(W, (x, y, z), (w, h), paint=fn(p, w_cm, h_cm))     camera-facing painted card (crisp at any size)
    kit.panel(W, (x, y, z), (w, h), paint, ry=0, axis="v"|"h", on=wall)  fixed painted plane with perspective
paint functions draw with the pen in centimetres: p.rect(x, y, w, h, fill), p.ellipse(...), p.text(...) etc.
"""
import math

import numpy as np

from .core import INK, SIGN_FONTS, Rand, hexc, mix, rgb, shade
from .paint import mat
from .pen import Pen, bez, ell, qbez, rrect, star
from .world import Box, Card, Quad, Tex, quad_from_rect, rot_y, v3


# ================================================================ primitives
def box(W, x, y, z, w, h, d, color="#b08a5a", kind="wood", ry=0.0, top=None, front=None, sides=None, ink=1.0, name="",
        shadow=True, collide=True, seed=1, glow=0.0):
    """solid box. front=paint(p, w_cm, h_cm) draws on the front face (labels, drawers, panels)."""
    faces = {}
    for s in Box.SIDES:
        if s in ("front", "back"):
            fw, fh = w, h
        elif s in ("left", "right"):
            fw, fh = d, h
        else:
            fw, fh = w, d
        col = top if (s == "top" and top) else (sides or color) if s in ("left", "right") and sides else color
        if s == "front" and front is not None:
            faces[s] = painted_tex(fw, fh, front, base=col, kind=kind, seed=seed)
        else:
            faces[s] = mat(kind, col, fw, fh, seed=seed + Box.SIDES.index(s))
    b = Box(x, y, z, w, h, d, faces, ry=ry, ink=ink, name=name, shadow=shadow, collide=collide, glow=glow)
    W.add(b, name=name or None)
    return b


def painted_tex(w_m, h_m, paint, base=None, kind="flat", seed=1, res=900, ink_cm=0.9, alpha=False):
    """paint(p, w_cm, h_cm) on a texture of w_m x h_m metres"""
    wc, hc = w_m * 100, h_m * 100
    k = min(res / max(wc, hc), 12.0)
    if base is not None and not alpha:
        img = mat(kind, base, w_m, h_m, seed=seed, ppm=k * 100).levels[0][2:-2, 2:-2]
        from PIL import Image
        bg = Image.fromarray(img, "RGBA")
    else:
        bg = None
    p = Pen(wc * k, hc * k, scale=k, ink_px=ink_cm * k)
    if bg is not None:
        p.paste(bg.resize((p.W, p.H)), 0, 0)
    paint(p, wc, hc)
    return Tex(p.image(), opaque=not alpha)


def card(W, pos, size, paint, name="", shadow=True, glow=0.0, anchor=(0.5, 1.0), flip=False, ink=1.0, blend="normal",
         visible=None, haze=True, anim=False):
    """camera-facing card of size (w, h) metres standing at pos (foot point); paint(p, w_cm, h_cm).
    anim=True: paint(p, w_cm, h_cm, t) is called for every frame (spinning wheels, ticking clocks, counters)"""
    w_m, h_m = size
    wc, hc = w_m * 100, h_m * 100

    def painter(ppm, t):
        k = ppm / 100.0
        p = Pen(wc * k, hc * k, scale=k, ink_px=min(W.ink_px * W.S * ink, max(1.0, 0.07 * min(wc, hc) * k)))
        if anim:
            paint(p, wc, hc, t)
        else:
            paint(p, wc, hc)
        return p.image()
    c = Card(pos, h_m, painter, name=name, shadow=shadow, glow=glow, anchor=anchor, flip=flip, blend=blend, haze=haze)
    c.w = w_m
    c.anim = anim
    if visible:
        c.visible_fn = visible
    W.add(c, name=name or None)
    return c


def panel(W, centre, size, paint, ry=0.0, axis="v", on=None, base=None, res=1100, two_sided=False, glow=0.0, name="",
          ink_cm=0.9, text=False, alpha=True, blend="normal"):
    """fixed painted plane (sign, poster, map, floor marking). on=wall quad attaches it as a decal of that wall."""
    w_m, h_m = size
    tex = painted_tex(w_m, h_m, paint, base=base, res=res, ink_cm=ink_cm, alpha=alpha and base is None)
    q = quad_from_rect(centre, w_m, h_m, ry=ry, tex=tex, axis=axis, layer=3, two_sided=two_sided, glow=glow, shade=True, blend=blend)
    q.name = name
    if text:
        W.signs.append(q)
    if on is not None:
        q.layer = 3
        W.decal(on, q)
    else:
        W.add(q)
    return q


def sign_font(style):
    return SIGN_FONTS.get(style, style)


# ================================================================ ground and nature
def ground(W, kind="grass", color=None, size=80.0, centre=(0, 0), tile=4.0, y=0.0, seed=3):
    color = color or {"grass": "#7cae5a", "dirt": "#c49a6c", "stone": "#a9a39a", "slabs": "#b8b0a4", "planks": "#a87a4e",
                      "sand": "#e6cf98", "snow": "#eef3f8"}.get(kind, "#9a9a9a")
    k = {"sand": "dirt", "snow": "flat"}.get(kind, kind)
    t = mat(k, color, tile, tile, seed=seed, ppm=256, repeat=True)
    n = max(1, int(size / tile))
    q = Quad((centre[0] - size / 2, y, centre[1] - size / 2), (size, 0, 0), (0, 0, size), t, layer=1, normal=(0, 1, 0),
             subdiv=(6, 6), repeat=(n, n), name="ground")
    W.add(q)
    return q


def path(W, a, b, width=2.0, kind="slabs", color="#c9b89a", y=0.003, seed=5):
    """a flat path or road on the ground from a=(x, z) to b=(x, z)"""
    A, B = np.array([a[0], y, a[1]], float), np.array([b[0], y, b[1]], float)
    dv = B - A
    L = float(np.linalg.norm(dv))
    side = np.cross(np.array([0, 1.0, 0]), dv / max(L, 1e-6)) * width
    t = mat(kind, color, width, width, seed=seed, ppm=220, repeat=True)
    q = Quad(A - side / 2, side, dv, t, layer=3, normal=(0, 1, 0), repeat=(1, max(1, int(round(L / width)))),
             subdiv=(1, max(1, min(8, int(L / 3)))))
    W.floor_decals.append(q)
    return q


def water(W, x=0, z=0, w=10, d=10, color="#4a9ad0", y=0.01):
    t = mat("water", color, 4, 4, seed=9, ppm=200, repeat=True)
    q = Quad((x - w / 2, y, z - d / 2), (w, 0, 0), (0, 0, d), t, layer=3, normal=(0, 1, 0), repeat=(max(1, int(w / 4)), max(1, int(d / 4))), subdiv=(3, 3))
    q.glow = 0.0
    W.floor_decals.append(q)
    return q


def hills(W, color="#8fb870", dist=60.0, n=5, seed=4, height=8.0, width=None):
    """far rolling hills (cards around the scene, hazed by distance)"""
    r = Rand(seed)
    out = []
    for i in range(n):
        a = (i / n) * 2 * math.pi + r.range(-.2, .2)
        hw = width or r.range(30, 55)
        hh = height * r.range(.6, 1.2)
        col = shade(color, r.range(-.12, .08))

        def paint(p, wc, hc, col=col, s=r()):
            pts = [(0, hc)]
            for k in range(13):
                x = wc * k / 12
                pts.append((x, hc * (.25 + .5 * (1 - math.sin(math.pi * k / 12)) + .08 * math.sin(k * 2.3 + s * 9))))
            pts.append((wc, hc))
            p.shape(pts, col, 0.6)
        c = card(W, (math.sin(a) * dist, -0.5, math.cos(a) * dist), (hw, hh), paint, shadow=False, ink=0.5)
        out.append(c)
    return out


def mountains(W, color="#7f8fb4", dist=120.0, n=6, seed=6, height=30.0, snow=True):
    r = Rand(seed)
    for i in range(n):
        a = (i / n) * 2 * math.pi + r.range(-.25, .25)
        hw, hh = r.range(60, 100), height * r.range(.7, 1.2)
        col = shade(color, r.range(-.1, .08))

        def paint(p, wc, hc, col=col, s=r()):
            peak = wc * (.35 + .3 * s)
            pts = [(0, hc), (peak, hc * .05), (wc, hc)]
            p.shape(pts, col, 0.5)
            if snow:
                p.shape([(peak - wc * .1, hc * .3), (peak, hc * .05), (peak + wc * .12, hc * .32), (peak + wc * .03, hc * .26), (peak - wc * .04, hc * .33)], "#f4f6fa", 0.4)
        card(W, (math.sin(a) * dist, -1, math.cos(a) * dist), (hw, hh), paint, shadow=False, ink=0.4)


def clouds(W, n=7, seed=8, height=(18, 30), dist=(60, 110), color="#ffffff"):
    r = Rand(seed)
    for i in range(n):
        a = r.range(0, 2 * math.pi)
        dd = r.range(*dist)
        cw = r.range(10, 22)

        def paint(p, wc, hc, s=r()):
            blobs = [(wc * .25, hc * .62, hc * .3), (wc * .45, hc * .45, hc * .42), (wc * .68, hc * .55, hc * .34), (wc * .82, hc * .7, hc * .22)]
            for x, y, rr in blobs:
                p.circle(x, y, rr, None, 0.7)
            p.rect(wc * .2, hc * .62, wc * .65, hc * .3, None, 0.7, r=hc * .15)
            for x, y, rr in blobs:
                p.circle(x, y, rr, color, 0)
            p.rect(wc * .2, hc * .62, wc * .65, hc * .3, color, 0, r=hc * .15)
            p.ellipse(wc * .42, hc * .34, wc * .1, hc * .07, "#ffffffb0", 0)
        card(W, (math.sin(a) * dd, r.range(*height), math.cos(a) * dd), (cw, cw * .45), paint, shadow=False, ink=0.6, haze=False)


def tree(W, x=0, z=0, s=1.0, kind="round", color=None, trunk="#7a5236", seed=None):
    r = Rand(seed if seed is not None else int(x * 31 + z * 17 + 5))
    color = color or "#5a9a4a"
    h = (4.2 if kind == "round" else 5.0 if kind == "pine" else 5.5) * s * r.range(.85, 1.15)
    w = h * (.8 if kind == "round" else .55 if kind == "pine" else .8)
    rs = r()

    def paint(p, wc, hc):
        tw = wc * .1
        if kind == "palm":
            p.shape(bez((wc * .48, hc), (wc * .5, hc * .6), (wc * .62, hc * .35), (wc * .55, hc * .18)) + bez((wc * .61, hc * .18), (wc * .69, hc * .35), (wc * .57, hc * .6), (wc * .56, hc))[0:], trunk, 0.8)
            for a in (-150, -110, -70, -30, 10):
                ra = math.radians(a)
                tip = (wc * .58 + math.cos(ra) * wc * .45, hc * .2 + math.sin(ra) * hc * .14 + hc * .12)
                p.shape(qbez((wc * .58, hc * .18), ((wc * .58 + tip[0]) / 2, hc * .02), tip) + qbez(tip, ((wc * .58 + tip[0]) / 2, hc * .14), (wc * .58, hc * .2))[1:], color, 0.8)
            return
        p.rect(wc / 2 - tw / 2, hc * .55, tw, hc * .45, trunk, 1.0)
        if kind == "pine":
            for k in range(3):
                y0 = hc * (.1 + k * .2)
                ww = wc * (.32 + k * .1)
                p.shape([(wc / 2, y0), (wc / 2 + ww, y0 + hc * .32), (wc / 2 - ww, y0 + hc * .32)], shade(color, -.05 * k), 1.0)
            return
        blobs = [(wc * .5, hc * .3, wc * .3), (wc * .3, hc * .42, wc * .22), (wc * .7, hc * .42, wc * .23), (wc * .5, hc * .5, wc * .26)]
        for bx, by, br in blobs:
            p.circle(bx, by, br, None, 1.0)
        for bx, by, br in blobs:
            p.circle(bx, by, br, color, 0)
        p.circle(wc * .42, hc * .22, wc * .1, shade(color, .18), 0)
        for k in range(5):
            a = rs * 9 + k * 1.3
            p.ink_line(ell(wc * .5 + math.cos(a) * wc * .2, hc * .4 + math.sin(a) * hc * .12, wc * .05, wc * .03, 200, 340), 0.45)
    return card(W, (x, 0, z), (w, h), paint, name="", anchor=(0.5, 1.0))


def bush(W, x=0, z=0, s=1.0, color="#5e9e50", flowers=None):
    w, h = 1.3 * s, .8 * s

    def paint(p, wc, hc):
        blobs = [(wc * .3, hc * .62, hc * .34), (wc * .55, hc * .45, hc * .42), (wc * .75, hc * .64, hc * .32)]
        for bx, by, br in blobs:
            p.circle(bx, by, br, None, 1.0)
        p.rect(wc * .1, hc * .6, wc * .8, hc * .38, None, 1.0, r=hc * .18)
        for bx, by, br in blobs:
            p.circle(bx, by, br, color, 0)
        p.rect(wc * .1, hc * .6, wc * .8, hc * .38, color, 0, r=hc * .18)
        if flowers:
            for k in range(6):
                p.circle(wc * (.2 + .12 * k), hc * (.45 + .2 * ((k * 7) % 3) / 2), hc * .05, flowers, 0.3)
    return card(W, (x, 0, z), (w, h), paint)


def rock(W, x=0, z=0, s=1.0, color="#9a948c"):
    def paint(p, wc, hc):
        p.shape([(wc * .08, hc), (wc * .15, hc * .45), (wc * .45, hc * .1), (wc * .8, hc * .3), (wc * .95, hc)], color, 1.0)
        p.ink_line([(wc * .45, hc * .1), (wc * .5, hc * .6), (wc * .8, hc * .3)], 0.4)
    return card(W, (x, 0, z), (0.9 * s, 0.6 * s), paint)


def cactus(W, x=0, z=0, s=1.0, color="#5f9a58"):
    def paint(p, wc, hc):
        p.rect(wc * .4, hc * .05, wc * .2, hc * .95, color, 1.0, r=wc * .1)
        p.rect(wc * .12, hc * .35, wc * .15, hc * .3, color, 1.0, r=wc * .07)
        p.rect(wc * .12, hc * .55, wc * .3, hc * .08, color, 1.0, r=wc * .04)
        p.rect(wc * .73, hc * .25, wc * .15, hc * .25, color, 1.0, r=wc * .07)
        p.rect(wc * .58, hc * .45, wc * .3, hc * .08, color, 1.0, r=wc * .04)
        for k in range(5):
            p.ink_line([(wc * .5, hc * (.15 + k * .16)), (wc * .5, hc * (.2 + k * .16))], 0.35)
    return card(W, (x, 0, z), (1.2 * s, 2.4 * s), paint)


# ================================================================ buildings and street
def _facade(w, h, wall, wallColor, trim, windows, door, sign, sign_font_name, seed, glow_windows):
    def paint(p, wc, hc):
        for win in windows:
            if win.get("side", "front") != "front":
                continue
            x = wc / 2 + win.get("x", 0) * 100
            y = hc - win.get("y", 1.6) * 100
            ww, wh = win.get("w", .9) * 100, win.get("h", 1.1) * 100
            lit = win.get("lit", glow_windows)
            glass = "#ffe7a6" if lit else "#9fd0ec"
            if win.get("shutters"):
                for s in (-1, 1):
                    p.rect(x + s * (ww / 2 + 14) - 12, y - wh / 2, 24, wh, win["shutters"], 0.8, r=2)
            p.rect(x - ww / 2 - 6, y - wh / 2 - 6, ww + 12, wh + 12, trim, 1.0, r=3)
            p.rect(x - ww / 2, y - wh / 2, ww, wh, glass, 0.6)
            if not lit:
                p.shape([(x - ww / 2 + 6, y + wh / 2 - 10), (x - ww / 2 + ww * .45, y - wh / 2 + 6), (x - ww / 2 + ww * .62, y - wh / 2 + 6), (x - ww / 2 + 6, y + wh / 2 - 30)], "#ffffff70", 0)
            p.line([(x, y - wh / 2), (x, y + wh / 2)], 4, trim)
            p.line([(x - ww / 2, y), (x + ww / 2, y)], 4, trim)
            p.rect(x - ww / 2 - 12, y + wh / 2 + 4, ww + 24, 10, shade(trim, .15), 0.8)
        if door:
            dx = wc / 2 + door.get("x", 0) * 100
            dw, dh = door.get("w", 1.0) * 100, door.get("h", 2.1) * 100
            col = door.get("color", "#8a4a32")
            p.rect(dx - dw / 2 - 8, hc - dh - 8, dw + 16, dh + 8, trim, 1.0)
            p.rect(dx - dw / 2, hc - dh, dw, dh, col, 0.8)
            for k in range(2):
                p.rect(dx - dw / 2 + 12, hc - dh + 14 + k * dh * .45, dw - 24, dh * .38, shade(col, -.12), 0.5, r=3)
            p.circle(dx + dw * .32, hc - dh * .48, 5, "#e2b84a", 0.5)
            p.rect(dx - dw / 2 - 16, hc - 8, dw + 32, 8, shade(trim, .2), 0.6)
        if sign:
            fs = sign.get("size", 38)
            font = sign_font(sign.get("font", sign_font_name))
            tw = p.text_width(sign["text"], fs, font) + 40
            sy = hc - sign.get("y", 2.75) * 100
            p.rect(wc / 2 - tw / 2, sy - fs * .8, tw, fs * 1.6, sign.get("board", "#f1e4c4"), 1.0, r=6)
            p.text(wc / 2, sy, sign["text"], fs, font, sign.get("color", INK), "mm")
        # base line and corner boards
        p.rect(0, hc - 18, wc, 18, shade(wallColor, -.25), 0)
    return paint


def house(W, x=0, z=0, ry=0.0, w=6.0, d=5.0, h=3.6, wall="plaster", wallColor="#e8d6b4", roof="tiles", roofColor="#b8553f",
          trim="#5a3a2a", door=None, windows=None, chimney=None, awning=None, sign=None, sign_font_name="slab",
          glow=False, seed=None, roof_h=None):
    """a house: facade with windows, door and sign painted on, a pitched roof with gables, optional chimney/awning.
    door={"x": 0, "color": "#8a4a32"} or False; windows=[{"x", "y", "w", "h", "shutters", "lit"}]; sign="TEXT" or dict."""
    seed = seed if seed is not None else int(abs(x) * 13 + abs(z) * 7 + 1)
    if windows is None:
        windows = [{"x": -w * .28, "y": 1.6, "shutters": shade(trim, .3)}, {"x": w * .28, "y": 1.6, "shutters": shade(trim, .3)}]
    if door is None:
        door = {"x": 0}
    if isinstance(sign, str):
        sign = {"text": sign}
    base_kind = wall if wall in ("plaster", "brick", "stone", "planks") else "plaster"
    front = painted_tex(w, h, _facade(w, h, wall, wallColor, trim, windows, door, sign, sign_font_name, seed, glow),
                        base=wallColor, kind=base_kind if base_kind != "planks" else "planks", seed=seed, res=1400)
    faces = {"front": front, "back": mat(base_kind, wallColor, w, h, seed=seed), "left": mat(base_kind, shade(wallColor, -.05), d, h, seed=seed + 1),
             "right": mat(base_kind, shade(wallColor, -.05), d, h, seed=seed + 2), "top": mat("flat", shade(wallColor, -.2), w, d)}
    b = Box(x, 0, z, w, h, d, faces, ry=ry, ink=1.0, name="house")
    W.add(b)
    # roof: two sloped planes along the width, gables on the sides
    R = rot_y(ry)
    c = np.array([x, h, z], float)
    rh = roof_h if roof_h is not None else d * .38
    over = .25
    ex, ez = R @ np.array([w / 2 + over, 0, 0]), R @ np.array([0, 0, d / 2 + over])
    ridge = c + np.array([0, rh, 0])
    rt = mat("roof" if roof == "tiles" else "planks", roofColor, w + 2 * over, math.hypot(d / 2 + over, rh), seed=seed + 3)
    for s in (1, -1):
        P0 = ridge - ex
        U = 2 * ex
        V = c + s * ez - ridge
        n = np.cross(U, V)
        n = n / np.linalg.norm(n) * (1 if (n @ (s * ez)) > 0 or n[1] > 0 else -1)
        q = Quad(P0, U, V, rt, layer=3, ink=1.0, normal=n if n[1] > 0 else -n, two_sided=True)
        W.add(q)
    gtex = _gable_tex(wallColor, trim)
    for s in (1, -1):
        exs = R @ np.array([s * w / 2, 0, 0])
        P0 = c + exs - R @ np.array([0, 0, d / 2]) * s + np.array([0, rh, 0])
        P0 = c + exs + np.array([0, rh, 0]) - (R @ np.array([0, 0, d / 2])) * s
        U = (R @ np.array([0, 0, d])) * s
        V = np.array([0, -rh, 0])
        # texture is a triangle (apex at the top centre): place its box corners
        P0 = c + exs + np.array([0, rh, 0]) + (R @ np.array([0, 0, -d / 2])) * s
        q = Quad(P0, U, V, gtex, layer=3, ink=None, normal=exs / np.linalg.norm(exs), two_sided=True)
        W.add(q)
    if chimney:
        cx = chimney.get("x", w * .25) if isinstance(chimney, dict) else w * .25
        p = c + R @ np.array([cx, 0, -d * .15])
        box(W, p[0], h + rh * .3, p[2], .5, rh * .9, .5, shade(wallColor, -.3), "brick", ry=ry, shadow=False)
    if awning:
        fz = R @ np.array([0, 0, d / 2])
        P0 = c + fz + R @ np.array([-w * .4, 0, 0]) - np.array([0, h - 2.6, 0])
        U = R @ np.array([w * .8, 0, 0])
        V = R @ np.array([0, -.5, .9])

        def ap(p, wc, hc, col=awning):
            n = 8
            for k in range(n):
                p.rect(wc * k / n, 0, wc / n, hc, col if k % 2 == 0 else "#f4efe4", 0)
            for k in range(n):
                p.shape(ell(wc * (k + .5) / n, hc, wc / n / 2, hc * .12, 0, 180), col if k % 2 == 0 else "#f4efe4", 0)
            p.rect(0, 0, wc, hc, None, 1.0)
        t = painted_tex(np.linalg.norm(U), np.linalg.norm(V), ap, alpha=True, res=700)
        q = Quad(P0, U, V, t, layer=3, ink=None, two_sided=True)
        W.add(q)
    return b


def _gable_tex(wallColor, trim):
    n = 512
    p = Pen(n, n // 2, scale=1.0, ink_px=6)
    p.shape([(0, n / 2), (n / 2, 2), (n, n / 2)], wallColor, 1.0)
    p.circle(n / 2, n * .28, n * .06, "#9fd0ec", 0.8)
    return Tex(p.image())


def fence(W, a, b, color="#f2ead8", h=1.0, kind="picket"):
    a3, b3 = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float)
    L = float(np.linalg.norm(b3 - a3))

    def paint(p, wc, hc):
        n = max(2, int(wc / 14))
        for k in range(n):
            x = k * wc / n + 2
            pw = wc / n - 4
            p.shape([(x, hc), (x, hc * .14), (x + pw / 2, 0), (x + pw, hc * .14), (x + pw, hc)], color, 0.9)
        for y in (.35, .75):
            p.rect(0, hc * y, wc, hc * .09, shade(color, -.12), 0.8)
    t = painted_tex(L, h, paint, alpha=True, res=min(2048, int(L * 160)))
    q = Quad(a3 + np.array([0, h, 0]), b3 - a3, np.array([0, -h, 0]), t, layer=3, two_sided=True, ink=None)
    q.collide = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(abs(b[0] - a[0]) / 2, .05), max(abs(b[1] - a[1]) / 2, .05), 0)
    W.add(q)
    return q


def street_lamp(W, x=0, z=0, on=True, color="#ffd27a", h=3.2):
    def paint(p, wc, hc):
        p.rect(wc / 2 - 4, hc * .18, 8, hc * .8, "#2f2c36", 0.8)
        p.rect(wc / 2 - 12, hc - 14, 24, 14, "#2f2c36", 0.8)
        p.shape([(wc / 2 - 18, hc * .18), (wc / 2 + 18, hc * .18), (wc / 2 + 12, hc * .05), (wc / 2 - 12, hc * .05)], "#2f2c36", 0.8)
        p.rect(wc / 2 - 12, hc * .07, 24, hc * .1, shade(color, .4) if on else "#d9e4ea", 0.6)
    c = card(W, (x, 0, z), (.5, h), paint, glow=1.4 if on else 0.0)
    c.glow_color = color
    return c


def well(W, x=0, z=0, color="#a9a39a"):
    def paint(p, wc, hc):
        p.rect(wc * .1, hc * .55, wc * .8, hc * .45, color, 1.0, r=8)
        for k in range(3):
            p.ink_line([(wc * .1, hc * (.66 + k * .11)), (wc * .9, hc * (.66 + k * .11))], 0.4)
        p.rect(wc * .14, hc * .05, 8, hc * .5, "#7a5236", 0.8)
        p.rect(wc * .86 - 8, hc * .05, 8, hc * .5, "#7a5236", 0.8)
        p.shape([(wc * .02, hc * .14), (wc / 2, 0), (wc * .98, hc * .14)], "#b8553f", 1.0)
        p.rect(wc * .42, hc * .25, wc * .16, hc * .14, "#8a5a36", 0.7, r=4)
        p.line([(wc / 2, hc * .1), (wc / 2, hc * .25)], 1.2, INK)
    return card(W, (x, 0, z), (1.5, 2.1), paint)


def stall(W, x=0, z=0, ry=0, color="#d9473a", goods="#e7b53a"):
    box(W, x, 0, z, 2.0, .95, .8, "#a8784e", "planks", ry=ry)

    def paint(p, wc, hc):
        n = 6
        for k in range(n):
            p.rect(wc * k / n, 0, wc / n, hc * .3, color if k % 2 == 0 else "#f6efe2", 0)
            p.shape(ell(wc * (k + .5) / n, hc * .3, wc / n / 2, hc * .05, 0, 180), color if k % 2 == 0 else "#f6efe2", 0)
        p.rect(0, 0, wc, hc * .3, None, 1.0)
        p.rect(4, hc * .3, 6, hc * .7, "#6a4630", 0.6)
        p.rect(wc - 10, hc * .3, 6, hc * .7, "#6a4630", 0.6)
        for k in range(7):
            p.circle(wc * (.15 + k * .11), hc * .62, hc * .045, goods, 0.6)
    R = rot_y(ry)
    f = R @ np.array([0, 0, .42])
    return card(W, (x + f[0], 0, z + f[2]), (2.1, 2.3), paint)


def flag(W, x=0, z=0, h=4.0, paint=None, w=1.4, fh=0.9, ry=0):
    """flag on a pole. paint(p, w_cm, h_cm) draws the correct flag yourself."""
    def pole(p, wc, hc):
        p.rect(wc / 2 - 3, 4, 6, hc - 4, "#d8d2c6", 0.7)
        p.circle(wc / 2, 6, 6, "#e2b84a", 0.6)
    card(W, (x, 0, z), (.12, h), pole)
    R = rot_y(ry)
    c = np.array([x, h - fh / 2 - .08, z]) + R @ np.array([w / 2 + .05, 0, 0])
    return panel(W, c, (w, fh), paint or (lambda p, wc, hc: p.rect(0, 0, wc, hc, "#d9473a", 1.0)), ry=ry, two_sided=True)


def sign_board(W, text, x=0, y=None, z=0, ry=0, w=None, h=0.55, board="#f1e4c4", color=INK, font="slab", posts=True,
               size=None, on=None, small=None):
    """readable sign. font: a style (western slab ancient medieval modern bold pirate japan typewriter round) or a font name"""
    fname = sign_font(font)
    size = size or h * 100 * .5
    from .pen import get_font
    tw = Pen(1, 1).text_width(text, size, fname) / 100 + .3
    w = w or max(tw, .6)
    y = y if y is not None else (1.9 if posts else 1.6)

    def paint(p, wc, hc):
        p.rect(3, 3, wc - 6, hc - 6, board, 1.0, r=6)
        p.rect(12, 12, wc - 24, hc - 24, None, 0.4, r=4)
        p.text(wc / 2, hc * (.45 if small else .52), text, size, fname, color, "mm", max_w=wc - 30)
        if small:
            p.text(wc / 2, hc * .8, small, size * .3, "SpecialElite-Regular", color, "mm", max_w=wc - 30)
    q = panel(W, (x, y, z), (w, h), paint, ry=ry, text=True, on=on, two_sided=False)
    if posts and on is None:
        R = rot_y(ry)
        for s in (-1, 1):
            pp = np.array([x, 0, z]) + R @ np.array([s * w * .38, 0, -.03])
            box(W, pp[0], 0, pp[2], .08, y - h / 2 + .05, .08, "#6a4630", "wood", ry=ry, shadow=False, collide=False)
    return q
