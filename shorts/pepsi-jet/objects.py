"""Objects of 'The Man Who Ordered a Fighter Jet' (fictional brand FIZZ COLA, never a real logo)."""
from rc.api import *
from rc import scenery as sc

BLUE, RED, CREAM = "#2b5fd9", "#e2403a", "#f6efd8"


def harrier(W, x, z, ry=0.0, scale=1.0, y=0.0):
    """grey jump jet as a big inked side-view card (7.4 m x 2.7 m), FIZZ-blue tail"""
    def paint(p, w, h):
        G, D, L = "#8d96a3", "#4f5865", "#c3cad4"
        p.rect(184, 160, 30, 62, D, 0.9, r=6); p.rect(300, 160, 30, 62, D, 0.9, r=6)      # rear nozzles under the body
        p.shape([(60, 118), (250, 98), (480, 104), (650, 138), (490, 168), (250, 176), (60, 156)], G, 1.0)
        p.shape([(560, 118), (650, 138), (560, 156)], L, 1.0)
        p.shape([(76, 116), (36, 34), (118, 34), (160, 108)], BLUE, 1.0)
        p.shape([(44, 52), (118, 52), (124, 34), (36, 34)], RED, 0.8)
        p.shape([(250, 150), (150, 200), (320, 188), (380, 152)], "#7d8693", 1.0)
        p.shape([(390, 104), (478, 106), (512, 126), (408, 126)], "#79c7ea", 1.0)
        p.shape([(410, 110), (450, 110), (430, 120)], "#d9f1fb", 0.0)
        p.ellipse(366, 146, 36, 24, fill=D, ink=1.0)
        p.rect(206, 116, 26, 44, RED, 0.7); p.rect(236, 116, 14, 44, "#ffffff", 0.7)
        p.text(330, 130, "FIZZ", 30, fill="#ffffff", ink=0.6)
        for cx, top in ((500, 168), (330, 176), (190, 176)):
            p.line([(cx, top), (cx, 230)], 6, "#333333"); p.circle(cx, 236, 17, fill="#222222", ink=1.0)
        p.line([(120, 190), (420, 190)], 0.0, "#00000000")
    return kit.card(W, (x, y, z), (7.4 * scale, 2.7 * scale), paint, name="harrier", flip=bool(ry))

def mailbox_big(W, x, z, ry=0.0):
    """a US-style blue street mailbox with a slot and a red flag; slot faces +z"""
    def front(p, w, h):
        p.rect(0, 0, w, h, "#2f5fb5", 1.0, r=10)
        p.rect(w * 0.2, h * 0.28, w * 0.6, h * 0.09, "#10213f", 0.8, r=3)
        p.text(w / 2, h * 0.62, "MAIL", 14, fill="#ffffff", ink=0.0)
    kit.box(W, x, 0.0, z, 0.2, 1.0, 0.2, color="#555", kind="metal", ry=ry)
    kit.box(W, x, 0.95, z, 0.8, 1.05, 0.62, color="#2f5fb5", kind="metal", front=front, ry=ry)
    kit.box(W, x + 0.45, 1.5, z, 0.06, 0.4, 0.2, color=RED, kind="metal", ry=ry)


def courthouse(W, x, z):
    def pediment(p, w, h):
        p.rect(0, 0, w, h, "#e9e2d0", 1.0)
        p.shape([(0, h), (w / 2, 4), (w, h)], "#d8cfb8", 1.0)
        p.text(w / 2, h * 0.72, "COURT", 17, fill="#3a3326", ink=0.0)
    for i, (w, d) in enumerate(((10, 7), (9, 6), (8, 5))):
        kit.box(W, x, i * 0.3, z, w, 0.3, d, color="#cfc8b8", kind="stone")
    kit.box(W, x, 0.9, z - 1.2, 8, 5.4, 3.4, color="#e9e2d0", kind="stone")
    kit.box(W, x, 0.9, z + 0.52, 1.7, 3.0, 0.15, color="#4b3a2a", kind="wood")
    for i in range(6):
        kit.box(W, x - 3.1 + i * 1.24, 0.9, z + 1.6, 0.55, 5.0, 0.55, color="#f4efe4", kind="stone")
    kit.box(W, x, 5.9, z + 1.0, 8.4, 0.5, 4.4, color="#b9b1a0", kind="stone")
    kit.box(W, x, 6.4, z + 1.2, 7.4, 1.6, 0.5, color="#e9e2d0", kind="stone", front=pediment)
    kit.flag(W, x=x + 5.8, z=z + 2.4, paint=lambda p, w, h: (p.rect(0, 0, w, h, "#2b4fa8", 1.0), [p.rect(0, i * h / 6, w, h / 12, "#e2403a", 0.0) for i in range(0, 6, 2)]))


