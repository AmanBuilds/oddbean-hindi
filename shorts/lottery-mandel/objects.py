"""Objects of 'The Man Who Bought Every Lottery Ticket' (Stefan Mandel). Fictional brand 'STATE LOTTO', no real logos.
print_warehouse, ticket_pile, ball_machine (TV draw), lotto_shop, jackpot_board, answer_sheet."""
from rc.api import *
import math
import numpy as np
from rc import scenery as sc

PAPER, INKC, RED, BLUE, GOLD = "#f6efd8", "#1d2230", "#d23a3a", "#2a5aa8", "#e8b92e"


# ------------------------------------------------------------------ painters
def ticket_paint(p, w, h, marks=(8, 11, 13, 15, 19, 20)):
    p.rect(0, 0, w, h, PAPER, 1.0, r=4)
    p.rect(0, 0, w, h * 0.16, RED, 0.0, r=4)
    p.text(w / 2, h * 0.085, "STATE LOTTO", min(h * 0.11, w * 0.1), fill="#ffffff", ink=0.0)
    cols, rows = 11, 4
    for i in range(44):
        cx = w * (0.1 + 0.8 * (i % cols + 0.5) / cols)
        cy = h * (0.24 + 0.54 * (i // cols + 0.5) / rows)
        on = (i + 1) in marks
        p.circle(cx, cy, w * 0.032, GOLD if on else "#ffffff", 0.6)
        p.text(cx, cy, str(i + 1), w * 0.032, fill=INKC if not on else RED, ink=0.0)
    p.text(w / 2, h * 0.9, "PICK 6 OF 44   $1", h * 0.07, fill=INKC, ink=0.0)


def ticket_pile_paint(p, w, h):
    for i in range(9):
        ox = w * (0.04 + 0.1 * (i % 5))
        oy = h * (0.55 - 0.09 * (i // 5)) + (i % 3) * 3
        p.rect(ox, oy, w * 0.34, h * 0.4, PAPER if i % 2 else "#efe4c4", 1.0, r=3)
        p.rect(ox, oy, w * 0.34, h * 0.07, RED, 0.0, r=3)
        for k in range(6):
            p.circle(ox + w * (0.05 + 0.05 * k), oy + h * 0.2, w * 0.012, GOLD if (i + k) % 3 == 0 else "#d9cfae", 0.0)


def held_ticket():
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 30, hand[1] - 70, 60, 80, PAPER, 1.0, r=4)
        pen.rect(hand[0] - 30, hand[1] - 70, 60, 14, RED, 0.0, r=4)
        for r_ in range(3):
            for c_ in range(5):
                pen.circle(hand[0] - 20 + c_ * 10, hand[1] - 42 + r_ * 12, 3, GOLD if (r_ + c_) % 4 == 0 else "#ffffff", 0.0)
    return paint


def answer_sheet_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, PAPER, 1.0, r=6)
    p.text(w / 2, h * 0.07, "QUESTION 7", h * 0.06, fill=INKC, ink=0.0)
    p.line([(w * 0.1, h * 0.13), (w * 0.9, h * 0.13)], 2, INKC)
    for i, lab in enumerate("ABCD"):
        y = h * (0.3 + 0.17 * i)
        p.text(w * 0.2, y, lab, h * 0.08, fill=INKC, ink=0.0)
        filled = min(1.0, max(0.0, (t - 0.3 * i) / 0.3))
        p.circle(w * 0.5, y, h * 0.065, "#ffffff", 1.0)
        if filled > 0:
            p.circle(w * 0.5, y, h * 0.055 * filled, INKC, 0.0)
    p.text(w * 0.5, h * 0.95, "FILL ALL FOUR", h * 0.05, fill=RED, ink=0.0)


def draw_tv_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#10151f", 1.0, r=6)
    p.rect(w * 0.04, h * 0.06, w * 0.92, h * 0.12, RED, 0.0, r=4)
    p.text(w / 2, h * 0.12, "LIVE  DRAW", h * 0.09, fill="#ffffff", ink=0.0)
    nums = (8, 11, 13, 15, 19, 20)
    for i, n in enumerate(nums):
        shown = t > 0.4 + 0.5 * i
        cx = w * (0.1 + 0.16 * i)
        p.circle(cx, h * 0.55, w * 0.07, GOLD if shown else "#2a3345", 1.0)
        if shown:
            p.text(cx, h * 0.55, str(n), w * 0.07, fill=INKC, ink=0.0)
    p.text(w / 2, h * 0.88, "WINNING NUMBERS", h * 0.07, fill="#9fb2d6", ink=0.0)


def jackpot_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#16203a", 1.0, r=8)
    p.rect(w * 0.03, h * 0.05, w * 0.94, h * 0.9, None, 1.0, r=6, color=GOLD)
    p.text(w / 2, h * 0.22, "JACKPOT", h * 0.17, fill=GOLD, ink=0.0)
    v = 15.5 + min(1.0, t / 2.0) * 11.5
    p.text(w / 2, h * 0.62, "$%.1f MILLION" % v, h * 0.17, fill="#ffffff", ink=0.0)
    p.text(w / 2, h * 0.86, "STATE LOTTO", h * 0.07, fill="#9fb2d6", ink=0.0)


def sign_paint(text, bg=RED, fg="#ffffff"):
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=6)
        p.text(w / 2, h / 2, text, h * 0.5, fill=fg, ink=0.0)
    return paint


def screen_paint(p, w, h, t=0.0):
    p.rect(0, 0, w, h, "#0f1a2a", 1.0, r=3)
    for k in range(5):
        y = h * (0.15 + 0.17 * k)
        p.rect(w * 0.08, y, w * (0.84 if (k + int(t * 3)) % 3 else 0.55), h * 0.07, "#6fd08a", 0.0)


# ------------------------------------------------------------------ 1. print warehouse (Melbourne): desks with PCs, laser printers, paper stacks
def print_warehouse(W, x, z, ry=0.0):
    screen = lambda p, w, h: screen_paint(p, w, h, 0.0)
    parts = [
        dict(b=(0, 0.0, -4.2, 16.0, 5.5, 0.3), color="#8f98a6", kind="plaster"),               # back wall
        dict(b=(-8.0, 0.0, -2.0, 0.3, 5.5, 4.4), color="#8f98a6", kind="plaster"),             # side wall
        dict(b=(4.5, 3.4, -3.9, 3.0, 1.4, 0.1), color="#d8d2bf", kind="flat", front=sign_paint("MELBOURNE", "#2a5aa8"), collide=False),
    ]
    for r_ in range(3):
        for c_ in range(5):
            bx, bz = -6.0 + c_ * 3.0, -2.6 + r_ * 2.6
            parts += [
                dict(b=(bx, 0.0, bz, 2.4, 0.8, 1.1), color="#b9a27a", kind="wood", top="#c9b48a"),            # desk
                dict(b=(bx - 0.5, 0.8, bz, 0.7, 0.5, 0.08), color="#1d2230", kind="metal", front=screen),     # monitor
                dict(b=(bx - 0.5, 0.8, bz + 0.0, 0.2, 0.08, 0.3), color="#555d6a", kind="metal"),
                dict(b=(bx + 0.5, 0.8, bz, 0.9, 0.38, 0.7), color="#e4e6ea", kind="plaster"),                 # laser printer
                dict(b=(bx + 0.5, 1.18, bz, 0.7, 0.05, 0.5), color="#f6efd8", kind="flat", collide=False),     # paper out
                dict(b=(bx + 0.5, 0.8, bz + 0.38, 0.6, 0.05, 0.05), color="#2a2f38", kind="metal", collide=False),
            ]
    for i in range(5):                                                                          # paper reams
        parts.append(dict(b=(7.2, i * 0.28, -1.0, 1.0, 0.26, 0.7), color="#f4f4ef", kind="plaster"))
        parts.append(dict(b=(7.2, i * 0.28, 0.2, 1.0, 0.26, 0.7), color="#ecebe3", kind="plaster"))
    parts += [dict(b=(-7.2, 0.0, 1.6, 1.4, 1.6, 0.9), color="#8a6a3a", kind="wood")]            # boxes of finished tickets
    parts += [dict(b=(-7.2, 1.6, 1.6, 1.0, 0.9, 0.7), color="#7a5a2a", kind="wood")]
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x + 7.2, 1.9, z + 1.2), (1.6, 0.6), lambda p, w, h: p.text(w / 2, h / 2, "TICKETS", h * 0.5, fill="#c23a3a", ink=0.0),
             name="tickets_label", shadow=False)
    return (x, 1.4, z)


