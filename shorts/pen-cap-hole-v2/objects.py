"""Objects and set dressing for 'Why Does Every Pen Cap Have a Hole?' (ISO 11540).
Fictional brand WRITEX. Places: classroom 1978, x-ray room, engineers' workshop 1990, pen factory, modern classroom."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc.api import *
from rc import scenery as sc
from textures import *
import numpy as np
import cv2
from PIL import Image

INK, PAPER, RED, BLUE, TEAL, GOLD = "#1d2230", "#f6efd8", "#d23a3a", "#2a5aa8", "#2aa7a0", "#e8b92e"


# ------------------------------------------------------------------ extra textures (own, built from the texture helpers)
def chalk_img(N=512, seed=11):
    from textures import _fbm, _rgb, _cached
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 5, 3)
        base, dark = _rgb("#2f4d3f"), _rgb("#223a30")
        img = (dark + (base - dark) * n[..., None]).astype(np.uint8)
        for _ in range(26):                               # chalk smudges
            x, y = int(rng.integers(0, N)), int(rng.integers(0, N))
            ov = img.copy()
            cv2.ellipse(ov, (x, y), (int(rng.integers(30, 120)), int(rng.integers(6, 20))), float(rng.integers(0, 180)), 0, 360, (150, 170, 160), -1, cv2.LINE_AA)
            img = cv2.addWeighted(ov, 0.07, img, 0.93, 0)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("chalk", N, seed), make)


def lino_img(N=256, seed=12, a="#c9b79a", b="#b5a283"):
    from textures import _rgb, _cached
    def make():
        rng = np.random.default_rng(seed)
        img = np.zeros((N, N, 3), np.uint8)
        ca, cb = _rgb(a), _rgb(b)
        h = N // 4
        for r_ in range(4):
            for c_ in range(4):
                col = ca if (r_ + c_) % 2 == 0 else cb
                img[r_ * h:(r_ + 1) * h, c_ * h:(c_ + 1) * h] = col + rng.integers(-6, 6, (h, h, 1))
        img = np.clip(img, 0, 255).astype(np.uint8)
        cv2.GaussianBlur(img, (3, 3), 0, dst=img)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("lino", N, seed, a, b), make)


def concrete_img(N=256, seed=13, base="#8f948f", dark="#6c716c"):
    from textures import _fbm, _rgb, _cached
    def make():
        rng = np.random.default_rng(seed)
        n = _fbm(N, rng, 6, 4)
        b_, d_ = _rgb(base), _rgb(dark)
        img = (d_ + (b_ - d_) * n[..., None]).astype(np.uint8)
        for k in range(0, N, N // 4):                   # saw joints
            img[k:k + 2, :] = (60, 64, 60)
            img[:, k:k + 2] = (60, 64, 60)
        return Image.fromarray(img, "RGB").convert("RGBA")
    return _cached(("concrete", N, seed, base), make)


# ------------------------------------------------------------------ painters
def pen_cap_paint(p, w, h, t=0.0, with_hole=True):
    """big view of a pen cap (side) with the air hole, used on a card"""
    p.rect(w * 0.1, h * 0.28, w * 0.8, h * 0.44, BLUE, 1.0, r=h * 0.08)
    p.rect(w * 0.1, h * 0.28, w * 0.16, h * 0.44, "#1d3f78", 0.0, r=h * 0.08)
    p.rect(w * 0.3, h * 0.3, w * 0.55, h * 0.06, "#7fa6e0", 0.0, r=4)
    if with_hole:
        p.circle(w * 0.88, h * 0.5, h * 0.07, INK, 1.0)


def board_paint(lines, title="", bg="#2f4d3f"):
    def paint(p, w, h):
        p.paste(chalk_img(), 0, 0, w, h)
        p.rect(w * 0.01, h * 0.02, w * 0.98, h * 0.96, None, 1.0, r=4, color="#7a5a34")
        if title:
            p.text(w * 0.5, h * 0.17, title, h * 0.13, fill="#f0f0e6", ink=0.0)
        for i, ln in enumerate(lines):
            p.text(w * 0.5, h * (0.38 + 0.16 * i), ln, h * 0.09, fill="#e4e6dc", ink=0.0)
    return paint


def sign_paint(text, bg=RED, fg="#ffffff", size=0.5):
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=6)
        p.text(w / 2, h / 2, text, h * size, fill=fg, ink=0.0)
    return paint


def windpipe_paint(vented):
    """x-ray style cutaway of a windpipe with a lodged pen cap; animated air through the hole when vented"""
    def paint(p, w, h, t=0.0):
        p.rect(0, 0, w, h, "#0c2a3a", 1.0, r=8)
        for i in range(8):
            p.rect(w * 0.1, h * (0.06 + 0.11 * i), w * 0.8, 1.5, "#12425a", 0.0)
        p.rect(w * 0.33, h * 0.1, w * 0.34, h * 0.8, "#1b6b86", 1.0, r=w * 0.12)         # windpipe tube
        p.rect(w * 0.37, h * 0.1, w * 0.26, h * 0.8, "#0a1e2a", 0.0, r=w * 0.08)         # airway
        for i in range(9):                                                                # cartilage rings
            p.line([(w * 0.33, h * (0.16 + 0.085 * i)), (w * 0.67, h * (0.16 + 0.085 * i))], 2, "#2f9ab8")
        p.rect(w * 0.37, h * 0.47, w * 0.26, h * 0.1, "#2a5aa8", 1.0, r=6)                # lodged cap
        if vented:
            p.circle(w * 0.5, h * 0.5, w * 0.025, "#0a1e2a", 1.0)
            for k in range(7):                                                            # moving air dashes through the hole
                y = (h * (0.14 + 0.72 * ((t * 0.7 + k / 7.0) % 1.0)))
                p.rect(w * 0.488, y, w * 0.024, h * 0.04, "#bfefff", 0.0, r=3)
            p.text(w * 0.5, h * 0.95, "AIR KEEPS FLOWING", h * 0.045, fill="#bfefff", ink=0.0)
        else:
            p.text(w * 0.5, h * 0.95, "AIRWAY BLOCKED", h * 0.045, fill="#ff7a6a", ink=0.0)
        p.text(w * 0.5, h * 0.045, "WITH HOLE" if vented else "NO HOLE", h * 0.05, fill="#ffffff", ink=0.0)
    return paint


def gauge_paint(p, w, h, t=0.0, t0=0.0):
    p.circle(w / 2, h / 2, w * 0.48, "#f4f1e6", 1.0)
    p.circle(w / 2, h / 2, w * 0.4, "#fffdf4", 0.0)
    for i in range(11):
        a = math.radians(210 - i * 24)
        p.line([(w / 2 + math.cos(a) * w * 0.34, h / 2 - math.sin(a) * w * 0.34), (w / 2 + math.cos(a) * w * 0.4, h / 2 - math.sin(a) * w * 0.4)], 2, INK)
    k = min(1.0, max(0.0, (t - t0) / 1.6))
    a = math.radians(210 - (k * 8.4 + math.sin(t * 9) * 0.1 * k) * 24)
    p.line([(w / 2, h / 2), (w / 2 + math.cos(a) * w * 0.33, h / 2 - math.sin(a) * w * 0.33)], 4, RED)
    p.circle(w / 2, h / 2, w * 0.04, INK, 0.0)
    p.text(w / 2, h * 0.72, "L/MIN", w * 0.08, fill=INK, ink=0.0)
    p.text(w / 2, h * 0.86, "8", w * 0.12, fill=RED, ink=0.0)


def held_pen():
    def paint(pen, hand, hands):
        x, y = hand
        pen.rect(x - 8, y - 70, 16, 80, "#cfe6f2", 1.0, r=4)
        pen.rect(x - 9, y - 90, 18, 26, BLUE, 1.0, r=5)
        pen.circle(x, y - 86, 3, INK, 0.0)
    return paint


def held_cap():
    def paint(pen, hand, hands):
        x, y = hand
        pen.rect(x - 11, y - 30, 22, 44, BLUE, 1.0, r=6)
        pen.circle(x, y - 24, 4, INK, 0.0)
    return paint


def held_paper():
    def paint(pen, hand, hands):
        x, y = hand
        pen.rect(x - 28, y - 60, 56, 74, PAPER, 1.0, r=3)
        for i in range(5):
            pen.rect(x - 20, y - 50 + i * 11, 40, 2, "#8a7f66", 0.0)
    return paint


# ------------------------------------------------------------------ hero: giant pen on a stand (macro object, two visible holes)
def barrel_front(p, w, h):
    p.rect(0, 0, w, h, "#d6ecf7", 1.0, r=h * 0.2)
    p.rect(w * 0.02, h * 0.38, w * 0.9, h * 0.24, "#1d3f78", 0.0, r=h * 0.1)          # ink tube
    p.rect(w * 0.08, h * 0.12, w * 0.5, h * 0.12, "#f6efd8", 0.0, r=3)
    p.text(w * 0.33, h * 0.18, "WRITEX  CRISTAL", h * 0.1, fill="#1d2230", ink=0.0)
    p.circle(w * 0.62, h * 0.78, h * 0.14, "#10151f", 1.0)                              # barrel hole (pressure)
    p.circle(w * 0.62, h * 0.78, h * 0.05, "#7a8a9a", 0.0)


def cap_front(p, w, h):
    p.rect(0, 0, w, h, BLUE, 1.0, r=h * 0.2)
    p.rect(w * 0.1, h * 0.18, w * 0.62, h * 0.1, "#9bbcf0", 0.0, r=3)
    p.circle(w * 0.84, h * 0.5, h * 0.17, "#10151f", 1.0)                                # cap hole (air)
    p.circle(w * 0.84, h * 0.5, h * 0.06, "#7a8a9a", 0.0)


def hero_pen(W, x, z, ry=0.0, s=2.4):
    parts = [
        dict(b=(0, 0.0, 0, 0.9, 0.5, 0.5), color="#4a3a2a", kind="wood"),                              # plinth
        dict(b=(0.25, 0.5, 0, 0.9 * s, 0.17 * s, 0.17 * s), color="#d6ecf7", kind="plaster", front=barrel_front),
        dict(b=(0.25 + 0.9 * s / 2 + 0.06 * s, 0.5 + 0.02 * s, 0, 0.12 * s, 0.13 * s, 0.13 * s), color="#d8dde4", kind="metal"),   # tip
        dict(b=(0.25 - 0.9 * s / 2 - 0.18 * s, 0.5, 0, 0.36 * s, 0.17 * s, 0.17 * s), color=BLUE, kind="plaster", front=cap_front),  # cap
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    return (x, 0.5 + 0.1 * s, z)


# ------------------------------------------------------------------ set builders (all take the palette)
def _room(W, pal, rid, x, z, w, d, h, floor, wall, **kw):
    spec = {"id": rid, "x": x, "z": z, "w": w, "d": d, "h": h, "floor": floor, "wall": wall, "ceiling": True, "open": ["s"]}
    spec.update(kw)
    return build_set(W, palette=pal, rooms=[spec])


def classroom(W, pal, x, z, era="1978"):
    st = _room(W, pal, "class" + era, x, z, 9.0, 7.0, 3.5,
               {"kind": "planks", "color": "#8a6a44"}, {"kind": "plaster", "color": "#d7dcc0"},
               openings=[{"side": "n", "kind": "window", "at": -2.4, "w": 1.6, "h": 1.5, "sill": 1.0},
                         {"side": "n", "kind": "window", "at": 2.4, "w": 1.6, "h": 1.5, "sill": 1.0},
                         {"side": "w", "kind": "door"}])
    decal(W, wood_img(seed=4, base="#8a6a44", dark="#4a3220"), x, z, 9.0, 7.0, y=0.004, repeat=(4, 3))
    kit.box(W, x, 0.95, z - 3.38, 4.6, 1.7, 0.06, color="#7a5a34", kind="wood", front=board_paint(["SPELLING TEST", "PENS READY"], title=era))
    for r_ in range(3):
        for c_ in range(3):
            dx, dz = -2.7 + c_ * 2.7, -1.4 + r_ * 1.9
            prop.desk(W, pal, x=x + dx, z=z + dz, ry=0)
            prop.chair(W, pal, x=x + dx, z=z + dz + 0.7, ry=180)
            kit.box(W, x + dx - 0.15, 0.78, z + dz - 0.05, 0.28, 0.02, 0.2, color=PAPER, kind="flat", collide=False)
    prop.bookshelf(W, pal, x=x - 4.1, z=z - 1.0, ry=90)
    prop.clock(W, pal, x=x + 3.2, y=2.7, z=z - 3.44)
    prop.coat_rack(W, pal, x=x + 4.0, z=z - 2.6)
    prop.plant(W, pal, x=x + 3.9, z=z + 2.8)
    kit.panel(W, (x - 4.46, 1.9, z + 0.8), (1.6, 1.1), sign_paint("READ A BOOK", "#e8b92e", INK, 0.28), ry=90)
    kit.panel(W, (x + 4.46, 1.8, z + 0.6), (1.5, 1.0), sign_paint("A B C D E F", "#8fc7e8", INK, 0.34), ry=-90)
    lights.practical(W, kind="ceiling", x=x - 1.5, y=3.3, z=z, color="#fff0c8", light=False)
    lights.practical(W, kind="ceiling", x=x + 1.5, y=3.3, z=z, color="#fff0c8", light=False)
    for sx in (-2.4, 2.4):
        lights.shaft(W, start=(x + sx, 2.3, z - 3.3), dir=(0.2, -0.9, 0.5), w=1.0, length=4.2)
    return st


def xray_room(W, pal, x, z):
    st = _room(W, pal, "xray", x, z, 8.0, 5.0, 3.2, {"kind": "flat", "color": "#233a46"}, {"kind": "plaster", "color": "#2d4b5a"})
    decal(W, lino_img(a="#31505c", b="#294450"), x, z, 8.0, 5.0, y=0.004, repeat=(6, 4))
    for sx_, vent in ((-1.9, False), (1.9, True)):
        kit.box(W, x + sx_, 0.9, z - 2.36, 3.4, 2.2, 0.08, color="#1a2a33", kind="metal")
        kit.card(W, (x + sx_, 0.98, z - 2.1), (3.2, 2.05), (lambda v: (lambda p, w, h, t: windpipe_paint(v)(p, w, h, t)))(vent),
                 anim=True, shadow=False, glow=0.2, name="wp_vent" if vent else "wp_block")
    prop.desk(W, pal, x=x - 3.0, z=z + 0.4, ry=90)
    prop.chair(W, pal, x=x - 2.3, z=z + 0.4, ry=-90)
    prop.monitor(W, pal, x=x - 3.0, z=z + 0.4, y=0.78)
    prop.cabinet(W, pal, x=x + 3.5, z=z - 1.8)
    kit.panel(W, (x, 2.6, z - 2.44), (3.0, 0.4), sign_paint("RADIOLOGY", "#1f6a80", "#e0f4ff", 0.5), name="rad")
    lights.practical(W, kind="panel", x=x, y=3.0, z=z, color="#bfe6ff", light=False)
    return st


def workshop(W, pal, x, z):
    st = _room(W, pal, "workshop", x, z, 10.0, 7.0, 3.6, {"kind": "flat", "color": "#8f948f"}, {"kind": "brick", "color": "#a86a50"},
               openings=[{"side": "n", "kind": "window", "at": -2.8, "w": 1.8, "h": 1.5, "sill": 1.1},
                         {"side": "n", "kind": "window", "at": 2.8, "w": 1.8, "h": 1.5, "sill": 1.1}])
    decal(W, concrete_img(), x, z, 10.0, 7.0, y=0.004, repeat=(5, 4))
    prop.workbench(W, pal, x=x - 2.6, z=z - 2.4, ry=0)
    prop.tool_board(W, pal, x=x - 2.6, z=z - 3.42)
    prop.workbench(W, pal, x=x + 2.6, z=z - 2.4, ry=0)
    prop.wall_shelf(W, pal, x=x + 4.2, z=z - 0.8, ry=-90)
    prop.crate_stack(W, pal, x=x + 4.0, z=z + 2.4)
    prop.barrel(W, pal, x=x - 4.1, z=z + 2.2)
    prop.lab_bench(W, pal, x=x + 0.2, z=z - 0.6, ry=0)
    # drill press (hand built)
    sc.assemble(W, [dict(b=(0, 0.0, 0, 0.5, 0.1, 0.5), color="#506070", kind="metal"), dict(b=(0.0, 0.1, -0.15, 0.1, 1.5, 0.1), color="#7a8a9a", kind="metal"),
                    dict(b=(0.0, 1.2, -0.05, 0.3, 0.3, 0.35), color="#2a5aa8", kind="metal"), dict(b=(0.0, 0.7, 0.1, 0.04, 0.5, 0.04), color="#cfd5dc", kind="metal")],
                x - 1.1, z - 2.6, 0, 1.0)
    # airflow test rig on the middle bench: tube + gauge
    kit.box(W, x + 0.2, 1.0, z - 0.6, 0.9, 0.14, 0.14, color="#cfe6f2", kind="plaster")
    kit.card(W, (x + 0.7, 1.0, z - 0.1), (0.7, 0.7), lambda p, w, h, t: gauge_paint(p, w, h, t, 0.0), anim=True, name="gauge")
    kit.panel(W, (x + 2.6, 2.1, z - 3.44), (1.5, 1.1), sign_paint("1 9 9 0", "#f6efd8", RED, 0.5), name="cal")
    kit.panel(W, (x - 0.4, 2.2, z - 3.44), (2.2, 1.3), lambda p, w, h: (p.rect(0, 0, w, h, "#2a5aa8", 1.0, r=4), p.text(w / 2, h * 0.2, "BLUEPRINT", h * 0.12, fill="#d8ecff", ink=0.0), pen_cap_paint(p, w * 0.9, h * 0.7)), name="blueprint")
    lights.practical(W, kind="pendant", x=x - 1.5, y=3.3, z=z, color="#ffe2a8", light=True)
    lights.practical(W, kind="pendant", x=x + 2.0, y=3.3, z=z, color="#ffe2a8", light=False)
    return st


def conveyor(W, x, z, length=8.0, ry=0.0):
    parts = [dict(b=(0, 0.0, 0, length, 0.85, 0.9), color="#4d5560", kind="metal"),
             dict(b=(0, 0.85, 0, length, 0.04, 0.8), color="#2a2f38", kind="flat", collide=False)]
    for i in range(int(length)):
        parts.append(dict(b=(-length / 2 + 0.5 + i, 0.0, 0, 0.1, 0.85, 1.0), color="#7a8592", kind="metal"))
    sc.assemble(W, parts, x, z, ry, 1.0)
    def pens(p, w, h, t=0.0):
        for k in range(14):
            xx = (w * ((k / 14.0 + t * 0.07) % 1.0))
            p.rect(xx, h * 0.45, w * 0.045, h * 0.1, "#cfe6f2", 1.0, r=2)
            p.rect(xx - w * 0.015, h * 0.45, w * 0.022, h * 0.1, BLUE, 0.0, r=2)
    kit.card(W, (x, 0.9, z), (length, 0.5), pens, anim=True, shadow=False, name="pens_on_belt")


def factory(W, pal, x, z):
    st = _room(W, pal, "factory", x, z, 16.0, 9.0, 5.0, {"kind": "flat", "color": "#8f948f"}, {"kind": "brick", "color": "#9b5a44"},
               openings=[{"side": "n", "kind": "window", "at": -4.5, "w": 2.2, "h": 1.6, "sill": 2.0},
                         {"side": "n", "kind": "window", "at": 0.0, "w": 2.2, "h": 1.6, "sill": 2.0},
                         {"side": "n", "kind": "window", "at": 4.5, "w": 2.2, "h": 1.6, "sill": 2.0}])
    decal(W, concrete_img(seed=15), x, z, 16.0, 9.0, y=0.004, repeat=(8, 4))
    conveyor(W, x - 1.0, z - 1.8, 11.0)
    conveyor(W, x - 1.0, z + 0.4, 11.0)
    for i in range(4):
        prop.crate_stack(W, pal, x=x + 6.4, z=z - 3.0 + i * 1.6)
    prop.barrel(W, pal, x=x - 7.0, z=z + 3.4)
    kit.panel(W, (x, 3.3, z - 4.42), (5.6, 1.2), sign_paint("ISO 11540", "#f6efd8", BLUE, 0.55), name="iso_sign")
    kit.panel(W, (x - 5.4, 2.6, z - 4.42), (2.6, 0.9), sign_paint("SAFETY FIRST", "#e8b92e", INK, 0.4), name="safe_sign")
    kit.panel(W, (x + 5.4, 2.6, z - 4.42), (2.6, 0.9), sign_paint("WRITEX PENS", RED, "#ffffff", 0.4), name="brand_sign")
    for i in range(4):
        lights.practical(W, kind="ceiling", x=x - 5.0 + i * 3.4, y=4.6, z=z - 1.0, color="#fff0c8", light=(i == 1))
    return st


def pen_crate(W, x, z):
    sc.assemble(W, [dict(b=(0, 0.0, 0, 1.0, 0.6, 0.7), color="#b8905a", kind="wood", front=sign_paint("WRITEX", BLUE, "#fff", 0.4)),
                    dict(b=(0.0, 0.6, 0, 0.9, 0.05, 0.6), color="#cfe6f2", kind="plaster")], x, z, 0, 1.0)
