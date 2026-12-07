"""Objects of 'The Prince of a Rusty Sea Fort' (Sealand, Roy Bates, 1967 to 1987). Fictional art, no real logos."""
from rc.api import *
import math
from rc import scenery as sc

CONC, CONC_D, RUST, STEEL = "#7f858e", "#646a73", "#a4553a", "#3f4650"
RED, BLACK, WHITE = "#d8262c", "#1d1d22", "#f4f1ea"


# ------------------------------------------------------------------ flag painter (red, white, black diagonals)
def sealand_flag_paint(p, w, h):
    p.rect(0, 0, w, h, WHITE, 1.0)
    p.shape([(0, 0), (w * 0.78, 0), (0, h * 0.78)], RED, 1.0)
    p.shape([(w, h * 0.22), (w, h), (w * 0.22, h)], BLACK, 1.0)


# ------------------------------------------------------------------ 1. the sea fort (Roughs Tower style)
def sea_fort(W, x, z, ry=0.0, scale=1.0, flag=True):
    """two concrete towers on a pontoon with a steel deck, cabins, radio mast, flag. About 24 m wide, 17 m high. Front faces +z."""
    def tower_front(p, w, h):
        p.rect(0, 0, w, h, CONC, 1.0)
        for i in range(5):
            p.rect(w * 0.12, h * (0.10 + i * 0.17), w * 0.76, h * 0.012, CONC_D, 0.0)
        for row in range(3):
            p.rect(w * 0.30, h * (0.14 + row * 0.25), w * 0.12, h * 0.09, "#2b3138", 0.8, r=2)
            p.rect(w * 0.58, h * (0.14 + row * 0.25), w * 0.12, h * 0.09, "#2b3138", 0.8, r=2)
        p.rect(w * 0.40, h * 0.80, w * 0.20, h * 0.20, "#3a2f28", 1.0, r=3)
        p.rect(0, h * 0.90, w, h * 0.10, RUST, 0.4)

    def cabin_front(p, w, h):
        p.rect(0, 0, w, h, "#d9d2bd", 1.0)
        p.rect(0, 0, w, h * 0.16, "#8a3a2a", 1.0)
        p.text(w / 2, h * 0.58, "SEALAND", 15, fill="#1f2a44", ink=0.0)
        p.rect(w * 0.06, h * 0.74, w * 0.14, h * 0.2, "#2b3138", 0.7, r=2)
        p.rect(w * 0.80, h * 0.74, w * 0.14, h * 0.2, "#2b3138", 0.7, r=2)

    parts = [
        dict(b=(0, 0.0, 0, 23.0, 1.3, 9.4), color="#7a3f2c", kind="metal", top="#4a5058"),
        dict(b=(-6.3, 1.3, 0, 4.0, 7.2, 4.0), color=CONC, kind="stone", front=tower_front),
        dict(b=(6.3, 1.3, 0, 4.0, 7.2, 4.0), color=CONC, kind="stone", front=tower_front),
        dict(b=(0, 8.5, 0, 24.0, 0.55, 10.4), color=STEEL, kind="metal", top="#7b6a58"),
        # rails around the deck
        dict(b=(0, 9.05, 5.05, 24.0, 0.9, 0.08), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(0, 9.05, -5.05, 24.0, 0.9, 0.08), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(-11.9, 9.05, 0, 0.08, 0.9, 10.4), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(11.9, 9.05, 0, 0.08, 0.9, 10.4), color="#bfc4cc", kind="metal", collide=False),
        # cabins
        dict(b=(-2.6, 9.05, -0.6, 6.0, 3.0, 4.2), color="#d9d2bd", kind="plaster", front=cabin_front),
        dict(b=(-2.6, 12.05, -0.6, 6.4, 0.35, 4.6), color="#8a3a2a", kind="metal"),
        dict(b=(4.4, 9.05, -1.5, 3.2, 2.2, 3.0), color="#c9b78a", kind="plaster"),
        dict(b=(4.4, 11.25, -1.5, 3.5, 0.3, 3.3), color="#6a4a30", kind="metal"),
        # old gun mounts, one at each front corner
        dict(b=(-10.0, 9.05, 3.4, 1.6, 0.8, 1.6), color="#5a6270", kind="metal"),
        dict(b=(-9.4, 9.85, 3.4, 2.2, 0.2, 0.2), color="#2a2f38", kind="metal", ry=-18),
        dict(b=(10.0, 9.05, 3.4, 1.6, 0.8, 1.6), color="#5a6270", kind="metal"),
        dict(b=(10.6, 9.85, 3.4, 2.2, 0.2, 0.2), color="#2a2f38", kind="metal", ry=18),
        # radio mast with a red light
        dict(b=(-8.4, 9.05, -2.6, 0.28, 8.0, 0.28), color="#8d939c", kind="metal"),
        dict(b=(-8.4, 17.05, -2.6, 0.45, 0.45, 0.45), color="#ff4a3a", kind="flat", glow=0.9),
        dict(b=(-8.4, 14.8, -2.6, 2.4, 0.08, 0.08), color="#8d939c", kind="metal", collide=False),
        dict(b=(-8.4, 13.2, -2.6, 1.6, 0.08, 0.08), color="#8d939c", kind="metal", collide=False),
        # flag pole
        dict(b=(9.0, 9.05, -2.8, 0.14, 6.2, 0.14), color="#d9d9d9", kind="metal"),
        # rust streaks and a ladder down the front tower
        dict(b=(-6.3, 0.0, 2.05, 0.35, 8.5, 0.12), color="#7d8087", kind="metal", collide=False),
    ]
    out = sc.assemble(W, parts, x, z, ry, scale)
    if flag:
        a, b = sc._rot(ry, 9.7 * scale, -2.8 * scale)
        kit.flag(W, x=x + a, z=z + b, paint=sealand_flag_paint)
    return (x, 9.0 * scale, z)


