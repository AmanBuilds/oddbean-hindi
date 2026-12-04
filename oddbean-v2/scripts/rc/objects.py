"""Object-design helpers for any topic.  In story.py:  from rc.api import *   then   obj.ticket_card(...), obj.billboard(...), ...

Rule: every object the script names gets a shape, a colour, a label (where a real one has a label) and a real-world size.
These helpers turn the common ones into one call. Anything missing: compose it from kit.box (painted front), kit.card (flat prop) and fx.
All sizes are metres; paint units are centimetres (as in kit.card)."""
import math

from . import kit, lights
from .paint import make_palette
from .toon import make_look


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def money(n):
    return "${:,}".format(int(n))


# ----------------------------------------------------------------- flat props (cards)
def label_card(W, pos, size, text, bg="#ffd23a", fg="#2a1a08", sub=None, name="", visible=None, r=6, pt=None, glow=0.0):
    """small sign / tag / sticker: one big word and an optional small line"""
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=r)
        p.text(w / 2, h * (0.40 if sub else 0.5), text, pt or h * 0.36, fill=fg, ink=0.0)
        if sub:
            p.text(w / 2, h * 0.78, sub, (pt or h * 0.36) * 0.42, fill=fg, ink=0.0)
    return kit.card(W, pos, size, paint, name=name, visible=visible, glow=glow)


def ticket_card(W, pos, size=(0.7, 1.0), title="TICKET", price="$2", bg="#ffcf3a", accent="#e0552f", name="", visible=None):
    def paint(p, w, h):
        p.rect(0, 0, w, h, bg, 1.0, r=8)
        p.rect(6, 6, w - 12, 26, accent, 0.8, r=4)
        p.text(w / 2, 19, title, 8, fill="#ffffff", ink=0.5)
        p.circle(w / 2, 62, 20, "#ffffff", 1.0)
        p.text(w / 2, 62, price, 20, fill=accent, ink=0.6)
        for k in range(4):
            p.rect(10, 92 + k * 14, w - 20, 8, "#f4a62a", 0.5, r=3)
    return kit.card(W, pos, size, paint, name=name, visible=visible)


def money_card(W, pos, label, size=(0.6, 0.4), name="", visible=None, green="#4caf50"):
    def paint(p, w, h):
        p.rect(0, 0, w, h, green, 1.0, r=4)
        p.rect(4, h - 14, w - 8, 9, "#2e7d32", 0.5)
        p.text(w / 2, h / 2 - 3, label, min(18, h * 0.32), fill="#ffffff", ink=0.7)
    return kit.card(W, pos, size, paint, name=name, visible=visible)


def number_board(W, pos, size, title, value_fn, frame="#3a2f5a", face="#171232", title_color="#ff9a3c", value_color="#7dff9a", name="", glow=0.0):
    """animated counter board. value_fn(t) -> text (or (text, color)). Use it for jackpots, prices, scores, distances."""
    def paint(p, w, h, t):
        p.rect(0, 0, w, h, frame, 1.0, r=6)
        p.rect(8, 8, w - 16, h - 16, face, 0.6, r=4)
        p.text(w / 2, h * 0.17, title, h * 0.10, fill=title_color, ink=0.0)
        v = value_fn(t)
        col = value_color
        if isinstance(v, tuple):
            v, col = v
        p.text(w / 2, h * 0.58, v, h * 0.22, fill=col, ink=0.8)
    return kit.card(W, pos, size, paint, anim=True, name=name, glow=glow)


# ----------------------------------------------------------------- solid props (boxes with a painted face)
def labeled_box(W, x, z, w, h, d, label, color="#b08a5a", fg="#ffffff", y=0.0, kind="wood", ry=0.0):
    def front(p, fw, fh):
        p.text(fw / 2, fh / 2, label, min(fh * 0.3, 16), fill=fg, ink=0.5)
    return kit.box(W, x, y, z, w, h, d, color=color, kind=kind, front=front, ry=ry)


def fascia(W, x, z, w, text, sub=None, y=3.0, h=0.95, color="#c8372d", fg="#fff3c8", sub_fg="#ffd23a", neon="#ffd23a"):
    """shop sign board across a shop front (no empty facade). Also adds a glowing neon."""
    def front(p, fw, fh):
        p.rect(0, 0, fw, fh, color, 1.0, r=6)
        p.rect(5, 5, fw - 10, fh - 10, "#000000", 0.18, r=4)
        p.text(fw * (0.3 if sub else 0.5), fh / 2, text, fh * 0.21, fill=fg, ink=0.0)
        if sub:
            p.text(fw * 0.76, fh / 2, sub, fh * 0.16, fill=sub_fg, ink=0.0)
    b = kit.box(W, x, y, z, w, h, 0.3, color=color, kind="flat", front=front)
    if neon:
        lights.practical(W, kind="neon", x=x, y=y + 0.2, z=z + 0.3, color=neon)
    return b


