"""Story-specific scenery built from boxes and cards, for worlds that do not look like a room:
rails, locomotive, ship, crowd stands, farm (field, windmill, barn, silo), cannon, gas station, suspension bridge,
tunnel portal, water tower, biplane, foundry. Every builder takes W first and positions on the ground (x, z).
Use them to design one world per story (see references/world-brief.md); never reuse the room presets.
Trains and ships run along x (ry is not supported for groups).
"""
import math

from . import kit


# ------------------------------------------------------------------ small helpers
def _wheel(p, w, h, t=0.0, spin=0.0, col="#2a2a35", hub="#d9a830"):
    cx, cy, r = w / 2, h / 2, min(w, h) * 0.46
    p.circle(cx, cy, r, fill=col, ink=1.0)
    p.circle(cx, cy, r * 0.62, fill="#4a4a58", ink=0.6)
    for k in range(6):
        a = spin + k * math.pi / 3
        p.line([(cx, cy), (cx + r * 0.58 * math.cos(a), cy + r * 0.58 * math.sin(a))], 2.4, hub)
    p.circle(cx, cy, r * 0.16, fill=hub, ink=0.8)


def wheel_card(W, x, z, r=0.45, speed=0.0, name="", col="#2a2a35"):
    """a spinning wheel as a card (speed in rad/s, 0 = still)"""
    def paint(p, w, h, t):
        _wheel(p, w, h, t, spin=t * speed, col=col)
    return kit.card(W, (x, 0.0, z), (2 * r, 2 * r), paint, anim=True, name=name, shadow=False)


# ------------------------------------------------------------------ railway
def rails(W, x0, x1, z, gauge=1.5, tie_every=0.75, rail_color="#8d939c", tie_color="#6a4a30"):
    n = int(abs(x1 - x0) / tie_every)
    xa = min(x0, x1)
    for i in range(n + 1):
        kit.box(W, xa + i * tie_every, 0.0, z, 0.28, 0.08, gauge + 0.7, color=tie_color, kind="wood", collide=False, shadow=False)
    for dz in (-gauge / 2, gauge / 2):
        kit.box(W, (x0 + x1) / 2, 0.08, z + dz, abs(x1 - x0), 0.1, 0.1, color=rail_color, kind="metal", collide=False, shadow=False)


def locomotive(W, x, z, body="#2f4a6a", trim="#d9a830", length=6.0, smoke=True, wheels=4, speed=0.0, coal=True):
    """steam locomotive + tender, nose to the right (+x). x, z = centre of the whole train"""
    x0 = x - length / 2
    kit.box(W, x0 + length * 0.36, 0.45, z, length * 0.72, 0.18, 1.5, color="#2a2a35", kind="metal")                  # frame
    kit.box(W, x0 + length * 0.60, 0.55, z, length * 0.46, 1.05, 1.15, color=body, kind="metal")                      # boiler
    kit.box(W, x0 + length * 0.60, 1.60, z, length * 0.46, 0.08, 1.2, color=trim, kind="metal")                       # boiler top
    kit.box(W, x0 + length * 0.78, 1.60, z, 0.5, 0.55, 0.5, color=trim, kind="metal")                                 # dome
    kit.box(W, x0 + length * 0.92, 1.60, z, 0.34, 0.75, 0.34, color="#1b1b24", kind="metal")                          # chimney
    kit.box(W, x0 + length * 0.92, 2.32, z, 0.52, 0.12, 0.52, color="#1b1b24", kind="metal")
    kit.box(W, x0 + length * 1.0, 0.30, z, 0.4, 0.3, 1.25, color="#3a3a46", kind="metal")                              # cowcatcher
    kit.box(W, x0 + length * 0.34, 0.55, z, length * 0.20, 1.5, 1.35, color=body, kind="metal")                       # cab
    kit.box(W, x0 + length * 0.34, 2.05, z, length * 0.26, 0.1, 1.5, color=trim, kind="metal")                        # cab roof
    kit.box(W, x0 + length * 0.12, 0.45, z, length * 0.24, 1.0, 1.3, color="#2a2a35", kind="metal", top="#1b1b24")    # tender
    if coal:
        kit.box(W, x0 + length * 0.12, 1.45, z, length * 0.20, 0.3, 1.1, color="#15151c", kind="stone")
    for i in range(wheels):
        wheel_card(W, x0 + length * (0.32 + 0.20 * i), z + 0.8, r=0.42, speed=speed)
    if smoke:
        W.smoke = getattr(W, "smoke", []) + [(x0 + length * 0.92, 2.5, z)]
    return (x0 + length * 0.92, 2.5, z)      # chimney top (emit steam there)


