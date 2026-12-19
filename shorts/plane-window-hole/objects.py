"""Objects for 'The Tiny Hole In Every Plane Window' (breather hole). Fictional airline SKYWAYS.
Hero: window wall with the hole, animated cutaways (normal / outer pane cracked), fuselage cabin, jet, cricket bench, fogged window."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc.api import *
from rc import scenery as sc

INK, CREAM, SKY, RED, GREEN, TEAL, GOLD = "#1d2230", "#f2ecdc", "#8fc7ee", "#d23a3a", "#2fa86a", "#2aa7a0", "#e8b92e"


# ------------------------------------------------------------------ painters
def sign_paint(text, bg=RED, fg="#ffffff", size=0.5):
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=6)
        p.text(w / 2, h / 2, text, h * size, fill=fg, ink=0.0)
    return paint


def window_view(p, w, h, hole=True, fog=0.0, t=0.0):
    """oval cabin window seen from the seat: sky, cloud, frame, tiny hole at the bottom of the middle pane"""
    p.rect(0, 0, w, h, "#d9d2c0", 1.0, r=w * 0.1)                                  # sidewall
    p.rect(w * 0.12, h * 0.1, w * 0.76, h * 0.8, "#b9b1a0", 1.0, r=w * 0.34)       # frame ring
    p.rect(w * 0.18, h * 0.15, w * 0.64, h * 0.7, SKY, 1.0, r=w * 0.3)             # glass = sky
    p.rect(w * 0.2, h * 0.6, w * 0.6, h * 0.22, "#eaf4fb", 0.0, r=w * 0.1)          # cloud deck
    p.circle(w * 0.62, h * 0.32, w * 0.07, "#fff6c8", 0.0)                          # sun
    if fog > 0:
        p.rect(w * 0.18, h * 0.15, w * 0.64, h * 0.7, "#dfe9ee", 0.0, r=w * 0.3)
    if hole:
        p.circle(w * 0.5, h * 0.78, w * 0.022, "#10151f", 1.0)
        p.circle(w * 0.5, h * 0.78, w * 0.008, "#8a96a4", 0.0)


def cutaway_paint(mode="normal"):
    """side-view cutaway: OUTSIDE (left)  | outer pane | gap | middle pane (hole) | gap | inner pane |  CABIN (right)"""
    def paint(p, w, h, t=0.0):
        p.rect(0, 0, w, h, "#0f2233", 1.0, r=10)
        p.rect(0, h * 0.1, w * 0.2, h * 0.8, "#1c3f5e", 0.0)                         # outside, thin air
        p.rect(w * 0.64, h * 0.1, w * 0.36, h * 0.8, "#274a38", 0.0)                 # cabin air
        px = [w * 0.26, w * 0.43, w * 0.58]
        cols = ["#9fd6ff", "#c9e8ff", "#e6f4ff"]
        names = ["OUTER", "MIDDLE", "INNER"]
        for i in range(3):
            p.rect(px[i], h * 0.12, w * 0.055, h * 0.76, cols[i], 1.0, r=4)
            p.text(px[i] + w * 0.027, h * 0.07, names[i], h * 0.035, fill="#ffffff", ink=0.0)
        hole_y = h * 0.8
        p.rect(px[1] + w * 0.012, hole_y - h * 0.018, w * 0.032, h * 0.036, "#0f2233", 0.0)      # hole in the middle pane
        # cabin air leaking through the inner gap and the hole (animated dashes)
        for k in range(6):
            u = (t * 0.55 + k / 6.0) % 1.0
            x = w * (0.98 - 0.5 * u)
            p.rect(x, hole_y - h * 0.008, w * 0.035, h * 0.016, "#bfffd8", 0.0, r=3)
        if mode == "normal":
            for k in range(5):                                                       # outer pane carries the push
                y = h * (0.2 + 0.13 * k)
                p.line([(w * 0.41, y), (w * 0.29, y)], 5, RED)
                p.shape([(w * 0.27, y), (w * 0.31, y - h * 0.018), (w * 0.31, y + h * 0.018)], RED)
            p.text(w * 0.5, h * 0.95, "OUTER PANE TAKES ALL THE PUSH", h * 0.04, fill="#ffd0c8", ink=0.0)
            p.text(w * 0.43 + w * 0.027, h * 0.55, "RESTING", h * 0.032, fill=GREEN, ink=0.0)
        else:
            p.line([(px[0] + w * 0.01, h * 0.25), (px[0] + w * 0.04, h * 0.45), (px[0] + w * 0.015, h * 0.62), (px[0] + w * 0.045, h * 0.8)], 4, "#ffffff")
            for k in range(5):
                y = h * (0.2 + 0.13 * k)
                p.line([(w * 0.58, y), (w * 0.49, y)], 5, GOLD)
                p.shape([(w * 0.47, y), (w * 0.51, y - h * 0.018), (w * 0.51, y + h * 0.018)], GOLD)
            p.text(w * 0.5, h * 0.95, "OUTER CRACKED, MIDDLE HOLDS", h * 0.04, fill="#ffe9a8", ink=0.0)
        p.text(w * 0.1, h * 0.93, "OUTSIDE", h * 0.035, fill="#9fd6ff", ink=0.0)
        p.text(w * 0.82, h * 0.93, "CABIN", h * 0.035, fill="#bfffd8", ink=0.0)
    return paint


def pressure_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#10202e", 1.0, r=10)
    p.rect(w * 0.5, h * 0.06, w * 0.06, h * 0.88, "#cfe6f2", 1.0, r=4)              # the window pane
    for k in range(7):
        y = h * (0.14 + 0.12 * k)
        off = 0.012 * math.sin(t * 6 + k)
        p.line([(w * 0.42 + w * off, y), (w * 0.12, y)], 6, RED)                    # cabin push (strong)
        p.shape([(w * 0.1, y), (w * 0.18, y - h * 0.025), (w * 0.18, y + h * 0.025)], RED)
        p.line([(w * 0.62, y), (w * 0.7, y)], 2, "#7fb0d0")                         # outside (weak)
    p.text(w * 0.25, h * 0.04, "CABIN AIR", h * 0.04, fill="#ffd0c8", ink=0.0)
    p.text(w * 0.78, h * 0.04, "THIN AIR", h * 0.04, fill="#9fd6ff", ink=0.0)


def fuselage_front(p, w, h):
    p.rect(0, 0, w, h, "#f4f6f8", 1.0, r=h * 0.4)
    p.rect(0, h * 0.62, w, h * 0.1, "#1f6a8a", 0.0)                                  # cheat line
    for i in range(30):
        p.rect(w * (0.12 + 0.027 * i), h * 0.32, w * 0.012, h * 0.1, "#27323f", 1.0, r=3)
    p.text(w * 0.5, h * 0.2, "S K Y W A Y S", h * 0.1, fill="#1f6a8a", ink=0.0)


def batsman_paint(padded=True, batting=True):
    def paint(p, w, h, t=0.0):
        p.circle(w * 0.5, h * 0.16, w * 0.14, "#e0b080", 1.0)                         # head
        p.rect(w * 0.34, h * 0.06, w * 0.32, h * 0.08, "#2a5aa8", 1.0, r=8)            # helmet
        p.rect(w * 0.3, h * 0.3, w * 0.4, h * 0.34, "#f6f6f0", 1.0, r=10)              # shirt
        p.rect(w * 0.32, h * 0.62, w * 0.36, h * 0.12, "#f6f6f0", 1.0, r=6)            # trousers
        if padded:
            p.rect(w * 0.32, h * 0.72, w * 0.14, h * 0.24, "#fffdf4", 1.0, r=6)       # pads
            p.rect(w * 0.54, h * 0.72, w * 0.14, h * 0.24, "#fffdf4", 1.0, r=6)
            p.line([(w * 0.35, h * 0.78), (w * 0.43, h * 0.78)], 2, INK)
        if batting:
            sw = math.sin(t * 5) * 0.12
            p.line([(w * 0.7, h * 0.4), (w * (0.88 + sw), h * 0.66)], 9, "#c89a52")     # bat
    return paint


# ------------------------------------------------------------------ objects
def window_wall(W, x, z, ry=0.0):
    """HERO: cabin sidewall with the oval window, the tiny hole, a shade and a label"""
    parts = [dict(b=(0, 0.0, 0, 2.6, 3.0, 0.18), color="#d9d2c0", kind="plaster"),
             
             dict(b=(0, 0.0, 0.0, 2.8, 0.18, 0.3), color="#8d8672", kind="plaster"),
             dict(b=(0.0, 0.0, 0.0, 0.1, 0.1, 0.1), color="#d9d2c0", kind="plaster")]     # shade pulled half down
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x, 0.62, z + 0.3), (1.4, 1.75), lambda p, w, h, t: window_view(p, w, h), anim=True, shadow=False, haze=False, name="win_view")
    kit.panel(W, (x, 2.75, z + 0.1), (1.6, 0.3), sign_paint("BREATHER HOLE", "#1f6a80", "#e0f4ff", 0.5), name="hole_label")


def jet(W, x, z, ry=0.0, s=1.0):
    parts = [dict(b=(0, 3.0, 0, 37.0, 4.0, 4.0), color="#f4f6f8", kind="plaster", front=fuselage_front),
             dict(b=(-1.0, 3.4, 0, 6.0, 0.4, 36.0), color="#cfd6dd", kind="metal"),                  # wings
             dict(b=(-17.0, 6.0, 0, 5.0, 5.0, 0.4), color="#1f6a8a", kind="metal"),                  # tail fin
             dict(b=(-17.0, 4.2, 0, 4.0, 0.3, 12.0), color="#cfd6dd", kind="metal"),                 # tailplane
             dict(b=(1.5, 2.2, 7.0, 3.6, 1.6, 1.6), color="#9aa6b2", kind="metal"),                   # engines
             dict(b=(1.5, 2.2, -7.0, 3.6, 1.6, 1.6), color="#9aa6b2", kind="metal")]
    sc.assemble(W, parts, x, z, ry, s)



def _airflow(p, w, h, t=0.0):
    """dashes moving from the cabin (right) under the inner pane, through the hole (left)"""
    for k in range(8):
        u = (t * 0.45 + k / 8.0) % 1.0
        x = w * (0.98 - 0.96 * u)
        p.rect(x, h * 0.34, w * 0.07, h * 0.3, "#9dffc8", 0.0, r=6)


def _gapdots(p, w, h, t=0.0):
    for i in range(3):
        for j in range(9):
            on = (math.sin(t * 4 + i * 1.7 + j * 0.9) > 0.3)
            if on:
                p.circle(w * (0.25 + 0.25 * i), h * (0.06 + 0.11 * j), w * 0.022, "#bfffd8", 0.0)


def _arrows(color, n=5, length=0.8, direction=-1, thick=7):
    def paint(p, w, h, t=0.0):
        for k in range(n):
            y = h * (0.1 + 0.8 * k / max(1, n - 1))
            off = 0.03 * math.sin(t * 5 + k) * w
            x0, x1 = (w * 0.95, w * (0.95 - length)) if direction < 0 else (w * 0.05, w * (0.05 + length))
            p.line([(x0 + off, y), (x1 + off, y)], thick, color)
            tip = x1 + off
            d = -1 if direction < 0 else 1
            p.shape([(tip, y), (tip - d * w * 0.1, y - h * 0.045), (tip - d * w * 0.1, y + h * 0.045)], color)
    return paint


def _crack(p, w, h, t=0.0):
    p.line([(w * 0.3, h * 0.02), (w * 0.7, h * 0.22), (w * 0.35, h * 0.42), (w * 0.72, h * 0.64), (w * 0.4, h * 0.98)], 7, "#ffffff")
    p.line([(w * 0.7, h * 0.22), (w * 0.95, h * 0.3)], 4, "#ffffff")
    p.line([(w * 0.35, h * 0.42), (w * 0.05, h * 0.5)], 4, "#ffffff")


def cutaway3d(W, x, z, fail=False):
    """REAL cross-section: outer / middle (with a real gap = the breather hole) / inner pane. Outside = -x, cabin = +x."""
    outer_c = "#8fb4d4" if fail else "#6fc0f5"
    parts = [dict(b=(-1.6, 0.0, 0, 1.8, 0.35, 1.6), color="#1c3f5e", kind="flat"),
             dict(b=(0.9, 0.0, 0, 1.8, 0.35, 1.6), color="#2d6a50", kind="flat"),
             dict(b=(-0.3, 0.0, 0, 0.9, 0.35, 1.6), color="#2a3340", kind="metal"),
             dict(b=(0.0, 0.35, -0.82, 3.6, 2.7, 0.06), color="#0d1a28", kind="flat"),
             dict(b=(-0.6, 0.35, 0, 0.14, 2.65, 1.4), color=outer_c, kind="flat"),                      # OUTER
             dict(b=(0.0, 0.35, 0, 0.14, 0.22, 1.4), color="#bfe6ff", kind="flat"),                      # MIDDLE (lower piece)
             dict(b=(0.0, 0.77, 0, 0.14, 2.23, 1.4), color="#bfe6ff", kind="flat"),                      # MIDDLE (upper piece) -> gap = the hole
             dict(b=(0.6, 0.95, 0, 0.14, 2.05, 1.4), color="#eaf6ff", kind="flat")]                      # INNER (open below)
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    zf = z + 0.9
    for dx, name, col in ((-0.7, "OUTER", "#2a7fc0"), (0.0, "MIDDLE", "#c99a10"), (0.7, "INNER", "#2f9a62")):
        kit.panel(W, (x + dx, 3.35, zf), (0.5, 0.26), sign_paint(name, col, "#ffffff", 0.5), name="lbl_" + name)
    kit.panel(W, (x - 1.5, 0.55, zf), (0.9, 0.26), sign_paint("OUTSIDE", "#1c5a8a", "#cfeaff", 0.5), name="lbl_out")
    kit.panel(W, (x + 1.5, 0.55, zf), (0.9, 0.26), sign_paint("CABIN", "#2d7a58", "#d8ffe8", 0.5), name="lbl_cab")
    kit.card(W, (x + 0.55, 0.5, zf), (1.9, 0.44), _airflow, anim=True, shadow=False, haze=False, name="airflow")
    kit.card(W, (x - 0.32, 0.35, zf), (0.5, 2.6), _gapdots, anim=True, shadow=False, haze=False, name="gap_out")
    kit.card(W, (x + 0.3, 0.35, zf), (0.5, 2.6), _gapdots, anim=True, shadow=False, haze=False, name="gap_in")
    kit.card(W, (x + 1.15, 0.9, zf), (0.9, 2.0), _arrows("#e03a3a", 5, 0.8, -1, 8), anim=True, shadow=False, haze=False, name="cabin_push")
    kit.card(W, (x - 1.4, 0.9, zf), (0.8, 2.0), _arrows("#7fb0d0", 3, 0.35, -1, 3), anim=True, shadow=False, haze=False, name="thin_air")
    if not fail:
        kit.card(W, (x - 1.0, 0.9, zf), (0.8, 2.0), _arrows("#ff5a3c", 4, 0.8, -1, 10), anim=True, shadow=False, haze=False, name="outer_load")
    else:
        kit.card(W, (x - 0.6, 0.35, zf), (0.14, 2.65), _crack, anim=False, shadow=False, haze=False, name="crack")
        kit.card(W, (x - 0.48, 1.0, zf), (0.6, 1.8), _arrows("#f2b21c", 4, 0.8, -1, 8), anim=True, shadow=False, haze=False, name="middle_load")


def seat_window(W, x, z):
    """cabin sidewall with the oval window and a seat-side look: cream wall, overhead bin, window card with the tiny hole"""
    parts = [dict(b=(0, 0.0, 0, 3.4, 2.9, 0.2), color="#e2dac6", kind="plaster"),
             dict(b=(0, 2.45, 0.35, 3.4, 0.45, 0.6), color="#cdc4ae", kind="plaster"),
             dict(b=(0, 0.0, 0.25, 3.4, 0.35, 0.5), color="#6a7280", kind="flat"),
             dict(b=(-1.25, 0.0, 0.8, 0.9, 1.2, 0.35), color="#2f5fa8", kind="flat"),
             dict(b=(-1.25, 0.0, 0.45, 0.9, 0.55, 0.7), color="#2a5090", kind="flat"),
             dict(b=(1.3, 0.0, 0.8, 0.9, 1.2, 0.35), color="#2f5fa8", kind="flat"),
             dict(b=(1.3, 0.0, 0.45, 0.9, 0.55, 0.7), color="#2a5090", kind="flat")]
    sc.assemble(W, parts, x, z, 0.0, 1.0)
    kit.card(W, (x, 0.55, z + 0.28), (1.6, 2.0), lambda p, w, h, t: window_view(p, w, h), anim=True, shadow=False, haze=False, name="seat_win")


def fog_pair(W, x, z):
    """two windows side by side on the room wall: left has no hole and fogs, right has the hole and stays clear"""
    kit.card(W, (x - 0.8, 0.55, z), (1.5, 1.9), lambda p, w, h, t: window_view(p, w, h, hole=False, fog=1.0), anim=True, shadow=False, haze=False, name="win_fogged")
    kit.card(W, (x + 0.8, 0.55, z), (1.5, 1.9), lambda p, w, h, t: window_view(p, w, h, hole=True), anim=True, shadow=False, haze=False, name="win_clear")
    kit.panel(W, (x - 0.8, 2.75, z + 0.05), (1.4, 0.3), sign_paint("NO HOLE: FOGS UP", "#8a2f2f", "#ffe0e0", 0.5), name="fog_lbl1")
    kit.panel(W, (x + 0.8, 2.75, z + 0.05), (1.4, 0.3), sign_paint("HOLE: STAYS CLEAR", "#1f7a50", "#e0ffee", 0.5), name="fog_lbl2")


def cricket_scene(W, x, z):
    parts = [dict(b=(0, 0.0, 0, 10.0, 0.05, 1.8), color="#c9ad6e", kind="flat"),
             dict(b=(1.6, 0.0, -2.4, 3.2, 0.45, 0.7), color="#6a4a2a", kind="wood"),
             dict(b=(1.6, 0.45, -2.75, 3.2, 1.3, 0.1), color="#8a6a3a", kind="wood")]
    for sx in (-4.4, 4.4):
        for dz in (-0.12, 0.0, 0.12):
            parts.append(dict(b=(sx, 0.0, dz, 0.04, 0.72, 0.04), color="#e8d8a0", kind="wood"))
    sc.assemble(W, parts, x, z, 0, 1.0)
    kit.card(W, (x - 3.4, 0.0, z + 0.4), (1.6, 2.6), batsman_paint(False, True), anim=True, name="bat_on_pitch")
    kit.card(W, (x + 1.0, 0.45, z - 2.0), (1.4, 2.2), batsman_paint(True, False), anim=True, name="bat_waiting")


OBJECTS = {"window_wall": window_wall, "cutaway3d": cutaway3d, "seat_window": seat_window, "fog_pair": fog_pair,
           "jet": jet, "cricket_scene": cricket_scene}
CAM = {"window_wall": {"look": (0, 1.5, 0.2), "dist": 7.5, "yaw": -15, "height": 1.5},
       "cutaway3d": {"look": (0, 1.6, -1.0), "dist": 9.0, "yaw": -18, "height": 1.8},
       "seat_window": {"look": (0, 1.5, 0.3), "dist": 6.5, "yaw": -10, "height": 1.5},
       "fog_pair": {"look": (0, 1.5, 0.0), "dist": 7.0, "yaw": -8, "height": 1.5},
       "jet": {"look": (0, 3.0, 0), "dist": 62.0, "yaw": -35, "height": 8.0},
       "cricket_scene": {"look": (-1.0, 1.1, -0.4), "dist": 9.0, "yaw": -18, "height": 1.6}}
