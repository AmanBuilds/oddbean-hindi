"""Light presets (warm sun / cool ambient), and visible light: practical fixtures with bloom, light shafts,
window light patches with bar shadows on the floor, and glowing screens.

A preset is a plain dict; tint_light(preset, pal) gives the ambient fill the palette's colour family.
    lights.practical(W, kind="pendant", x=0, y=2.6, z=-1, color="#ffd27a", light=True)
    lights.shaft(W, start=(x, y, z), dir=(dx, dy, dz), w=0.8, length=3.5, color="#ffe2a0", strength=0.35)
    lights.patch(W, window=set.windows[0], strength=0.5)
    lights.screen(W, x=0, y=1.2, z=-2, w=0.6, h=0.4, paint=lambda p, w, h: ..., brightness=1.0)
"""
import copy
import math

import numpy as np

from .core import INK, hexc, mix, rgb, shade
from .pen import Pen, ell, rrect
from .world import Card, Quad, Tex, norm, quad_from_rect, rot_y, v3

LIGHTS = {
    "day": dict(kind="exterior", sun=dict(dir=(-0.45, 0.78, 0.42), color="#fff0d4", k=0.36), amb=dict(color="#dfe8f6", k=0.8),
                exposure=0.91, sky=("#5f9fe6", "#d6ecfa"), haze="#d4e4f2", haze_k=0.012, shadow=0.36, shadow_col="#4b4a8c",
                card="#ffffff", grade=dict(warm=0.07, cool=0.07, contrast=0.08), bloom=0.55, sun_disc=True),
    "golden": dict(kind="exterior", sun=dict(dir=(-0.75, 0.32, 0.5), color="#ffc98a", k=0.45), amb=dict(color="#e8d2d6", k=0.74),
                   exposure=0.91, sky=("#e98a5e", "#ffe0a8"), haze="#f6c9a0", haze_k=0.016, shadow=0.42, shadow_col="#5a3c7a",
                   card="#fff1e2", grade=dict(warm=0.12, cool=0.06, contrast=0.1), bloom=0.8, sun_disc=True),
    "night": dict(kind="exterior", sun=dict(dir=(0.4, 0.75, 0.45), color="#b8c8ff", k=0.25), amb=dict(color="#8796c8", k=0.72),
                  exposure=1.0, sky=("#1b2a5a", "#4a5f9c"), haze="#3b4a80", haze_k=0.02, shadow=0.38, shadow_col="#141a3c",
                  card="#c9d2f2", grade=dict(warm=0.03, cool=0.14, contrast=0.08), bloom=1.2, stars=True, moon=True),
    "storm": dict(kind="exterior", sun=dict(dir=(0.3, 0.8, 0.4), color="#c6d2ec", k=0.18), amb=dict(color="#a9b6d6", k=0.78),
                  exposure=1.0, sky=("#26355e", "#6f82a8"), haze="#6c7ea4", haze_k=0.03, shadow=0.25, shadow_col="#1e2440",
                  card="#d9e0f2", grade=dict(warm=0.02, cool=0.12, contrast=0.1), bloom=0.6),
    "interior": dict(kind="interior", sun=dict(dir=(-0.55, 0.62, 0.55), color="#ffe6bf", k=0.3), amb=dict(color="#e9e3ee", k=0.8),
                     exposure=0.90, sky=("#8fc2ee", "#e4f2fb"), haze="#000000", haze_k=0.0, shadow=0.34, shadow_col="#4a3f78",
                     card="#fffaf2", grade=dict(warm=0.09, cool=0.07, contrast=0.08), bloom=0.9),
    "cosy": dict(kind="interior", sun=dict(dir=(0.5, 0.7, 0.5), color="#ffc78a", k=0.32), amb=dict(color="#e6cfc8", k=0.76),
                 exposure=0.90, sky=("#2b3b74", "#6f6aa8"), haze="#000000", haze_k=0.0, shadow=0.38, shadow_col="#4a2f5a",
                 card="#fff0dc", grade=dict(warm=0.13, cool=0.05, contrast=0.1), bloom=1.1),
}


def tint_light(base, pal, strength=0.6, **over):
    """copy of a preset whose ambient fill follows the palette's colour family. over: sun_dir, exposure, ..."""
    if isinstance(base, str):
        base = LIGHTS[base]
    L = copy.deepcopy(base)
    L["amb"]["color"] = mix(L["amb"]["color"], pal.fill, 0.35 * strength)
    if L["kind"] == "interior":
        L["shadow_col"] = mix(L["shadow_col"], pal.dark, 0.3)
    if "sun_dir" in over:
        L["sun"]["dir"] = tuple(over.pop("sun_dir"))
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(L.get(k), dict):
            L[k].update(v)
        else:
            L[k] = v
    return L


def face_factor(L, n):
    """colour multiplier for a surface with normal n under preset L (warm lit side, cool shadow side)"""
    s = norm(L["sun"]["dir"])
    lam = max(0.0, float(np.dot(norm(n), s)))
    a = np.array(rgb(L["amb"]["color"])) / 255 * L["amb"]["k"]
    b = np.array(rgb(L["sun"]["color"])) / 255 * L["sun"]["k"] * lam
    return np.clip((a + b) * L.get("exposure", 1.0), 0, 1.6)


