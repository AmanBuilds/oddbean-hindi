"""Why Does Every Pen Cap Have a Hole? (Hindi). ISO 11540 and the UK nine children, 1970 to 1984.
Places: pen factory (0), classroom 1978 (60), x-ray room (120), engineers' workshop 1990 (180), classroom today (240).
All timings come from script lines (first word of each sentence) and word offsets."""
from rc.api import *
import importlib.util
import sys
import math
import numpy as np

SEED = 83


def _load(S):
    sys.path.insert(0, str(S.dir))
    sp = importlib.util.spec_from_file_location("so_pen", str(S.dir / "objects.py"))
    M = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(M)
    return M


def build(S):
    W, R = S.W, S.rand
    END = S.end
    M = _load(S)
    WD = S.words
    L1 = 2 / 30
    lines = [ln.split() for ln in open(str(S.dir / "script_hi.txt"), encoding="utf-8").read().strip().splitlines()]
    starts, c = [], 0
    for ln in lines:
        starts.append(c)
        c += len(ln)

    def A(line, off=0, lead=0.0):
        i = min(starts[line] + off, len(WD) - 1)
        return max(0.0, WD[i]["start"] - lead)

    # palettes and lights (one family per place, no peach everywhere)
    p_fac = make_palette(R.fork(1), family="orange", accent="teal")
    p_c78 = make_palette(R.fork(2), family="olive", accent="amber")
    p_xr = make_palette(R.fork(3), family="teal", accent="blue")
    p_ws = make_palette(R.fork(4), family="indigo", accent="orange")
    p_c26 = make_palette(R.fork(5), family="mint", accent="pink")
    sky = ("#3a7fdb", "#f0e4c4")
    L_fac = S.light("fac", "interior", p_fac, grade=dict(warm=0.1, cool=0.05, contrast=0.24), bloom=0.9)
    L_c78 = S.light("c78", "interior", p_c78, grade=dict(warm=0.12, cool=0.04, contrast=0.22), bloom=0.9)
    L_xr = S.light("xr", "night", p_xr, grade=dict(warm=0.0, cool=0.12, contrast=0.28), bloom=1.1)
    L_ws = S.light("ws", "interior", p_ws, grade=dict(warm=0.06, cool=0.1, contrast=0.26), bloom=0.9)
    L_c26 = S.light("c26", "day", p_c26, sky=sky, haze="#dfe6ee", haze_k=0.003, exposure=1.0,
                    sun=dict(dir=(-0.35, 0.5, 0.45), color="#fff1d6", k=0.5), amb=dict(color="#e6ecf4", k=0.8),
                    grade=dict(warm=0.06, cool=0.06, contrast=0.2), bloom=0.7)
    kit.ground(W, kind="slabs", color="#aeb0a2", size=900, centre=(120, 0))
    kit.hills(W, color="#9fb0a0", dist=230, n=5, height=9.0, seed=9)
    kit.clouds(W, n=9, seed=14, height=(26, 50), dist=(95, 190))

    FX, CX78, XX, WX, CX26 = 0.0, 60.0, 120.0, 180.0, 240.0
    M.factory(W, p_fac, FX, 0.0)
    M.hero_pen(W, FX + 2.6, 2.6, ry=0, s=2.4)
    M.pen_crate(W, FX - 4.6, 2.8)
    M.classroom(W, p_c78, CX78, 0.0, era="1978")
    M.xray_room(W, p_xr, XX, 0.0)
    M.workshop(W, p_ws, WX, 0.0)
    M.classroom(W, p_c26, CX26, 0.0, era="2026")

    # cast
    kid = obj.person(S, R, "kid", (CX78, 1.5), "#d7a63a", 41, role="child", hairStyle="short", outfit="shirt")
    teacher = obj.person(S, R, "teacher", (CX78 + 2.2, 1.7), "#8a4a6a", 42, hairStyle="bun", outfit="coat", fem=True)
    eng1 = obj.person(S, R, "eng1", (WX - 3.0, 0.9), "#e8e8e0", 43, hairStyle="short", outfit="lab", glasses="round")
    eng2 = obj.person(S, R, "eng2", (WX + 3.2, 0.9), "#5a7a9a", 44, hairStyle="side", outfit="vest", mustache="#3a2a1a")
    worker = obj.person(S, R, "worker", (FX - 2.2, 2.2), "#d89a3a", 45, hairStyle="short", outfit="overalls", hat="hardhat")
    kid2 = obj.person(S, R, "kid2", (CX26, 1.5), "#d34a6a", 46, role="child", hairStyle="curly", outfit="tee", fem=True)
    teacher2 = obj.person(S, R, "teacher2", (CX26 + 2.8, 2.4), "#3a8a7a", 47, hairStyle="short", outfit="shirt")
    for pp in (kid, teacher, eng1, eng2, kid2, teacher2):
        pp.hide(0)

    def show_at(pp, t, pos=None, face="neutral", arms="idle"):
        if pos:
            pp.place(t - 0.05, pos)
        pp.show(t - 0.04)
        pp.face(t, face).arms(t, arms)

    # factory worker hook
    worker.face(0, "determined").arms(0, "hold").hold(0.1, A(1, 0), M.held_cap())
    worker.face(A(0, 11), "worried").arms(A(0, 11), "think").face(A(1, 0), "smug").arms(A(1, 0), "point")
    # classroom 1978
    show_at(kid, A(2, 0, 0.2), (CX78, 1.5), "happy", "hold")
    kid.hold(A(2, 0, 0.2), A(3, 0), M.held_cap())
    kid.face(A(2, 3), "thinking")
    show_at(teacher, A(4, 0, 0.2), (CX78 + 2.2, 1.7), "worried", "cross")
    kid.hide(A(3, 0, 0.3))
    # workshop
    show_at(eng1, A(5, 0, 0.1), (WX - 3.0, 0.9), "thinking", "think")
    show_at(eng2, A(5, 0, 0.1), (WX + 3.2, 0.9), "determined", "hips")
    eng1.hold(A(6, 0), A(8, 0, 0.3), M.held_cap())
    eng1.face(A(6, 2), "happy").arms(A(6, 0), "hold")
    eng2.face(A(7, 0), "smug").arms(A(7, 0), "point")
    eng1.hide(A(8, 0, 0.3)); eng2.hide(A(8, 0, 0.3))
    show_at(eng1, A(9, 0, 0.1), (WX - 3.0, 0.9), "determined", "point")
    show_at(eng2, A(9, 0, 0.1), (WX + 3.2, 0.9), "happy", "hold")
    eng2.hold(A(9, 0), A(11, 0, 0.3), M.held_paper())
    eng1.face(A(10, 6), "smug").arms(A(10, 6), "hips")
    eng1.hide(A(11, 0, 0.3)); eng2.hide(A(11, 0, 0.3))
    # classroom today
    show_at(kid2, A(14, 0, 0.2), (CX26, 1.5), "happy", "hold")
    kid2.hold(A(14, 0, 0.2), A(15, 0), M.held_pen())
    show_at(teacher2, A(14, 0, 0.2), (CX26 + 2.8, 2.4), "happy", "idle")
    teacher2.face(A(15, 0), "worried").arms(A(15, 0), "point").face(A(16, 0), "thinking").arms(A(16, 0), "hold")

    S.hud.chip(0.2, 3.0, "YOUR PEN CAP HAS A HOLE", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(A(4, 3), A(4, 3) + 2.6, "UK 1970-84: 9 CHILDREN", pos=(0.5, 0.2), color="#ff7a6a")
    S.hud.chip(A(7, 0), A(7, 0) + 2.2, "UK RULE 1990", pos=(0.5, 0.2), color="#7dd3ff")
    S.hud.chip(A(9, 0), A(9, 0) + 2.2, "ISO 11540 - 1993", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(A(10, 0), A(10, 0) + 3.4, "AGE UP TO 14  |  8 L/MIN", pos=(0.5, 0.2), color="#7dff9a")
    S.hud.chip(A(11, 0), A(11, 0) + 2.4, "BODY HOLE: PRESSURE", pos=(0.5, 0.2), color="#7dd3ff")
    S.hud.chip(A(13, 0), A(13, 0) + 2.6, "CAP: AIR   BODY: PRESSURE", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(A(14, 0), A(14, 0) + 2.4, "FAR FEWER DEATHS", pos=(0.5, 0.2), color="#7dff9a")
    obj.dust(S, A(5, 0), A(8, 0), (WX, 1.5, 0.0), spread=3.0, count=10, color="#f4f1e0")
    obj.dust(S, 0, A(2, 0), (FX, 2.0, 0.0), spread=5.0, count=10, color="#f4f1e0")
    obj.sparkle(S, A(17, 0), END, (FX + 2.9, 1.3, 2.6), spread=0.9, count=12, color="#ffe9a0")

    pe = lambda pp, t: (lambda e: [e[0], e[1] - 0.4, e[2]])(pp.eyes(t))
    PEN = (FX + 2.9, 1.0, 2.6)
    cam = [
        {"t": 0.0, **aim((1.65, 0.72, 2.7), 3.4, yaw=14, height=0.1, fov=30), "light": L_fac},
        go(A(0, 3), aim((1.65, 0.72, 2.7), 2.2, yaw=8, height=0.05, fov=28), 50),
        cut(A(0, 8, 0.1), aim(pe(worker, A(0, 8)), 3.4, yaw=8, height=0.2, fov=34)),
        dissolve(A(0, 10, 0.1), aim((XX - 1.9, 1.9, -2.2), 4.4, yaw=0, height=0.2, fov=34), tframes=4, light=L_xr),
        go(A(0, 14), aim((XX - 1.9, 1.9, -2.2), 3.4, yaw=0, height=0.1, fov=30), 30),
        dissolve(A(1, 0, 0.1), aim((1.7, 0.72, 2.7), 3.6, yaw=14, height=0.1, fov=32), tframes=4, light=L_fac),
        go(A(1, 3), aim((2.3, 0.75, 2.7), 4.8, yaw=-10, height=0.2, fov=36), 40),
        dissolve(A(2, 0, 0.3), aim((CX78, 1.4, 0.8), 11.0, yaw=-14, height=1.6, fov=46), tframes=7, light=L_c78),
        go(A(2, 3), aim(pe(kid, A(2, 3)), 6.0, yaw=8, height=0.4, fov=40), 40, lens={"focus": "kid", "px": 7}),
        dissolve(A(3, 0, 0.2), aim((XX - 1.9, 1.9, 0.0), 8.0, yaw=-6, height=0.6, fov=44), tframes=7, light=L_xr),
        go(A(3, 6), aim((XX - 1.9, 1.9, -2.2), 4.6, yaw=0, height=0.2, fov=36), 40),
        dissolve(A(4, 0, 0.2), aim((CX78, 1.5, 0.5), 12.0, yaw=12, height=2.2, fov=46), tframes=7, light=L_c78),
        go(A(4, 6), aim(pe(teacher, A(4, 6)), 7.5, yaw=-10, height=0.5, fov=42), 36),
        whip(A(5, 0, 0.2), aim((WX, 2.0, 0.0), 12.0, yaw=-14, height=1.6, fov=46), tframes=7, light=L_ws),
        go(A(6, 0, 0.3), aim((WX + 0.4, 1.1, -0.3), 6.0, yaw=10, height=0.6, fov=40), 40),
        go(A(6, 6), aim((WX + 1.0, 1.0, -0.2), 4.0, yaw=-6, height=0.3, fov=34), 36),
        go(A(7, 0, 0.3), aim((WX + 3.0, 2.0, -3.0), 8.0, yaw=-20, height=0.4, fov=42), 36),
        dissolve(A(8, 0, 0.2), aim((FX + 0.0, 1.0, -0.8), 14.0, yaw=-12, height=1.2, fov=46), tframes=7, light=L_fac),
        go(A(8, 4), aim((FX - 1.0, 1.1, -1.8), 6.0, yaw=14, height=0.7, fov=40), 40),
        dissolve(A(9, 0, 0.2), aim((WX, 2.0, 0.0), 10.0, yaw=10, height=1.4, fov=44), tframes=7, light=L_ws),
        go(A(10, 0, 0.3), aim((WX + 0.6, 1.0, -0.2), 5.0, yaw=-8, height=0.4, fov=38), 40),
        go(A(10, 10), aim((WX + 0.9, 1.0, 0.3), 3.8, yaw=10, height=0.2, fov=34), 36),
        cut(A(11, 0, 0.05), aim((PEN[0] - 0.1, 0.75, PEN[2]), 7.5, yaw=-20, height=0.5, fov=40), move="push"),
        go(A(11, 4), aim((3.1, 0.65, 2.7), 3.2, yaw=12, height=0.1, fov=32), 40),
        go(A(12, 0, 0.3), aim((2.4, 0.7, 2.7), 4.6, yaw=-14, height=0.2, fov=36), 40),
        dissolve(A(13, 0, 0.2), aim((XX + 1.9, 1.9, -0.0), 8.0, yaw=8, height=0.6, fov=44), tframes=7, light=L_xr),
        go(A(13, 4), aim((XX + 1.9, 1.9, -2.2), 4.6, yaw=0, height=0.2, fov=36), 40),
        whip(A(14, 0, 0.2), aim((CX26, 1.5, 0.5), 11.0, yaw=-14, height=1.6, fov=46), tframes=7, light=L_c26),
        go(A(14, 5), aim(pe(kid2, A(14, 5)), 6.0, yaw=10, height=0.4, fov=40), 36),
        go(A(15, 0, 0.3), aim(pe(teacher2, A(15, 0)), 7.5, yaw=-12, height=0.5, fov=42), 36),
        dissolve(A(16, 0, 0.2), aim((XX + 1.9, 1.9, -0.0), 8.0, yaw=-8, height=0.5, fov=44), tframes=7, light=L_xr),
        go(A(16, 5), aim((XX + 1.9, 1.9, -2.2), 4.2, yaw=6, height=0.2, fov=34), 36),
        dissolve(A(17, 0, 0.3), aim(PEN, 7.0, yaw=-16, height=0.9, fov=42), tframes=8, light=L_fac),
        go(A(17, 5), aim((FX + 1.0, 1.4, 0.8), 14.0, yaw=-8, height=2.4, fov=46), 50),
        go(END - 0.5, aim((FX + 0.6, 1.8, 0.6), 18.0, yaw=-6, height=3.6, fov=48), 45),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    # keep the camera alive: slow push during holds, plus an extra push-in in any long hold
    for k in cam:
        if k.get("move") == "locked":
            k["move"] = "push"
    extra = []
    for i in range(len(cam) - 1):
        k, n = cam[i], cam[i + 1]
        gap = n["t"] - k["t"]
        if gap > 2.6 and "pos" in k:
            pos, look = np.array(k["pos"]), np.array(k["look"])
            newpos = look + (pos - look) * 0.84
            extra.append(go(k["t"] + gap * 0.5, {"pos": newpos.tolist(), "look": look.tolist(), "fov": k["fov"]}, 36))
    cam = sorted(cam + extra, key=lambda k: k["t"])
    return {"camera": cam, "kicks": []}
