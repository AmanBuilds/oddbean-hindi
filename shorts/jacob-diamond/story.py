"""The Diamond That Became a Paperweight (Hindi). Jacob Diamond, Hyderabad Nizams, 1891 to 1995.
Places: study (shoe, desk, safe), palace hall, palace courtyard, court, strongroom, window.
All timings are word anchors (indices into words.json); nothing is a fixed second."""
from rc.api import *
import importlib.util
import math

SEED = 57


def _load(S):
    sp = importlib.util.spec_from_file_location("so2", str(S.dir / "objects.py"))
    M = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(M)
    return M


def build(S):
    W, R = S.W, S.rand
    END = S.end
    M = _load(S)
    WD = S.words
    L1 = 2 / 30

    def A(i, lead=0.0):
        return max(0.0, WD[i]["start"] - lead)

    # ---------------------------------------------------------------- anchors (word indices of script_hi.txt)
    a_dunia = A(9); a_kyon = A(23, L1); a_wajah = A(25); a_san = A(31, L1); a_jauhari = A(36); a_pahuncha = A(41)
    a_chhathe = A(42); a_heeron = A(48); a_jacob2 = A(53); a_hira = A(59); a_niz3 = A(61); a_na = A(67)
    a_angrez = A(69); a_kharch = A(73); a_sauda = A(77); a_mamla = A(81); a_adalat = A(82)
    a_niz86 = A(86); a_manhoos = A(88); a_jute95 = A(95); a_san1911 = A(99, L1); a_chal = A(105)
    a_maana = A(107); a_mila = A(121); a_sabne = A(122); a_tij = A(128); a_ruko = A(131, L1); a_kya = A(132)
    a_rakha = A(133); a_meez = A(136); a_kaghaz = A(139); a_jaise = A(143); a_gahna = A(149); a_pallaa = A(152)
    a_jis = A(157); a_barson = A(165); a_san1995 = A(169, L1); a_bharat = A(175); a_aaya = A(179)
    a_jute180 = A(180); a_mez182 = A(182); a_mez185 = A(185); a_tak = A(189)

    # ---------------------------------------------------------------- palettes, lights, world
    pal_day = make_palette(R.fork(1), family="amber", accent="teal")
    pal_hall = make_palette(R.fork(2), family="amber", accent="indigo")
    pal_ct = make_palette(R.fork(3), family="amber", accent="indigo")
    pal_mus = make_palette(R.fork(4), family="blue", accent="amber")
    L_day = S.light("day2", "day", pal_day, sky=("#3f86dc", "#d6e8f6"), haze="#c4daea", haze_k=0.003, exposure=0.98,
                    sun=dict(dir=(-0.3, 0.55, 0.5), color="#fff4df", k=0.45), amb=dict(color="#dde9f5", k=0.8),
                    grade=dict(warm=0.06, cool=0.08, contrast=0.2), bloom=0.7)
    L_hall = S.light("hall", "interior", pal_hall, grade=dict(warm=0.1, cool=0.06, contrast=0.22), bloom=1.0)
    L_study = S.light("study", "interior", pal_hall, grade=dict(warm=0.12, cool=0.05, contrast=0.24), bloom=1.0)
    L_ct = S.light("court", "interior", pal_ct, grade=dict(warm=0.1, cool=0.06, contrast=0.22), bloom=1.0)
    L_mus = S.light("museum", "interior", pal_mus, grade=dict(warm=0.02, cool=0.1, contrast=0.26), bloom=1.0)
    kit.ground(W, kind="slabs", color="#d9cfb2", size=900, centre=(150, 0))
    kit.hills(W, color="#98ae8c", dist=230, n=4, height=5.0, seed=9)
    kit.clouds(W, n=12, seed=12, height=(24, 48), dist=(95, 190))
    kit.clouds(W, n=7, seed=21, height=(16, 30), dist=(48, 80))

    # ---------------------------------------------------------------- PLACE 1: palace courtyard (0,0)
    M.courtyard(W, 0.0, 0.0)

    # ---------------------------------------------------------------- PLACE 2: palace hall (60,0)
    HX, HZ = 60.0, 0.0
    build_set(W, palette=pal_hall, rooms=[{
        "id": "hall", "x": HX, "z": HZ, "w": 18, "d": 11, "h": 5.8,
        "floor": {"kind": "flat", "color": "#e8dfcb"}, "wall": {"kind": "plaster", "color": "#efe3c0"}, "ceiling": True, "open": ["s"]}])
    M.palace_hall(W, HX, HZ, 18.0, 11.0)
    M.side_table(W, HX, HZ + 1.6)
    M.velvet_tray(W, HX, HZ + 1.6, y0=0.8)

    # ---------------------------------------------------------------- PLACE 3: study (120,0): desk, shelf, safe, the shoe
    SX, SZ = 120.0, 0.0
    build_set(W, palette=pal_hall, rooms=[{
        "id": "study", "x": SX, "z": SZ, "w": 9, "d": 6.4, "h": 3.8,
        "floor": {"kind": "planks", "color": "#7a5030"}, "wall": {"kind": "plaster", "color": "#d9c9a0"}, "ceiling": True, "open": ["s"]}])
    M.nizam_desk(W, SX, SZ - 0.4, gem=True, gem_visible=lambda t: t >= a_meez + 0.3)
    M.bookshelf(W, SX - 2.6, SZ - 2.8, w=2.6, h=2.6)
    M.tijori(W, SX + 3.0, SZ - 2.2)
    M.jooti(W, SX + 1.8, SZ + 2.0, ry=0.0, scale=2.0, gem=True, gem_visible=lambda t: t <= a_ruko + 0.2)
    lights.practical(W, kind="pendant", x=SX, y=3.4, z=SZ + 0.5, color="#ffd9a0", light=True)

    # ---------------------------------------------------------------- PLACE 4: court (180,-30)
    CX, CZ = 180.0, -30.0
    build_set(W, palette=pal_ct, rooms=[{
        "id": "court", "x": CX, "z": CZ, "w": 14, "d": 9, "h": 4.6,
        "floor": {"kind": "planks", "color": "#8a5a38"}, "wall": {"kind": "plaster", "color": "#c9a46a"}, "ceiling": True, "open": ["s"]}])
    kit.path(W, (CX, -34.6), (CX, -10.0), width=15.0, kind="planks", color="#8a5a38")
    M.courtroom(W, CX, -28.6)
    lights.practical(W, kind="pendant", x=CX, y=3.8, z=-29.0, color="#ffd27a", light=True)

    # ---------------------------------------------------------------- PLACE 5: museum (240,0)
    MX, MZ = 240.0, 0.0
    build_set(W, palette=pal_mus, rooms=[{
        "id": "museum", "x": MX, "z": MZ, "w": 12, "d": 8, "h": 4.4,
        "floor": {"kind": "flat", "color": "#3a3f48"}, "wall": {"kind": "plaster", "color": "#8d949c"}, "ceiling": True, "open": ["s"]}])
    for k_, sx_ in enumerate((-2.6, 0.0, 2.6)):
        M.tijori(W, MX + sx_, MZ - 2.4, scale=1.25 if k_ == 1 else 1.0)
    lights.practical(W, kind="pendant", x=MX, y=4.0, z=MZ - 1.0, color="#e8f0ff", light=True)

    # ---------------------------------------------------------------- PLACE 6: the window (300,0)
    kit.path(W, (300.0, -3.0), (300.0, 7.0), width=9.0, kind="slabs", color="#d9cfae")
    M.shutter_window(W, 300.0, -3.0)

    # ---------------------------------------------------------------- cast
    nizam = obj.person(S, R, "nizam", (HX, HZ - 0.9), "#efe6d2", 21, role="elder", hairStyle="bald", mustache="#cfcfcf", outfit="robe",
                       hat="turban", hatColor="#f1e8d2", h=1.7)
    jacob = obj.person(S, R, "jacob", (HX - 1.5, HZ + 1.9), "#26262e", 22, hairStyle="side", mustache="#3a2a1a", glasses="round",
                       outfit="suit", hat="bowler", hatColor="#1d1d22")
    resident = obj.person(S, R, "resident", (HX + 1.7, HZ + 1.0), "#b9a77a", 23, hairStyle="short", mustache="#6a4a2a", outfit="uniform",
                          hat="helmet", hatColor="#e8dcc0")
    judge = obj.person(S, R, "judge", (CX, -31.75), "#1f2430", 24, role="elder", hairStyle="bald", outfit="robe", h=1.7)
    jacob2 = obj.person(S, R, "jacob2", (CX - 1.6, -27.4), "#26262e", 22, hairStyle="side", mustache="#3a2a1a", glasses="round",
                        outfit="suit", hat="bowler", hatColor="#1d1d22")
    osman = obj.person(S, R, "osman", (SX + 0.6, SZ + 2.2), "#2a2f44", 25, hairStyle="side", mustache="#2a2018", glasses="square",
                       outfit="coat")
    nizam2 = obj.person(S, R, "nizam2", (-1.0, 4.0), "#efe6d2", 21, role="elder", hairStyle="bald", mustache="#cfcfcf", outfit="robe",
                        hat="turban", hatColor="#f1e8d2", h=1.7)
    jacob3 = obj.person(S, R, "jacob3", (-3.6, 7.2), "#26262e", 22, hairStyle="side", mustache="#3a2a1a", glasses="round",
                        outfit="suit", hat="bowler", hatColor="#1d1d22")
    for c in (nizam, jacob, resident, judge, jacob2, osman, nizam2, jacob3):
        c.hide(0)

    # --- courtyard 1891: Jacob arrives at the palace
    jacob3.show(a_jauhari - 0.3).face(a_jauhari, "happy").arms(a_jauhari, "hold").hold(a_jauhari, a_pahuncha + 1.0, M.held_case())
    jacob3.walk(a_jauhari, a_chhathe - 0.2, [(-3.6, 7.2), (-3.4, 3.6)]).arms(a_pahuncha, "wave").hide(a_chhathe - 0.1)
    # --- hall: the Nizam loves diamonds, Jacob shows the stone
    nizam.show(a_chhathe - 0.2).face(a_chhathe, "grin").arms(a_chhathe, "hips")
    obj.sparkle(S, a_heeron, a_heeron + 1.6, (HX, 2.0, HZ - 0.9), spread=0.5, count=8)
    jacob.show(a_jacob2 - 0.3).face(a_jacob2, "happy").arms(a_jacob2, "hold").hold(a_jacob2, a_hira, M.held_case())
    jacob.arms(a_hira, "point")
    obj.sparkle(S, a_hira, a_hira + 2.2, (HX, 1.3, HZ + 1.6), spread=0.5, count=10, color="#e6f4ff")
    nizam.face(a_niz3, "thinking").arms(a_niz3, "think").face(a_na, "smug").arms(a_na, "cross")
    jacob.face(a_na, "worried")
    resident.show(a_angrez - 0.2).face(a_angrez, "worried").arms(a_angrez, "hips")
    S.fx.add("sweat", a_kharch, a_kharch + 1.2, (HX + 1.7, 2.0, HZ + 1.0), size=0.5)
    jacob.face(a_sauda, "angry").arms(a_sauda, "armsUp"); nizam.face(a_sauda, "smug")
    # --- court
    judge.show(a_mamla - 0.5).face(a_mamla, "neutral").arms(a_mamla, "idle")
    jacob2.show(a_mamla - 0.5).face(a_mamla, "worried").arms(a_mamla, "hold").hold(a_mamla, a_niz86, M.held_charge_sheet())
    judge.talk(a_adalat, a_adalat + 1.5)
    # --- back in the hall: unlucky stone
    nizam.face(a_niz86, "worried").arms(a_niz86, "hands" if False else "think").face(a_manhoos, "confused")
    S.fx.add("question", a_manhoos, a_manhoos + 1.2, (HX, 2.2, HZ - 0.9), size=0.7)
    jacob.hide(a_niz86 - 0.2); resident.hide(a_niz86 - 0.2)
    nizam.hide(a_jute95 - 0.3)
    obj.sparkle(S, a_jute95, a_jute95 + 1.4, (SX + 1.6, 0.8, SZ + 2.1), spread=0.3, count=6)
    # --- 1911: the Nizam is gone
    nizam2.show(a_san1911 - 0.3).face(a_san1911, "neutral").arms(a_san1911, "idle").face(a_chal, "sleepy")
    nizam2.hide(a_chal + 0.5)
    obj.dust(S, a_chal, a_chal + 1.8, (-1.0, 1.5, 4.0), spread=1.2, count=10)
    # --- the son finds the stone in the shoe
    osman.show(a_maana - 0.3).face(a_maana, "thinking").arms(a_maana, "think").face(a_mila, "surprised").arms(a_mila, "reach")
    obj.sparkle(S, a_mila, a_mila + 1.8, (SX + 1.6, 0.8, SZ + 2.1), spread=0.35, count=8)
    osman.face(a_sabne, "thinking").arms(a_sabne, "think")
    S.fx.add("idea", a_tij, a_tij + 1.0, (SX + 0.6, 2.4, SZ + 2.2), size=0.6)
    # --- "रुको, क्या?": he walks to the desk with the stone and sets it down
    osman.face(a_ruko, "shocked").arms(a_ruko, "armsUp").face(a_kya, "smug").arms(a_rakha, "hold")
    osman.hold(a_kya, a_meez + 0.3, M.held_gem())
    osman.walk(a_rakha, a_meez, [(SX + 0.6, SZ + 2.2), (SX + 0.2, SZ + 1.1)]).turn(a_meez, "left").arms(a_meez + 0.3, "point")
    obj.sparkle(S, a_meez + 0.3, a_meez + 2.2, (SX + 0.3, 1.2, SZ - 0.2), spread=0.3, count=8, color="#e6f4ff")
    osman.face(a_kaghaz, "happy").arms(a_kaghaz, "hips").hide(a_jaise - 0.3)
    # --- ambient motion in every place
    obj.dust(S, 0, a_kyon, (SX + 1.6, 1.0, SZ + 2.0), spread=1.6, count=8)
    obj.dust(S, a_kyon, a_san, (HX, 1.6, HZ + 1.5), spread=2.4, count=10, color="#ffe9b0")
    obj.dust(S, a_chhathe, a_mamla, (HX, 2.0, HZ), spread=5.0, count=14, color="#ffe9b0")
    obj.dust(S, a_jis, a_san1995, (SX + 0.3, 1.3, SZ - 0.2), spread=1.4, count=10, color="#ffe9b0")
    obj.dust(S, a_san1995, END, (MX, 2.0, MZ - 1.0), spread=4.0, count=10, color="#ffe9b0")

    # HUD chips
    S.hud.chip(a_san, a_san + 2.4, "1891", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_san1911, a_san1911 + 2.4, "1911", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_san1995, a_san1995 + 2.6, "1995", pos=(0.5, 0.2), color="#7dff9a")

    # ---------------------------------------------------------------- camera
    neye = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(nizam.eyes(t))
    oeye = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(osman.eyes(t))
    cam = [
        {"t": 0.0, **aim((SX + 1.7, 0.55, SZ + 2.2), 5.4, yaw=-28, height=0.9, fov=40), "light": L_study},
        go(a_dunia, aim((SX + 1.6, 0.55, SZ + 2.2), 3.8, yaw=-20, height=0.6, fov=36), 60),
        dissolve(a_kyon - 0.1, aim((HX, 1.1, HZ + 1.6), 4.6, yaw=-16, height=0.5, fov=40), tframes=7, light=L_hall),
        go(a_wajah, aim((HX, 1.0, HZ + 1.6), 3.4, yaw=10, height=0.3, fov=36), 60),
        dissolve(a_san - 0.1, aim((0.0, 3.5, -4.0), 34.0, yaw=-8, height=3.2, fov=46), tframes=7, light=L_day),
        cut(a_jauhari - 0.05, aim((-3.5, 1.3, 3.8), 9.0, yaw=14, height=0.4, fov=44), move="locked"),
        go(a_pahuncha - 0.4, aim((-3.4, 1.3, 2.0), 8.0, yaw=-10, height=0.3, fov=44), 34),
        dissolve(a_chhathe - 0.1, aim((HX, 1.4, HZ - 0.9), 9.6, yaw=-10, height=0.6, fov=46), tframes=7, light=L_hall),
        go(a_heeron - 0.2, aim(neye(a_heeron + 0.3), 4.2, yaw=32, fov=40), 30, lens={"focus": "nizam", "px": 7}),
        go(a_jacob2 - 0.3, aim((HX - 0.9, 1.4, HZ + 0.9), 11.0, yaw=-6, height=0.5, fov=46), 36),
        go(a_hira - 0.2, aim((HX - 0.3, 1.0, HZ + 1.6), 4.6, yaw=-12, height=0.3, fov=38), 40),
        cut(a_niz3 - 0.05, aim(neye(a_niz3 + 0.2), 3.6, yaw=32, fov=38), move="locked"),
        go(a_na - 0.2, aim(neye(a_na), 3.0, yaw=30, fov=36), 24, roll=0.03, lens={"focus": "nizam", "px": 7}),
        cut(a_angrez - 0.05, aim((HX + 0.6, 1.4, HZ + 0.1), 11.0, yaw=-10, fov=46), move="locked"),
        go(a_sauda - 0.1, aim((HX - 0.8, 1.4, HZ + 0.6), 11.0, yaw=12, fov=46), 44),
        dissolve(a_mamla - 0.1, aim((CX, 1.2, -29.5), 11.0, yaw=0, height=0.6, fov=46), tframes=7, light=L_ct),
        go(a_adalat - 0.2, aim((CX - 1.0, 1.2, -28.0), 8.4, yaw=-10, fov=44), 44),
        dissolve(a_niz86 - 0.1, aim((HX, 1.4, HZ - 0.9), 8.8, yaw=-6, height=0.4, fov=44), tframes=7, light=L_hall),
        go(a_manhoos - 0.1, aim(neye(a_manhoos + 0.3), 3.8, yaw=-34, fov=38), 30, lens={"focus": "nizam", "px": 7}),
        dissolve(a_jute95 - 0.2, aim((SX + 1.7, 0.5, SZ + 2.2), 4.6, yaw=-30, height=0.7, fov=38), tframes=7, light=L_study),
        go(a_jute95 + 0.6, aim((SX + 1.5, 0.55, SZ + 2.2), 3.6, yaw=-18, height=0.5, fov=34), 36),
        dissolve(a_san1911 - 0.1, aim((0.0, 3.2, -2.0), 22.0, yaw=-10, height=2.2, fov=46), tframes=7, light=L_day),
        go(a_chal - 0.2, aim((-1.0, 1.3, 4.0), 9.6, yaw=8, height=0.4, fov=44), 44),
        dissolve(a_maana - 0.1, aim((SX + 0.9, 1.0, SZ + 1.6), 9.6, yaw=-12, height=0.5, fov=46), tframes=7, light=L_study),
        go(a_mila - 1.0, aim((SX + 1.3, 0.7, SZ + 2.2), 5.2, yaw=-16, height=0.3, fov=40), 40),
        cut(a_sabne - 0.05, aim(oeye(a_sabne + 0.2), 4.0, yaw=6, fov=38), move="locked"),
        go(a_tij - 0.4, aim((SX + 3.0, 1.0, SZ - 2.0), 6.4, yaw=-18, height=0.3, fov=40), 40),
        cut(a_ruko - 0.05, aim(oeye(a_ruko + 0.2), 3.4, yaw=-8, fov=36), move="locked"),
        go(a_rakha - 0.1, aim((SX + 0.4, 1.3, SZ + 1.4), 9.0, yaw=10, height=0.5, fov=44), 40),
        dissolve(a_meez - 0.2, aim((SX + 0.3, 1.1, SZ - 0.4), 6.2, yaw=-18, height=1.2, fov=38), tframes=7, light=L_study),
        go(a_kaghaz - 0.1, aim((SX + 0.3, 1.0, SZ - 0.2), 4.0, yaw=-24, height=1.0, fov=34), 44),
        dissolve(a_jaise - 0.2, aim((300.0, 1.4, -2.4), 11.0, yaw=-14, height=1.2, fov=46), tframes=7, light=L_day),
        go(a_gahna - 0.3, aim((298.7, 0.3, -1.1), 3.2, yaw=-14, height=0.3, fov=34), 40),
        go(a_pallaa - 0.2, aim((298.9, 0.9, -1.8), 4.4, yaw=-18, height=0.5, fov=38), 40),
        dissolve(a_jis - 0.1, aim((SX + 0.3, 1.0, SZ - 0.2), 4.8, yaw=-30, height=1.2, fov=36), tframes=7, light=L_study),
        go(a_barson - 0.3, aim((SX + 0.3, 1.1, SZ - 0.2), 3.4, yaw=-14, height=0.6, fov=34), 70),
        dissolve(a_san1995 - 0.1, aim((MX, 1.5, MZ - 2.4), 11.0, yaw=-22, height=1.6, fov=46), tframes=7, light=L_mus),
        go(a_bharat - 0.2, aim((MX, 1.5, MZ - 2.4), 6.8, yaw=18, height=1.1, fov=40), 50),
        dissolve(a_jute180 - 0.05, aim((SX + 1.7, 0.5, SZ + 2.2), 5.0, yaw=-28, height=0.8, fov=40), tframes=4, light=L_study),
        dissolve(a_mez182 - 0.05, aim((SX + 0.3, 1.0, SZ - 0.2), 4.2, yaw=-26, height=1.0, fov=36), tframes=4, light=L_study),
        dissolve(a_mez185 - 0.05, aim((MX, 1.5, MZ - 2.4), 6.8, yaw=-20, height=1.3, fov=42), tframes=4, light=L_mus),
        go(a_tak - 0.1, aim((MX, 1.6, MZ - 2.4), 9.8, yaw=-6, height=1.3, fov=46), 70),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    return {"camera": cam, "kicks": [shake(a_na, 0.05)]}
