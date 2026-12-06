"""Objects of 'The Prince of a Rusty Sea Fort' (Sealand, Roy Bates, 1967 to 1987). Fictional art, no real logos."""
from rc.api import *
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


# ------------------------------------------------------------------ ground-level sets so the cast can stand in them
def fort_deck_set(W, x, z, flag_up=True):
    """the fort's deck seen from close: planks at ground level, rails, cabin with SEALAND, radio mast, gun mount. 16 x 10 m, front +z."""
    kit.path(W, (x, z - 9.0), (x, z + 9.0), width=17.0, kind="planks", color="#a87a4e")
    def cabin_front(p, w, h):
        p.rect(0, 0, w, h, "#d9d2bd", 1.0)
        p.rect(0, 0, w, h * 0.14, "#8a3a2a", 1.0)
        p.text(w / 2, h * 0.52, "SEALAND", 15, fill="#1f2a44", ink=0.0)
        p.rect(w * 0.08, h * 0.66, w * 0.14, h * 0.26, "#2b3138", 0.7, r=2)
        p.rect(w * 0.40, h * 0.60, w * 0.20, h * 0.40, "#4a3a2a", 1.0, r=3)
        p.rect(w * 0.78, h * 0.66, w * 0.14, h * 0.26, "#2b3138", 0.7, r=2)
    parts = [
        dict(b=(-8.0, 0.0, 0.0, 0.08, 1.0, 10.0), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(8.0, 0.0, 0.0, 0.08, 1.0, 10.0), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(0, 0.0, -5.0, 16.0, 1.0, 0.08), color="#bfc4cc", kind="metal", collide=False),
        dict(b=(-1.0, 0.0, -3.0, 6.4, 3.0, 3.0), color="#d9d2bd", kind="plaster", front=cabin_front),
        dict(b=(-1.0, 3.0, -3.0, 6.8, 0.3, 3.4), color="#8a3a2a", kind="metal"),
        dict(b=(5.6, 0.0, -3.4, 3.0, 2.3, 2.6), color="#c9b78a", kind="plaster"),
        dict(b=(5.6, 2.3, -3.4, 3.3, 0.28, 2.9), color="#6a4a30", kind="metal"),
        dict(b=(-7.0, 0.0, -3.8, 0.28, 8.0, 0.28), color="#8d939c", kind="metal"),
        dict(b=(-7.0, 8.0, -3.8, 0.45, 0.45, 0.45), color="#ff4a3a", kind="flat", glow=0.9),
        dict(b=(-7.0, 6.2, -3.8, 2.4, 0.08, 0.08), color="#8d939c", kind="metal", collide=False),
        dict(b=(-6.6, 0.0, 3.6, 1.6, 0.8, 1.6), color="#5a6270", kind="metal"),
        dict(b=(-5.9, 0.8, 3.6, 2.2, 0.2, 0.2), color="#2a2f38", kind="metal", ry=-18),
    ]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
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
