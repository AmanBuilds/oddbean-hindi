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


def cutaway_normal(W, x, z):
    kit.card(W, (x, 0.0, z + 0.1), (3.5, 3.8), cutaway_paint("normal"), anim=True, shadow=False, haze=False, name="cut_normal")


def cutaway_fail(W, x, z):
    kit.card(W, (x, 0.0, z + 0.1), (3.5, 3.8), cutaway_paint("fail"), anim=True, shadow=False, haze=False, name="cut_fail")


def pressure_card(W, x, z):
    kit.card(W, (x, 0.1, z + 0.1), (3.1, 3.4), pressure_paint, anim=True, shadow=False, haze=False, name="pressure")


def jet(W, x, z, ry=0.0, s=1.0):
    parts = [dict(b=(0, 3.0, 0, 37.0, 4.0, 4.0), color="#f4f6f8", kind="plaster", front=fuselage_front),
             dict(b=(-1.0, 3.4, 0, 6.0, 0.4, 36.0), color="#cfd6dd", kind="metal"),                  # wings
             dict(b=(-17.0, 6.0, 0, 5.0, 5.0, 0.4), color="#1f6a8a", kind="metal"),                  # tail fin
             dict(b=(-17.0, 4.2, 0, 4.0, 0.3, 12.0), color="#cfd6dd", kind="metal"),                 # tailplane
             dict(b=(1.5, 2.2, 7.0, 3.6, 1.6, 1.6), color="#9aa6b2", kind="metal"),                   # engines
             dict(b=(1.5, 2.2, -7.0, 3.6, 1.6, 1.6), color="#9aa6b2", kind="metal")]
    sc.assemble(W, parts, x, z, ry, s)


def cricket_bench(W, x, z):
    parts = [dict(b=(0, 0.0, 0, 8.0, 0.05, 1.4), color="#c2a56a", kind="flat"),                      # pitch strip
             dict(b=(-3.6, 0.0, 0, 0.05, 0.7, 0.3), color="#d8c488", kind="wood"),                   # stumps
             dict(b=(3.6, 0.0, 0, 0.05, 0.7, 0.3), color="#d8c488", kind="wood"),
             dict(b=(6.0, 0.0, -2.2, 2.6, 0.45, 0.6), color="#6a4a2a", kind="wood")]                 # pavilion bench
    sc.assemble(W, parts, x, z, 0, 1.0)
    kit.card(W, (x - 2.9, 0.0, z + 0.2), (1.1, 1.9), batsman_paint(False, True), anim=True, name="bat_on_pitch")
    kit.card(W, (x + 6.0, 0.45, z - 2.0), (1.0, 1.7), batsman_paint(True, False), anim=True, name="bat_waiting")


def fogged_window(W, x, z):
    kit.box(W, x, 1.2, z - 0.1, 1.5, 2.0, 0.06, color="#b9b1a0", kind="plaster")
    kit.card(W, (x - 0.35, 0.35, z + 0.2), (0.62, 1.7), lambda p, w, h, t: window_view(p, w, h, hole=False, fog=1.0), anim=True, shadow=False, haze=False, name="win_fogged")
    kit.card(W, (x + 0.35, 0.35, z + 0.2), (0.62, 1.7), lambda p, w, h, t: window_view(p, w, h, hole=True), anim=True, shadow=False, haze=False, name="win_clear")
    kit.panel(W, (x, 2.45, z + 0.1), (1.4, 0.3), sign_paint("NO HOLE   |   HOLE", "#1f6a80", "#e0f4ff", 0.5), name="fog_label")


OBJECTS = {"window_wall": window_wall, "cutaway_normal": cutaway_normal, "cutaway_fail": cutaway_fail,
           "pressure_card": pressure_card, "jet": jet, "cricket_bench": cricket_bench, "fogged_window": fogged_window}
CAM = {"window_wall": {"look": (0, 1.5, 0.2), "dist": 7.5, "yaw": -15, "height": 1.5},
       "cutaway_normal": {"look": (0, 1.9, 0.1), "dist": 12.0, "yaw": 0, "height": 1.9},
       "cutaway_fail": {"look": (0, 1.9, 0.1), "dist": 12.0, "yaw": 0, "height": 1.9},
       "pressure_card": {"look": (0, 1.8, 0.1), "dist": 11.0, "yaw": 0, "height": 1.8},
       "jet": {"look": (0, 3.0, 0), "dist": 62.0, "yaw": -35, "height": 8.0},
       "cricket_bench": {"look": (2.5, 0.9, -0.5), "dist": 17.0, "yaw": -20, "height": 2.5},
       "fogged_window": {"look": (0, 1.3, 0.1), "dist": 7.0, "yaw": -10, "height": 1.3}}