# ------------------------------------------------------------------ 2. government buoy tender (bow +x)
def patrol_boat(W, x, z, ry=0.0, scale=1.0):
    def side(p, w, h):
        p.rect(0, 0, w, h, "#27384f", 1.0)
        p.rect(0, h * 0.62, w, h * 0.12, "#c9362b", 0.6)
        for i in range(6):
            p.circle(w * (0.14 + i * 0.14), h * 0.3, h * 0.09, fill="#cfe6f2", ink=0.8)
    parts = [
        dict(b=(0, 0.0, 0, 10.0, 1.5, 3.2), color="#27384f", kind="metal", top="#9a7a52", front=side),
        dict(b=(5.4, 0.0, 0, 2.4, 1.2, 2.2), color="#27384f", kind="metal", top="#9a7a52"),
        dict(b=(6.9, 0.0, 0, 1.2, 0.9, 1.2), color="#27384f", kind="metal"),
        dict(b=(-1.4, 1.5, 0, 3.6, 2.0, 2.4), color="#f4f1ea", kind="plaster"),
        dict(b=(-1.4, 3.5, 0, 3.8, 0.25, 2.6), color="#c9362b", kind="metal"),
        dict(b=(-1.8, 3.75, 0, 0.9, 1.4, 0.9), color="#2a2f38", kind="metal"),       # funnel
        dict(b=(-1.8, 5.1, 0, 1.0, 0.22, 1.0), color="#c9362b", kind="metal"),
        dict(b=(-0.7, 3.75, 0, 0.16, 3.0, 0.16), color="#8d939c", kind="metal"),     # mast
        dict(b=(3.6, 1.5, 0.0, 0.3, 3.4, 0.3), color="#e0a22b", kind="metal"),       # crane post
        dict(b=(4.9, 4.7, 0.0, 3.4, 0.22, 0.22), color="#e0a22b", kind="metal", ry=0),
        dict(b=(6.5, 3.1, 0.0, 0.05, 1.6, 0.05), color="#2a2a2a", kind="metal", collide=False),
        dict(b=(2.4, 1.5, 0.9, 0.9, 0.9, 0.9), color=RED, kind="metal"),             # spare buoy on deck
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 2.0 * scale, z)