# ------------------------------------------------------------------ 2. ticket pile + giant ticket
def ticket_pile(W, x, z, ry=0.0):
    kit.card(W, (x, 0.0, z), (3.2, 1.6), ticket_pile_paint, name="ticket_pile", shadow=True)
    kit.card(W, (x + 2.8, 0.0, z + 0.4), (1.5, 2.1), lambda p, w, h: ticket_paint(p, w, h), name="giant_ticket", shadow=True)
    sc.assemble(W, [dict(b=(-1.2, 0.0, 0.8, 1.2, 0.7, 0.9), color="#8a6a3a", kind="wood"),
                    dict(b=(-1.2, 0.7, 0.8, 1.0, 0.4, 0.7), color="#f6efd8", kind="plaster")], x, z, ry, 1.0)
    return (x, 1.0, z)


# ------------------------------------------------------------------ 3. TV draw: ball machine on a stage with a screen
def ball_machine(W, x, z, ry=0.0, t0=0.0):
    def balls(p, w, h, t=0.0):
        p.circle(w / 2, h / 2, w * 0.48, "#cfe6f2", 0.8)
        for i in range(14):
            a = i * 0.9 + t * 3.0 * (1 + (i % 3) * 0.4)
            r_ = w * (0.1 + 0.2 * ((i * 37) % 10) / 10.0)
            cx, cy = w / 2 + math.cos(a) * r_, h / 2 + math.sin(a * 1.3) * r_
            p.circle(cx, cy, w * 0.055, [RED, GOLD, "#ffffff", BLUE][i % 4], 1.0)
            p.text(cx, cy, str(1 + (i * 7) % 44), w * 0.045, fill=INKC, ink=0.0)
    parts = [
        dict(b=(0, 0.0, 0, 7.0, 0.5, 3.2), color="#2a2f48", kind="plaster", top="#3a4060"),
        dict(b=(0, 0.5, 0.3, 1.5, 0.9, 1.0), color="#d23a3a", kind="plaster"),
        dict(b=(-0.6, 1.4, 0.3, 0.08, 0.3, 0.08), color="#aab3c0", kind="metal"),
        dict(b=(0.6, 1.4, 0.3, 0.08, 0.3, 0.08), color="#aab3c0", kind="metal"),
        dict(b=(0, 0.5, -1.2, 6.6, 3.6, 0.2), color="#141a2c", kind="plaster"),
        dict(b=(2.4, 0.5, 0.8, 0.9, 1.1, 0.9), color="#e8b92e", kind="metal", glow=0.2),
    ]
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x, 1.3, z + 0.45), (1.8, 1.8), balls, anim=True, name="balls_globe", shadow=False)
    kit.card(W, (x, 1.1, z - 1.06), (5.4, 3.0), lambda p, w, h, t: draw_tv_paint(p, w, h, t - t0), anim=True, name="draw_tv", shadow=False, glow=0.25)
    return (x, 1.6, z)


