"""The Prince of a Rusty Sea Fort (Hindi). Sealand: Roy Bates, 1967 to 1987. Places: sea, fort deck, boat deck, court, garden wall, map.
All timings are word anchors (indices into words.json); nothing is a fixed second."""
from rc.api import *
import importlib.util
import math

SEED = 44
LIGHT = "gold"


def _load(S):
    sp = importlib.util.spec_from_file_location("so", str(S.dir / "objects.py"))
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
    a_sad = A(3, L1); a_major = A(7); a_samudra = A(9); a_kila = A(14); a_jhanda = A(16, L1); a_raj = A(21); a_ghoshit = A(22)
    a_pura = A(25); a_desh = A(27); a_lohe = A(29, L1); a_kyon = A(33, L1)
    a_yudh = A(38); a_brit = A(40); a_khali = A(48)
    a_roy = A(52); a_radio = A(58, L1); a_chalana = A(59)
    a_usne = A(61); a_radio2 = A(64); a_chhina = A(67, L1); a_parivar = A(69); a_basa = A(72, L1)
    a_brit2 = A(74); a_hansa = A(75); a_gussa = A(78, L1)
    a_agle = A(80); a_sarkari = A(82); a_boya = A(86, L1); a_pahunche = A(89)
    a_bete = A(92); a_hawa = A(94); a_chetavani = A(96, L1); a_goliyan = A(98, L1)
    a_pita = A(101); a_adalat = A(107); a_hathiyar = A(109); a_mukadma = A(111, L1)
    a_sabne = A(113); a_jail = A(118, L1)
    a_ruko = A(120, L1); a_kya = A(121); a_judge = A(122); a_kharij = A(126, L1)
    a_asal = A(129); a_teen = A(139, L1); a_meel = A(140)
    a_jaise = A(143); a_ghar = A(145); a_char = A(147); a_khatm1 = A(150, L1); a_khatm2 = A(155, L1)
    a_kila2 = A(158); a_bahar = A(162, L1)
    a_adalat2 = A(165); a_adhikar = A(170)
    a_1987 = A(178, L1); a_barah = A(187, L1); a_andar = A(196)
    a_raj2 = A(199); a_kiya = A(202); a_usne2 = A(203); a_barah2 = A(207, L1)
    a_aaj = A(211); a_maanta = A(217); a_beta = A(221); a_raj3 = A(222)

    # ---------------------------------------------------------------- palettes and lights
    pal_sea = make_palette(R.fork(1), family="blue", accent="orange")
    pal_deck = make_palette(R.fork(2), family="teal", accent="amber")
    pal_ct = make_palette(R.fork(3), family="amber", accent="indigo")
    pal_gr = make_palette(R.fork(4), family="green", accent="amber")
    L = obj.lights_pack(S, pal_sea, pal_deck)
    L_ct = S.light("court", "interior", pal_ct, grade=dict(warm=0.12, cool=0.05, contrast=0.22), bloom=1.0)
    L_gr = S.light("garden", "day", pal_gr, grade=dict(warm=0.08, cool=0.06, contrast=0.2), bloom=0.9)
    L_sea = S.light("sea_day", "day", pal_sea, sky=("#3b7fd4", "#cfe3f2"), haze="#b9d2e6", haze_k=0.0028, exposure=0.97,
                    sun=dict(dir=(-0.32, 0.5, 0.48), color="#fff4df", k=0.42), amb=dict(color="#dce8f4", k=0.8),
                    grade=dict(warm=0.05, cool=0.09, contrast=0.2), bloom=0.75)
    L_dusk = S.light("sea_dusk", "golden", pal_sea, sky=("#5f78b8", "#f2c79a"), haze="#e6c3a4", haze_k=0.007,
                     grade=dict(warm=0.14, cool=0.08, contrast=0.2), bloom=1.0)
    kit.ground(W, kind="grass", color="#7fb068", size=900, centre=(120, 0))
    kit.hills(W, color="#8aa5bd", dist=230, n=4, height=4.0, seed=9)
    kit.clouds(W, n=12, seed=12, height=(24, 48), dist=(95, 190))
    kit.clouds(W, n=7, seed=21, height=(16, 30), dist=(48, 80))

    # ---------------------------------------------------------------- PLACE 1: open sea, the fort, the boat, the buoy, the 3 mile markers
    M.ocean(W)
    M.foam_decal(W, 0.0, -30.0, 42.0, 17.0)
    M.wake_decal(W, 25.0, -6.0, 30.0, 8.0)
    M.foam_decal(W, 21.0, -12.0, 4.5, 4.5, seed=8)
    M.sea_fort(W, 0.0, -30.0)
    M.limit_line(W, -7.0, -2.0, n=7, gap=4.0, label="3 MILES")
    M.patrol_boat(W, 30.0, -6.0, ry=0.0)
    M.buoy(W, 21.0, -12.0)

    # ---------------------------------------------------------------- PLACE 2: the fort deck at ground level (cast stands here)
    DX, DZ = 100.0, 0.0
    M.fort_deck_set(W, DX, DZ)
    M.radio_set(W, DX - 2.3, DZ - 0.7)
    pole = kit.card(W, (DX + 3.8, 0.0, DZ + 1.6), (2.6, 4.6),
                    lambda p, w, h, t: (p.line([(w * 0.12, h), (w * 0.12, h * 0.02)], 5, "#d9d9d9"),
                                        M.sealand_flag_paint(_Sub(p, w * 0.12 + 2, h * 0.04), w * 0.8, h * 0.3)),
                    anim=True, name="flagpole", anchor=(0.5, 1.0), shadow=True, visible=lambda t: t >= a_jhanda + 0.6)

    # ---------------------------------------------------------------- PLACE 3: boat deck
    BX, BZ = 170.0, 40.0
    M.boat_deck_set(W, BX, BZ)
    M.buoy(W, BX - 2.8, BZ + 1.0)

    # ---------------------------------------------------------------- PLACE 4: courtroom
    st = build_set(W, palette=pal_ct, rooms=[{
        "id": "court", "x": 170, "z": -30, "w": 14, "d": 9, "h": 4.6,
        "floor": {"kind": "planks", "color": "#8a5a38"}, "wall": {"kind": "plaster", "color": "#c9a46a"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "w", "kind": "window", "at": 3.5, "w": 1.2, "h": 1.8, "sill": 1.2}, {"side": "e", "kind": "window", "at": 3.5, "w": 1.2, "h": 1.8, "sill": 1.2}]}])
    kit.path(W, (170, -34.6), (170, -10.0), width=15.0, kind="planks", color="#8a5a38")
    M.courtroom(W, 170.0, -28.6)
    lights.practical(W, kind="pendant", x=170, y=3.8, z=-29.0, color="#ffd27a", light=True)

    # ---------------------------------------------------------------- PLACE 5: garden wall (the 'where the wall ends' picture)
    kit.ground(W, "grass", size=34, centre=(-60, 0), y=0.004)
    M.garden_wall_house(W, -60.0, 0.0)
    kit.tree(W, x=-68.0, z=-4.0, s=1.4)

    # ---------------------------------------------------------------- PLACE 6: the map board
    kit.ground(W, "grass", size=30, centre=(-130, 0), y=0.004)
    M.map_board(W, -130.0, 0.0, paint=lambda p, w, h, t: M.map_paint(p, w, h, t, a_teen, a_kila2, a_barah))
    kit.tree(W, x=-138.0, z=-4.0, s=1.4)

    # ---------------------------------------------------------------- cast
    bates = obj.person(S, R, "bates", (DX - 1.0, DZ + 2.4), "#8a7a4a", 21, hairStyle="short", hair="#4a3a2a", mustache="#4a3a2a", outfit="coat", hat="cap", hatColor="#5a4a30")
    joan = obj.person(S, R, "joan", (DX + 1.6, DZ + 2.4), "#c9506a", 22, hairStyle="bun", fem=True, outfit="dress")
    son = obj.person(S, R, "son", (DX + 3.0, DZ + 2.6), "#3b6fd2", 23, role="child", hairStyle="spiky", outfit="tee", h=1.5)
    riv1 = obj.person(S, R, "riv1", (DX - 3.2, DZ + 1.4), "#8e5cd6", 24, hairStyle="side", outfit="tee", hat="cap", hatColor="#333333")
    riv2 = obj.person(S, R, "riv2", (DX - 4.0, DZ + 2.0), "#e07a3f", 25, hairStyle="curly", outfit="vest")
    prince = obj.person(S, R, "prince", (DX + 1.6, DZ + 2.6), "#f4efe6", 26, hairStyle="short", outfit="suit", hat="crown", hatColor="#d8b24a", h=1.8)
    w1 = obj.person(S, R, "w1", (BX - 0.8, BZ + 0.6), "#e07a3f", 27, hairStyle="short", outfit="overalls", hat="hardhat", hatColor="#f2c14e")
    w2 = obj.person(S, R, "w2", (BX + 0.8, BZ + 1.6), "#4c9a6a", 28, hairStyle="bob", fem=True, outfit="overalls", hat="hardhat", hatColor="#f2c14e")
    judge = obj.person(S, R, "judge", (170.0, -31.75), "#1f2430", 29, role="elder", hairStyle="bald", outfit="robe", h=1.7)
    bates2 = obj.person(S, R, "bates2", (168.2, -27.6), "#8a7a4a", 21, hairStyle="short", hair="#4a3a2a", mustache="#4a3a2a", outfit="coat")
    son2 = obj.person(S, R, "son2", (169.2, -27.0), "#3b6fd2", 23, role="child", hairStyle="spiky", outfit="tee", h=1.5)
    owner = obj.person(S, R, "owner", (-61.4, 1.6), "#26a69a", 30, hairStyle="side", outfit="shirt", glasses="round")
    prof = obj.person(S, R, "prof", (-128.0, 1.4), "#2a2f44", 31, hairStyle="bald", mustache="#3a2a20", outfit="coat", glasses="square")
    for c in (joan, son, riv1, riv2, prince, w1, w2, judge, bates2, son2, owner, prof):
        c.hide(0)

    # --- deck: the major plants the flag, claims the throne
    bates.face(0, "determined").arms(0, "hold").hold(0, a_jhanda + 0.3, M.held_flag())
    bates.show(a_major - 0.2).walk(a_major, a_jhanda, [(DX - 1.0, DZ + 2.4), (DX + 2.6, DZ + 2.4)]).arms(a_jhanda, "reach")
    bates.arms(a_jhanda + 0.8, "hips").face(a_raj, "smug").arms(a_raj, "armsUp").face(a_ghoshit + 0.4, "grin")
    S.fx.emit("dust", a_jhanda + 0.35, a_jhanda + 1.0, (DX + 3.8, 0.15, DZ + 1.7), size=0.3, rise=0.3, spread=0.5, count=8)
    # --- radio: the old fort is empty, he wants his radio
    bates.place(a_roy - 0.1, (DX - 1.2, DZ + 1.6)).turn(a_roy - 0.1, "right").face(a_roy, "thinking").arms(a_roy, "think")
    S.fx.add("idea", a_radio, a_radio + 1.0, (DX - 2.3, 2.0, DZ - 0.7), size=0.6)
    # --- he takes it from the rivals
    riv1.show(a_usne - 0.3).face(a_usne - 0.3, "worried"); riv2.show(a_usne - 0.3).face(a_usne - 0.3, "worried")
    bates.place(a_usne - 0.1, (DX - 1.0, DZ + 2.2)).turn(a_usne - 0.1, "left").face(a_usne, "angry").arms(a_chhina, "point")
    riv1.walk(a_chhina, a_basa, [(DX - 3.2, DZ + 1.4), (DX - 6.2, DZ + 1.0)]).arms(a_chhina, "armsUp")
    riv2.walk(a_chhina + 0.2, a_basa, [(DX - 4.0, DZ + 2.0), (DX - 6.4, DZ + 2.4)]).arms(a_chhina + 0.2, "shrug")
    riv1.hide(a_basa + 0.6); riv2.hide(a_basa + 0.6)
    joan.show(a_parivar - 0.2).face(a_parivar, "happy").arms(a_parivar, "wave"); son.show(a_parivar - 0.2).face(a_parivar, "happy").arms(a_parivar, "wave")
    bates.place(a_basa, (DX - 0.2, DZ + 2.4)).turn(a_basa, "right").face(a_basa, "grin").arms(a_basa, "hips")
    # --- Britain is angry: the major keeps his smug look
    bates.place(a_hansa - 0.2, (DX - 0.2, DZ + 2.4)).face(a_hansa, "smug").arms(a_hansa, "cross").face(a_gussa, "worried")
    S.fx.add("anger", a_gussa, a_gussa + 1.2, (DX - 0.2, 2.2, DZ + 2.4), size=0.7)
    # --- the buoy repair crew
    w1.show(a_sarkari - 0.2).face(a_sarkari, "neutral").arms(a_sarkari, "hold")
    w2.show(a_sarkari - 0.2).face(a_sarkari, "neutral").arms(a_boya, "point")
    w1.walk(a_boya, a_pahunche, [(BX - 0.8, BZ + 0.6), (BX - 2.0, BZ + 1.6)]).arms(a_boya + 0.6, "reach")
    S.fx.emit("sparkle", a_boya + 0.2, a_boya + 1.2, (BX - 2.8, 3.0, BZ + 1.0), size=0.15, rise=0.3, spread=0.4, count=6, color="#ffd27a")
    w1.face(a_bete, "surprised"); w2.face(a_bete, "shocked").arms(a_bete, "armsUp")
    # --- the son fires warning shots (smoke puffs, no gun drawn)
    son.place(a_bete - 0.2, (DX + 3.0, DZ + 2.6)).turn(a_bete - 0.2, "left").face(a_bete, "determined").arms(a_chetavani, "armsUp")
    S.fx.emit("smoke", a_chetavani + 0.1, a_chetavani + 0.9, (DX + 3.0, 2.3, DZ + 2.6), size=0.4, rise=0.8, spread=0.3, count=6)
    S.fx.add("burst", a_goliyan, a_goliyan + 0.5, (DX + 3.0, 2.2, DZ + 2.8), size=0.7)
    S.fx.add("burst", a_goliyan + 0.55, a_goliyan + 1.0, (DX + 3.3, 2.3, DZ + 2.8), size=0.6)
    S.fx.add("sweat", a_goliyan + 0.2, a_goliyan + 1.2, (BX - 0.8, 2.0, BZ + 1.0), size=0.5)
    # --- court: father and son, the case, the shock
    judge.show(a_pita - 0.5).face(a_pita, "neutral").arms(a_pita, "idle")
    bates2.show(a_pita - 0.5).face(a_pita, "worried"); son2.show(a_pita - 0.5).face(a_pita, "worried")
    bates2.hold(a_pita, a_ruko, M.held_charge_sheet())
    judge.talk(a_hathiyar, a_mukadma + 1.0).arms(a_adalat, "hold")
    S.fx.add("question", a_sabne + 0.2, a_sabne + 1.3, (168.2, 2.3, -27.6), size=0.7)
    bates2.face(a_jail, "sad"); son2.face(a_jail, "sad")
    judge.face(a_ruko, "neutral").arms(a_kya, "hips")
    judge.face(a_judge, "grin").arms(a_judge, "armsUp").arms(a_kharij + 0.3, "hips")
    S.fx.add("exclaim", a_kya, a_kya + 1.0, (168.2, 2.3, -27.6), size=0.8)
    bates2.face(a_kharij, "surprised").arms(a_kharij, "armsUp"); son2.face(a_kharij, "happy").hop(a_kharij + 0.3, 0.15)
    S.fx.emit("sparkle", a_kharij, a_kharij + 0.8, (170.0, 1.6, -31.0), size=0.2, rise=0.4, spread=0.5, count=8, color="#fff0c0")
    # --- the wall comparison
    owner.show(a_jaise - 0.3).face(a_jaise, "thinking").arms(a_jaise, "point")
    owner.arms(a_char, "reach").face(a_khatm1, "surprised")
    owner.place(a_khatm2 - 0.2, (-60.0, 4.9)).turn(a_khatm2, "left").face(a_khatm2, "grin").arms(a_khatm2, "point")
    # --- the map
    prof.show(a_asal - 0.2).face(a_asal, "thinking").arms(a_asal, "point")
    prof.face(a_teen, "determined").arms(a_teen, "point").face(a_kila2, "grin").arms(a_kila2, "point")
    prof.face(a_barah, "smug").arms(a_barah, "hips")
    # --- the new prince at the end
    prince.show(a_beta - 0.3).face(a_beta, "smug").arms(a_beta, "hips")
    bates.hide(a_beta - 0.3); joan.hide(a_beta - 0.3); son.hide(a_beta - 0.3)

    # HUD chips
    S.hud.chip(a_sad, a_sad + 2.4, "1967", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_teen, a_ghar - 0.2, "BRITAIN: 3 MILES", pos=(0.5, 0.2), color="#ff6b5a")
    S.hud.chip(a_1987, a_andar + 0.8, "1987: 3 TO 12 MILES", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_barah2, a_barah2 + 2.2, "SEALAND: 12 MILES", pos=(0.5, 0.2), color="#7dff9a")

    # ambient motion
    obj.dust(S, 0, a_pura, (0, 3.0, -20), spread=18.0)
    obj.dust(S, a_major, a_agle, (DX, 1.4, DZ + 1.0), spread=6.0)
    obj.dust(S, a_pita, a_sabne, (170, 1.6, -29.0), spread=4.0, color="#ffe9b0")
    obj.dust(S, a_aaj, END, (DX, 1.6, DZ + 1.0), spread=6.0)

    # ---------------------------------------------------------------- camera
    be = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(bates.eyes(t))
    cam = [
        {"t": 0.0, **aim((0, 8.5, -30), 62.0, yaw=-14, height=16.0, fov=46), "light": L_sea},
        go(a_sad + 0.6, aim((0, 9.0, -30), 40.0, yaw=-6, height=7.0, fov=46), 50),
        dissolve(a_major - 0.1, aim((DX + 0.8, 1.3, DZ + 2.0), 10.6, yaw=-12, height=0.6, fov=46), tframes=7, light=L_sea),
        go(a_jhanda - 0.2, aim((DX + 2.2, 1.2, DZ + 2.0), 8.0, yaw=-18, fov=44), 40),
        go(a_raj - 0.1, aim(be(a_raj + 0.2), 3.6, yaw=6, fov=40), 26, lens={"focus": "bates", "px": 7}),
        dissolve(a_pura - 0.1, aim((0, 7.5, -30), 48.0, yaw=-24, height=5.0, fov=46), tframes=8, light=L_sea),
        go(a_desh - 0.2, aim((-6.3, 3.5, -30), 15.0, yaw=-20, height=1.0, fov=44), 60),
        go(a_lohe, aim((6.3, 4.0, -30), 13.0, yaw=18, height=1.4, fov=44), 40),
        go(a_kyon, aim((0, 10.5, -30), 30.0, yaw=0, height=5.0, fov=46), 40),
        dissolve(a_yudh - 0.2, aim((DX - 0.6, 1.5, DZ - 2.4), 8.0, yaw=-14, height=0.3, fov=46), tframes=7, light=L_sea),
        go(a_khali, aim((DX - 1.8, 1.2, DZ + 0.4), 8.0, yaw=10, height=0.2, fov=46), 50),
        go(a_roy - 0.2, aim(be(a_roy + 0.3), 6.6, yaw=-10, fov=44), 36, lens={"focus": "bates", "px": 7}),
        go(a_radio - 0.1, aim((DX - 2.1, 1.2, DZ - 0.3), 3.6, yaw=-12, fov=40), 30),
        dissolve(a_usne - 0.3, aim((DX - 2.0, 1.3, DZ + 1.8), 10.6, yaw=14, height=0.4, fov=46), tframes=7, light=L_sea),
        go(a_chhina - 0.1, aim((DX - 3.8, 1.2, DZ + 1.8), 10.4, yaw=-10, fov=46), 40),
        go(a_parivar - 0.3, aim((DX + 1.4, 1.3, DZ + 2.4), 10.6, yaw=-8, height=0.5, fov=46), 46),
        go(a_basa, aim((DX + 1.2, 1.3, DZ + 2.4), 9.6, yaw=16, fov=44), 36),
        go(a_brit2, aim(be(a_hansa), 4.6, yaw=-8, fov=42), 40, roll=0.02, lens={"focus": "bates", "px": 7}),
        dissolve(a_agle - 0.2, aim((20.0, 2.0, -9.0), 20.0, yaw=-26, height=3.0, fov=48), tframes=7, light=L_sea),
        go(a_sarkari, aim((26.0, 2.4, -9.0), 12.0, yaw=20, height=2.0, fov=46), 70),
        dissolve(a_boya - 0.1, aim((BX - 1.6, 1.4, BZ + 1.2), 8.2, yaw=-14, height=0.4, fov=46), tframes=7, light=L_sea),
        go(a_pahunche, aim((BX - 1.2, 1.3, BZ + 1.2), 8.4, yaw=10, height=0.2, fov=46), 40),
        cut(a_bete - 0.05, aim((DX + 2.0, 1.3, DZ + 2.6), 9.0, yaw=10, height=0.2, fov=44), move="locked"),
        go(a_chetavani, aim((DX + 3.0, 1.9, DZ + 2.7), 4.6, yaw=-14, height=0.2, fov=40), 26),
        cut(a_goliyan - 0.05, aim((BX - 0.6, 1.2, BZ + 1.0), 8.4, yaw=-8, fov=44), move="locked"),
        dissolve(a_pita - 0.2, aim((170.0, 1.6, -29.0), 11.0, yaw=0, height=0.6, fov=46), tframes=7, light=L_ct),
        go(a_adalat, aim((170.0, 1.4, -31.0), 7.0, yaw=-10, fov=42), 40),
        go(a_hathiyar - 0.1, aim((168.7, 1.2, -27.3), 8.4, yaw=14, fov=44), 36, lens={"focus": "bates2", "px": 6}),
        go(a_sabne, aim((169.0, 1.2, -27.3), 8.2, yaw=-8, fov=44), 40),
        go(a_ruko, aim((170.0, 1.3, -31.7), 4.0, yaw=0, fov=38), 24, roll=0.03, lens={"focus": "judge", "px": 7}),
        cut(a_judge - 0.05, aim((170.0, 1.4, -31.75), 3.4, yaw=0, fov=36), move="locked"),
        go(a_kharij + 0.3, aim((169.0, 1.3, -28.2), 7.2, yaw=-12, fov=44), 40),
        dissolve(a_asal - 0.2, aim((-130.0, 1.5, 0.4), 6.4, yaw=-8, height=0.4, fov=44), tframes=7, light=L_gr),
        go(a_teen - 0.1, aim((-130.0, 1.3, 0.4), 4.2, yaw=6, fov=38), 24),
        go(a_meel, aim((-130.0, 1.3, 0.4), 5.4, yaw=-6, fov=40), 36),
        dissolve(a_jaise - 0.2, aim((-60.0, 1.5, 2.0), 13.0, yaw=-24, height=1.2, fov=46), tframes=7, light=L_gr),
        go(a_char, aim((-60.0, 1.2, 3.2), 8.0, yaw=18, height=0.4, fov=44), 50),
        go(a_khatm2 - 0.3, aim((-60.0, 1.2, 4.0), 6.0, yaw=-10, fov=42), 28),
        {"t": a_kila2 - 0.6, "pos": [-14.0, 2.4, 12.0], "look": [0.0, 8.0, -30.0], "fov": 44, "move": "push", "light": L_sea},
        go(a_bahar - 0.2, {"pos": [-12.0, 2.8, 8.0], "look": [-2.0, 6.0, -22.0], "fov": 44}, 54),
        dissolve(a_adalat2 - 0.2, aim((170.0, 0.9, -31.0), 8.0, yaw=-6, height=0.4, fov=44), tframes=7, light=L_ct),
        go(a_adhikar, aim((170.0, 1.1, -31.75), 5.6, yaw=0, fov=40), 40),
        dissolve(a_1987 - 0.1, aim((-130.0, 1.3, 0.4), 5.6, yaw=8, height=0.3, fov=42), tframes=7, light=L_gr),
        go(a_barah, aim((-130.0, 1.3, 0.4), 4.4, yaw=-6, fov=38), 26),
        go(a_andar, aim((-130.0, 1.4, 0.4), 6.2, yaw=10, fov=42), 40),
        dissolve(a_raj2 - 0.2, aim((DX + 1.0, 1.3, DZ + 2.6), 11.0, yaw=-12, height=0.5, fov=46), tframes=7, light=L_sea),
        dissolve(a_usne2 - 0.1, aim((0.0, 9.0, -30.0), 46.0, yaw=-12, height=10.0, fov=46), tframes=7, light=L_sea),
        go(a_barah2, aim((0.0, 9.0, -30.0), 34.0, yaw=14, height=6.0, fov=46), 50),
        dissolve(a_aaj - 0.1, aim((DX + 1.2, 1.3, DZ + 2.6), 11.0, yaw=-10, height=0.4, fov=46), tframes=7, light=L_dusk),
        go(a_beta - 0.2, aim((DX + 1.6, 1.4, DZ + 2.6), 5.6, yaw=8, fov=42), 40, lens={"focus": "prince", "px": 7}),
        go(a_raj3 + 0.5, aerial((DX + 1.6, 1.0, DZ + 2.0), 22.0), 80),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    return {"camera": cam, "kicks": [shake(a_goliyan, 0.07), shake(a_kharij - 0.05, 0.06)]}


class _Sub:
    """lets the flag painter draw at an offset inside a card painter"""
    def __init__(self, pen, ox, oy):
        self.p, self.ox, self.oy = pen, ox, oy

    def rect(self, x, y, w, h, fill, ink=1.0, r=0):
        self.p.rect(self.ox + x, self.oy + y, w, h, fill, ink, r=r)

    def shape(self, pts, fill, ink=1.0):
        self.p.shape([(self.ox + a, self.oy + b) for a, b in pts], fill, ink)