def billboard(W, x, z, paint, size=(3.6, 2.1), y=1.35, posts=True, neon="#ff9a3c", name="billboard"):
    """roadside board on two posts; paint(p, w, h, t) animated (counter, banner, status)"""
    if posts:
        for dx in (-size[0] / 2 + 0.3, size[0] / 2 - 0.3):
            kit.box(W, x + dx, 0, z, 0.18, y + size[1] + 0.2, 0.18, color="#4a3a2c", kind="wood")
    c = kit.card(W, (x, y, z), size, paint, anim=True, name=name, glow=0.25)
    if neon:
        lights.practical(W, kind="neon", x=x, y=y + size[1] + 0.15, z=z + 0.1, color=neon)
    return c


# ----------------------------------------------------------------- world pieces
def world_base(W, grass="#79ad62", hills="#7a9f6a", size=300, centre=(50, 0), cloud_n=9):
    kit.ground(W, kind="grass", color=grass, size=size, centre=centre)
    kit.hills(W, color=hills, dist=75, height=11)
    kit.clouds(W, n=cloud_n)


def street(W, pal, x0, x1, road_z=3.0, walk_z=-2.1, lamps=(), trees=(), cars=(), road="#565a6a", walk="#cfc4b0"):
    """road + sidewalk + lamps (x list) + trees (x, z list) + cars (x, z, colour list). Keep cars out of the camera line."""
    from . import props as prop
    kit.path(W, (x0, road_z), (x1, road_z), width=5.6, kind="slabs", color=road)
    kit.path(W, (x0, walk_z), (x1, walk_z), width=4.2, kind="slabs", color=walk)
    for x in lamps:
        kit.street_lamp(W, x=x, z=walk_z + 1.8)
    for x, zz in trees:
        kit.tree(W, x=x, z=zz, s=1.5)
    for x, zz, col in cars:
        prop.car(W, pal, x=x, z=zz, color=col)


def shop_row(W, xs, names, colors, z=-6.5, w=6.0, d=4.0, h=4.4):
    for x, nm, col in zip(xs, names, colors):
        kit.house(W, x=x, z=z, w=w, d=d, h=h, wall="brick", wallColor=col, sign=nm, glow=True)


def lights_pack(S, pal, hall_pal=None):
    """the three lights of the v2 look: golden day, blue night with bloom, warm interior"""
    return {
        "gold": S.light("gold", "golden", pal, grade=dict(warm=0.16, cool=0.08, contrast=0.2), bloom=1.1),
        "night": S.light("night2", "night", pal, grade=dict(warm=0.05, cool=0.16, contrast=0.22), bloom=1.6),
        "inside": S.light("inside", "interior", hall_pal or pal, grade=dict(warm=0.1, cool=0.08, contrast=0.2), bloom=1.1),
    }


# ----------------------------------------------------------------- cast and held props
def person(S, R, name, pos, top, seed, role="adult", hat="none", h=1.72, **look):
    """character with an explicit hat (default none: the random pick can add a tall hat) and hairStyle (not hair)"""
    return S.cast.add(name, make_look(R.fork(seed), role, hat=hat, top=top, **look), pos=pos, h=h)


def held_card(title, sub=None, bg="#ffcf3a", fg="#c8372d", w=80, h=110):
    """painter for character.hold(t0, t1, painter): a card in the hand (ticket, slip, note, phone)"""
    def paint(pen, hand, hands):
        pen.rect(hand[0] - w / 2, hand[1] - h - 10, w, h, bg, 1.0, r=7)
        pen.text(hand[0], hand[1] - h * 0.7, title, 11, fill=fg, ink=0.0)
        if sub:
            pen.text(hand[0], hand[1] - h * 0.35, sub, 18, fill=fg, ink=0.5)
    return paint


def held_bag(label="BAG", color="#8a6a42"):
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 34, hand[1] - 70, 68, 70, color, 1.0, r=6)
        pen.text(hand[0], hand[1] - 38, label, 10, fill="#ffffff", ink=0.4)
    return paint


def held_book(label="BOOK", color="#2e8b57"):
    def paint(pen, hand, hands):
        pen.rect(hand[0] - 32, hand[1] - 92, 64, 88, color, 1.0, r=5)
        pen.text(hand[0], hand[1] - 70, label, 12, fill="#ffffff", ink=0.4)
        for k in range(4):
            pen.rect(hand[0] - 22, hand[1] - 54 + k * 12, 44, 4, "#e8f5e9", 0.3)
    return paint


# ----------------------------------------------------------------- ambient motion (something moves in every shot)
def dust(S, t0, t1, pos, spread=4.0, count=14, color="#fff0c0"):
    S.fx.emit("dust", t0, t1, pos, size=0.12, rise=0.2, spread=spread, count=count, color=color)


def steam(S, t0, t1, pos, count=12):
    S.fx.emit("steam", t0, t1, pos, size=0.6, rise=1.4, spread=0.35, count=count, color="#e8eef8")


def sparkle(S, t0, t1, pos, spread=0.6, count=8, color="#ffd23a", falling=False):
    S.fx.emit("sparkle", t0, t1, pos, size=0.18, rise=-1.2 if falling else 0.5, spread=spread, count=count, color=color)