def railcar(W, x, z, color="#a8342a", length=4.4, roof="#5a2a20"):
    kit.box(W, x, 0.45, z, length, 1.6, 1.6, color=color, kind="wood", top=roof)
    kit.box(W, x, 2.05, z, length + 0.1, 0.12, 1.7, color=roof, kind="wood")
    for i in range(2):
        wheel_card(W, x - length * 0.3 + i * length * 0.6, z + 0.9, r=0.3)


def tunnel_portal(W, x, z, w=4.2, h=3.6, stone="#8a8f99", dark="#0b0b12"):
    def paint(p, wc, hc):
        p.rect(0, 0, wc, hc, stone, 1.0, r=8)
        p.ellipse(wc / 2, hc * 0.62, wc * 0.34, hc * 0.40, fill=dark, ink=1.0)
        p.rect(wc * 0.16, hc * 0.62, wc * 0.68, hc * 0.38, dark, 0.0)
        for k in range(7):
            p.line([(0, hc * (0.1 + 0.13 * k)), (wc, hc * (0.1 + 0.13 * k))], 1.0, "#6c717b")
    return kit.box(W, x, 0.0, z, w, h, 1.2, color=stone, kind="stone", front=paint)


# ------------------------------------------------------------------ sea and sky
def ship(W, x, z, length=16.0, hull="#4a525e", deck="#9a7a52", funnels=2, turrets=2):
    """battleship, bow to the right (+x), deck at y 1.4"""
    kit.box(W, x, 0.0, z, length, 1.4, 3.6, color=hull, kind="metal", top=deck)
    kit.box(W, x + length * 0.52, 0.0, z, 2.4, 1.0, 2.2, color=hull, kind="metal", top=deck)
    for i in range(turrets):
        tx = x + length * (0.30 - 0.52 * i)
        kit.box(W, tx, 1.4, z, 1.6, 0.9, 1.6, color="#5a6270", kind="metal")
        kit.box(W, tx + 1.6, 1.8, z - 0.3, 2.0, 0.22, 0.22, color="#2a2f38", kind="metal")
        kit.box(W, tx + 1.6, 1.8, z + 0.3, 2.0, 0.22, 0.22, color="#2a2f38", kind="metal")
    kit.box(W, x - length * 0.05, 1.4, z, 3.0, 2.2, 1.8, color="#6a7280", kind="metal")
    kit.box(W, x - length * 0.05, 3.6, z, 1.6, 1.2, 1.4, color="#5a6270", kind="metal")
    for i in range(funnels):
        kit.box(W, x - length * (0.16 + 0.10 * i), 3.6, z, 0.9, 1.5, 0.9, color="#2a2f38", kind="metal")
    for dz in (-1.7, 1.7):
        kit.box(W, x, 1.4, z + dz, length * 0.96, 0.9, 0.05, color="#cfd6e0", kind="metal", collide=False)
    return (x, 1.4, z)