def school(W, x, z):
    def facade(p, w, h):
        p.rect(0, 0, w, h, "#b4533f", 1.0)
        for row in range(2):
            for col in range(7):
                if col == 3 and row == 1:
                    continue
                p.rect(w * (0.06 + col * 0.13), h * (0.2 + row * 0.38), w * 0.08, h * 0.24, "#cfe6f2", 1.0, r=2)
        p.rect(w * 0.435, h * 0.58, w * 0.13, h * 0.42, "#5a3a24", 1.0, r=3)
        p.rect(0, h * 0.94, w, h * 0.06, "#8e4030", 0.6)
    kit.box(W, x, 0.0, z, 17, 6.4, 6.0, color="#b4533f", kind="brick", front=facade)
    kit.box(W, x, 6.4, z, 17.4, 0.4, 6.4, color="#e8e2d2", kind="stone")
    obj.fascia(W, x, z + 3.05, 8.6, "HIGH SCHOOL", sub="GO FIZZ BEARS", y=5.0, h=1.0, color="#2b4fa8")
    kit.box(W, x + 9.6, 0.0, z + 5, 0.14, 8.0, 0.14, color="#d9d9d9", kind="metal")
    kit.flag(W, x=x + 10.3, z=z + 5, paint=lambda p, w, h: (p.rect(0, 0, w, h, "#e2403a", 1.0), p.rect(0, 0, w * 0.4, h * 0.5, "#2b4fa8", 0.0)))


def tv_ad(p, w, h, t, t_num=1e9, num="7,000,000", kidding_t=1e9):
    """the ad on the TV: a boy lands a jet at school, then the points number slams in"""
    p.rect(0, 0, w, h, "#8fd0f2", 0.0)
    p.rect(0, h * 0.72, w, h * 0.28, "#6fb35c", 0.0)
    p.rect(w * 0.55, h * 0.34, w * 0.38, h * 0.42, "#b4533f", 0.8)
    for i in range(4):
        p.rect(w * (0.58 + i * 0.085), h * 0.42, w * 0.055, h * 0.1, "#cfe6f2", 0.5)
    k = min(1.0, max(0.0, (t % 3.0) / 3.0))
    jx = w * (0.08 + 0.34 * k)
    p.rect(jx, h * 0.52, w * 0.26, h * 0.11, "#8d96a3", 0.9, r=6)
    p.shape([(jx + w * 0.26, h * 0.52), (jx + w * 0.33, h * 0.57), (jx + w * 0.26, h * 0.63)], "#b9c1cc", 0.9)
    p.rect(jx + w * 0.06, h * 0.45, w * 0.1, h * 0.08, "#79c7ea", 0.8, r=3)
    p.shape([(jx, h * 0.52), (jx - w * 0.04, h * 0.40), (jx + w * 0.04, h * 0.52)], "#2b5fd9", 0.8)
    if t >= t_num:
        pop = min(1.0, (t - t_num) / 0.25)
        p.rect(w * 0.06, h * 0.06, w * 0.88, h * 0.26 * pop, "#12122a", 1.0, r=6)
        if pop > 0.6:
            p.text(w / 2, h * 0.14, "HARRIER JET", 6, fill="#ffffff", ink=0.0)
            p.text(w / 2, h * 0.245, num + " POINTS", 6.5, fill="#ffd23a", ink=0.0)
    if t >= kidding_t:
        p.rect(w * 0.55, h * 0.8, w * 0.42, h * 0.13, "#ffffff", 0.8, r=4)
        p.text(w * 0.76, h * 0.865, "JUST KIDDING", 6, fill="#222222", ink=0.0)


def tv_set(W, x, z, paint, ry=0.0, scale=1.0):
    kit.box(W, x, 0.0, z, 1.5 * scale, 0.55 * scale, 0.8 * scale, color="#7a5a3a", kind="wood")
    kit.box(W, x, 0.55 * scale, z, 1.3 * scale, 1.05 * scale, 0.9 * scale, color="#3a3d46", kind="metal")
    kit.card(W, (x, 0.68 * scale, z + 0.5 * scale), (0.98 * scale, 0.74 * scale), paint, anim=True, name="tv_screen", glow=0.6, shadow=False)