def card_factor(L):
    c = np.array(rgb(L.get("card", "#ffffff"))) / 255
    return c * L.get("exposure", 1.0)


# ---------------------------------------------------------------- visible lights
class LightPool:
    """additive warm pool on the floor under a practical light (part of the floor decals)"""


def _glow_disc(r_px, color, core=0.55):
    s = int(r_px * 2 + 4)
    p = Pen(s, s, scale=1.0, ss=1)
    p.radial(s / 2, s / 2, r_px, color + "ff", color + "00")
    p.radial(s / 2, s / 2, r_px * core, "#ffffffc0", "#ffffff00")
    return p.image()


def practical(W, kind="ceiling", x=0.0, y=2.6, z=0.0, color="#ffd27a", light=False, intensity=1.0, distance=4.0,
              body="#3a3340", pool=True, ry=0.0):
    """A visible light fixture that blooms. kind: ceiling panel pendant desk wall neon bulb lantern candle.
    light=True also throws a warm pool of light on the floor below (at most 4 in a video)."""
    col = hexc(color)
    items = []

    def paint(ppm, t, kind=kind):
        k = ppm / 100.0              # px per cm
        if kind == "pendant":
            w, h = 60, 120
        elif kind in ("desk",):
            w, h = 50, 60
        elif kind in ("candle",):
            w, h = 14, 34
        elif kind in ("lantern",):
            w, h = 34, 60
        elif kind == "neon":
            w, h = 120, 50
        else:
            w, h = 70, 30
        p = Pen(w * k, h * k, scale=k, ink_px=W.ink_px * W.S * 0.8)
        if kind == "pendant":
            p.line([(30, 0), (30, 70)], 1.2, INK)
            p.shape([(14, 92), (46, 92), (38, 70), (22, 70)], body, 0.7)
            p.ellipse(30, 96, 12, 8, shade(col, 0.4), 0.6)
        elif kind == "ceiling" or kind == "panel":
            p.rect(4, 8, 62, 16, shade(col, 0.45), 0.7, r=4)
        elif kind == "desk":
            p.shape([(8, 58), (42, 58), (34, 52), (16, 52)], body, 0.7)
            p.line([(25, 52), (25, 26), (36, 14)], 2.4, body)
            p.shape([(26, 6), (48, 14), (44, 26), (24, 18)], body, 0.7)
            p.ellipse(40, 24, 7, 4, shade(col, 0.4), 0.5)
        elif kind == "wall":
            p.rect(26, 4, 18, 22, body, 0.6, r=3)
            p.ellipse(35, 12, 14, 10, shade(col, 0.45), 0.6)
        elif kind == "neon":
            p.rect(4, 6, 112, 38, "#1d1a26", 0.6, r=8)
            p.rect(12, 14, 96, 22, None, 0.0, r=6)
            p.shape(rrect(14, 16, 92, 18, 6), None, 0.0)
            p.line(rrect(14, 16, 92, 18, 6) + [rrect(14, 16, 92, 18, 6)[0]], 2.2, shade(col, 0.5))
        elif kind == "candle":
            p.rect(3, 14, 8, 20, "#f4eedd", 0.5)
            p.shape(ell(7, 9, 3.5, 6), shade(col, 0.5), 0.3)
        elif kind == "lantern":
            p.rect(6, 10, 22, 40, shade(col, 0.4), 0.7, r=3)
            p.line([(17, 0), (17, 10)], 1.5, INK)
            p.rect(4, 48, 26, 6, body, 0.6)
            p.rect(4, 6, 26, 6, body, 0.6)
        else:  # bulb
            p.line([(35, 0), (35, 12)], 1.2, INK)
            p.ellipse(35, 20, 8, 9, shade(col, 0.5), 0.6)
        return p.image()

    sizes = {"pendant": (0.6, 1.2), "desk": (0.5, 0.6), "candle": (0.14, 0.34), "lantern": (0.34, 0.6), "neon": (1.2, 0.5)}
    w_m, h_m = sizes.get(kind, (0.7, 0.3))
    top_anchor = kind in ("pendant", "ceiling", "panel", "bulb")
    yy = y - h_m if top_anchor else y
    card = Card((x, yy, z), h_m, paint, name=f"light_{kind}", shadow=False, glow=1.2 * intensity, haze=False)
    card.glow_color = col
    items.append(card)
    W.add(card)
    if light:
        W.lights_on = getattr(W, "lights_on", 0) + 1
        if W.lights_on > 4:
            W.warnings.append("more than 4 practical lights with light=True")
        if pool:
            r = max(0.8, distance * 0.45)
            q = _pool_quad(x, z, r, col, 0.5 * intensity)
            W.floor_decals.append(q)
            items.append(q)
    return items