# ------------------------------------------------------------------ 3. big navigation buoy (a hero in the repair scene)
def buoy(W, x, z, ry=0.0, scale=1.0, light=True):
    def band(p, w, h):
        p.rect(0, 0, w, h, "#f4f1ea", 1.0)
        p.rect(0, 0, w, h * 0.34, RED, 0.0)
        p.text(w / 2, h * 0.68, "7", 20, fill="#1d1d22", ink=0.0)
    parts = [
        dict(b=(0, 0.0, 0, 1.9, 0.5, 1.9), color=RED, kind="metal"),
        dict(b=(0, 0.5, 0, 1.5, 1.1, 1.5), color="#f4f1ea", kind="metal", front=band),
        dict(b=(0, 1.6, 0, 0.5, 1.5, 0.5), color="#3a3f48", kind="metal"),
        dict(b=(0, 3.1, 0, 0.7, 0.6, 0.7), color="#ffd27a", kind="flat", glow=0.9 if light else 0.0),
        dict(b=(0, 3.7, 0, 0.9, 0.18, 0.9), color="#2a2f38", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 1.6 * scale, z)


# ------------------------------------------------------------------ 4. the three mile line, as marker buoys with a sign
def limit_line(W, x, z, n=7, gap=4.0, label="3 MILES"):
    def sign(p, w, h):
        p.rect(0, 0, w, h, "#12304f", 1.0, r=6)
        p.rect(w * 0.04, h * 0.08, w * 0.92, h * 0.84, "#12304f", 0.0)
        p.text(w / 2, h * 0.52, label, 15, fill="#ffffff", ink=0.0)
    z0 = z - (n - 1) * gap / 2
    for i in range(n):
        zz = z0 + i * gap
        kit.box(W, x, 0.0, zz, 0.9, 0.5, 0.9, color="#e07a3f", kind="metal")
        kit.box(W, x, 0.5, zz, 0.7, 0.5, 0.7, color="#f4f1ea", kind="metal")
        kit.box(W, x, 1.0, zz, 0.12, 1.6, 0.12, color="#3a3f48", kind="metal", collide=False)
        kit.box(W, x, 2.6, zz, 0.3, 0.3, 0.3, color="#ffd27a", kind="flat", glow=0.8, collide=False)
    kit.box(W, x, 0.0, z, 0.25, 3.2, 0.25, color="#5a4a30", kind="wood")
    kit.box(W, x, 3.2, z, 2.6, 1.0, 0.12, color="#12304f", kind="metal", front=sign)
    return (x, 2.0, z)


# ------------------------------------------------------------------ 5. map board: coast, 3 mile line, the fort outside it
def map_paint(p, w, h, t=0.0, t_line=1e9, t_fort=1e9, t_line2=1e9):
    """animated chart. land at the left, sea at the right; red dashed line = 3 miles; blue dashed = 12 miles (1987)."""
    p.rect(0, 0, w, h, "#3f86b5", 1.0, r=6)
    p.shape([(0, 0), (w * 0.28, 0), (w * 0.22, h * 0.25), (w * 0.30, h * 0.5), (w * 0.2, h * 0.75), (w * 0.26, h), (0, h)], "#d9c48a", 1.0)
    p.text(w * 0.11, h * 0.5, "UK", 14, fill="#5a4a30", ink=0.0)
    for i in range(7):
        p.line([(w * (0.34 + i * 0.09), h * 0.08), (w * (0.38 + i * 0.09), h * 0.1)], 2, "#8cc4e3")
    def dashed(xr, col, k):
        n = 12
        for i in range(n):
            if i / n > k:
                break
            y0, y1 = h * (0.04 + i * 0.08), h * (0.04 + i * 0.08 + 0.05)
            p.line([(xr, y0), (xr, y1)], 5, col)
    if t >= t_line:
        k = min(1.0, (t - t_line) / 0.9)
        dashed(w * 0.45, "#e2403a", k)
        if k > 0.6:
            p.text(w * 0.45, h * 0.97, "3", 12, fill="#ffffff", ink=0.0)
    if t >= t_line2:
        k = min(1.0, (t - t_line2) / 0.9)
        dashed(w * 0.82, "#ffe27a", k)
        if k > 0.6:
            p.text(w * 0.82, h * 0.97, "12", 12, fill="#ffffff", ink=0.0)
    if t >= t_fort:
        pop = 1.0 + 0.25 * max(0.0, 1.0 - (t - t_fort) / 0.4)
        fx, fy = w * 0.62, h * 0.5
        p.rect(fx - 20 * pop, fy - 6 * pop, 40 * pop, 12 * pop, "#8b9097", 1.0, r=2)
        p.rect(fx - 15 * pop, fy - 22 * pop, 11 * pop, 18 * pop, CONC, 1.0)
        p.rect(fx + 4 * pop, fy - 22 * pop, 11 * pop, 18 * pop, CONC, 1.0)
        p.rect(fx - 22 * pop, fy - 28 * pop, 44 * pop, 7 * pop, STEEL, 1.0)


def map_board(W, x, z, ry=0.0, paint=None):
    kit.box(W, x - 1.1, 0.0, z, 0.14, 3.0, 0.14, color="#6a4a30", kind="wood", ry=ry)
    kit.box(W, x + 1.1, 0.0, z, 0.14, 3.0, 0.14, color="#6a4a30", kind="wood", ry=ry)
    kit.box(W, x, 3.0, z, 2.5, 0.16, 0.2, color="#6a4a30", kind="wood", ry=ry)
    paint = paint or (lambda p, w, h, t=0.0: map_paint(p, w, h, t, 0.5, 1.5, 2.5))
    kit.card(W, (x, 0.35, z + 0.18), (1.9, 2.55), paint, anim=True, name="map_board", shadow=False)
    return (x, 1.6, z)


# ------------------------------------------------------------------ 6. courtroom: bench, seal, gavel, witness stand
def courtroom(W, x, z, ry=0.0):
    def bench_front(p, w, h):
        p.rect(0, 0, w, h, "#6a4528", 1.0)
        for i in range(4):
            p.rect(w * (0.06 + i * 0.235), h * 0.14, w * 0.2, h * 0.72, "#7d5434", 0.8, r=3)
    def seal(p, w, h):
        p.circle(w / 2, h / 2, w * 0.46, fill="#d8b24a", ink=1.0)
        p.circle(w / 2, h / 2, w * 0.34, fill="#f1d77a", ink=0.8)
        p.line([(w * 0.5, h * 0.25), (w * 0.5, h * 0.75)], 3, "#5a4a30")
        p.line([(w * 0.3, h * 0.32), (w * 0.7, h * 0.32)], 3, "#5a4a30")
        p.circle(w * 0.32, h * 0.52, w * 0.07, fill="#d8b24a", ink=0.8)
        p.circle(w * 0.68, h * 0.52, w * 0.07, fill="#d8b24a", ink=0.8)
    parts = [
        dict(b=(0, 0.0, -3.4, 12.0, 4.4, 0.3), color="#8d5f3a", kind="wood"),             # back wall panel
        dict(b=(0, 0.0, -2.4, 6.0, 0.85, 1.4), color="#6a4528", kind="wood", front=bench_front),
        dict(b=(0, 0.85, -2.4, 6.4, 0.12, 1.7), color="#4a2f1a", kind="wood"),
        dict(b=(0, 0.0, -2.9, 1.6, 0.3, 1.0), color="#4a2f1a", kind="wood"),
        dict(b=(4.6, 0.0, -0.8, 2.4, 1.1, 1.6), color="#6a4528", kind="wood"),             # witness stand
        dict(b=(4.6, 1.1, -0.8, 2.6, 0.12, 1.8), color="#4a2f1a", kind="wood"),
        dict(b=(-4.6, 0.0, 0.2, 3.0, 0.9, 1.0), color="#6a4528", kind="wood"),             # lawyers' bench
        dict(b=(1.6, 0.97, -1.9, 0.5, 0.1, 0.28), color="#3a2414", kind="wood"),          # gavel block
        dict(b=(1.6, 1.07, -1.9, 0.1, 0.4, 0.1), color="#8d5f3a", kind="wood", ry=35), # gavel handle
        dict(b=(1.8, 1.4, -1.9, 0.4, 0.17, 0.17), color="#5a3a22", kind="wood", ry=35),  # gavel head
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x, 1.9, z - 3.22), (1.7, 1.7), seal, name="court_seal", shadow=False)
    return (x, 1.0, z - 2.4)


