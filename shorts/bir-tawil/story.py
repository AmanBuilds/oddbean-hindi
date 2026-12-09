"""The Land That Nobody Wanted (Hindi). Bir Tawil, Egypt-Sudan border, 1899 to 2017.
Places: open desert, 1899 survey camp, border map board, farm plot, Virginia living room, Dixit's jeep.
All timings are word anchors (indices into words.json); nothing is a fixed second."""
from rc.api import *
import importlib.util
import math

SEED = 63


def _load(S):
    sp = importlib.util.spec_from_file_location("so3", str(S.dir / "objects.py"))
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
    a_gada = A(11); a_beti = A(13); a_raj = A(15); a_kyon = A(19, L1); a_desh = A(24)
    a_san1899 = A(28, L1); a_angrez = A(33); a_misr = A(35); a_sidhi = A(41); a_san1902 = A(44, L1)
    a_seema = A(54); a_badlav = A(58); a_zameen2 = A(61); a_halaib = A(70); a_sookhi = A(73); a_bir = A(75)
    a_aazadi = A(77, L1); a_misr2 = A(80); a_sudan = A(86); a_dono = A(88, L1); a_sabne = A(94); a_ladenge = A(103)
    a_ruko = A(104, L1); a_bir3 = A(106); a_kamzor = A(115); a_jaise = A(119, L1); a_banjar = A(127); a_mana = A(131)
    a_san2014 = A(134, L1); a_heaton = A(139); a_pahunche = A(142); a_beti2 = A(143); a_pucha = A(146); a_asli = A(150)
    a_san2017 = A(155, L1); a_indore = A(160); a_rajya = A(168); a_heaton2 = A(172); a_kaha = A(174); a_nahin = A(179)
    a_jis = A(180, L1); a_dora = A(188); a_end = A(191)

    # ---------------------------------------------------------------- palettes, lights, world
    pal_day = make_palette(R.fork(1), family="amber", accent="teal")
    pal_home = make_palette(R.fork(2), family="amber", accent="indigo")
    L_day = S.light("desert", "day", pal_day, sky=("#3a7fdb", "#f0e4c4"), haze="#e6d6ae", haze_k=0.0032, exposure=0.98,
                    sun=dict(dir=(-0.35, 0.5, 0.45), color="#fff1d6", k=0.5), amb=dict(color="#e6ecf4", k=0.75),
                    grade=dict(warm=0.1, cool=0.05, contrast=0.22), bloom=0.7)
    L_gold = S.light("survey", "golden", pal_day, sky=("#6a86b8", "#f0cfa0"), haze="#e8cfa4", haze_k=0.0035,
                     grade=dict(warm=0.14, cool=0.06, contrast=0.22), bloom=0.9)
    L_dusk = S.light("dusk", "golden", pal_day, sky=("#5f78b8", "#f2c79a"), haze="#e6c3a4", haze_k=0.006,
                     grade=dict(warm=0.16, cool=0.08, contrast=0.22), bloom=1.0)
    L_home = S.light("home", "interior", pal_home, grade=dict(warm=0.1, cool=0.05, contrast=0.22), bloom=0.9)
    kit.ground(W, kind="slabs", color="#d9b878", size=900, centre=(150, 0))
    kit.hills(W, color="#bf9f6a", dist=230, n=5, height=9.0, seed=9)
    kit.clouds(W, n=7, seed=14, height=(26, 50), dist=(95, 190))
    M.desert_ground(W, 100.0, 0.0, size=380.0, seed=1)

    # ---------------------------------------------------------------- PLACE 1: open desert (0,0)
    M.rocks(W, 0.0, 0.0, n=9, spread=16.0, seed=1, scale=1.4)
    M.shrubs(W, 0.0, 0.0, n=16, spread=16.0, seed=2)
    M.well(W, -6.0, -4.0)
    M.signpost(W, -4.0, -1.0)
    M.camel(W, 7.5, -5.0, ry=-30)
    M.camel(W, 10.0, -3.0, ry=-70, kneel=True, blanket="#1f5a8a")
    M.bedouin_tent(W, 15.0, -9.0, ry=-20)
    M.kids_flag(W, 1.6, 1.0, height=3.2, visible=lambda t: t >= a_gada + 0.4, which="kids")
    M.kids_flag(W, 8.4, 2.0, height=3.2, visible=lambda t: t >= a_jis - 0.2, which="dixit")

    # ---------------------------------------------------------------- PLACE 2: 1899 survey camp (60,0)
    M.rocks(W, 60.0, 0.0, n=5, spread=9.0, seed=3)
    M.surveyor_camp(W, 60.0, 0.0)

    # ---------------------------------------------------------------- PLACE 3: border map board (120,0)
    M.rocks(W, 120.0, 0.0, n=4, spread=8.0, seed=4)
    M.border_map_board(W, 120.0, 0.0, paint=lambda p, w, h, t: M.border_map_paint(
        p, w, h, t, a_sidhi, a_san1902 + 0.3, a_zameen2, a_halaib - 0.8, a_dono, a_sabne, a_ruko, a_kamzor - 0.9))

    # ---------------------------------------------------------------- PLACE 4: farm plot (180,0)
    M.farm_plot(W, 180.0, 0.0)

    # ---------------------------------------------------------------- PLACE 5: Dixit's jeep (240,0)
    M.rocks(W, 240.0, 0.0, n=5, spread=9.0, seed=5)
    M.shrubs(W, 240.0, 0.0, n=6, spread=9.0, seed=6)
    M.jeep(W, 237.6, -1.6, ry=0.0)
    M.kids_flag(W, 244.6, 0.6, height=3.0, visible=lambda t: t >= a_rajya + 0.2, which="dixit")

    # ---------------------------------------------------------------- PLACE 6: Virginia living room (300,0)
    build_set(W, palette=pal_home, rooms=[{
        "id": "home", "x": 300, "z": 0, "w": 9, "d": 6.4, "h": 3.4,
        "floor": {"kind": "planks", "color": "#9a6e44"}, "wall": {"kind": "plaster", "color": "#e8dcc0"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "n", "kind": "window", "at": 4.5, "w": 1.6, "h": 1.4, "sill": 1.1}]}])
    M.home_corner(W, 300.0, 0.0)

    # ---------------------------------------------------------------- cast
    heaton = obj.person(S, R, "heaton", (-3.4, 4.6), "#6a7a4a", 21, hairStyle="short", hair="#5a3a22", mustache="#5a3a22", outfit="coat", hat="cap", hatColor="#3a4a2a")
    emily = obj.person(S, R, "emily", (300.9, 1.4), "#e86a9a", 22, role="child", hairStyle="bun", fem=True, outfit="dress", hat="crown", hatColor="#e8c14a", h=1.3)
    dixit = obj.person(S, R, "dixit", (241.8, 1.8), "#2a6a8a", 23, hairStyle="side", mustache="#2a2018", glasses="round", outfit="coat")
    s1 = obj.person(S, R, "s1", (59.0, -0.4), "#b9a77a", 24, hairStyle="short", mustache="#6a4a2a", outfit="uniform", hat="helmet", hatColor="#e8dcc0")
    s2 = obj.person(S, R, "s2", (61.4, -0.4), "#c9b88a", 25, hairStyle="side", mustache="#4a3a2a", outfit="uniform", hat="helmet", hatColor="#e8dcc0")
    s3 = obj.person(S, R, "s3", (118.0, 1.6), "#b9a77a", 24, hairStyle="short", mustache="#6a4a2a", outfit="uniform", hat="helmet", hatColor="#e8dcc0")
    bro1 = obj.person(S, R, "bro1", (178.6, 3.8), "#8e5cd6", 26, hairStyle="curly", outfit="shirt")
    bro2 = obj.person(S, R, "bro2", (181.8, 3.8), "#e07a3f", 27, hairStyle="side", outfit="shirt", mustache="#2a2018")
    hk = obj.person(S, R, "hk", (2.8, 2.6), "#6a7a4a", 21, hairStyle="short", hair="#5a3a22", mustache="#5a3a22", outfit="coat", hat="crown", hatColor="#e8c14a")
    dk = obj.person(S, R, "dk", (7.2, 2.8), "#2a6a8a", 23, hairStyle="side", mustache="#2a2018", glasses="round", outfit="coat", hat="crown", hatColor="#e8c14a")
    for c in (emily, dixit, s1, s2, s3, bro1, bro2, hk, dk):
        c.hide(0)

    # --- hook: the American father plants the children's flag and crowns his daughter
    heaton.face(0, "determined").arms(0, "hold").hold(0.1, a_gada + 0.3, M.held_flag())
    heaton.walk(0.2, a_gada - 0.1, [(-3.4, 4.6), (0.4, 2.4)]).arms(a_gada - 0.1, "reach")
    heaton.arms(a_gada + 0.6, "hips").face(a_beti, "grin").arms(a_raj, "armsUp").face(a_raj, "happy")
    obj.sparkle(S, a_raj, a_raj + 1.8, (0.4, 2.6, 2.4), spread=0.6, count=10, color="#ffe9a0")
    S.fx.emit("dust", a_gada + 0.3, a_gada + 1.2, (1.6, 0.2, 1.0), size=0.3, rise=0.3, spread=0.5, count=8)
    # --- 1899: surveyors with the map
    s1.show(a_san1899 - 0.2).face(a_san1899, "thinking").arms(a_san1899, "think").face(a_angrez, "determined").arms(a_misr, "point")
    s2.show(a_san1899 - 0.2).face(a_san1899, "neutral").arms(a_san1899, "hold").arms(a_angrez, "point")
    s1.hide(a_sidhi - 0.1); s2.hide(a_sidhi - 0.1)
    # --- the border map: a surveyor stands beside it
    s3.show(a_sidhi).face(a_sidhi, "determined").arms(a_sidhi, "point").face(a_san1902, "smug").arms(a_san1902, "hips").arms(a_zameen2, "point")
    S.fx.add("exclaim", a_zameen2, a_zameen2 + 1.0, (118.0, 2.5, 1.6), size=0.6)
    s3.hide(a_jaise - 0.3)
    # --- the two brothers and the fields
    bro1.show(a_jaise - 0.2).face(a_jaise, "happy").arms(a_jaise, "point").face(a_banjar, "worried")
    bro2.show(a_jaise - 0.2).face(a_jaise, "grin").arms(a_jaise, "point").face(a_banjar, "worried").arms(a_banjar, "cross")
    bro1.arms(a_mana, "cross").face(a_mana, "sad"); bro2.face(a_mana, "angry").arms(a_mana, "shrug")
    bro1.hide(a_san2014 - 0.3); bro2.hide(a_san2014 - 0.3)
    # --- 2014: Heaton arrives, then the living-room question
    heaton.place(a_san2014 - 0.3, (-7.0, 4.0)).face(a_san2014, "determined").arms(a_san2014, "idle")
    heaton.walk(a_san2014, a_pahunche, [(-7.0, 4.0), (0.8, 2.4)]).arms(a_pahunche, "hips").face(a_pahunche, "smug")
    heaton.place(a_beti2 - 0.1, (299.0, 1.6)).face(a_beti2, "happy").arms(a_beti2, "idle")
    emily.show(a_beti2 - 0.2).face(a_beti2, "happy").arms(a_beti2, "hold")
    emily.talk(a_pucha, a_pucha + 3.4).face(a_pucha, "thinking").arms(a_pucha, "reach").face(a_asli, "wink").arms(a_asli, "armsUp")
    S.fx.add("question", a_pucha + 1.2, a_pucha + 2.4, (300.9, 2.1, 1.4), size=0.5)
    heaton.face(a_asli + 0.6, "grin").arms(a_asli + 0.6, "armsUp")
    emily.hide(a_san2017 - 0.3)
    # --- 2017: Dixit and the sunflower seeds
    dixit.show(a_san2017 - 0.2).face(a_san2017, "happy").arms(a_san2017, "hold").hold(a_san2017, a_rajya + 0.2, M.held_seed_packet())
    dixit.arms(a_indore, "point").face(a_rajya - 0.4, "grin").arms(a_rajya - 0.4, "reach")
    S.fx.emit("dust", a_rajya, a_rajya + 1.4, (243.0, 0.2, 1.2), size=0.25, rise=0.25, spread=0.6, count=10)
    dixit.arms(a_rajya + 0.8, "hips").face(a_rajya + 0.8, "smug")
    heaton.place(a_heaton2 - 0.3, (0.8, 2.4)).face(a_heaton2, "angry").arms(a_heaton2, "hold").hold(a_heaton2, a_nahin + 0.8, M.held_phone())
    heaton.arms(a_kaha, "armsUp").face(a_nahin, "angry")
    S.fx.add("anger", a_kaha, a_kaha + 1.4, (0.8, 2.6, 2.4), size=0.7)
    heaton.hide(a_jis - 0.2)
    # --- ending: two kings on one empty land
    hk.show(a_jis).face(a_jis, "smug").arms(a_jis, "hips")
    dk.show(a_jis).face(a_jis, "smug").arms(a_jis, "cross")
    hk.face(a_dora, "grin").arms(a_dora, "armsUp"); dk.face(a_dora + 0.2, "grin").arms(a_dora + 0.2, "armsUp")
    # --- ambient: sand blowing and dust in light
    obj.dust(S, 0, a_san1899, (0.0, 1.0, 1.0), spread=9.0, count=14, color="#f2dfb0")
    obj.dust(S, a_san2014, a_beti2, (0.0, 1.0, 1.0), spread=9.0, count=14, color="#f2dfb0")
    obj.dust(S, a_heaton2, END, (4.0, 1.0, 1.0), spread=12.0, count=16, color="#f2dfb0")
    obj.dust(S, a_san1899, a_sidhi, (60.0, 1.0, 0.5), spread=5.0, count=10, color="#f2dfb0")
    obj.dust(S, a_jaise, a_san2014, (180.0, 0.8, 3.0), spread=8.0, count=10, color="#f2dfb0")
    obj.dust(S, a_san2017, a_heaton2, (241.0, 0.8, 1.0), spread=8.0, count=12, color="#f2dfb0")

    # HUD chips
    S.hud.chip(a_san1899, a_san1899 + 2.6, "1899", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_san1902, a_san1902 + 2.6, "1902", pos=(0.5, 0.2), color="#7dd3ff")
    S.hud.chip(a_misr2, a_misr2 + 2.0, "EGYPT: 1899 LINE", pos=(0.5, 0.2), color="#ff6b5a")
    S.hud.chip(a_sudan, a_sudan + 2.0, "SUDAN: 1902 LINE", pos=(0.5, 0.28), color="#7dd3ff")
    S.hud.chip(a_san2014, a_san2014 + 2.4, "2014", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_san2017, a_san2017 + 2.4, "2017", pos=(0.5, 0.2), color="#7dff9a")

    # ---------------------------------------------------------------- camera
    heye = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(heaton.eyes(t))
    eeye = lambda t: (lambda e: [e[0], e[1] - 0.3, e[2]])(emily.eyes(t))
    cam = [
        {"t": 0.0, **aim((-1.0, 1.5, 3.0), 11.0, yaw=-22, height=0.8, fov=46), "light": L_day},
        go(a_gada - 0.5, aim((1.0, 1.4, 1.8), 6.4, yaw=-18, fov=42), 40),
        go(a_beti - 0.2, aim(heye(a_beti + 0.4), 4.6, yaw=8, fov=38), 30, lens={"focus": "heaton", "px": 7}),
        dissolve(a_kyon - 0.1, aim((-5.0, 1.3, -3.0), 8.0, yaw=-18, height=0.8, fov=44), tframes=7, light=L_day),
        go(a_desh - 0.3, aim((7.0, 1.2, -4.0), 16.0, yaw=10, height=1.8, fov=46), 70),
        dissolve(a_san1899 - 0.1, aim((60.0, 1.1, 0.4), 9.4, yaw=-14, height=0.6, fov=44), tframes=7, light=L_gold),
        go(a_angrez - 0.2, aim((60.3, 1.1, 0.8), 9.2, yaw=10, height=0.9, fov=44), 40),
        dissolve(a_sidhi - 0.4, aim((120.0, 1.7, 0.3), 8.2, yaw=-8, height=0.8, fov=44), tframes=6, light=L_day),
        go(a_san1902, aim((120.1, 1.8, 0.3), 6.6, yaw=6, fov=40), 40),
        go(a_zameen2 - 0.3, aim((120.5, 1.7, 0.3), 5.6, yaw=-6, fov=38), 40),
        go(a_halaib - 0.4, aim((120.55, 1.75, 0.3), 4.4, yaw=8, fov=34), 30),
        go(a_bir - 0.3, aim((120.15, 1.6, 0.3), 4.6, yaw=-8, fov=34), 36),
        go(a_seema - 0.4, aim((120.2, 1.8, 0.3), 6.0, yaw=-4, fov=40), 36),
        go(a_sookhi - 0.3, aim((120.1, 1.65, 0.3), 5.0, yaw=6, fov=36), 36),
        go(a_aazadi - 0.2, aim((120.0, 1.7, 0.3), 7.6, yaw=0, fov=44), 44),
        go(a_misr2 - 0.2, aim((120.0, 2.0, 0.3), 5.8, yaw=-8, fov=38), 36),
        go(a_dono - 0.2, aim((120.5, 1.8, 0.3), 5.6, yaw=-10, fov=38), 40),
        go(a_sabne - 0.2, aim((120.3, 1.7, 0.3), 6.2, yaw=8, fov=40), 40),
        cut(a_ruko - 0.05, aim((120.15, 1.65, 0.3), 4.4, yaw=0, fov=34), move="locked"),
        go(a_ladenge - 0.3, aim((120.2, 1.7, 0.3), 5.4, yaw=8, fov=36), 30),
        go(a_bir3 - 0.1, aim((120.2, 1.7, 0.3), 6.6, yaw=-8, fov=40), 40),
        go(a_kamzor - 1.6, aim((120.0, 2.4, 0.3), 5.2, yaw=6, fov=38), 40),
        dissolve(a_jaise - 0.1, aim((180.0, 1.0, 3.0), 12.0, yaw=-12, height=0.8, fov=46), tframes=7, light=L_day),
        go(a_banjar - 0.3, aim((180.2, 0.8, 3.2), 11.0, yaw=10, height=0.5, fov=44), 30),
        go(a_mana - 0.3, aim((180.0, 1.1, 3.6), 10.0, yaw=-8, fov=42), 30),
        dissolve(a_san2014 - 0.1, aim((0.4, 1.4, 2.0), 11.0, yaw=-16, height=0.7, fov=46), tframes=7, light=L_day),
        go(a_heaton - 0.3, aim((0.6, 1.4, 2.0), 8.0, yaw=-10, height=0.6, fov=44), 40),
        go(a_pahunche - 0.3, aim(heye(a_pahunche + 0.3), 5.4, yaw=10, fov=40), 30),
        dissolve(a_beti2 - 0.2, aim((299.9, 1.1, 1.5), 9.4, yaw=-10, height=0.5, fov=44), tframes=7, light=L_home),
        go(a_pucha - 0.3, aim(eeye(a_pucha + 0.4), 4.6, yaw=8, fov=38), 40, lens={"focus": "emily", "px": 7}),
        go(a_asli - 0.4, aim((299.9, 1.1, 1.5), 7.6, yaw=-8, height=0.4, fov=42), 36),
        dissolve(a_san2017 - 0.1, aim((241.0, 1.2, 0.8), 11.0, yaw=-18, height=0.7, fov=46), tframes=7, light=L_day),
        go(a_indore - 0.4, aim((241.6, 1.3, 1.6), 7.2, yaw=10, fov=42), 40),
        go(a_rajya - 0.4, aim((242.6, 1.4, 1.0), 9.8, yaw=-10, fov=44), 40),
        dissolve(a_heaton2 - 0.1, aim((0.6, 1.4, 2.0), 8.6, yaw=14, height=0.6, fov=44), tframes=6, light=L_day),
        go(a_kaha - 0.2, aim(heye(a_kaha + 0.3), 4.2, yaw=-12, fov=36), 30),
        dissolve(a_jis - 0.1, aim((5.0, 1.6, 2.2), 20.0, yaw=-10, height=3.0, fov=50), tframes=8, light=L_dusk),
        go(a_dora - 0.3, aim((5.0, 1.7, 2.3), 17.0, yaw=8, height=3.4, fov=48), 44),
        go(a_end - 0.3, aim((5.0, 2.0, 2.4), 24.0, yaw=-6, height=5.0, fov=50), 70),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    return {"camera": cam, "kicks": [shake(a_raj, 0.04)]}