def _pool_quad(x, z, r, col, strength):
    n = 128
    p = Pen(n, n, scale=1.0, ss=1)
    p.radial(n / 2, n / 2, n / 2, col + "%02x" % int(255 * min(1, strength)), col + "00")
    q = quad_from_rect((x, 0.004, z), 2 * r, 2 * r, axis="h", tex=Tex(p.image()), layer=3, blend="screen", shade=False)
    return q


def shaft(W, start=(0, 2.5, -2), dir=(0.4, -0.8, 0.5), w=0.8, length=3.5, color="#ffe8b0", strength=0.35):
    """translucent light beam (screen blend) from start along dir; drawn as two crossed soft planes"""
    d = norm(dir)
    col = hexc(color)
    n = 256
    p = Pen(64, n, scale=1.0, ss=1)
    p.grad([(0, 0), (64, 0), (64, n), (0, n)], col + "%02x" % int(255 * strength), col + "00", (32, 0), (32, n))
    img = np.asarray(p.image()).copy()
    xs = np.linspace(-1, 1, 64)
    img[..., 3] = (img[..., 3] * (1 - xs[None, :] ** 2) ** 1.5).astype(np.uint8)
    tex = Tex(img)
    s = v3(start)
    side = norm(np.cross(d, np.array([0, 0, 1.0]))) if abs(d[2]) < 0.9 else norm(np.cross(d, np.array([1.0, 0, 0])))
    side2 = norm(np.cross(d, side))
    out = []
    for sd in (side, side2):
        P0 = s - sd * w / 2
        q = Quad(P0, sd * w, d * length, tex, layer=3, blend="screen", shade=False, two_sided=True, haze=False)
        q.is_fx = True
        W.add(q)
        out.append(q)
    return out


def patch(W, window, dir=None, strength=0.5, color="#fff0c8", bars=True):
    """sunlight through a window onto the floor: a bright parallelogram with the window bars as shadows.
    window = an entry of set.windows (dict with x, y, z, w, h, side normal) ; dir = direction the light travels."""
    L = getattr(W, "light_dir", None)
    d = norm(dir) if dir is not None else -norm(L if L is not None else (-0.55, 0.62, 0.55))
    if d[1] >= -0.05:
        d = norm((d[0], -0.6, d[2]))
    c, wn, ww, wh = v3(window["centre"]), v3(window["normal"]), window["w"], window["h"]
    if np.dot(d, wn) > 0:   # light must come in through the window: travel against the wall normal
        pass
    tang = norm(np.cross(np.array([0, 1.0, 0]), wn))
    corners = [c - tang * ww / 2 + np.array([0, wh / 2, 0]), c + tang * ww / 2 + np.array([0, wh / 2, 0]),
               c + tang * ww / 2 - np.array([0, wh / 2, 0]), c - tang * ww / 2 - np.array([0, wh / 2, 0])]
    g = [P - d * (P[1] / d[1]) for P in corners]   # down to the floor
    g = [np.array([P[0], 0.006, P[2]]) for P in g]
    n = 256
    p = Pen(n, n, scale=1.0, ss=2)
    col = hexc(color)
    p.fill([(0, 0), (n, 0), (n, n), (0, n)], col + "%02x" % int(255 * strength))
    if bars:
        for f in (0.5,):
            p.fill([(n * f - 6, 0), (n * f + 6, 0), (n * f + 6, n), (n * f - 6, n)], "#00000000")
        p.fill([(0, n * 0.5 - 5), (n, n * 0.5 - 5), (n, n * 0.5 + 5), (0, n * 0.5 + 5)], "#00000000")
    img = np.asarray(p.image()).copy()
    import cv2
    img[..., 3] = cv2.GaussianBlur(img[..., 3], (0, 0), 3)
    # top edge of the texture = top of the window (corners 0, 1), bottom = corners 3, 2
    q = Quad(g[0], g[1] - g[0], g[3] - g[0], Tex(img), layer=3, blend="screen", shade=False, two_sided=True, haze=False,
             normal=(0, 1, 0))
    W.floor_decals.append(q)
    return q


def screen(W, x=0.0, y=1.2, z=0.0, w=0.6, h=0.4, ry=0.0, paint=None, brightness=1.0, bezel="#2a2730", res=600):
    """glowing display (TV, monitor, sign board): paint(p, w_cm, h_cm) draws the picture"""
    k = res / max(w, h) / 100.0
    wc, hc = w * 100, h * 100
    p = Pen(wc * k, hc * k, scale=k, ink_px=4)
    p.rect(0, 0, wc, hc, bezel, 0.0, r=2)
    p.rect(3, 3, wc - 6, hc - 6, "#7fc8e8", 0.0, r=1)
    if paint:
        with p.clip(rrect(3, 3, wc - 6, hc - 6, 1)):
            p.ox, p.oy = p.ox - 3, p.oy - 3
            paint(p, wc - 6, hc - 6)
            p.ox, p.oy = p.ox + 3, p.oy + 3
    p.shape(rrect(1, 1, wc - 2, hc - 2, 2), None, 1.0)
    q = quad_from_rect((x, y, z), w, h, ry=ry, tex=Tex(p.image()), layer=3, shade=False, glow=0.6 * brightness, two_sided=False)
    W.add(q)
    return q