# ------------------------------------------------------------------ 7. house with a garden wall (the 'where the wall ends' comparison)
def garden_wall_house(W, x, z, ry=0.0):
    def gate(p, w, h):
        p.rect(0, 0, w, h, "#6a4a30", 1.0, r=3)
        for i in range(5):
            p.rect(w * (0.08 + i * 0.18), h * 0.08, w * 0.1, h * 0.84, "#7d5a3a", 0.7)
    def wall_front(p, w, h):
        p.rect(0, 0, w, h, "#c9b79a", 1.0)
        for r in range(3):
            for c in range(10):
                p.rect(w * (c / 10 + (0.05 if r % 2 else 0)), h * (r / 3), w * 0.09, h * 0.3, "#b7a285", 0.5)
    kit.house(W, x=x, z=z - 1.6, ry=ry, w=5.0, d=4.0, h=3.0, wall="plaster", wallColor="#e8d9b0", roof="tiles", roofColor="#a4553a")
    parts = [
        dict(b=(-3.2, 0.0, 3.2, 3.2, 1.1, 0.35), color="#c9b79a", kind="stone", front=wall_front),   # front wall left
        dict(b=(3.2, 0.0, 3.2, 3.2, 1.1, 0.35), color="#c9b79a", kind="stone", front=wall_front),    # front wall right
        dict(b=(0, 0.0, 3.2, 3.0, 1.0, 0.2), color="#6a4a30", kind="wood", front=gate),             # gate
        dict(b=(-4.6, 0.0, 0.0, 0.35, 1.1, 6.4), color="#c9b79a", kind="stone"),                    # side walls
        dict(b=(4.6, 0.0, 0.0, 0.35, 1.1, 6.4), color="#c9b79a", kind="stone"),
        dict(b=(0, 0.0, -3.2, 9.4, 1.1, 0.35), color="#c9b79a", kind="stone"),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    return (x, 1.0, z)


# ------------------------------------------------------------------ 8. radio set with an ON AIR sign
def radio_set(W, x, z, ry=0.0, scale=1.0):
    def radio_front(p, w, h):
        p.rect(0, 0, w, h, "#7a4a2a", 1.0, r=6)
        p.rect(w * 0.08, h * 0.12, w * 0.5, h * 0.76, "#d9c27a", 1.0, r=4)
        for i in range(6):
            p.line([(w * 0.12, h * (0.22 + i * 0.11)), (w * 0.54, h * (0.22 + i * 0.11))], 2, "#7a5a2a")
        p.circle(w * 0.78, h * 0.3, h * 0.17, fill="#e8e2d2", ink=1.0)
        p.circle(w * 0.78, h * 0.72, h * 0.12, fill="#e8e2d2", ink=1.0)
    def on_air(p, w, h):
        p.rect(0, 0, w, h, "#b81d1d", 1.0, r=5)
        p.text(w / 2, h * 0.55, "ON AIR", 12, fill="#ffffff", ink=0.0)
    parts = [
        dict(b=(0, 0.0, 0, 1.6, 0.8, 0.9), color="#6a4a30", kind="wood"),                               # table
        dict(b=(0, 0.8, 0, 1.0, 0.7, 0.45), color="#7a4a2a", kind="wood", front=radio_front),
        dict(b=(0.35, 1.5, 0, 0.05, 0.9, 0.05), color="#cfd6e0", kind="metal", collide=False),          # aerial
        dict(b=(0, 1.55, 0.05, 0.8, 0.3, 0.1), color="#b81d1d", kind="flat", front=on_air, glow=0.7, collide=False),
        dict(b=(-0.5, 0.8, 0.1, 0.3, 0.3, 0.3), color="#3a3f48", kind="metal"),                         # microphone stand
        dict(b=(-0.5, 1.1, 0.1, 0.12, 0.26, 0.12), color="#8d939c", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, ry, scale)
    return (x, 1.1 * scale, z)


# ------------------------------------------------------------------ 9. big flag on a pole (planting scene)
def sealand_flag_pole(W, x, z, ry=0.0, h=5.0):
    kit.box(W, x, 0.0, z, 0.9, 0.35, 0.9, color="#8b9097", kind="stone", ry=ry)
    kit.box(W, x, 0.35, z, 0.1, h, 0.1, color="#d9d9d9", kind="metal", ry=ry)
    kit.flag(W, x=x + 0.9, z=z, paint=sealand_flag_paint)
    return (x, h * 0.8, z)


# ------------------------------------------------------------------ held props for the cast
def held_flag():
    def paint(pen, hand, hands):
        pen.line([(hand[0], hand[1] + 40), (hand[0], hand[1] - 190)], 6, "#d9d9d9")
        sealand_flag_paint(_Sub(pen, hand[0] + 4, hand[1] - 190), 110, 70)
    return paint


class _Sub:
    """tiny helper so the same flag painter can draw at an offset inside a hand painter"""
    def __init__(self, pen, ox, oy):
        self.p, self.ox, self.oy = pen, ox, oy
    def rect(self, x, y, w, h, fill, ink=1.0, r=0):
        self.p.rect(self.ox + x, self.oy + y, w, h, fill, ink, r=r)
    def shape(self, pts, fill, ink=1.0):
        self.p.shape([(self.ox + a, self.oy + b) for a, b in pts], fill, ink)


def held_charge_sheet():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 46, hand[1] - 96, 92, 90, "#fbfaf2", 1.0, r=3)
        pen.text(hand[0], hand[1] - 70, "CHARGE", 9, fill="#8a1f1f", ink=0.0)
        for k in range(4):
            pen.line([(hand[0] - 32, hand[1] - 52 + k * 11), (hand[0] + 32, hand[1] - 52 + k * 11)], 2, "#999999")
    return paint



# ================================================================== SEA: ocean texture, foam, wake
import numpy as np
import cv2
from PIL import Image
from rc.world import Quad, Tex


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


# ------------------------------------------------------------------ ground-level sets so the cast can stand in them
def fort_deck_set(W, x, z, flag_up=True):
    """the fort's deck at ground level: steel plates, railings with posts, cabin and mast at the left end, clutter. Open sea behind. 20 x 10 m, front +z."""
    def plates(p, w, h):
        p.rect(0, 0, w, h, "#6e7782", 1.0)
        for i in range(1, 6):
            p.line([(w * i / 6, 0), (w * i / 6, h)], 2, "#4d5560")
        for j in range(1, 6):
            p.line([(0, h * j / 6), (w, h * j / 6)], 2, "#4d5560")
        for i in range(6):
            for j in range(6):
                for dx_, dy_ in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
                    p.circle(w * (i + dx_) / 6, h * (j + dy_) / 6, 3, "#8a929c", 0.0)
        for k in range(5):
            p.rect(w * (0.1 + k * 0.2), h * 0.5, w * 0.06, h * 0.012, "#8a4a30", 0.0)
    kit.path(W, (x, z - 9.0), (x, z + 9.0), width=20.0, kind="slabs", color="#68717c")
    kit.path(W, (x, z - 8.0), (x, z + 8.0), width=19.0, kind="slabs", color="#707a86", seed=9)
    def cabin_front(p, w, h):
        p.rect(0, 0, w, h, "#cfc8b4", 1.0)
        p.rect(0, 0, w, h * 0.14, "#8a3a2a", 1.0)
        p.text(w / 2, h * 0.50, "SEALAND", 15, fill="#1f2a44", ink=0.0)
        p.rect(w * 0.08, h * 0.64, w * 0.16, h * 0.26, "#2b3138", 0.7, r=2)
        p.rect(w * 0.42, h * 0.58, w * 0.18, h * 0.42, "#4a3a2a", 1.0, r=3)
        p.rect(w * 0.76, h * 0.64, w * 0.16, h * 0.26, "#2b3138", 0.7, r=2)
        p.rect(0, h * 0.9, w, h * 0.1, "#8a4a30", 0.3)
    CX = -6.8
    parts = [
        # perimeter railing: posts + two bars, open at the front so the camera can see the cast
        dict(b=(0, 0.0, -5.0, 20.0, 0.06, 0.06), color="#c9ced6", kind="metal", collide=False),
        dict(b=(0, 0.55, -5.0, 20.0, 0.06, 0.06), color="#c9ced6", kind="metal", collide=False),
        dict(b=(0, 1.05, -5.0, 20.0, 0.06, 0.06), color="#c9ced6", kind="metal", collide=False),
        dict(b=(-10.0, 0.55, 0.0, 0.06, 0.06, 10.0), color="#c9ced6", kind="metal", collide=False),
        dict(b=(10.0, 0.55, 0.0, 0.06, 0.06, 10.0), color="#c9ced6", kind="metal", collide=False),
        dict(b=(-10.0, 1.05, 0.0, 0.06, 0.06, 10.0), color="#c9ced6", kind="metal", collide=False),
        dict(b=(10.0, 1.05, 0.0, 0.06, 0.06, 10.0), color="#c9ced6", kind="metal", collide=False),
        # cabin at the left end
        dict(b=(CX, 0.0, -3.0, 5.4, 3.0, 3.0), color="#cfc8b4", kind="plaster", front=cabin_front),
        dict(b=(CX, 3.0, -3.0, 5.8, 0.3, 3.4), color="#8a3a2a", kind="metal"),
        dict(b=(CX + 4.2, 0.0, -3.6, 2.4, 2.2, 2.4), color="#b8a574", kind="plaster"),
        dict(b=(CX + 4.2, 2.2, -3.6, 2.7, 0.28, 2.7), color="#5a4a38", kind="metal"),
        # radio mast with a red light, on the cabin roof
        dict(b=(CX - 1.8, 3.3, -3.0, 0.24, 7.0, 0.24), color="#8d939c", kind="metal"),
        dict(b=(CX - 1.8, 10.3, -3.0, 0.4, 0.4, 0.4), color="#ff4a3a", kind="flat", glow=0.9),
        dict(b=(CX - 1.8, 8.4, -3.0, 2.2, 0.07, 0.07), color="#8d939c", kind="metal", collide=False),
        dict(b=(CX - 1.8, 6.6, -3.0, 1.5, 0.07, 0.07), color="#8d939c", kind="metal", collide=False),
        # old gun mount, front-left, and clutter: crates, barrels, bollards, rope coil
        dict(b=(-8.6, 0.0, 3.6, 1.6, 0.8, 1.6), color="#5a6270", kind="metal"),
        dict(b=(-7.9, 0.8, 3.6, 2.2, 0.2, 0.2), color="#2a2f38", kind="metal", ry=-18),
        dict(b=(5.8, 0.0, -3.4, 1.2, 0.9, 1.2), color="#8a6a42", kind="wood"),
        dict(b=(6.6, 0.0, -2.6, 0.9, 0.7, 0.9), color="#9a7a4a", kind="wood", ry=20),
        dict(b=(6.2, 0.9, -3.4, 0.8, 0.6, 0.8), color="#7a5a34", kind="wood", ry=-12),
        dict(b=(8.2, 0.0, -3.8, 0.7, 1.0, 0.7), color="#3a5a8a", kind="metal"),
        dict(b=(8.9, 0.0, -3.2, 0.7, 1.0, 0.7), color="#8a3a2a", kind="metal"),
        dict(b=(9.2, 0.0, 3.8, 0.4, 0.5, 0.4), color="#3a3f48", kind="metal"),
        dict(b=(-3.6, 0.0, 4.2, 0.4, 0.5, 0.4), color="#3a3f48", kind="metal"),
        dict(b=(4.2, 0.0, 4.4, 1.0, 0.25, 1.0), color="#a78c5a", kind="wood", ry=15),
    ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    for px in range(-10, 11, 2):
        kit.box(W, x + px, 0.0, z - 5.0, 0.07, 1.05, 0.07, color="#c9ced6", kind="metal", collide=False)
    for pz in range(-4, 5, 2):
        kit.box(W, x - 10.0, 0.0, z + pz, 0.07, 1.05, 0.07, color="#c9ced6", kind="metal", collide=False)
        kit.box(W, x + 10.0, 0.0, z + pz, 0.07, 1.05, 0.07, color="#c9ced6", kind="metal", collide=False)
    # a life ring on the cabin wall
    def ring(p, w, h):
        p.circle(w / 2, h / 2, w * 0.46, "#f4f1ea", 1.0)
        for k in range(4):
            a_ = k * 1.5708
            p.circle(w / 2 + math.cos(a_) * w * 0.3, h / 2 + math.sin(a_) * h * 0.3, w * 0.13, "#d8262c", 0.0)
        p.circle(w / 2, h / 2, w * 0.2, "#6e7782", 1.0)
    kit.card(W, (x + CX + 2.0, 1.2, z - 1.4), (0.8, 0.8), ring, name="life_ring", shadow=False)
    return (x, 0.0, z)


def boat_deck_set(W, x, z):
    """a low boat deck at ground level: planks, hull sides, cabin at the back, crane, red buoy on deck. 12 x 5 m, front +z."""
    kit.path(W, (x, z - 7.0), (x, z + 7.0), width=13.0, kind="planks", color="#9a6e44")
    parts = [
        dict(b=(0, 0.0, 2.5, 12.0, 0.9, 0.3), color="#27384f", kind="metal"),
        dict(b=(0, 0.0, -2.5, 12.0, 0.9, 0.3), color="#27384f", kind="metal"),
        dict(b=(-6.0, 0.0, 0.0, 0.3, 0.9, 5.3), color="#27384f", kind="metal"),
        dict(b=(2.5, 0.0, -1.2, 3.8, 2.4, 2.4), color="#f4f1ea", kind="plaster"),
        dict(b=(2.5, 2.4, -1.2, 4.0, 0.25, 2.6), color="#c9362b", kind="metal"),
        dict(b=(3.0, 2.65, -1.2, 0.8, 1.3, 0.8), color="#2a2f38", kind="metal"),
        dict(b=(-4.6, 0.0, -1.2, 0.3, 3.8, 0.3), color="#e0a22b", kind="metal"),
        dict(b=(-3.4, 3.6, -1.2, 2.8, 0.22, 0.22), color="#e0a22b", kind="metal"),
    ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    return (x, 0.0, z)


OBJECTS = {
    "sea_fort": lambda W, x, z: sea_fort(W, x, z),
    "patrol_boat": lambda W, x, z: patrol_boat(W, x, z),
    "buoy": lambda W, x, z: buoy(W, x, z),
    "limit_line": lambda W, x, z: limit_line(W, x, z),
    "map_board": lambda W, x, z: map_board(W, x, z),
    "courtroom": lambda W, x, z: courtroom(W, x, z),
    "garden_wall_house": lambda W, x, z: garden_wall_house(W, x, z),
    "radio_set": lambda W, x, z: radio_set(W, x, z),
    "flag_pole": lambda W, x, z: sealand_flag_pole(W, x, z),
}

# gallery framing per object: look point (relative), distance (m), yaw, camera height, fov
CAM = {
    "sea_fort": {"look": (0, 7.5, 0), "dist": 80, "yaw": -12, "height": 11.0},
    "patrol_boat": {"look": (0, 2.0, 0), "dist": 30, "yaw": -20, "height": 3.5},
    "buoy": {"look": (0, 1.8, 0), "dist": 7, "yaw": -20, "height": 1.8},
    "limit_line": {"look": (0, 2.0, 0), "dist": 22, "yaw": -35, "height": 2.4},
    "map_board": {"look": (0, 1.6, 0), "dist": 7, "yaw": -8, "height": 1.7},
    "courtroom": {"look": (0, 1.6, -2), "dist": 27, "yaw": -12, "height": 2.6},
    "garden_wall_house": {"look": (0, 1.4, 0), "dist": 17, "yaw": -28, "height": 3.0},
    "radio_set": {"look": (0, 1.1, 0), "dist": 4.5, "yaw": -18, "height": 1.2},
    "flag_pole": {"look": (1.5, 3.0, 0), "dist": 14, "yaw": -15, "height": 2.4},
}