def biplane_card(W, x, y, z, size=2.6, flip=False, color="#d9c27a", name="biplane"):
    """a side-on biplane as a card at height y (use for fly-bys; the camera does the moving)"""
    def paint(p, w, h):
        p.ellipse(w * 0.52, h * 0.52, w * 0.34, h * 0.09, fill=color, ink=1.0)
        p.rect(w * 0.20, h * 0.16, w * 0.56, h * 0.06, "#a8342a", 1.0, r=3)
        p.rect(w * 0.22, h * 0.70, w * 0.52, h * 0.06, "#a8342a", 1.0, r=3)
        p.line([(w * 0.34, h * 0.22), (w * 0.34, h * 0.70)], 2.0, "#4a3a2a")
        p.line([(w * 0.62, h * 0.22), (w * 0.62, h * 0.70)], 2.0, "#4a3a2a")
        p.circle(w * 0.86, h * 0.52, h * 0.14, fill="#c9c9d0", ink=0.8)
        p.rect(w * 0.12, h * 0.34, w * 0.10, h * 0.16, "#a8342a", 1.0, r=2)
        p.circle(w * 0.56, h * 0.42, h * 0.07, fill="#2a2a35", ink=0.6)
    return kit.card(W, (x, y, z), (size, size * 0.6), paint, name=name, anchor=(0.5, 0.5), flip=flip, shadow=False)


# ------------------------------------------------------------------ crowds and stands
def crowd_stand(W, x, z, w=14.0, rows=6, per_row=14, seed=1, colors=None, cheer_from=0.0, cheer_to=9999.0, rise=0.5):
    """tiered stand with animated spectators (cards). Stand faces +z (the camera side)."""
    colors = colors or ["#d9473a", "#3b6fd2", "#f2c14e", "#4c9a6a", "#8e5cd6", "#e07a3f", "#f4efe6"]
    for r in range(rows):
        kit.box(W, x, 0.0, z - r * 0.9, w, rise * (r + 1), 0.9, color="#8a8f99" if r % 2 else "#9aa0aa", kind="stone", collide=False)
    for r in range(rows):
        for i in range(per_row):
            cx = x - w / 2 + (i + 0.5) * w / per_row + ((r * 37 + i * 11 + seed) % 5 - 2) * 0.05
            cz = z - r * 0.9 + 0.2
            c = colors[(i * 5 + r * 3 + seed) % len(colors)]
            ph = ((i * 13 + r * 7 + seed) % 10) / 10.0 * 6.28

            def paint(p, wc, hc, t, c=c, ph=ph):
                act = cheer_from <= t < cheer_to
                up = (abs(math.sin(t * 7 + ph)) * hc * 0.12) if act else 0.0
                p.rect(wc * 0.22, hc * 0.50 - up, wc * 0.56, hc * 0.42, c, 1.0, r=4)
                p.circle(wc * 0.5, hc * 0.32 - up, wc * 0.30, fill="#f4e0c4", ink=1.0)
                if act:
                    p.line([(wc * 0.24, hc * 0.56 - up), (wc * 0.08, hc * 0.20 - up)], 3.0, c)
                    p.line([(wc * 0.76, hc * 0.56 - up), (wc * 0.92, hc * 0.20 - up)], 3.0, c)
                p.circle(wc * 0.42, hc * 0.30 - up, wc * 0.04, fill="#1d1626", ink=0.0)
                p.circle(wc * 0.58, hc * 0.30 - up, wc * 0.04, fill="#1d1626", ink=0.0)
            kit.card(W, (cx, rise * (r + 1), cz), (0.62, 0.62), paint, anim=True, shadow=False)


# ------------------------------------------------------------------ farm
def windmill(W, x, z, h=6.0, color="#d9d2c0", blade="#8a5a36"):
    kit.box(W, x, 0.0, z, 1.8, h * 0.55, 1.8, color=color, kind="plaster")
    kit.box(W, x, h * 0.55, z, 1.3, h * 0.35, 1.3, color=color, kind="plaster")
    kit.box(W, x, h * 0.90, z, 1.5, 0.35, 1.5, color="#6a4a30", kind="wood")

    def paint(p, w, hh, t):
        a0 = t * 0.9
        for k in range(4):
            a = a0 + k * math.pi / 2
            ex, ey = w / 2 + math.cos(a) * w * 0.46, hh / 2 + math.sin(a) * hh * 0.46
            p.line([(w / 2, hh / 2), (ex, ey)], 6.0, blade)
            nx, ny = -math.sin(a), math.cos(a)
            p.line([(w / 2 + math.cos(a) * w * 0.14 + nx * 14, hh / 2 + math.sin(a) * hh * 0.14 + ny * 14), (ex + nx * 14, ey + ny * 14)], 4.0, "#f1e4c4")
        p.circle(w / 2, hh / 2, 8, fill="#3a2a1a", ink=0.8)
    kit.card(W, (x, h * 0.92 - 1.6, z + 1.0), (3.2, 3.2), paint, anim=True, shadow=False, anchor=(0.5, 0.0))


