"""The Tiny Hole In Every Plane Window (Hindi). Places: cabin (0), window studio (60), lab cutaways (116), cricket ground (180), fog room (240), sky (300)."""
from rc.api import *
import importlib.util, sys, math
import numpy as np

SEED = 97


def _load(S):
    sys.path.insert(0, str(S.dir))
    sp = importlib.util.spec_from_file_location("so_win", str(S.dir / "objects.py"))
    M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
    return M


def build(S):
    W, R = S.W, S.rand
    END = S.end
    M = _load(S)
    WD = S.words
    lines = [ln.split() for ln in open(str(S.dir / "script_hi.txt"), encoding="utf-8").read().strip().splitlines()]
    starts, c = [], 0
    for ln in lines:
        starts.append(c); c += len(ln)

    def A(line, off=0, lead=0.0):
        i = min(starts[line] + off, len(WD) - 1)
        return max(0.0, WD[i]["start"] - lead)

    p_cab = make_palette(R.fork(1), family="blue", accent="orange")
    p_stu = make_palette(R.fork(2), family="indigo", accent="amber")
    p_lab = make_palette(R.fork(3), family="teal", accent="orange")
    p_fog = make_palette(R.fork(4), family="mint", accent="pink")
    p_cri = make_palette(R.fork(5), family="olive", accent="amber")
    sky = ("#3a7fdb", "#f0e4c4")
    L_cab = S.light("cab", "interior", p_cab, grade=dict(warm=0.08, cool=0.06, contrast=0.22), bloom=0.9)
    L_stu = S.light("stu", "interior", p_stu, grade=dict(warm=0.06, cool=0.1, contrast=0.28), bloom=1.0)
    L_lab = S.light("lab", "night", p_lab, grade=dict(warm=0.0, cool=0.12, contrast=0.3), bloom=1.1)
    L_fog = S.light("fog", "interior", p_fog, grade=dict(warm=0.04, cool=0.1, contrast=0.22), bloom=0.9)
    L_cri = S.light("cri", "day", p_cri, sky=sky, haze="#dfe6ee", haze_k=0.003, exposure=1.0,
                    sun=dict(dir=(-0.35, 0.5, 0.45), color="#fff1d6", k=0.5), amb=dict(color="#e6ecf4", k=0.8),
                    grade=dict(warm=0.08, cool=0.05, contrast=0.2), bloom=0.7)
    L_sky = S.light("skyl", "day", p_cab, sky=("#2f6fd0", "#fbe9c8"), haze="#eaf3fb", haze_k=0.0015, exposure=1.05,
                    sun=dict(dir=(-0.4, 0.6, 0.3), color="#fff3d8", k=0.6), amb=dict(color="#e8f0fb", k=0.8),
                    grade=dict(warm=0.06, cool=0.06, contrast=0.2), bloom=0.8)
    kit.ground(W, kind="slabs", color="#e9f1f8", size=900, centre=(150, 0))
    kit.clouds(W, n=12, seed=21, height=(10, 30), dist=(60, 160))

    CX, SX, LX, KX, FX, JX = 0.0, 60.0, 116.0, 180.0, 240.0, 300.0
    # cabin
    stc = build_set(W, palette=p_cab, rooms=[{"id": "cab", "x": CX, "z": 0.0, "w": 4.2, "d": 11.0, "h": 2.5,
        "floor": {"kind": "flat", "color": "#6a7280"}, "wall": {"kind": "plaster", "color": "#e6dfcc"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "e", "kind": "window", "at": -3.6 + 1.2 * i, "w": 0.5, "h": 0.7, "sill": 1.0} for i in range(7)]}])
    for i in range(7):
        z = -3.6 + 1.2 * i
        for dx in (0.9, 0.2, -0.5):
            prop.armchair(W, p_cab, x=CX + dx, z=z, ry=90)
        prop.armchair(W, p_cab, x=CX - 1.4, z=z, ry=90)
    for i in range(4):
        kit.box(W, CX + 1.7, 2.2, -4 + 2.6 * i, 0.5, 0.35, 2.2, color="#d8d0bc", kind="plaster")
    # window studio
    sts = build_set(W, palette=p_stu, rooms=[{"id": "stu", "x": SX, "z": 0.0, "w": 10.0, "d": 6.0, "h": 3.6,
        "floor": {"kind": "flat", "color": "#2c3350"}, "wall": {"kind": "plaster", "color": "#33405f"}, "ceiling": True, "open": ["s"]}])
    M.window_wall(W, SX, -2.4)
    # lab cutaways
    stl = build_set(W, palette=p_lab, rooms=[{"id": "lab", "x": LX, "z": 0.0, "w": 26.0, "d": 7.0, "h": 5.2,
        "floor": {"kind": "flat", "color": "#16222c"}, "wall": {"kind": "plaster", "color": "#102430"}, "ceiling": True, "open": ["s"]}])
    M.cutaway_normal(W, LX, -3.1)
    M.cutaway_fail(W, LX + 8.0, -3.1)
    M.pressure_card(W, LX - 8.0, -3.1)
    # cricket ground
    kit.panel(W, (KX, 0.02, 0), (50, 36), lambda p, w, h: p.rect(0, 0, w, h, "#7fae56", 0.0), axis="h", name="grass")
    M.cricket_bench(W, KX, 0.0)
    for k in range(5):
        kit.tree(W, x=KX - 14 + 7 * k, z=-14, seed=30 + k) if hasattr(kit, "tree") else None
    # fog comparison
    stf = build_set(W, palette=p_fog, rooms=[{"id": "fog", "x": FX, "z": 0.0, "w": 7.0, "d": 5.0, "h": 3.4,
        "floor": {"kind": "flat", "color": "#6b8a7e"}, "wall": {"kind": "plaster", "color": "#b8d4c8"}, "ceiling": True, "open": ["s"]}])
    M.fogged_window(W, FX, -1.9)
    # jet in the sky
    M.jet(W, JX, 0.0, 0.0, 1.0)

    # cast
    pax = obj.person(S, R, "pax", (CX + 0.2, 0.2), "#d8704a", 61, hairStyle="short", outfit="tee")
    eng = obj.person(S, R, "eng", (SX + 2.2, -1.2), "#e8e8e0", 62, hairStyle="short", outfit="lab", glasses="round")
    eng2 = obj.person(S, R, "eng2", (LX + 3.0, -1.5), "#e8e8e0", 63, hairStyle="side", outfit="lab", fem=True)
    for pp in (pax, eng, eng2):
        pp.hide(0)

    def show_at(pp, t, pos=None, face="neutral", arms="idle"):
        if pos: pp.place(t - 0.05, pos)
        pp.show(t - 0.04); pp.face(t, face).arms(t, arms)

    show_at(eng, A(1, 0, 0.1), (SX + 1.9, -1.0), "determined", "point")
    eng.hide(A(1, 9, 0.2))
    show_at(eng2, A(6, 0, 0.05), (LX + 3.0, -1.5), "thinking", "think")
    eng2.face(A(7, 0), "happy").arms(A(7, 0), "point")
    eng2.hide(A(10, 0, 0.3))
    show_at(eng, A(14, 0, 0.3), (SX + 1.9, -1.0), "happy", "point")
    eng.hide(A(14, 5, 0.2))

    S.hud.chip(0.2, 2.1, "PLANE WINDOW HOLE", pos=(0.5, 0.18), color="#ffd23a")
    S.hud.chip(A(0, 6), A(0, 6) + 3.4, "35,000 FT UP", pos=(0.5, 0.18), color="#ff7a6a")
    S.hud.chip(A(3, 5), A(3, 5) + 1.6, "OUTER", pos=(0.5, 0.18), color="#7dd3ff")
    S.hud.chip(A(3, 7), A(3, 7) + 1.6, "MIDDLE", pos=(0.5, 0.18), color="#ffd23a")
    S.hud.chip(A(3, 10), A(3, 10) + 1.6, "INNER", pos=(0.5, 0.18), color="#7dff9a")
    S.hud.chip(A(5, 6), A(5, 6) + 2.8, "CABIN PUSHES OUT", pos=(0.5, 0.18), color="#ff7a6a")
    S.hud.chip(A(7, 0), A(7, 0) + 2.6, "HOLE: MIDDLE PANE", pos=(0.5, 0.18), color="#ffd23a")
    S.hud.chip(A(9, 0), A(9, 0) + 2.8, "OUTER TAKES ALL", pos=(0.5, 0.18), color="#ff7a6a")
    S.hud.chip(A(11, 0), A(11, 0) + 3.2, "OUTER CRACKS: MIDDLE HOLDS", pos=(0.5, 0.18), color="#ffd23a")
    S.hud.chip(A(12, 0), A(12, 0) + 2.8, "HOLE = BACKUP SAFE", pos=(0.5, 0.18), color="#7dff9a")
    S.hud.chip(A(13, 0), A(13, 0) + 2.8, "ALSO STOPS FOG", pos=(0.5, 0.18), color="#7dd3ff")
    obj.dust(S, 0, END, (SX, 1.4, -1.0), spread=3.0, count=10, color="#f4f1e0")
    obj.sparkle(S, A(14, 5), END, (SX, 1.0, -2.1), spread=0.7, count=12, color="#ffe9a0")

    HOLE = (SX, 1.0, -2.1)              # the breather hole on the window wall
    LH = lambda dx: (LX + dx - 0.15, 0.76, -3.0)   # hole in a cutaway card
    pe = lambda pp, t: (lambda e: [e[0], e[1] - 0.4, e[2]])(pp.eyes(t))
    cam = [
        {"t": 0.0, **aim(HOLE, 1.9, yaw=10, height=0.0, fov=26), "light": L_stu},
        cut(A(0, 6, 0.1), aim((JX, 3.0, 0.0), 46.0, yaw=-38, height=7.0, fov=42), move="push", light=L_sky),
        dissolve(A(0, 14, 0.1), aim((SX, 1.5, -2.2), 7.5, yaw=-12, height=1.5, fov=42), tframes=5, light=L_stu),
        cut(A(1, 0, 0.1), aim((SX + 0.9, 1.0, -1.8), 11.0, yaw=-18, height=1.0, fov=46), move="push"),
        go(A(1, 8), aim(HOLE, 2.6, yaw=8, height=0.0, fov=28), 36),
        whip(A(2, 0, 0.2), aim((CX + 2.0, 1.1, 0.0), 2.9, yaw=-75, height=1.0, fov=46), tframes=6, light=L_cab),
        go(A(2, 5), aim((CX + 2.05, 1.3, 0.3), 1.9, yaw=-80, height=1.2, fov=36), 40),
        cut(A(2, 9, 0.05), aim(HOLE, 1.5, yaw=4, height=0.0, fov=24), move="push", light=L_stu),
        dissolve(A(3, 0, 0.2), aim((LX, 1.9, -3.0), 11.5, yaw=0, height=1.9, fov=44), tframes=7, light=L_lab),
        go(A(3, 4), aim((LX - 0.7, 2.2, -3.0), 5.0, yaw=0, height=1.8, fov=34), 40),
        go(A(3, 8), aim((LX - 0.05, 2.2, -3.0), 5.0, yaw=0, height=1.8, fov=34), 30),
        go(A(3, 11), aim((LX + 0.4, 2.2, -3.0), 5.0, yaw=0, height=1.8, fov=34), 30),
        go(A(4, 0, 0.1), aim((LX + 0.4, 1.8, -3.0), 3.2, yaw=-6, height=1.2, fov=30), 36),
        whip(A(5, 0, 0.2), aim((LX - 8.0, 1.8, -3.0), 10.5, yaw=-8, height=1.8, fov=44), tframes=6, light=L_lab),
        go(A(5, 10), aim((LX - 8.4, 1.8, -3.0), 5.2, yaw=6, height=1.4, fov=34), 40),
        cut(A(6, 0, 0.05), aim(LH(0.0), 4.5, yaw=-6, height=0.7, fov=34), move="push", light=L_lab),
        go(A(6, 6), aim(LH(0.0), 2.4, yaw=0, height=0.4, fov=28), 36),
        go(A(7, 0, 0.2), aim((LX, 1.6, -3.0), 6.2, yaw=-18, height=1.2, fov=38), 36),
        go(A(8, 0, 0.2), aim(LH(0.0), 2.6, yaw=0, height=0.4, fov=28), 36),
        go(A(8, 12), aim((LX + 0.05, 1.8, -3.0), 4.2, yaw=0, height=1.2, fov=32), 36),
        go(A(9, 0, 0.2), aim((LX - 0.75, 2.2, -3.0), 4.6, yaw=0, height=1.6, fov=32), 36),
        dissolve(A(10, 0, 0.2), aim((KX - 0.5, 0.9, 0.0), 11.0, yaw=-24, height=2.0, fov=44), tframes=7, light=L_cri),
        go(A(10, 4), aim((KX + 1.5, 0.9, -0.6), 9.5, yaw=-16, height=1.6, fov=42), 40),
        go(A(10, 8), aim((KX + 6.0, 1.0, -2.0), 5.2, yaw=-14, height=0.8, fov=38), 36),
        dissolve(A(11, 0, 0.2), aim((LX + 8.0, 1.9, -3.0), 11.0, yaw=0, height=1.9, fov=44), tframes=7, light=L_lab),
        go(A(11, 7), aim((LX + 7.4, 2.2, -3.0), 5.0, yaw=0, height=1.6, fov=34), 36),
        go(A(11, 12), aim((LX + 8.2, 1.2, -3.0), 4.0, yaw=0, height=0.8, fov=32), 36),
        dissolve(A(12, 0, 0.2), aim((SX, 1.5, -2.2), 5.5, yaw=-10, height=1.4, fov=38), tframes=6, light=L_stu),
        go(A(12, 5), aim(HOLE, 2.0, yaw=6, height=0.0, fov=26), 36),
        dissolve(A(13, 0, 0.2), aim((FX, 1.3, -1.9), 7.0, yaw=-10, height=1.3, fov=40), tframes=6, light=L_fog),
        go(A(13, 6), aim((FX + 0.4, 1.2, -1.9), 3.8, yaw=6, height=1.0, fov=32), 36),
        dissolve(A(14, 0, 0.3), aim((SX + 0.9, 1.0, -1.8), 11.0, yaw=-18, height=1.0, fov=46), tframes=7, light=L_stu),
        go(A(14, 6), aim(HOLE, 2.4, yaw=8, height=0.0, fov=28), 40),
        cut(A(14, 10, 0.1), aim((JX, 3.0, 0.0), 56.0, yaw=-40, height=9.0, fov=44), move="push", light=L_sky),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    for k in cam:
        if k.get("move") == "locked": k["move"] = "push"
    extra = []
    for i in range(len(cam) - 1):
        k, n = cam[i], cam[i + 1]
        gap = n["t"] - k["t"]
        if gap > 2.6 and "pos" in k:
            pos, look = np.array(k["pos"]), np.array(k["look"])
            extra.append(go(k["t"] + gap * 0.5, {"pos": (look + (pos - look) * 0.84).tolist(), "look": look.tolist(), "fov": k["fov"]}, 36))
    cam = sorted(cam + extra, key=lambda k: k["t"])
    return {"camera": cam, "kicks": []}
