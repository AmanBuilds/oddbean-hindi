"""The Wall That Pushes Sideways (Hindi). Every shot is tied to the spoken word.
Places: arch dam canyon (0), straight dam (100), weak-rock dam (200), plan boards (300/330/360), wrestlers (400), squeeze (430)."""
from rc.api import *
import importlib.util, sys
import numpy as np

SEED = 55


def _load(S):
    sys.path.insert(0, str(S.dir))
    sp = importlib.util.spec_from_file_location("so_dam", str(S.dir / "objects.py"))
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
        n = 0
        for i, tok in enumerate(clean[line]):
            if tok == word:
                n += 1
                if n == nth:
                    return max(0.0, WD[min(starts[line] + i, len(WD) - 1)]["start"] - lead)
        raise KeyError((line, word, nth))

    pal = make_palette(R.fork(1), family="orange", accent="blue")
    sky = ("#3a7fdb", "#f6e7c4")
    L_day = S.light("day", "day", pal, sky=sky, haze="#e6e2d6", haze_k=0.0025, exposure=1.0,
                    sun=dict(dir=(-0.35, 0.55, 0.5), color="#fff1d6", k=0.7), amb=dict(color="#e6ecf4", k=0.8),
                    grade=dict(warm=0.08, cool=0.05, contrast=0.22), bloom=0.7)
    kit.ground(W, kind="slabs", color="#d9c9a6", size=1200, centre=(220, 0))
    kit.clouds(W, n=10, seed=11, height=(20, 45), dist=(80, 220))

    AX, SXX, WX, PX = 0.0, 100.0, 200.0, 300.0
    M.dam_canyon(W, AX, 0.0, "arch")
    M.dam_canyon(W, SXX, 0.0, "straight")
    M.dam_canyon(W, WX, 0.0, "weak")
    M.plan_board(W, PX, 0.0, "arch")
    M.plan_board(W, PX + 30, 0.0, "straight")
    M.plan_board(W, PX + 60, 0.0, "weak")
    M.wrestlers(W, 400.0, 0.0)
    M.squeeze(W, 430.0, 0.0)

    eng = obj.person(S, R, "eng", (6.0, 8.0), "#e8e8e0", 62, hairStyle="short", outfit="lab", glasses="round")
    eng.hide(0)
    t0 = T(14, "इसीलिए", 1, 0.0)
    eng.place(t0 - 0.05, (6.0, 8.0)); eng.show(t0 - 0.04); eng.face(t0, "determined").arms(t0, "point")
    eng.hide(T(15, "इस", 1, 0.3))

    ch = lambda a, b, txt, col, y=0.18: S.hud.chip(a, b, txt, pos=(0.5, y), color=col)
    ch(T(0, "झील"), T(0, "झील") + 2.2, "A WHOLE LAKE BEHIND IT", "#7dd3ff")
    ch(T(0, "कंक्रीट"), T(0, "कंक्रीट") + 2.2, "NOT JUST CONCRETE", "#ffd23a")
    ch(T(1, "पहाड़"), T(1, "पहाड़") + 2.4, "THE MOUNTAINS CARRY IT", "#7dff9a")
    ch(T(3, "वज़न"), T(3, "वज़न") + 2.0, "ONLY WEIGHT HOLDS IT", "#ff7a6a")
    ch(T(3, "अकेले"), T(3, "अकेले") + 1.8, "STANDS ALONE", "#ff7a6a")
    ch(T(4, "झुका"), T(4, "झुका") + 2.2, "CURVED TOWARD THE LAKE", "#ffd23a")
    ch(T(5, "धकेलता"), T(5, "धकेलता") + 2.0, "WATER PUSHES", "#ff7a6a")
    ch(T(6, "फिसलता"), T(6, "फिसलता") + 2.0, "FORCE SLIDES SIDEWAYS", "#ffd23a")
    ch(T(7, "चट्टान"), T(7, "चट्टान") + 2.0, "CANYON ROCK WALLS", "#7dff9a")
    ch(T(8, "दबता"), T(8, "दबता") + 1.8, "FORCE ENTERS ROCK", "#ffd23a")
    ch(T(8, "वापस"), T(8, "वापस") + 2.0, "ROCK PUSHES BACK", "#7dff9a")
    ch(T(9, "पहलवान"), T(9, "पहलवान") + 2.0, "FORCE vs FORCE", "#ffd23a")
    ch(T(9, "पीछे"), T(9, "पीछे") + 2.0, "NOBODY MOVES", "#7dff9a")
    ch(T(10, "भिंच"), T(10, "भिंच") + 2.0, "CONCRETE SQUEEZED", "#ffd23a")
    ch(T(10, "मज़बूत"), T(10, "मज़बूत") + 2.0, "STRONGER", "#7dff9a")
    ch(T(11, "कम"), T(11, "कम") + 2.4, "LESS CONCRETE, WHOLE LAKE", "#7dd3ff")
    ch(T(12, "तंग"), T(12, "तंग") + 1.8, "NARROW CANYON", "#ffd23a")
    ch(T(12, "सख़्त"), T(12, "सख़्त") + 2.0, "HARD ROCK", "#7dff9a")
    ch(T(13, "कमज़ोर"), T(13, "कमज़ोर") + 2.0, "WEAK ROCK", "#ff7a6a")
    ch(T(13, "काम"), T(13, "काम") + 2.2, "ARCH LOSES ITS SUPPORT", "#ff7a6a")
    ch(T(14, "परखा"), T(14, "परखा") + 2.6, "ROCK TESTED AND CLEANED FIRST", "#7dd3ff")
    ch(T(15, "मिलकर"), T(15, "मिलकर") + 2.6, "WALL + MOUNTAIN TOGETHER", "#7dff9a")
    obj.dust(S, 0, END, (AX, 6.0, 4.0), spread=14.0, count=14, color="#f4efe0")

    PB = (PX, 0.0)      # plan board arch centre
    cam = [
        {"t": 0.0, **aim((AX, 4.0, 1.0), 54.0, yaw=16, height=16, fov=44), "light": L_day},
        go(T(0, "झील", 1, 0.3), aim((AX, 3.0, -6.0), 44.0, yaw=-10, height=22, fov=44), 40),
        go(T(0, "कंक्रीट", 1, 0.4), aim((AX, 5.0, 3.0), 26.0, yaw=14, height=9, fov=40), 36),
        cut(T(1, "उसका", 1, 0.1), aim((AX + 10.5, 6.0, 4.0), 20.0, yaw=-36, height=6, fov=40), move="push"),
        go(T(1, "पहाड़", 1, 0.3), aim((AX - 10.5, 6.0, 4.0), 20.0, yaw=36, height=6, fov=40), 30),
        dissolve(T(2, "सीधी", 1, 0.2), aim((SXX, 4.0, 3.0), 54.0, yaw=16, height=16, fov=44), tframes=7, light=L_day),
        go(T(3, "अपने", 1, 0.2), aim((SXX, 4.0, 3.0), 40.0, yaw=44, height=12, fov=42), 40),
        dissolve(T(4, "अब", 1, 0.2), aim((AX, 2.0, 1.5), 6.0, yaw=0, height=34, fov=46), tframes=7, light=L_day),
        cut(T(5, "पानी", 1, 0.1), aim((PX, 0.0, -1.6), 2.0, yaw=0, height=10, fov=40), move="push"),
        go(T(5, "ज़ोर", 1, 0.3), aim((PX, 0.0, -0.8), 2.0, yaw=0, height=11, fov=40), 30),
        go(T(6, "वो", 1, 0.2), aim((PX + 2.2, 0.0, 0.2), 2.0, yaw=0, height=9, fov=40), 36),
        cut(T(7, "किनारों", 1, 0.1), aim((AX + 11.0, 6.0, 2.0), 22.0, yaw=-40, height=8, fov=42), move="push", light=L_day),
        cut(T(8, "ज़ोर", 1, 0.1), aim((PX + 3.2, 0.0, 0.8), 1.6, yaw=0, height=7, fov=38), move="push"),
        go(T(8, "वापस", 1, 0.4), aim((PX + 3.6, 0.0, 0.6), 1.6, yaw=0, height=7, fov=38), 30),
        dissolve(T(9, "ये", 1, 0.2), aim((400.0, 1.3, 0.0), 7.5, yaw=0, height=1.2, fov=40), tframes=7, light=L_day),
        dissolve(T(10, "इस", 1, 0.2), aim((430.0, 1.1, 0.0), 7.5, yaw=0, height=1.1, fov=40), tframes=7, light=L_day),
        dissolve(T(11, "इसलिए", 1, 0.2), aim((AX, 4.0, -4.0), 46.0, yaw=-14, height=18, fov=44), tframes=7, light=L_day),
        go(T(12, "पर", 1, 0.2), aim((AX, 3.0, 2.0), 40.0, yaw=60, height=16, fov=44), 40),
        go(T(12, "सख़्त", 1, 0.4), aim((AX + 11.0, 5.0, 2.0), 20.0, yaw=-40, height=6, fov=40), 36),
        dissolve(T(13, "चट्टान", 1, 0.2), aim((WX + 10.5, 5.0, 4.0), 20.0, yaw=-30, height=7, fov=42), tframes=7, light=L_day),
        cut(T(13, "ये", 1, 0.1), aim((PX + 60, 0.0, 0.4), 2.0, yaw=0, height=10, fov=44), move="push"),
        cut(T(14, "इसीलिए", 1, 0.1), aim((6.0, 1.3, 8.0), 9.0, yaw=8, height=3.2, fov=44), move="push", light=L_day),
        dissolve(T(15, "इस", 1, 0.3), aim((AX, 4.0, 1.0), 54.0, yaw=14, height=16, fov=44), tframes=7, light=L_day),
        go(END - 0.3, aim((AX, 5.0, 0.0), 76.0, yaw=24, height=26, fov=46), 70),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    for k in cam:
        if k.get("move") == "locked": k["move"] = "push"
    extra = []
    for i in range(len(cam) - 1):
        k, n = cam[i], cam[i + 1]
        gap = n["t"] - k["t"]
        if gap > 3.0 and "pos" in k:
            pos, look = np.array(k["pos"]), np.array(k["look"])
            extra.append(go(k["t"] + gap * 0.5, {"pos": (look + (pos - look) * 0.86).tolist(), "look": look.tolist(), "fov": k["fov"]}, 36))
    cam = sorted(cam + extra, key=lambda k: k["t"])
    return {"camera": cam, "kicks": []}