def barn(W, x, z, w=7.0, d=5.0, h=4.2, wall="#a8342a"):
    return kit.house(W, x, z, 0.0, w, d, h, wall="plaster", wallColor=wall, roof="tiles", roofColor="#5a3a2a")


def silo(W, x, z, h=7.0, color="#c9ccd2"):
    kit.box(W, x, 0.0, z, 2.0, h, 2.0, color=color, kind="metal")
    kit.box(W, x, h, z, 2.3, 0.4, 2.3, color="#8a8f99", kind="metal")


def plowed_field(W, x, z, w=18.0, d=12.0, rows=14, color="#7a5636", furrow="#5a3c24", cracked=False):
    kit.ground(W, "dirt", color=color, size=max(w, d), centre=(x, z), tile=3.0, y=0.004)
    for i in range(rows):
        zz = z - d / 2 + (i + 0.5) * d / rows
        kit.path(W, (x - w / 2, zz), (x + w / 2, zz), width=0.35, kind="dirt", color=furrow, y=0.006)


def hole(W, x, z, r=0.35):
    """a dug hole + soil mound (a ground decal and a small box) - add many to show a field being dug"""
    kit.box(W, x, 0.0, z, r * 2.0, 0.02, r * 2.0, color="#2a1c10", kind="dirt", collide=False, shadow=False)
    kit.box(W, x + r * 1.4, 0.0, z + r * 0.3, r * 1.3, 0.16, r * 1.1, color="#8a6440", kind="dirt", collide=False, shadow=False)


# ------------------------------------------------------------------ industry, roads, towns
def cannon(W, x, z, barrel="#2a2f38", carriage="#6a4a30", length=2.6, scale=1.0):
    kit.box(W, x, 0.25 * scale, z, length * 0.7, 0.35 * scale, 0.8 * scale, color=carriage, kind="wood")
    kit.box(W, x + 0.3 * scale, 0.7 * scale, z, length * scale, 0.42 * scale, 0.42 * scale, color=barrel, kind="metal")
    kit.box(W, x + length * 0.75 * scale, 0.7 * scale, z, 0.15 * scale, 0.5 * scale, 0.5 * scale, color="#1b1b24", kind="metal")
    wheel_card(W, x - 0.3 * scale, z + 0.5 * scale, r=0.42 * scale, col="#5a3c24")
    wheel_card(W, x + 0.7 * scale, z + 0.5 * scale, r=0.42 * scale, col="#5a3c24")


def furnace(W, x, z, w=2.4, h=3.2, glow="#ff8a2a"):
    def paint(p, wc, hc):
        p.rect(0, 0, wc, hc, "#5a4a44", 1.0, r=6)
        p.rect(wc * 0.28, hc * 0.52, wc * 0.44, hc * 0.30, glow, 1.0, r=10)
        p.rect(wc * 0.34, hc * 0.58, wc * 0.32, hc * 0.18, "#ffd23a", 0.0, r=8)
    return kit.box(W, x, 0.0, z, w, h, 1.6, color="#5a4a44", kind="brick", front=paint, glow=0.35)


