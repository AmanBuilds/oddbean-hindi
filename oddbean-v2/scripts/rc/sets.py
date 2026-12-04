"""Interiors: connected rooms with doors, arches and windows cut into painted walls, plus theme dressing.

    set_ = build_set(W, palette=pal, rooms=[{ "id": "lab", "x": 0, "z": 0, "w": 6, "d": 5, "h": 3.2,
              "floor": {"kind": "tiles", "color": pal.floor, "check": pal.floor2}, "wall": {"kind": "plaster", "color": pal.wall},
              "ceiling": True, "open": ["s"],
              "openings": [{"side": "n", "kind": "window", "at": 1.2, "w": 1.4, "h": 1.2, "sill": 1.0},
                           {"side": "e", "kind": "door", "at": 0.0}] }])
    set_.rooms["lab"]  -> room info (walls by side, floor quad, bounds) ; set_.windows ; set_.doors
    dress(W, set_.rooms["lab"], "lab", pal=pal, keep_clear=[(x, z, r)], centre=True, fixture=fn)
Sides: n = back (-z), s = front (+z, open toward the camera by default), e = +x, w = -x.
'at' = offset along the wall from its centre, positive to the right as seen from inside the room.
Opening kinds: window, door (closed, painted), doorway / arch (open, walk-through).
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from .core import INK, Rand, rgb, shade
from .paint import PAINTERS
from .pen import Pen, ell, rrect
from .world import Quad, Tex, v3
from . import props as P


class Room(dict):
    __getattr__ = dict.__getitem__


class SetInfo:
    def __init__(self):
        self.rooms, self.windows, self.doors = {}, [], []


def _wall_geo(r, side):
    x, z, w, d, h = r["x"], r["z"], r["w"], r["d"], r["h"]
    if side == "n":
        return np.array([x - w / 2, h, z - d / 2]), np.array([w, 0, 0.0]), (0, 0, 1), w
    if side == "s":
        return np.array([x + w / 2, h, z + d / 2]), np.array([-w, 0, 0.0]), (0, 0, -1), w
    if side == "e":
        return np.array([x + w / 2, h, z - d / 2]), np.array([0, 0, d * 1.0]), (-1, 0, 0), d
    return np.array([x - w / 2, h, z + d / 2]), np.array([0, 0, -d * 1.0]), (1, 0, 0), d


def _paint_wall(L, h, kind, color, trim, openings, seed, ppm):
    W_, H_ = max(8, int(L * ppm)), max(8, int(h * ppm))
    img = PAINTERS.get(kind, PAINTERS["plaster"])(W_, H_, color, seed=seed, ppm=ppm)
    img = img.convert("RGBA")
    a = np.asarray(img).copy()
    a[..., 3] = 255
    img = Image.fromarray(a, "RGBA")
    k = ppm / 100.0
    p = Pen(W_, H_, scale=k, ink_px=0.9 * k, ss=2)
    p.paste(img, 0, 0)
    wc, hc = L * 100, h * 100
    # skirting board and a picture rail
    p.rect(-2, hc - 12, wc + 4, 14, trim, 0.7)
    p.fill([(0, hc - 13), (wc, hc - 13), (wc, hc - 11), (0, hc - 11)], shade(trim, .3))
    holes = []
    for o in openings:
        kind_o = o.get("kind", "window")
        ow = o.get("w", 1.4 if kind_o == "window" else 1.2 if kind_o == "arch" else 0.95) * 100
        oh = o.get("h", 1.2 if kind_o == "window" else 2.3 if kind_o == "arch" else 2.1) * 100
        sill = o.get("sill", 0.95 if kind_o == "window" else 0.0) * 100
        cx = wc / 2 + o.get("at", 0.0) * 100
        top = hc - sill - oh
        tr = 9
        if kind_o == "arch":
            shape = [(cx - ow / 2, hc)] + ell(cx, top + ow / 2, ow / 2, ow / 2, 180, 360) + [(cx + ow / 2, hc)]
            outer = [(cx - ow / 2 - tr, hc)] + ell(cx, top + ow / 2, ow / 2 + tr, ow / 2 + tr, 180, 360) + [(cx + ow / 2 + tr, hc)]
            p.shape(outer, trim, 1.0)
            holes.append(("poly", shape))
        else:
            p.rect(cx - ow / 2 - tr, top - tr, ow + 2 * tr, oh + tr + (0 if sill == 0 else tr), trim, 1.0, r=2)
            if kind_o == "window":
                p.rect(cx - ow / 2 - tr - 6, top + oh + tr - 2, ow + 2 * tr + 12, 9, shade(trim, .2), 0.8)
            if kind_o == "door":
                dc = o.get("color", "#8a4a32")
                p.rect(cx - ow / 2, top, ow, oh, dc, 0.8)
                for j in range(2):
                    p.rect(cx - ow / 2 + 12, top + 14 + j * oh * .46, ow - 24, oh * .38, shade(dc, -.12), 0.5, r=3)
                p.circle(cx + ow * .34, top + oh * .52, 4.5, "#e2b84a", 0.5)
                if o.get("sign"):
                    p.rect(cx - 26, top + oh * .3, 52, 18, "#f1e4c4", 0.5, r=2)
                    p.text(cx, top + oh * .3 + 9, o["sign"], 10, "Montserrat-ExtraBold", INK, "mm", max_w=48)
            else:
                holes.append(("rect", (cx - ow / 2, top, ow, oh)))
        o["_px"] = (cx, top, ow, oh, sill)
    out = np.asarray(p.image()).copy()
    # cut the holes; windows keep their bars and a faint glass tint
    m = Image.new("L", (out.shape[1], out.shape[0]), 0)
    dm = ImageDraw.Draw(m)
    for kind_h, g in holes:
        if kind_h == "rect":
            x0, y0, ww, hh = g
            dm.rectangle((x0 * k, y0 * k, (x0 + ww) * k, (y0 + hh) * k), fill=255)
        else:
            dm.polygon([(x * k, y * k) for x, y in g], fill=255)
    mm = np.asarray(m) > 0
    out[mm, 3] = 0
    q = Pen(out.shape[1], out.shape[0], scale=k, ink_px=0.9 * k, ss=1)
    q.paste(Image.fromarray(out, "RGBA"), 0, 0)
    for o in openings:
        if o.get("kind", "window") != "window":
            continue
        cx, top, ow, oh, sill = o["_px"]
        q.rect(cx - ow / 2, top, ow, oh, "#cfeaf866", 0)
        bars = o.get("bars", 1)
        for j in range(1, bars + 1):
            xx = cx - ow / 2 + ow * j / (bars + 1)
            q.rect(xx - 3, top, 6, oh, trim, 0.4)
        q.rect(cx - ow / 2, top + oh / 2 - 3, ow, 6, trim, 0.4)
        q.shape([(cx - ow / 2 + 8, top + oh - 10), (cx - ow / 2 + ow * .35, top + 8), (cx - ow / 2 + ow * .48, top + 8), (cx - ow / 2 + 8, top + oh * .6)], "#ffffff30", 0)
    return q.image()


def build_set(W, palette=None, rooms=(), seed=1):
    pal = palette or {}
    info = SetInfo()
    existing = []      # (axis, coord, lo, hi, quad, has_openings)
    for ri, r in enumerate(rooms):
        r = dict(r)
        r.setdefault("x", 0.0); r.setdefault("z", 0.0); r.setdefault("w", 6.0); r.setdefault("d", 5.0); r.setdefault("h", 3.2)
        rid = r.get("id", f"room{ri}")
        fl = dict(kind="planks", color=pal.get("floor", "#a87a4e")) | dict(r.get("floor", {}))
        wl = dict(kind="plaster", color=pal.get("wall", "#e8d6b4")) | dict(r.get("wall", {}))
        trim = r.get("trim", pal.get("trim", "#4a3a3a"))
        x, z, w, d, h = r["x"], r["z"], r["w"], r["d"], r["h"]
        from .paint import mat
        ft = mat(fl["kind"] if fl["kind"] != "check" else "tiles", fl["color"], w, d, seed=seed + ri,
                 **({"check": fl["check"]} if fl.get("check") else {}))
        floor = Quad((x - w / 2, 0.001, z - d / 2), (w, 0, 0), (0, 0, d), ft, layer=1, normal=(0, 1, 0), name=f"{rid}.floor")
        W.add(floor)
        room = Room(id=rid, x=x, z=z, w=w, d=d, h=h, floor=floor, walls={}, openings=[], pal=pal, bounds=(x - w / 2, z - d / 2, x + w / 2, z + d / 2))
        opens = r.get("open", ["s"])
        for side in ("n", "e", "w", "s"):
            if side in opens:
                continue
            P0, U, n, L = _wall_geo(r, side)
            ops = [dict(o) for o in r.get("openings", []) if o.get("side") == side]
            axis = "z" if side in ("n", "s") else "x"
            coord = P0[2] if axis == "z" else P0[0]
            lo = min(P0[0], P0[0] + U[0]) if axis == "z" else min(P0[2], P0[2] + U[2])
            hi = max(P0[0], P0[0] + U[0]) if axis == "z" else max(P0[2], P0[2] + U[2])
            dup = None
            for e in existing:
                if e[0] == axis and abs(e[1] - coord) < 0.02 and min(hi, e[3]) - max(lo, e[2]) > 0.9 * min(hi - lo, e[3] - e[2]):
                    dup = e
            if dup is not None:
                if not ops:
                    room["walls"][side] = dup[4]
                    continue
                if dup[4] in W.planes:
                    W.planes.remove(dup[4])
                existing.remove(dup)
            ppm = min(180, 2000 / max(L, h))
            img = _paint_wall(L, h, wl["kind"], wl["color"] if side == "n" else shade(wl["color"], -.04), trim, ops, seed + ri * 7 + ord(side), ppm)
            q = Quad(P0, U, np.array([0, -h, 0.0]), Tex(img), layer=2, normal=n, ink=0.55, two_sided=True,
                     ink_edges=(1 if r.get("ceiling", True) else 0, 1, 1, 1), name=f"{rid}.{side}")
            W.add(q)
            existing.append((axis, coord, lo, hi, q, bool(ops)))
            room["walls"][side] = q
            q.collide = None
            for o in ops:
                cx_cm, top_cm, ow_cm, oh_cm, sill_cm = o["_px"]
                u = cx_cm / 100.0 / L
                centre = P0 + U * u + np.array([0, -(top_cm + oh_cm / 2) / 100.0, 0])
                ent = dict(room=rid, side=side, kind=o.get("kind", "window"), centre=centre.tolist(), normal=list(n),
                           w=ow_cm / 100, h=oh_cm / 100, wall=q)
                room["openings"].append(ent)
                (info.windows if ent["kind"] == "window" else info.doors).append(ent)
        if r.get("ceiling", True):
            cc = r.get("ceilingColor", pal.get("ceiling", "#efe9e0"))
            cq = Quad((x - w / 2, h, z + d / 2), (w, 0, 0), (0, 0, -d), mat("plaster", cc, w, d), layer=2, normal=(0, -1, 0),
                      two_sided=False, ink=None, name=f"{rid}.ceiling")
            W.add(cq)
            room["ceiling"] = cq
        info.rooms[rid] = room
    allinfo = getattr(W, "set_info", None)
    if allinfo is None:
        allinfo = W.set_info = SetInfo()
    allinfo.rooms.update(info.rooms)
    allinfo.windows += info.windows
    allinfo.doors += info.doors
    return info


# ================================================================ dressing
THEMES = {
    "office": dict(floor=[("desk_set", 1.6, .75), ("filing_cabinet", .5, .6), ("water_cooler", .45, .4), ("plant", .6, .5), ("bookshelf", 1.0, .32), ("printer_cab", .9, .5)],
                   wall=["whiteboard", "clock", "calendar", "notice_board", "poster", "vent"], centre="rug"),
    "home": dict(floor=[("sofa", 2.0, .85), ("bookshelf", 1.0, .32), ("plant", .6, .5), ("floor_lamp", .5, .5), ("lamp_cab", .9, .5), ("armchair", 1.0, .85)],
                 wall=["frame", "clock", "frame", "wall_shelf", "curtain"], centre="rug"),
    "kitchen": dict(floor=[("counter", 1.6, .6), ("stove", .7, .62), ("sink", 1.0, .6), ("fridge", .7, .65), ("shelf", 1.0, .4)],
                    wall=["clock", "wall_shelf", "calendar"], centre="table_set"),
    "shop": dict(floor=[("shop_shelf", 1.2, .4), ("shop_shelf", 1.2, .4), ("counter", 2.0, .6), ("crate_stack", 1.3, .6), ("barrel", .6, .6), ("shop_shelf", 1.2, .4)],
                 wall=["poster", "clock", "poster"], centre=None),
    "lab": dict(floor=[("lab_bench", 2.2, .7), ("shelf", 1.0, .4), ("filing_cabinet", .5, .6), ("desk_set", 1.6, .75), ("plant", .6, .5)],
                wall=["whiteboard", "poster", "clock", "vent"], centre=None),
    "classroom": dict(floor=[("bookshelf", 1.0, .32), ("plant", .6, .5), ("cabinet", .9, .5), ("bookshelf", 1.0, .32)],
                      wall=["whiteboard", "poster", "clock", "calendar"], centre="desks"),
    "workshop": dict(floor=[("workbench", 2.0, .75), ("crate_stack", 1.3, .6), ("barrel", .6, .6), ("ladder", .5, .2), ("shelf", 1.0, .4)],
                     wall=["tool_board", "clock", "vent"], centre=None),
    "hall": dict(floor=[("bench", 1.6, .38), ("plant", .6, .5), ("bench", 1.6, .38), ("plant", .6, .5)],
                 wall=["frame", "clock", "frame", "notice_board"], centre="rug"),
    "cell": dict(floor=[("bed", 1.4, 2.0), ("bin", .4, .4), ("sink", 1.0, .6)], wall=["vent", "calendar"], centre=None),
    "tavern": dict(floor=[("counter", 2.4, .6), ("barrel", .6, .6), ("shelf", 1.0, .4), ("barrel", .6, .6), ("crate_stack", 1.3, .6)],
                   wall=["poster", "frame", "wall_shelf"], centre="round_set"),
}


def _place_floor(W, pal, kind, x, z, ry):
    if kind == "desk_set":
        o = P.desk(W, pal, x, z, ry=ry)
        P.monitor(W, pal, x - .1, z - .08, y=o.top)
        P.mug(W, pal, x + .45, z + .1, y=o.top)
        cx = x + math.sin(math.radians(ry)) * .55
        cz = z + math.cos(math.radians(ry)) * .55
        P.chair(W, pal, cx - .1, cz, ry=ry + 180)
    elif kind == "printer_cab":
        o = P.cabinet(W, pal, x, z, ry=ry)
        P.printer(W, pal, x, z, y=o.top)
    elif kind == "lamp_cab":
        o = P.cabinet(W, pal, x, z, ry=ry, h=.75)
        P.lamp(W, pal, x - .2, z, y=o.top)
        P.book_pile(W, pal, x + .2, z, y=o.top)
    elif kind == "table_set":
        o = P.table(W, pal, x, z, ry=ry, w=1.2, d=.8)
        for s in (-1, 1):
            P.chair(W, pal, x + s * .75, z, ry=-90 * s)
        P.mug(W, pal, x, z, y=o.top)
    elif kind == "round_set":
        P.round_table(W, pal, x, z)
        for s in (-1, 1):
            P.stool(W, pal, x + s * .7, z + .1)
    else:
        f = getattr(P, kind)
        try:
            f(W, pal, x, z, ry=ry)
        except TypeError:
            f(W, pal, x, z)


def dress(W, room, theme="office", pal=None, set=None, keep_clear=(), centre=False, fixture=None, seed=3, density=1.0):
    """fill a room with theme props along the walls (and wall decor), leaving keep_clear circles [(x, z, r)] free.
    returns the number of props placed"""
    pal = pal or room.get("pal")
    T = THEMES.get(theme, THEMES["office"])
    r = Rand(seed)
    x0, z0, x1, z1 = room["bounds"]
    n = 0

    def clear(x, z, rad):
        for cx, cz, cr in keep_clear:
            if math.hypot(x - cx, z - cz) < cr + rad:
                return False
        return True

    def free_spans(side, L):
        spans = [(0.15, L - 0.15)]
        for o in room["openings"]:
            if o["side"] != side:
                continue
            c = v3(o["centre"])
            q = room["walls"][side]
            u = float((c - q.P0) @ (q.U / np.linalg.norm(q.U)))
            lo, hi = u - o["w"] / 2 - .15, u + o["w"] / 2 + .15
            if o["kind"] == "window" and c[1] - o["h"] / 2 > 1.0:
                continue  # furniture can stand under a high window
            new = []
            for a, b in spans:
                if hi <= a or lo >= b:
                    new.append((a, b))
                else:
                    if lo > a:
                        new.append((a, lo))
                    if hi < b:
                        new.append((hi, b))
            spans = new
        return spans

    items = list(T["floor"])
    queue = [items[i % len(items)] for i in range(int(len(items) * density) + 1)]
    for side in ("n", "e", "w"):
        q = room["walls"].get(side)
        if q is None:
            continue
        L = float(np.linalg.norm(q.U))
        Ud = q.U / L
        nrm = q.n
        ry = {"n": 0, "e": -90, "w": 90}[side]
        for a, b in free_spans(side, L):
            u = a + r.range(0, .3)
            while queue:
                kind, wdt, dep = queue[0]
                if u + wdt > b:
                    break
                cpos = q.P0 + Ud * (u + wdt / 2) + nrm * (dep / 2 + .04)
                if clear(cpos[0], cpos[2], max(wdt, dep) / 2):
                    _place_floor(W, pal, kind, cpos[0], cpos[2], ry)
                    n += 1
                    queue.pop(0)
                    u += wdt + r.range(.15, .45)
                else:
                    u += .3
            if not queue:
                break
    # wall decor on the back wall (and the side walls if there is room)
    deco = list(T["wall"])
    for side in ("n", "e", "w"):
        q = room["walls"].get(side)
        if q is None or not deco:
            continue
        L = float(np.linalg.norm(q.U))
        Ud = q.U / L
        slots = int(L / 1.4)
        for k in range(slots):
            if not deco:
                break
            u = (k + .5) * L / slots
            c = q.P0 + Ud * u
            ok = True
            for o in room["openings"]:
                if o["side"] == side and abs(float((v3(o["centre"]) - q.P0) @ Ud) - u) < o["w"] / 2 + .6:
                    ok = False
            if not ok:
                continue
            kind = deco.pop(0)
            y = {"clock": 2.35, "vent": 2.75, "curtain": 1.6}.get(kind, 1.65)
            ry = {"n": 0, "e": -90, "w": 90}[side]
            pos = c + q.n * .012
            f = getattr(P, kind)
            if kind == "wall_shelf":
                pos = c + q.n * .14
                f(W, pal, pos[0], 1.75, pos[2], ry=ry)
            else:
                f(W, pal, pos[0], y, pos[2], ry=ry, on=q)
            n += 1
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2 + .3
    if centre and T.get("centre"):
        c = T["centre"]
        if c == "rug":
            P.rug(W, pal, cx, cz)
        elif c == "desks":
            for i in (-1, 1):
                for j in (0, 1):
                    if clear(cx + i * .9, cz + j * 1.1, .5):
                        P.desk(W, pal, cx + i * .9, cz + j * 1.1, w=1.0, d=.55)
                        P.chair(W, pal, cx + i * .9, cz + j * 1.1 + .5, ry=180)
        elif clear(cx, cz, .9):
            _place_floor(W, pal, c, cx, cz, 0)
        n += 1
    if fixture:
        fixture(W, dict(x=cx, y=room["h"] - .02, z=(z0 + z1) / 2, room=room))
    return n