# ------------------------------------------------------------------ 4. lotto shop with counter, terminal, queue rail and sign
def lotto_shop(W, x, z, ry=0.0):
    parts = [
        dict(b=(0, 0.0, -2.2, 8.0, 3.4, 0.3), color="#e8dcc0", kind="plaster"),
        dict(b=(-4.0, 0.0, -1.0, 0.3, 3.4, 2.4), color="#d8cdb0", kind="plaster"),
        dict(b=(4.0, 0.0, -1.0, 0.3, 3.4, 2.4), color="#d8cdb0", kind="plaster"),
        dict(b=(0, 3.4, -1.3, 8.6, 0.25, 2.0), color="#c23a3a", kind="plaster"),
        dict(b=(0, 0.0, 0.2, 5.4, 1.0, 0.9), color="#8a6a3a", kind="wood", top="#a07a46"),            # counter
        dict(b=(-1.2, 1.0, 0.2, 0.8, 0.5, 0.5), color="#2a2f38", kind="metal"),                       # ticket terminal
        dict(b=(-1.2, 1.5, 0.05, 0.6, 0.35, 0.05), color="#0f1a2a", kind="flat", front=screen_paint, collide=False),
        dict(b=(1.4, 1.0, 0.2, 1.0, 0.1, 0.5), color="#f6efd8", kind="flat", collide=False),
        dict(b=(-3.6, 0.0, -2.0, 0.6, 1.6, 0.5), color="#7a5a2a", kind="wood"),
    ]
    for i in range(4):                                                                              # queue posts and rope
        parts.append(dict(b=(-2.4 + i * 1.6, 0.0, 2.6, 0.08, 0.9, 0.08), color="#c9a23a", kind="metal"))
    parts.append(dict(b=(0.4, 0.8, 2.6, 4.8, 0.04, 0.04), color="#c23a3a", kind="flat", collide=False))
    sc.assemble(W, parts, x, z, ry, 1.0)
    kit.card(W, (x, 2.5, z - 0.55), (6.0, 0.9), sign_paint("STATE LOTTO  TICKETS"), name="shop_sign", shadow=False, glow=0.3)
    kit.card(W, (x + 2.6, 1.0, z - 2.0), (1.4, 1.8), lambda p, w, h: ticket_paint(p, w, h, (3, 9, 17, 25, 33, 41)), name="shop_poster", shadow=False)
    return (x, 1.5, z)