def gas_station(W, x, z, w=9.0, canopy="#d9473a", pumps=2, name="STAR GAS"):
    for sx in (-w / 2 + 0.5, w / 2 - 0.5):
        kit.box(W, x + sx, 0.0, z, 0.35, 3.4, 0.35, color="#e8e8ee", kind="metal")
    kit.box(W, x, 3.4, z, w, 0.5, 4.2, color=canopy, kind="metal", top="#f4efe6")
    kit.box(W, x, 3.9, z, w, 0.12, 4.2, color="#f4efe6", kind="metal")
    for i in range(pumps):
        px = x - 1.6 + i * 3.2

        def paint(p, wc, hc):
            p.rect(0, 0, wc, hc, "#2f6fb5", 1.0, r=4)
            p.rect(wc * 0.18, hc * 0.12, wc * 0.64, hc * 0.20, "#1b2a1a", 0.8, r=3)
            p.text(wc / 2, hc * 0.22, "0.00", 9, fill="#7dff9a", ink=0.0)
        kit.box(W, px, 0.0, z, 0.8, 1.5, 0.6, color="#2f6fb5", kind="metal", front=paint)
    kit.house(W, x, z - 7.0, 0.0, w, 4.5, 3.2, wall="plaster", wallColor="#f4efe6", roof="flat", roofColor="#d9473a") if False else None
    kit.sign_board(W, name, x=x + w / 2 + 1.5, z=z + 1.0, w=2.6)


def suspension_bridge(W, x0, x1, z, h=1.2, tower="#c9a46a", deck="#7a5a3a", width=3.0):
    kit.box(W, (x0 + x1) / 2, h, z, abs(x1 - x0), 0.18, width, color=deck, kind="planks")
    for sx in (x0 + 1.2, x1 - 1.2):
        for dz in (-width / 2 - 0.3, width / 2 + 0.3):
            kit.box(W, sx, 0.0, z + dz, 0.8, h + 4.2, 0.8, color=tower, kind="stone")
        kit.box(W, sx, h + 4.0, z, 0.8, 0.5, width + 1.4, color=tower, kind="stone")
    n = int(abs(x1 - x0) / 1.0)
    xa = min(x0, x1)
    for i in range(n + 1):
        xx = xa + i
        u = (xx - (x0 + x1) / 2) / (abs(x1 - x0) / 2)
        top = h + 0.7 + (h + 3.4) * (u * u)
        for dz in (-width / 2, width / 2):
            kit.box(W, xx, h + 0.18, z + dz, 0.05, max(0.2, top - h - 0.18), 0.05, color="#cfd6e0", kind="metal", collide=False)
            kit.box(W, xx, top, z + dz, 1.05, 0.07, 0.07, color="#3a3f48", kind="metal", collide=False)


def water_tower(W, x, z, h=6.0, tank="#a8784e"):
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            kit.box(W, x + sx, 0.0, z + sz, 0.3, h, 0.3, color="#7a7f88", kind="metal")
    kit.box(W, x, h, z, 3.0, 2.2, 3.0, color=tank, kind="wood")
    kit.box(W, x, h + 2.2, z, 3.4, 0.5, 3.4, color="#6a3a2a", kind="wood")


def snow_world(W, size=260.0):
    """snow ground + pale mountains: call instead of a grass world"""
    kit.ground(W, "snow", size=size, centre=(0, 0), tile=6.0)
    kit.mountains(W, color="#9fb0d0", dist=120.0, n=6, height=34.0, snow=True)


def smoke_points(W):
    return getattr(W, "smoke", [])


# =====================================================================================================
# OBJECT FACTORY: build ANY object the script names (see references/object-factory.md)
# =====================================================================================================
def _rot(ry, dx, dz):
    a = math.radians(ry)
    c, s = math.cos(a), math.sin(a)
    return dx * c + dz * s, -dx * s + dz * c


def assemble(W, parts, x=0.0, z=0.0, ry=0.0, scale=1.0, y=0.0):
    """build an object from boxes. parts = [dict(b=(dx, dy, dz, w, h, d), color="#...", kind="metal", top=None, front=None, ry=0)]
    local coordinates in metres (dy = bottom of the box above the ground), rotated by ry (degrees) around (x, z)."""
    out = []
    for p in parts:
        dx, dy, dz, w, h, d = p["b"]
        ox, oz = _rot(ry, dx * scale, dz * scale)
        out.append(kit.box(W, x + ox, y + dy * scale, z + oz, w * scale, h * scale, d * scale, color=p.get("color", "#9a9a9a"),
                           kind=p.get("kind", "metal"), ry=ry + p.get("ry", 0.0), top=p.get("top"), front=p.get("front"),
                           collide=p.get("collide", True), glow=p.get("glow", 0.0)))
    return out


