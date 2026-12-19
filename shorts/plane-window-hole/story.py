"""The Tiny Hole In Every Plane Window (Hindi) v2. Every shot is tied to the word being spoken.
Places: seat window cabin (0), studio (60), lab with real 3D cutaways (116 and 124), cricket (180), fog room (240), sky (300)."""
from rc.api import *
import importlib.util, sys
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
    clean = [[t.strip(",।?") for t in ln] for ln in lines]
    starts, c = [], 0
    for ln in lines:
        starts.append(c); c += len(ln)

    def T(line, word, nth=1, lead=0.0):
        """time (s) at which `word` is spoken in script line `line`"""
        n = 0
        for i, tok in enumerate(clean[line]):
            if tok == word:
                n += 1
                if n == nth:
                    return max(0.0, WD[min(starts[line] + i, len(WD) - 1)]["start"] - lead)
        raise KeyError((line, word, nth))

    p_cab = make_palette(R.fork(1), family="blue", accent="orange")
    p_stu = make_palette(R.fork(2), family="indigo", accent="amber")
    p_lab = make_palette(R.fork(3), family="teal", accent="orange")
    p_fog = make_palette(R.fork(4), family="mint", accent="pink")
    sky = ("#3a7fdb", "#f0e4c4")
    L_cab = S.light("cab", "interior", p_cab, grade=dict(warm=0.08, cool=0.06, contrast=0.22), bloom=0.9)
    L_stu = S.light("stu", "interior", p_stu, grade=dict(warm=0.06, cool=0.1, contrast=0.28), bloom=1.0)
    L_lab = S.light("lab", "interior", p_lab, grade=dict(warm=0.02, cool=0.1, contrast=0.26), bloom=1.0)
    L_fog = S.light("fog", "interior", p_fog, grade=dict(warm=0.04, cool=0.1, contrast=0.22), bloom=0.9)
    L_cri = S.light("cri", "day", p_cab, sky=sky, haze="#dfe6ee", haze_k=0.003, exposure=1.0,
                    sun=dict(dir=(-0.35, 0.5, 0.45), color="#fff1d6", k=0.5), amb=dict(color="#e6ecf4", k=0.8),
                    grade=dict(warm=0.08, cool=0.05, contrast=0.2), bloom=0.7)
    L_sky = S.light("skyl", "day", p_cab, sky=("#2f6fd0", "#fbe9c8"), haze="#eaf3fb", haze_k=0.0015, exposure=1.05,
                    sun=dict(dir=(-0.4, 0.6, 0.3), color="#fff3d8", k=0.6), amb=dict(color="#e8f0fb", k=0.8),
                    grade=dict(warm=0.06, cool=0.06, contrast=0.2), bloom=0.8)
    kit.ground(W, kind="slabs", color="#e9f1f8", size=900, centre=(150, 0))
    kit.clouds(W, n=12, seed=21, height=(10, 30), dist=(60, 160))

    CX, SX, LX, KX, FX, JX = 0.0, 60.0, 116.0, 180.0, 240.0, 300.0
    # seat-window cabin
    build_set(W, palette=p_cab, rooms=[{"id": "cab", "x": CX, "z": 0.5, "w": 6.0, "d": 4.0, "h": 3.0,
        "floor": {"kind": "flat", "color": "#6a7280"}, "wall": {"kind": "plaster", "color": "#e6dfcc"}, "ceiling": True, "open": ["s"]}])
    M.seat_window(W, CX, -1.35)
    # studio with the hero window wall
    build_set(W, palette=p_stu, rooms=[{"id": "stu", "x": SX, "z": 0.0, "w": 10.0, "d": 6.0, "h": 3.6,
        "floor": {"kind": "flat", "color": "#2c3350"}, "wall": {"kind": "plaster", "color": "#33405f"}, "ceiling": True, "open": ["s"]}])
    M.window_wall(W, SX, -2.4)
    # lab with the real 3D cutaways
    build_set(W, palette=p_lab, rooms=[{"id": "lab", "x": LX + 4.0, "z": 0.0, "w": 22.0, "d": 7.0, "h": 5.2,
        "floor": {"kind": "flat", "color": "#1d3340"}, "wall": {"kind": "plaster", "color": "#17323f"}, "ceiling": True, "open": ["s"]}])
    M.cutaway3d(W, LX, -1.0, fail=False)
    M.cutaway3d(W, LX + 8.0, -1.0, fail=True)
    # cricket
    kit.panel(W, (KX, 0.02, 0), (60, 40), lambda p, w, h: p.rect(0, 0, w, h, "#7fae56", 0.0), axis="h", name="grass")
    M.cricket_scene(W, KX, 0.0)
    for k in range(6):
        kit.tree(W, x=KX - 16 + 6.5 * k, z=-12, seed=30 + k)
    # fog comparison room
    build_set(W, palette=p_fog, rooms=[{"id": "fog", "x": FX, "z": 0.0, "w": 7.0, "d": 5.0, "h": 3.4,
        "floor": {"kind": "flat", "color": "#6b8a7e"}, "wall": {"kind": "plaster", "color": "#b8d4c8"}, "ceiling": True, "open": ["s"]}])
    M.fog_pair(W, FX, -2.3)
    M.jet(W, JX, 0.0, 0.0, 1.0)

    eng = obj.person(S, R, "eng", (SX + 1.9, -1.0), "#e8e8e0", 62, hairStyle="short", outfit="lab", glasses="round")
    pax = obj.person(S, R, "pax", (CX - 1.6, -0.3), "#d8704a", 61, hairStyle="short", outfit="tee")
    for pp in (eng, pax):
        pp.hide(0)

    def show_at(pp, t, pos, face, arms):
        pp.place(t - 0.05, pos); pp.show(t - 0.04); pp.face(t, face).arms(t, arms)

    HOLE_W = (SX, 1.0, -2.1)
    HOLE_S = (CX, 0.99, -1.0)
    SEATW = (CX, 1.5, -1.0)
    HC = (LX, 0.67, -0.9)
    HF = (LX + 8.0, 0.67, -0.9)

    # cast
    show_at(eng, T(1, "इंजीनियरों", 1, 0.1), (SX + 1.9, -1.0), "determined", "point")
    eng.hide(T(1, "जानबूझकर", 1, 0.0))
    show_at(pax, T(2, "खिड़की", 1, 0.2), (CX - 1.6, -0.3), "thinking", "point")
    pax.hide(T(3, "खिड़की", 1, 0.3))
    show_at(eng, T(14, "इंजीनियरों", 1, 0.1), (SX + 1.9, -1.0), "happy", "point")
    eng.hide(T(14, "इसलिए", 1, 0.2))
    show_at(pax, T(14, "ताकि", 1, 0.1), (CX - 0.9, -0.3), "happy", "idle")

    # chips: each on the spoken word
    ch = lambda a, b, txt, col, y=0.18: S.hud.chip(a, b, txt, pos=(0.5, y), color=col)
    ch(0.2, 2.0, "PLANE WINDOW", "#ffd23a")
    ch(T(0, "पैंतीस"), T(0, "पैंतीस") + 2.6, "35,000 FT UP", "#ff7a6a")
    ch(T(0, "पतली"), T(0, "पतली") + 2.2, "ONLY A FEW THIN LAYERS", "#7dd3ff")
    ch(T(1, "जानबूझकर"), T(1, "जानबूझकर") + 2.2, "DRILLED ON PURPOSE", "#ffd23a")
    ch(T(2, "छेद"), T(2, "छेद") + 2.0, "THE TINY HOLE", "#ffd23a")
    ch(T(3, "बाहर"), T(3, "बाहर") + 1.3, "OUTER", "#7dd3ff")
    ch(T(3, "बीच"), T(3, "बीच") + 1.3, "MIDDLE", "#ffd23a")
    ch(T(3, "अंदर"), T(3, "अंदर") + 1.5, "INNER", "#7dff9a")
    ch(T(4, "खरोंच"), T(4, "खरोंच") + 1.8, "ONLY A SCRATCH GUARD", "#7dff9a")
    ch(T(5, "ज़्यादा"), T(5, "ज़्यादा") + 1.6, "CABIN: HIGH PRESSURE", "#ff7a6a")
    ch(T(5, "बहुत"), T(5, "बहुत") + 1.4, "OUTSIDE: THIN AIR", "#7dd3ff")
    ch(T(5, "धकेलता"), T(5, "धकेलता") + 1.8, "PUSHES THE WINDOW OUT", "#ff7a6a")
    ch(T(6, "छेद"), T(6, "छेद") + 2.2, "DOES THE AIR ESCAPE?", "#ffd23a")
    ch(T(7, "बीच"), T(7, "बीच") + 2.2, "HOLE IN THE MIDDLE PANE", "#ffd23a")
    ch(T(8, "दोनों"), T(8, "दोनों") + 1.8, "AIR ON BOTH SIDES", "#7dff9a")
    ch(T(8, "ज़ोर"), T(8, "ज़ोर") + 2.0, "NO PUSH ON MIDDLE", "#7dff9a")
    ch(T(9, "पूरा"), T(9, "पूरा") + 2.4, "OUTER TAKES THE FULL LOAD", "#ff7a6a")
    ch(T(10, "बल्लेबाज़"), T(10, "बल्लेबाज़") + 1.6, "BATTING", "#ffd23a")
    ch(T(10, "दूसरा"), T(10, "दूसरा") + 2.2, "BACKUP READY", "#7dff9a")
    ch(T(11, "चटक"), T(11, "चटक") + 1.8, "OUTER CRACKS", "#ff7a6a")
    ch(T(11, "संभाल"), T(11, "संभाल") + 2.0, "MIDDLE TAKES OVER", "#ffd23a")
    ch(T(12, "बैकअप"), T(12, "बैकअप") + 2.4, "HOLE KEEPS BACKUP SAFE", "#7dff9a")
    ch(T(13, "नमी"), T(13, "नमी") + 2.8, "MOISTURE ESCAPES: NO FOG", "#7dd3ff")
    obj.dust(S, 0, END, (SX, 1.4, -1.0), spread=3.0, count=10, color="#f4f1e0")
    obj.sparkle(S, T(14, "ताकि"), END, (CX, 1.0, -0.9), spread=0.6, count=12, color="#ffe9a0")

    cam = [
        {"t": 0.0, **aim(SEATW, 4.0, yaw=8, height=0.0, fov=36), "light": L_cab},
        go(T(0, "जानलेवा", 1, 0.3), aim(SEATW, 2.6, yaw=6, height=0.0, fov=32), 40),
        cut(T(0, "सिर्फ़", 1, 0.1), aim((LX + 0.1, 1.7, -1.0), 8.5, yaw=-20, height=1.2, fov=42), move="push", light=L_lab),
        cut(T(1, "इंजीनियरों", 1, 0.1), aim((SX + 0.9, 1.0, -1.8), 11.0, yaw=-18, height=1.0, fov=46), move="push", light=L_stu),
        go(T(1, "जानबूझकर", 1, 0.2), aim(HOLE_W, 2.8, yaw=8, height=0.0, fov=28), 36),
        go(T(1, "छेद", 1, 0.2), aim(HOLE_W, 1.6, yaw=4, height=0.0, fov=24), 30),
        cut(T(2, "खिड़की", 1, 0.1), aim((CX - 0.3, 1.5, -1.0), 5.2, yaw=-6, height=0.2, fov=40), move="push", light=L_cab),
        go(T(2, "नीचे", 1, 0.1), aim((CX, 1.05, -1.0), 2.8, yaw=0, height=0.0, fov=30), 36),
        cut(T(2, "छेद", 1, 0.05), aim(HOLE_S, 1.3, yaw=0, height=0.0, fov=24), move="push"),
        dissolve(T(3, "खिड़की", 1, 0.2), aim((LX + 0.1, 1.7, -1.0), 8.5, yaw=-20, height=1.2, fov=42), tframes=7, light=L_lab),
        go(T(3, "बाहर", 1, 0.35), aim((LX - 0.6, 1.7, -1.0), 4.4, yaw=-24, height=0.6, fov=34), 30),
        go(T(3, "बीच", 1, 0.35), aim((LX, 1.7, -1.0), 4.4, yaw=-24, height=0.6, fov=34), 30),
        go(T(3, "अंदर", 1, 0.35), aim((LX + 0.6, 1.7, -1.0), 4.4, yaw=-24, height=0.6, fov=34), 30),
        go(T(4, "अंदर", 1, 0.1), aim((LX + 0.65, 1.6, -1.0), 3.4, yaw=-28, height=0.4, fov=32), 36),
        go(T(5, "जहाज़", 1, 0.3), aim((LX + 0.4, 1.5, -1.0), 8.0, yaw=-16, height=1.0, fov=42), 40),
        go(T(5, "दबाव", 1, 0.2), aim((LX + 1.2, 1.6, -1.0), 4.6, yaw=-14, height=0.4, fov=34), 36),
        go(T(5, "बाहर", 1, 0.3), aim((LX - 1.3, 1.6, -1.0), 4.6, yaw=-14, height=0.4, fov=34), 36),
        go(T(5, "धकेलता", 1, 0.4), aim((LX - 0.7, 1.6, -1.0), 4.4, yaw=-22, height=0.4, fov=34), 36),
        cut(T(6, "रुको", 1, 0.05), aim(HC, 2.6, yaw=-18, height=0.1, fov=28), move="push", light=L_lab),
        go(T(7, "नहीं", 1, 0.2), aim((LX, 1.1, -1.0), 4.8, yaw=-18, height=0.5, fov=34), 36),
        go(T(8, "इससे", 1, 0.3), aim((LX + 0.55, 0.7, -1.0), 4.2, yaw=-12, height=0.2, fov=32), 36),
        go(T(8, "दोनों", 1, 0.4), aim((LX, 1.2, -1.0), 5.0, yaw=-18, height=0.6, fov=34), 36),
        go(T(8, "ज़ोर", 1, 0.4), aim((LX, 1.9, -1.0), 4.6, yaw=-20, height=0.4, fov=34), 36),
        go(T(9, "पूरा", 1, 0.2), aim((LX - 0.7, 1.6, -1.0), 4.4, yaw=-26, height=0.4, fov=34), 36),
        dissolve(T(10, "ये", 1, 0.2), aim((KX - 1.2, 1.3, -0.8), 11.5, yaw=-8, height=0.6, fov=46), tframes=7, light=L_cri),
        go(T(10, "बल्लेबाज़", 1, 0.2), aim((KX - 3.0, 1.4, 0.0), 9.5, yaw=-8, height=0.2, fov=46), 36),
        go(T(10, "दूसरा", 1, 0.3), aim((KX + 0.8, 1.3, -1.8), 9.5, yaw=-8, height=0.2, fov=46), 36),
        dissolve(T(11, "बाहर", 1, 0.3), aim((LX + 8.1, 1.7, -1.0), 8.5, yaw=-20, height=1.2, fov=42), tframes=7, light=L_lab),
        go(T(11, "चटक", 1, 0.4), aim((LX + 7.4, 1.7, -1.0), 4.4, yaw=-24, height=0.5, fov=34), 30),
        go(T(11, "बीच", 1, 0.2), aim((LX + 8.0, 1.5, -1.0), 4.6, yaw=-22, height=0.5, fov=34), 30),
        cut(T(12, "यानी", 1, 0.1), aim(HF, 2.8, yaw=-18, height=0.1, fov=28), move="push", light=L_lab),
        go(T(12, "बैकअप", 1, 0.3), aim((LX + 8.0, 1.4, -1.0), 5.0, yaw=-22, height=0.5, fov=34), 36),
        dissolve(T(13, "उसी", 1, 0.2), aim((FX, 1.5, -2.3), 6.4, yaw=-6, height=0.8, fov=40), tframes=6, light=L_fog),
        go(T(13, "नमी", 1, 0.3), aim((FX - 0.4, 1.5, -2.3), 4.0, yaw=-4, height=0.5, fov=34), 36),
        cut(T(14, "इंजीनियरों", 1, 0.1), aim((SX + 0.9, 1.0, -1.8), 11.0, yaw=-18, height=1.0, fov=46), move="push", light=L_stu),
        go(T(14, "इसलिए", 1, 0.3), aim(HOLE_W, 2.6, yaw=8, height=0.0, fov=28), 36),
        dissolve(T(14, "ताकि", 1, 0.2), aim((CX - 0.4, 1.3, -1.0), 6.2, yaw=-6, height=0.4, fov=40), tframes=7, light=L_cab),
        go(END - 0.2, aim((CX - 0.4, 1.3, -1.0), 6.0, yaw=-4, height=0.4, fov=40), 50),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    for k in cam:
        if k.get("move") == "locked": k["move"] = "push"
    extra = []
    for i in range(len(cam) - 1):
        k, n = cam[i], cam[i + 1]
        gap = n["t"] - k["t"]
        if gap > 2.8 and "pos" in k:
            pos, look = np.array(k["pos"]), np.array(k["look"])
            extra.append(go(k["t"] + gap * 0.5, {"pos": (look + (pos - look) * 0.86).tolist(), "look": look.tolist(), "fov": k["fov"]}, 36))
    cam = sorted(cam + extra, key=lambda k: k["t"])
    return {"camera": cam, "kicks": []}
