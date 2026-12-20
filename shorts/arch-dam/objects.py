"""Objects for 'The Wall That Pushes Sideways' (arch dam). Real 3D canyon + arch/straight/weak dams, plan-view force boards, wrestler and squeeze cards."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc.api import *
from rc import scenery as sc

INK, RED, ORANGE, GREEN, WATER = "#1d2230", "#e03a3a", "#f2a21c", "#2fa86a", "#3a8fd4"
R, HALF, N = 13.0, 50.0, 13


def sign_paint(text, bg=RED, fg="#ffffff", size=0.5):
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=6)
        p.text(w / 2, h / 2, text, h * size, fill=fg, ink=0.0)
    return paint


def _arrow(p, x0, y0, x1, y1, col, wd):
    p.line([(x0, y0), (x1, y1)], wd, col)
    a = math.atan2(y1 - y0, x1 - x0)
    s = wd * 2.4
    p.shape([(x1 + math.cos(a) * s, y1 + math.sin(a) * s),
             (x1 + math.cos(a + 2.5) * s, y1 + math.sin(a + 2.5) * s),
             (x1 + math.cos(a - 2.5) * s, y1 + math.sin(a - 2.5) * s)], col)


def plan_paint(mode):
    """top view. water at top, dam bulging toward the water, rock walls left/right, downstream at the bottom"""
    def paint(p, w, h):
        p.rect(0, 0, w, h, "#c8b48c", 1.0)
        wl, wr = 0.22 * w, 0.78 * w
        p.rect(0, 0, wl, h, "#8b6b4b", 1.0)
        p.rect(wr, 0, w - wr, h, "#8b6b4b", 1.0)
        for k in range(8):
            p.line([(0.02 * w, h * (0.05 + 0.12 * k)), (0.16 * w, h * (0.1 + 0.12 * k))], 2, "#6d5238")
            p.line([(0.84 * w, h * (0.05 + 0.12 * k)), (0.98 * w, h * (0.1 + 0.12 * k))], 2, "#6d5238")
        cx, cy, rr = 0.5 * w, 0.95 * h, 0.36 * w
        if mode == "straight":
            yb = 0.68 * h
            p.rect(wl, 0, wr - wl, yb, WATER, 0.0)
            p.rect(wl, yb, wr - wl, 0.12 * h, "#cfcfc8", 1.0)
            for k in range(6):
                x = wl + (wr - wl) * (0.12 + 0.15 * k)
                _arrow(p, x, yb - 0.2 * h, x, yb - 0.01 * h, RED, 8)
                _arrow(p, x, yb + 0.2 * h, x, yb + 0.14 * h, "#7a7a7a", 6)
            p.text(0.5 * w, 0.74 * h, "THICK, HEAVY WALL", h * 0.04, fill="#1d2230", ink=0.0)
            p.text(0.5 * w, 0.96 * h, "ONLY WEIGHT HOLDS IT", h * 0.036, fill="#7a2a2a", ink=0.0)
            p.text(0.5 * w, 0.06 * h, "LAKE", h * 0.06, fill="#e8f6ff", ink=0.0)
            return
        pts = []
        for i in range(41):
            th = math.radians(-HALF + 2 * HALF * i / 40)
            pts.append((cx + rr * math.sin(th), cy - rr * math.cos(th)))
        p.rect(wl, 0, wr - wl, cy - rr * math.cos(math.radians(HALF)) + 0.02 * h, WATER, 0.0)
        p.shape([(wl, 0), (wr, 0)] + list(reversed(pts)), WATER)                      # lake fills down to the arc
        p.line(pts, 0.04 * w, "#cfcfc8")
        p.text(0.5 * w, 0.06 * h, "LAKE", h * 0.06, fill="#e8f6ff", ink=0.0)
        for deg in (-36, -18, 0, 18, 36):
            th = math.radians(deg)
            ax, ay = cx + rr * math.sin(th), cy - rr * math.cos(th)
            _arrow(p, ax + 0.14 * w * math.sin(th), ay - 0.14 * w * math.cos(th), ax, ay, RED, 8)
        if mode == "arch":
            for deg in (-44, -26, 26, 44):
                th = math.radians(deg)
                ax, ay = cx + rr * math.sin(th), cy - rr * math.cos(th)
                d = 1 if deg > 0 else -1
                _arrow(p, ax, ay, ax + d * 0.07 * w * math.cos(th), ay + d * 0.07 * w * math.sin(th), ORANGE, 9)
            for sx, d in ((wl, 1), (wr, -1)):
                _arrow(p, sx - d * 0.12 * w, 0.62 * h, sx - d * 0.02 * w, 0.72 * h, GREEN, 9)
            p.text(0.5 * w, 0.92 * h, "FORCE FLOWS SIDEWAYS INTO ROCK", h * 0.03, fill="#1d2230", ink=0.0)
            p.text(0.1 * w, 0.5 * h, "ROCK", h * 0.045, fill="#f0e0c8", ink=0.0)
            p.text(0.9 * w, 0.5 * h, "ROCK", h * 0.045, fill="#f0e0c8", ink=0.0)
        else:
            for sx, d in ((wl, 1), (wr, -1)):
                for k in range(9):                                                   # crumbling wall
                    p.circle(sx - d * (0.01 + 0.012 * (k % 4)) * w - d * 0.02 * w, h * (0.58 + 0.04 * k), 0.012 * w, "#c8b48c", 0.0)
                p.line([(sx - d * 0.05 * w, 0.55 * h), (sx - d * 0.02 * w, 0.68 * h), (sx - d * 0.06 * w, 0.8 * h)], 5, "#3b2a1a")
            for deg in (-44, 44):
                th = math.radians(deg)
                ax, ay = cx + rr * math.sin(th), cy - rr * math.cos(th)
                d = 1 if deg > 0 else -1
                _arrow(p, ax, ay, ax + d * 0.08 * w, ay + d * 0.04 * w, ORANGE, 9)
            p.text(0.5 * w, 0.92 * h, "WEAK ROCK: NO SUPPORT", h * 0.034, fill="#7a2a2a", ink=0.0)
    return paint


def wrestlers_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#2a3a55", 1.0, r=10)
    sh = math.sin(t * 9) * 0.012 * w
    for sgn, cx, col in ((1, 0.3 * w, "#d8704a"), (-1, 0.7 * w, "#4a8ad8")):
        p.circle(cx + sh * sgn, 0.3 * h, 0.07 * w, "#e0b080", 1.0)
        p.rect(cx - 0.07 * w + sh * sgn, 0.38 * h, 0.14 * w, 0.28 * h, col, 1.0, r=10)
        p.rect(cx - 0.07 * w, 0.64 * h, 0.06 * w, 0.26 * h, "#222a38", 1.0, r=6)
        p.rect(cx + 0.01 * w, 0.64 * h, 0.06 * w, 0.26 * h, "#222a38", 1.0, r=6)
        p.line([(cx + sgn * 0.06 * w, 0.46 * h), (0.5 * w, 0.5 * h)], 12, "#e0b080")
    p.circle(0.5 * w, 0.5 * h, 0.03 * w, "#fff2a8", 1.0)
    p.text(0.5 * w, 0.08 * h, "FORCE vs FORCE: NOBODY MOVES", h * 0.06, fill="#ffffff", ink=0.0)


def squeeze_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#1c2a3a", 1.0, r=10)
    pulse = 0.01 * math.sin(t * 6) * w
    for k in range(7):
        x = 0.2 * w + k * 0.085 * w
        p.rect(x, 0.4 * h, 0.08 * w, 0.2 * h, "#cfcfc8", 1.0, r=3)
    _arrow(p, 0.02 * w + pulse, 0.5 * h, 0.17 * w + pulse, 0.5 * h, ORANGE, 14)
    _arrow(p, 0.98 * w - pulse, 0.5 * h, 0.83 * w - pulse, 0.5 * h, ORANGE, 14)
    p.text(0.5 * w, 0.2 * h, "CONCRETE GETS SQUEEZED TOGETHER", h * 0.06, fill="#ffe0a8", ink=0.0)
    p.text(0.5 * w, 0.8 * h, "SQUEEZED = STRONGER", h * 0.07, fill="#bfffd8", ink=0.0)


def dam_canyon(W, x, z, kind="arch"):
    """real 3D canyon. upstream = -z (the lake), downstream = +z. kind: arch | straight | weak"""
    parts = []
    for s in (-1, 1):
        rock = "#8b6b4b" if kind != "weak" else "#a58a6a"
        parts.append(dict(b=(s * 13.5, 0, -2, 9.0, 14, 34), color=rock, kind="plaster"))
        parts.append(dict(b=(s * 19.0, 0, -4, 6.0, 22, 38), color="#7a5c3e", kind="plaster"))
        parts.append(dict(b=(s * 10.4, 0, -6, 2.6, 8.5, 12), color="#9a7a58", kind="plaster"))
        if kind == "weak":
            for k in range(5):
                parts.append(dict(b=(s * (9.6 + 0.4 * k), 0, 1.0 + 2.0 * k, 0.9, 0.9, 0.9), color="#b09870", kind="plaster"))
    parts.append(dict(b=(0, 0, -11, 18, 6.2, 20), color=WATER, kind="flat"))
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    if kind == "straight":
        sc.assemble(W, [dict(b=(0, 0, 3.0, 18.2, 8.0, 7.0), color="#cfcfc8", kind="plaster"),
                        dict(b=(0, 8.0, 3.0, 18.2, 0.3, 7.0), color="#b0b0a8", kind="plaster"),
                        dict(b=(0, 0, -5.5, 18, 6.2, 5.0), color=WATER, kind="flat")], x, z, 0.0, 1.0)
        return
    for i in range(N):
        th = -HALF + 2 * HALF * i / (N - 1)
        px = R * math.sin(math.radians(th))
        pz = R - R * math.cos(math.radians(th))
        seg = [dict(b=(0, 0, 0, 2.4, 8.0, 1.5), color="#cfcfc8", kind="plaster"),
               dict(b=(0, 8.0, 0, 2.4, 0.3, 1.9), color="#b0b0a8", kind="plaster"),
               dict(b=(0, 0, -1.6, 2.5, 6.2, 1.8), color=WATER, kind="flat")]
        sc.assemble(W, seg, x + px, z + pz, -th, 1.0)
    kit.panel(W, (x, 0.03, z + 9.0), (18, 12), lambda p, w, h: p.rect(0, 0, w, h, "#a89070", 0.0), axis="h", name="dry_bed")


def plan_board(W, x, z, mode="arch"):
    kit.panel(W, (x, 0.05, z), (14, 9), plan_paint(mode), axis="h", name="plan_" + mode)


def wrestlers(W, x, z):
    kit.card(W, (x, 0.0, z), (3.4, 2.6), wrestlers_paint, anim=True, shadow=False, haze=False, name="wrestlers")


def squeeze(W, x, z):
    kit.card(W, (x, 0.0, z), (3.6, 2.2), squeeze_paint, anim=True, shadow=False, haze=False, name="squeeze")


OBJECTS = {"dam_arch": lambda W, x, z: dam_canyon(W, x, z, "arch"),
           "dam_straight": lambda W, x, z: dam_canyon(W, x, z, "straight"),
           "dam_weak": lambda W, x, z: dam_canyon(W, x, z, "weak"),
           "plan_arch": lambda W, x, z: plan_board(W, x, z, "arch"),
           "plan_straight": lambda W, x, z: plan_board(W, x, z, "straight"),
           "plan_weak": lambda W, x, z: plan_board(W, x, z, "weak"),
           "wrestlers": wrestlers, "squeeze": squeeze}
CAM = {"dam_arch": {"look": (0, 4, 0), "dist": 34, "yaw": 20, "height": 12},
       "dam_straight": {"look": (0, 4, 0), "dist": 34, "yaw": 20, "height": 12},
       "dam_weak": {"look": (0, 4, 0), "dist": 34, "yaw": 20, "height": 12},
       "plan_arch": {"look": (0, 0, 0), "dist": 3, "yaw": 0, "height": 15},
       "plan_straight": {"look": (0, 0, 0), "dist": 3, "yaw": 0, "height": 15},
       "plan_weak": {"look": (0, 0, 0), "dist": 3, "yaw": 0, "height": 15},
       "wrestlers": {"look": (0, 1.3, 0), "dist": 7, "yaw": 0, "height": 1.3},
       "squeeze": {"look": (0, 1.1, 0), "dist": 7, "yaw": 0, "height": 1.1}}