def sprite(W, ops, pos, size, anim=False, name="", visible=None, anchor=(0.5, 1.0), shadow=True, glow=0.0):
    """an inked picture from a list of shape ops in 0..1 coordinates (x right, y down), shown as a camera-facing card.
    ops: ("rect", x, y, w, h, fill[, r]) ("ellipse", cx, cy, rx, ry, fill) ("circle", cx, cy, r, fill) ("poly", [(x, y)...], fill)
         ("line", [(x, y)...], width_cm, color) ("text", x, y, "TXT", size_cm, color). With anim=True an op may be a function (p, w, h, t)."""
    def paint(p, w, h, t=0.0):
        for op in ops:
            if callable(op):
                op(p, w, h, t)
                continue
            k = op[0]
            if k == "rect":
                p.rect(op[1] * w, op[2] * h, op[3] * w, op[4] * h, op[5], 1.0, r=(op[6] if len(op) > 6 else 0.0))
            elif k == "ellipse":
                p.ellipse(op[1] * w, op[2] * h, op[3] * w, op[4] * h, fill=op[5], ink=1.0)
            elif k == "circle":
                p.circle(op[1] * w, op[2] * h, op[3] * min(w, h), fill=op[4], ink=1.0)
            elif k == "poly":
                p.shape([(a * w, b * h) for a, b in op[1]], fill=op[2], ink=1.0)
            elif k == "line":
                p.line([(a * w, b * h) for a, b in op[1]], op[2], op[3])
            elif k == "text":
                p.text(op[1] * w, op[2] * h, op[3], op[4], fill=op[5], ink=0.0)
    return kit.card(W, pos, size, paint, anim=True, name=name, visible=visible, anchor=anchor, shadow=shadow, glow=glow)


# ------------------------------------------------------------------ a library of ready objects (all along +x, base on the ground)
def lighthouse(W, x, z, h=9.0, stripe="#d9473a"):
    for i in range(5):
        kit.box(W, x, i * h / 5.0, z, 2.4 - i * 0.22, h / 5.0, 2.4 - i * 0.22, color=stripe if i % 2 else "#f4efe6", kind="plaster")
    kit.box(W, x, h, z, 1.4, 0.9, 1.4, color="#ffd27a", kind="flat", glow=0.8)
    kit.box(W, x, h + 0.9, z, 1.8, 0.35, 1.8, color="#2a2a35", kind="metal")


def hot_air_balloon(W, x, y, z, size=4.0, colors=("#d9473a", "#f2c14e", "#3b6fd2")):
    def paint(p, w, h):
        for i, c in enumerate(colors * 2):
            p.ellipse(w * (0.2 + 0.12 * i), h * 0.36, w * 0.18, h * 0.34, fill=c, ink=1.0)
        p.line([(w * 0.34, h * 0.66), (w * 0.44, h * 0.82)], 2.0, "#3a2a1a")
        p.line([(w * 0.66, h * 0.66), (w * 0.56, h * 0.82)], 2.0, "#3a2a1a")
        p.rect(w * 0.42, h * 0.82, w * 0.16, h * 0.12, "#a87a4e", 1.0, r=3)
    return kit.card(W, (x, y, z), (size, size), paint, anchor=(0.5, 0.5), shadow=False)


def oil_derrick(W, x, z, h=8.0):
    def paint(p, w, hh, t):
        p.shape([(w * 0.25, hh), (w * 0.5, hh * 0.05), (w * 0.75, hh)], fill=None, ink=1.0, closed=True)
        for k in range(1, 6):
            yy = hh * (0.1 + 0.16 * k)
            p.line([(w * (0.5 - 0.25 * k / 6.0 * 1.1), yy), (w * (0.5 + 0.25 * k / 6.0 * 1.1), yy)], 3.0, "#4a4f58")
        p.line([(w * 0.5, hh * 0.05), (w * 0.5, hh * (0.4 + 0.1 * math.sin(t * 3)))], 3.0, "#2a2a35")
    return kit.card(W, (x, 0.0, z), (h * 0.5, h), paint, anim=True, shadow=True)