# ------------------------------------------------------------------ 5. big jackpot board (animated counter)
def jackpot_board(W, x, z, ry=0.0, t0=0.0):
    sc.assemble(W, [dict(b=(-1.9, 0.0, -0.1, 0.18, 2.4, 0.18), color="#6a6f78", kind="metal"),
                    dict(b=(1.9, 0.0, -0.1, 0.18, 2.4, 0.18), color="#6a6f78", kind="metal")], x, z, ry, 1.0)
    kit.card(W, (x, 1.1, z), (4.4, 2.4), lambda p, w, h, t: jackpot_paint(p, w, h, t - t0), anim=True, name="jackpot_board", shadow=True, glow=0.35)
    return (x, 2.2, z)


# ------------------------------------------------------------------ 6. exam answer sheet (everyday comparison)
def answer_sheet(W, x, z, ry=0.0, t0=0.0):
    kit.card(W, (x, 0.0, z), (2.6, 3.4), lambda p, w, h, t: answer_sheet_paint(p, w, h, t - t0), anim=True, name="answer_sheet", shadow=True)
    sc.assemble(W, [dict(b=(-1.0, 0.0, 0.2, 0.3, 0.1, 0.9), color="#c9a23a", kind="metal", collide=False)], x, z, ry, 1.0)
    return (x, 1.7, z)


OBJECTS = {
    "print_warehouse": lambda W, x, z: print_warehouse(W, x, z),
    "ticket_pile": lambda W, x, z: ticket_pile(W, x, z),
    "ball_machine": lambda W, x, z: ball_machine(W, x, z),
    "lotto_shop": lambda W, x, z: lotto_shop(W, x, z),
    "jackpot_board": lambda W, x, z: jackpot_board(W, x, z),
    "answer_sheet": lambda W, x, z: answer_sheet(W, x, z),
}

CAM = {
    "print_warehouse": {"look": (0, 1.2, -1.5), "dist": 24.0, "yaw": -18, "height": 4.0},
    "ticket_pile": {"look": (1.4, 1.0, 0), "dist": 11.0, "yaw": -20, "height": 1.5},
    "ball_machine": {"look": (0, 1.6, -0.5), "dist": 11.0, "yaw": -15, "height": 1.8},
    "lotto_shop": {"look": (0, 1.5, -0.5), "dist": 12.0, "yaw": -18, "height": 1.8},
    "jackpot_board": {"look": (0, 1.8, 0), "dist": 8.0, "yaw": -12, "height": 1.6},
    "answer_sheet": {"look": (0, 1.7, 0), "dist": 6.5, "yaw": -10, "height": 1.6},
}