def catalog_page(p, w, h, t, t_scan=1e9):
    p.rect(0, 0, w, h, "#fff4d6", 1.0, r=5)
    p.rect(0, 0, w, h * 0.16, BLUE, 0.8)
    p.text(w / 2, h * 0.08, "FIZZ STUFF", 15, fill="#ffffff", ink=0.0)
    cells = [(0.06, 0.22), (0.53, 0.22), (0.06, 0.52)]
    for (cx, cy), what in zip(cells, ("cap", "jacket", "bike")):
        X, Y, cw, ch = w * cx, h * cy, w * 0.41, h * 0.26
        p.rect(X, Y, cw, ch, "#ffffff", 0.7, r=4)
        if what == "cap":
            p.ellipse(X + cw / 2, Y + ch * 0.55, cw * 0.28, ch * 0.28, fill=RED, ink=0.8)
            p.rect(X + cw * 0.48, Y + ch * 0.58, cw * 0.35, ch * 0.1, RED, 0.8)
        elif what == "jacket":
            p.shape([(X + cw * 0.25, Y + ch * 0.2), (X + cw * 0.75, Y + ch * 0.2), (X + cw * 0.9, Y + ch * 0.55),
                     (X + cw * 0.75, Y + ch * 0.6), (X + cw * 0.72, Y + ch * 0.9), (X + cw * 0.28, Y + ch * 0.9),
                     (X + cw * 0.25, Y + ch * 0.6), (X + cw * 0.1, Y + ch * 0.55)], "#4a3a2e", 0.8)
        else:
            for off in (0.28, 0.72):
                p.circle(X + cw * off, Y + ch * 0.62, ch * 0.24, fill=None, ink=1.0)
            p.line([(X + cw * 0.28, Y + ch * 0.62), (X + cw * 0.46, Y + ch * 0.35), (X + cw * 0.72, Y + ch * 0.62)], 4, "#2b5fd9")
    X, Y, cw, ch = w * 0.53, h * 0.52, w * 0.41, h * 0.26
    p.rect(X, Y, cw, ch, "#f0f0f0", 0.5, r=4)
    p.text(X + cw / 2, Y + ch / 2, "JET?", 13, fill="#999999", ink=0.0)
    p.rect(w * 0.06, h * 0.84, w * 0.88, h * 0.1, "#e8e0c4", 0.6, r=3)
    p.text(w / 2, h * 0.89, "ORDER FORM", 9, fill="#5a4a30", ink=0.0)
    if t >= t_scan:
        k = min(1.0, (t - t_scan) / 1.2)
        mx, my = w * (0.2 + 0.6 * k), h * (0.34 + 0.25 * k)
        p.circle(mx, my, w * 0.09, fill=None, ink=1.4, color="#2a2a2a")
        p.line([(mx + w * 0.065, my + w * 0.065), (mx + w * 0.12, my + w * 0.12)], 6, "#2a2a2a")
        if k >= 1.0:
            p.line([(X + cw * 0.1, Y + ch * 0.15), (X + cw * 0.9, Y + ch * 0.85)], 6, RED)
            p.line([(X + cw * 0.9, Y + ch * 0.15), (X + cw * 0.1, Y + ch * 0.85)], 6, RED)


def held_check():
    def paint(pen, hand, hands):
        w, h = 150, 78
        pen.rect(hand[0] - w / 2, hand[1] - h - 8, w, h, "#f3f0d6", 1.0, r=5)
        pen.rect(hand[0] - w / 2 + 6, hand[1] - h - 2, w - 12, 10, "#7fb58a", 0.4)
        pen.text(hand[0], hand[1] - h * 0.62, "$700,008.50", 15, fill="#1f3a1f", ink=0.0)
        pen.line([(hand[0] - 50, hand[1] - 18), (hand[0] + 10, hand[1] - 18)], 2, "#444444")
    return paint


def held_letter(txt="JUST A JOKE"):
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 50, hand[1] - 95, 100, 88, "#ffffff", 1.0, r=4)
        pen.text(hand[0], hand[1] - 62, txt, 9, fill="#c8372d", ink=0.0)
        for k in range(3):
            pen.line([(hand[0] - 36, hand[1] - 40 + k * 10), (hand[0] + 36, hand[1] - 40 + k * 10)], 2, "#999999")
    return paint


OBJECTS = {
    "harrier": lambda W, x, z: harrier(W, x, z),
    "mailbox": lambda W, x, z: mailbox_big(W, x, z),
    "courthouse": lambda W, x, z: courthouse(W, x, z),
    "school": lambda W, x, z: school(W, x, z),
    "tv": lambda W, x, z: tv_set(W, x, z, lambda p, w, h, t: tv_ad(p, w, h, t, 1.0)),
}