def rocket(W, x, z, h=7.0, body="#f4efe6", fin="#d9473a"):
    def paint(p, w, hh):
        p.shape([(w * 0.5, 0), (w * 0.72, hh * 0.28), (w * 0.28, hh * 0.28)], fill=fin, ink=1.0)
        p.rect(w * 0.28, hh * 0.28, w * 0.44, hh * 0.58, body, 1.0, r=6)
        p.circle(w * 0.5, hh * 0.42, w * 0.08, fill="#7fd6ff", ink=1.0)
        p.shape([(w * 0.28, hh * 0.62), (w * 0.08, hh * 0.92), (w * 0.28, hh * 0.86)], fill=fin, ink=1.0)
        p.shape([(w * 0.72, hh * 0.62), (w * 0.92, hh * 0.92), (w * 0.72, hh * 0.86)], fill=fin, ink=1.0)
        p.shape([(w * 0.36, hh * 0.86), (w * 0.5, hh), (w * 0.64, hh * 0.86)], fill="#ffd23a", ink=1.0)
    return kit.card(W, (x, 0.0, z), (h * 0.42, h), paint)


def rowboat(W, x, z, color="#a8784e", length=3.4):
    assemble(W, [dict(b=(0, 0.0, 0, length, 0.35, 1.1), color=color, kind="wood"),
                 dict(b=(length * 0.55, 0.0, 0, 0.6, 0.35, 0.7), color=color, kind="wood"),
                 dict(b=(0, 0.35, 0.0, length * 0.8, 0.06, 0.9), color="#d9c08c", kind="planks")], x=x, z=z)


def wagon(W, x, z, color="#a8784e", load="#d9c08c"):
    assemble(W, [dict(b=(0, 0.5, 0, 2.6, 0.5, 1.3), color=color, kind="wood"),
                 dict(b=(0, 1.0, 0, 2.4, 0.4, 1.1), color=load, kind="wood")], x=x, z=z)
    wheel_card(W, x - 0.8, z + 0.75, r=0.45, col="#5a3c24")
    wheel_card(W, x + 0.8, z + 0.75, r=0.45, col="#5a3c24")


def tent(W, x, z, color="#d9473a", size=3.2):
    def paint(p, w, h):
        p.shape([(w * 0.5, 0), (w, h), (0, h)], fill=color, ink=1.0)
        p.shape([(w * 0.5, h * 0.35), (w * 0.64, h), (w * 0.36, h)], fill="#2a1a10", ink=0.9)
        p.line([(w * 0.5, 0), (w * 0.5, -h * 0.1)], 3.0, "#3a2a1a")
    return kit.card(W, (x, 0.0, z), (size, size * 0.8), paint)


def castle_tower(W, x, z, h=8.0, stone="#a9a39a"):
    assemble(W, [dict(b=(0, 0, 0, 3.2, h, 3.2), color=stone, kind="stone"),
                 dict(b=(0, h, 0, 3.8, 0.5, 3.8), color=stone, kind="stone")] +
             [dict(b=(dx, h + 0.5, dz, 0.9, 0.7, 0.9), color=stone, kind="stone") for dx in (-1.4, 0, 1.4) for dz in (-1.4, 1.4)], x=x, z=z)


def anvil_forge(W, x, z):
    assemble(W, [dict(b=(0, 0, 0, 0.5, 0.6, 0.5), color="#5a4228", kind="wood"),
                 dict(b=(0, 0.6, 0, 1.0, 0.25, 0.45), color="#2a2f38", kind="metal"),
                 dict(b=(0.7, 0.6, 0, 0.5, 0.12, 0.3), color="#2a2f38", kind="metal")], x=x, z=z)
    furnace(W, x - 2.2, z - 0.4)


def mine_entrance(W, x, z):
    tunnel_portal(W, x, z, w=3.8, h=3.0, stone="#7a6a58")
    rails(W, x - 6, x + 0.2, z + 0.9, gauge=0.9)


def telescope(W, x, z):
    assemble(W, [dict(b=(0, 0, 0, 0.15, 1.3, 0.15), color="#5a4228", kind="wood"),
                 dict(b=(0.5, 1.3, 0, 1.5, 0.28, 0.28), color="#b08a5a", kind="metal"),
                 dict(b=(1.3, 1.3, 0, 0.35, 0.38, 0.38), color="#2a2f38", kind="metal")], x=x, z=z)


def treasure_chest(W, x, z, gold=True):
    assemble(W, [dict(b=(0, 0, 0, 1.0, 0.5, 0.6), color="#7a4a24", kind="wood"),
                 dict(b=(0, 0.5, 0, 1.04, 0.22, 0.64), color="#5a3418", kind="wood"),
                 dict(b=(0, 0.2, 0.32, 0.18, 0.2, 0.04), color="#e0b050", kind="metal")], x=x, z=z)
    if gold:
        kit.box(W, x, 0.5, z, 0.9, 0.12, 0.5, color="#e0b050", kind="metal", collide=False)


def telegraph_pole(W, x, z, h=6.0, wire_to=None):
    assemble(W, [dict(b=(0, 0, 0, 0.22, h, 0.22), color="#6a4a30", kind="wood"),
                 dict(b=(0, h - 0.4, 0, 1.6, 0.14, 0.14), color="#6a4a30", kind="wood")], x=x, z=z)
    if wire_to is not None:
        n = int(abs(wire_to - x) / 0.8)
        for i in range(n):
            u = (i + 0.5) / n
            kit.box(W, x + (wire_to - x) * u, h - 0.5 - 0.5 * math.sin(math.pi * u), z, abs(wire_to - x) / n, 0.04, 0.04, color="#1b1b24", kind="metal", collide=False, shadow=False)


def parachute(W, x, y, z, size=3.0, color="#d9473a"):
    def paint(p, w, h):
        p.ellipse(w * 0.5, h * 0.28, w * 0.5, h * 0.26, fill=color, ink=1.0)
        for fx in (0.08, 0.3, 0.5, 0.7, 0.92):
            p.line([(w * fx, h * 0.46), (w * 0.5, h * 0.82)], 1.6, "#3a2a1a")
        p.rect(w * 0.44, h * 0.82, w * 0.12, h * 0.16, "#3b6fd2", 1.0, r=3)
    return kit.card(W, (x, y, z), (size, size), paint, anchor=(0.5, 0.5), shadow=False)


def ferris_wheel(W, x, z, r=4.0):
    def paint(p, w, h, t):
        cx, cy, R = w / 2, h * 0.46, min(w, h) * 0.42
        p.circle(cx, cy, R, fill=None, ink=1.0)
        for k in range(8):
            a = t * 0.4 + k * math.pi / 4
            ex, ey = cx + R * math.cos(a), cy + R * math.sin(a)
            p.line([(cx, cy), (ex, ey)], 2.0, "#6a7080")
            p.rect(ex - 9, ey, 18, 14, ["#d9473a", "#f2c14e", "#3b6fd2", "#4c9a6a"][k % 4], 1.0, r=3)
        p.line([(cx, cy), (w * 0.2, h)], 4.0, "#4a4f58")
        p.line([(cx, cy), (w * 0.8, h)], 4.0, "#4a4f58")
    return kit.card(W, (x, 0.0, z), (r * 2, r * 2), paint, anim=True)


OBJECT_LIBRARY = {
    "rails": rails, "locomotive": locomotive, "railcar": railcar, "tunnel": tunnel_portal, "ship": ship, "biplane": biplane_card,
    "crowd": crowd_stand, "windmill": windmill, "barn": barn, "silo": silo, "field": plowed_field, "cannon": cannon,
    "furnace": furnace, "gas_station": gas_station, "bridge": suspension_bridge, "water_tower": water_tower,
    "lighthouse": lighthouse, "balloon": hot_air_balloon, "derrick": oil_derrick, "rocket": rocket, "rowboat": rowboat,
    "wagon": wagon, "tent": tent, "castle_tower": castle_tower, "forge": anvil_forge, "mine": mine_entrance,
    "telescope": telescope, "chest": treasure_chest, "telegraph": telegraph_pole, "parachute": parachute, "ferris_wheel": ferris_wheel,
}
