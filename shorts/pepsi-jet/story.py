"""The Man Who Ordered a Fighter Jet (Hindi). Fictional brand FIZZ COLA. Places: street + shop, school lawn, den, court (outside and inside), office."""
from rc.api import *
import importlib.util
import math

SEED = 21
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
    cur = [0.0]

    def A(word, lead=0.0):
        t = S.at(word, cur[0])
        cur[0] = t + 0.03
        return max(0.0, t - lead)

    # ---------------------------------------------------------------- anchors in script order
    L1 = 2 / 30
    a_adami = A("आदमी"); a_check = A("चेक", L1); a_fighter = A("फाइटर", 4 / 30); a_maanga = A("माँगा")
    a_asli = A("असली", L1); a_kyon = A("क्यों", L1); a_vigyapan = A("विज्ञापन"); a_ladka = A("लड़का"); a_utarta = A("उतरता", L1)
    a_screen = A("स्क्रीन"); a_sattar = A("सत्तर", L1); a_topi = A("टोपी", L1); a_jacket = A("जैकेट", L1); a_cycle = A("साइकिल", L1)
    a_milta = A("मिलता"); a_hisab = A("हिसाब", 6 / 30); a_seedhe = A("सीधे"); a_das = A("दस", L1); a_yani = A("यानी")
    a_saat = A("सात", L1); a_kai = A("कई"); a_juta = A("जुटाए"); a_mar = A("अट्ठाईस", L1); a_check2 = A("चेक"); a_dak = A("डाक"); a_dal = A("डाल", L1)
    a_jawab = A("जवाब"); a_mazaak = A("मज़ाक", L1); a_hansi = A("हँसी"); a_hansa = A("हँसा"); a_muk = A("मुक़दमा")
    a_ruko = A("रुको", L1); a_asal = A("असल"); a_kanoon = A("कानून"); a_bulava = A("बुलावा", L1)
    a_dukaan = A("दुकान"); a_board = A("बोर्ड"); a_sale = A("सेल", L1); a_counter = A("काउंटर"); a_yahan = A("यहाँ"); a_catalog = A("कैटलॉग", L1)
    a_jet = A("जेट"); a_nahi = A("नहीं", L1); a_1999 = A("उन्नीस"); a_judge = A("जज"); a_haq = A("हक़", 3 / 30)
    a_kya = A("क्या"); a_wahi = A("वही"); a_dobara = A("दोबारा"); a_bas = A("बस"); a_crore = A("करोड़", L1)

    # ---------------------------------------------------------------- palettes, lights
    pal_st = make_palette(R.fork(1), family="orange", accent="teal")
    pal_sch = make_palette(R.fork(2), family="green", accent="amber")
    pal_den = make_palette(R.fork(3), family="teal", accent="amber")
    pal_ct = make_palette(R.fork(4), family="amber", accent="indigo")
    pal_of = make_palette(R.fork(5), family="indigo", accent="orange")
    L = obj.lights_pack(S, pal_st, pal_den)
    L_day = S.light("schoolday", "day", pal_sch, grade=dict(warm=0.08, cool=0.06, contrast=0.2), bloom=0.9)
    L_ct = S.light("court", "interior", pal_ct, grade=dict(warm=0.12, cool=0.05, contrast=0.22), bloom=1.0)
    L_of = S.light("office", "interior", pal_of, grade=dict(warm=0.06, cool=0.1, contrast=0.22), bloom=1.0)
    obj.world_base(W)

    # ---------------------------------------------------------------- PLACE 1: street, man's house, mailbox, FIZZ MART (shop opens to the street)
    obj.street(W, pal_st, -26, 62, lamps=(-9, 6.5, 24, 40), trees=((-12, -3.2), (10.5, -3.4), (31, -3.2), (46, -3.4)), cars=((27, 4.9, "#d9473a"),))
    kit.house(W, x=0, z=-9, w=8, d=5, h=4.6, wall="brick", wallColor="#c9694a", roof="tiles", roofColor="#7a3b2a")
    kit.house(W, x=-14, z=-9, w=7, d=5, h=4.2, wall="plaster", wallColor="#e8cf8a", roof="tiles", roofColor="#8a4a38")
    kit.house(W, x=36, z=-9, w=8, d=5, h=4.4, wall="brick", wallColor="#7fb59a", roof="tiles", roofColor="#4a6a58")
    M.mailbox_big(W, 3.9, -1.2)
    kit.fence(W, (-3.9, -4.4), (-1.0, -4.4))
    st0 = build_set(W, palette=pal_st, rooms=[{
        "id": "shop", "x": 16, "z": -7.0, "w": 8, "d": 5, "h": 3.2,
        "floor": {"kind": "tiles", "color": "#eadfc4", "check": "#f4ead2"},
        "wall": {"kind": "plaster", "color": "#f2c25f"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "n", "kind": "window", "at": 6.0, "w": 1.4, "h": 1.1, "sill": 1.2}]}])
    dress(W, st0.rooms["shop"], "shop", pal=pal_st, set=st0, keep_clear=[(17.2, -7.6, 2.4), (16, -5.2, 2.2)], centre=True)
    prop.counter(W, pal_st, x=17.2, z=-8.0, w=3.0)
    obj.fascia(W, 16, -4.55, 8.4, "FIZZ MART", sub="BIG SALE")
    kit.sign_board(W, "SALE", x=11.4, z=-1.1, w=2.4)
    lights.practical(W, kind="pendant", x=14.4, y=2.9, z=-6.0, color="#ffd27a", light=True)
    kit.card(W, (17.2, 1.03, -8.05), (0.95, 0.66), lambda p, w, h, t: M.catalog_page(p, w, h, t, a_catalog + 0.6), anim=True, name="catalog")

    # ---------------------------------------------------------------- PLACE 2: school lawn with the jet
    kit.path(W, (96, 7.0), (130, 7.0), width=3.2, kind="slabs", color="#6a6f7e")
    M.school(W, 112, -9)
    kit.tree(W, x=102, z=-2.5, s=1.5); kit.tree(W, x=123, z=-2.2, s=1.5); kit.bush(W, x=105, z=-5.2); kit.bush(W, x=119.5, z=-5.2)
    M.harrier(W, 112.0, 0.4)
    kit.sign_board(W, "NO PARKING", x=107.2, z=4.2, w=2.0)

    # ---------------------------------------------------------------- PLACE 3: den (TV, sofa, desk with calculator)
    st1 = build_set(W, palette=pal_den, rooms=[{
        "id": "den", "x": 170, "z": 0, "w": 7, "d": 5, "h": 3.0,
        "floor": {"kind": "planks", "color": "#a9794c"}, "wall": {"kind": "plaster", "color": pal_den.wall}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "w", "kind": "window", "at": 2.0, "w": 1.3, "h": 1.2, "sill": 1.0}]}])
    M.tv_set(W, 169.0, -1.8, lambda p, w, h, t: M.tv_ad(p, w, h, t, a_sattar, "7,000,000"), scale=1.5)
    prop.armchair(W, pal_den, x=167.3, z=-0.1, ry=90)
    prop.desk(W, pal_den, x=172.6, z=-0.4, ry=-90)
    kit.card(W, (172.45, 0.78, -0.4), (0.42, 0.3),
             lambda p, w, h, t: (p.rect(0, 0, w, h, "#2c2f38", 1.0, r=4), p.rect(w * 0.08, h * 0.1, w * 0.84, h * 0.3, "#9fe0a6", 0.8),
                                 p.text(w / 2, h * 0.25, "700,000" if t >= a_saat else ("0.10" if t >= a_das else "0"), 11, fill="#143a1a", ink=0.0),
                                 [p.rect(w * (0.1 + i * 0.22), h * (0.5 + j * 0.2), w * 0.17, h * 0.14, "#ffd23a", 0.5, r=2) for i in range(4) for j in range(2)]),
             anim=True, name="calc")
    kit.box(W, 170.0, 0.0, -0.2, 3.2, 0.55, 0.8, color="#7a5a3a", kind="wood")
    for nm, x0, x1, ic in (("cap", 168.6, a_topi, "cap"), ("jacket", 170.0, a_jacket, "jacket"), ("bike", 171.4, a_cycle, "bike")):
        kit.card(W, (x0, 0.58, -0.2), (0.62, 0.5),
                 (lambda ic: lambda p, w, h: (
                     (p.ellipse(w * 0.5, h * 0.6, w * 0.34, h * 0.28, fill="#e2403a", ink=1.0), p.rect(w * 0.5, h * 0.62, w * 0.4, h * 0.14, "#e2403a", 1.0)) if ic == "cap" else
                     (p.shape([(w * 0.25, h * 0.15), (w * 0.75, h * 0.15), (w * 0.95, h * 0.6), (w * 0.78, h * 0.68), (w * 0.74, h * 0.98), (w * 0.26, h * 0.98), (w * 0.22, h * 0.68), (w * 0.05, h * 0.6)], "#4a3a2e", 1.0)) if ic == "jacket" else
                     ([p.circle(w * o, h * 0.68, h * 0.24, fill=None, ink=1.0) for o in (0.24, 0.76)], p.line([(w * 0.24, h * 0.68), (w * 0.46, h * 0.3), (w * 0.76, h * 0.68)], 5, "#2b5fd9"))))(ic),
                 name=nm, visible=(lambda lo, hi: (lambda t: lo <= t < hi))(x1, a_hisab))
    lights.practical(W, kind="ceiling", x=170, y=2.8, z=0.0, color="#ffd9a0", light=True)

    # ---------------------------------------------------------------- PLACE 4: court outside, PLACE 5: courtroom, PLACE 6: office
    kit.path(W, (-60, 6), (-60, -3), width=4.0, kind="slabs", color="#cfc4b0")
    M.courthouse(W, -60, -9)
    kit.tree(W, x=-67.5, z=-1.5, s=1.5); kit.tree(W, x=-52.5, z=-1.5, s=1.5)
    st2 = build_set(W, palette=pal_ct, rooms=[{
        "id": "court", "x": 170, "z": -30, "w": 9, "d": 6.5, "h": 4.2,
        "floor": {"kind": "planks", "color": "#8a5a38"}, "wall": {"kind": "plaster", "color": "#c9a46a"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "w", "kind": "window", "at": 3.0, "w": 1.2, "h": 1.8, "sill": 1.2}, {"side": "e", "kind": "window", "at": 3.0, "w": 1.2, "h": 1.8, "sill": 1.2}]}])
    kit.box(W, 170.0, 0.0, -32.0, 3.6, 0.8, 1.1, color="#5a3a24", kind="wood")
    kit.box(W, 167.3, 0.0, -29.6, 2.2, 0.85, 0.9, color="#6a4a2c", kind="wood")
    kit.box(W, 172.7, 0.0, -29.6, 2.2, 0.85, 0.9, color="#6a4a2c", kind="wood")
    M.tv_set(W, 174.9, -31.0, lambda p, w, h, t: M.tv_ad(p, w, h, t, a_asal - 60, "7,000,000"))
    kit.flag(W, x=166.4, z=-32.9, paint=lambda p, w, h: p.rect(0, 0, w, h, "#2b4fa8", 1.0))
    lights.practical(W, kind="pendant", x=170, y=3.6, z=-30.0, color="#ffd27a", light=True)
    st3 = build_set(W, palette=pal_of, rooms=[{
        "id": "office", "x": 170, "z": 30, "w": 8, "d": 7, "h": 3.4,
        "floor": {"kind": "tiles", "color": "#5b6279", "check": "#6a7290"}, "wall": {"kind": "plaster", "color": pal_of.wall}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "n", "kind": "window", "at": 2.4, "w": 2.2, "h": 1.6, "sill": 1.0}]}])
    prop.desk(W, pal_of, x=170.0, z=28.4, ry=0)
    M.tv_set(W, 173.0, 27.3, lambda p, w, h, t: M.tv_ad(p, w, h, t, a_crore, "700,000,000", kidding_t=a_crore + 0.9), scale=1.1)
    kit.card(W, (167.4, 0.0, 27.4), (0.5, 1.0), lambda p, w, h: (p.rect(0, 0, w, h, "#2b5fd9", 1.0, r=8), p.rect(0, h * 0.45, w, h * 0.12, "#e2403a", 0.6), p.text(w / 2, h * 0.22, "FIZZ", 9, fill="#fff", ink=0.0)), name="can")
    lights.practical(W, kind="pendant", x=170, y=3.0, z=29.5, color="#ffd27a", light=True)

    # ---------------------------------------------------------------- cast
    hero = obj.person(S, R, "hero", (2.0, -1.5), "#3b6fd2", 11, hairStyle="short", hair="#3a2a20", glasses="round", outfit="shirt")
    f1 = obj.person(S, R, "f1", (5.4, -1.6), "#f2a33a", 12, hairStyle="bun", fem=True, outfit="coat")
    f2 = obj.person(S, R, "f2", (-0.6, -1.7), "#26a69a", 13, hairStyle="curly", outfit="tee")
    teen = obj.person(S, R, "teen", (113.6, 2.6), "#e2403a", 14, role="child", hairStyle="spiky", outfit="tee", h=1.5)
    princ = obj.person(S, R, "princ", (108.9, 2.6), "#555a66", 15, hairStyle="bald", mustache="#3a2a20", outfit="suit", h=1.8)
    clerk = obj.person(S, R, "clerk", (17.2, -8.95), "#ffffff", 16, hat="cap", hatColor="#26a69a", outfit="apron")
    judge = obj.person(S, R, "judge", (170.0, -32.75), "#1f2430", 17, role="elder", hairStyle="bald", outfit="robe", h=1.7)
    boss = obj.person(S, R, "boss", (170.0, 27.5), "#2a2f44", 18, hairStyle="side", outfit="suit", glasses="square", h=1.8)
    for c in (f1, f2):
        c.hide(0)

    # hero: street opening, mails the check
    hero.face(0, "determined").arms(0, "hold").hold(0, a_check + 1.0, M.held_check())
    hero.walk(a_check, a_check + 1.1, [(2.0, -1.5), (3.1, -1.5)]).arms(a_check + 1.1, "reach").face(a_check + 1.1, "smug")
    hero.arms(a_check + 1.8, "idle")
    # school
    teen.face(a_fighter, "smug").arms(a_fighter, "hips")
    princ.face(a_fighter, "shocked").arms(a_ladka, "armsUp")
    teen.walk(a_utarta, a_utarta + 1.4, [(113.8, 2.6), (115.2, 3.2)]).hop(a_utarta, 0.2).face(a_utarta, "grin")
    S.fx.add("question", a_kyon, a_kyon + 1.0, (112.0, 3.4, 1.0), size=0.8)
    # den
    hero.place(a_screen, (166.9, 1.0)).face(a_screen, "surprised").turn(a_screen, "left").arms(a_screen, "point")
    hero.place(a_hisab, (170.3, 1.0)).turn(a_hisab, "right").face(a_hisab, "thinking").arms(a_hisab, "think")
    S.fx.add("idea", a_das, a_das + 1.0, (170.3, 2.1, 1.0), size=0.6)
    hero.face(a_saat, "smug").arms(a_saat, "hips")
    S.fx.add("money", a_saat, a_saat + 1.4, (172.0, 1.6, 0.0), size=0.7)
    # school again (the jet is expensive)
    S.fx.add("money", a_kai, a_kai + 1.6, (112.0, 2.6, 1.4), size=0.9)
    S.fx.add("money", a_kai + 0.3, a_kai + 1.8, (110.0, 2.2, 1.4), size=0.7)
    # street: friends and the mailbox
    hero.place(a_juta, (2.4, -1.5)).turn(a_juta, "right").face(a_juta, "grin").arms(a_juta, "hold")
    f1.place(a_juta, (4.9, -1.5)).show(a_juta).face(a_juta, "happy").arms(a_juta, "hold")
    f2.place(a_juta, (-0.5, -1.6)).show(a_juta).face(a_juta, "happy").arms(a_juta, "hold")
    kit.card(W, (3.0, 1.3, -0.6), (0.9, 0.9), lambda p, w, h, t: (p.rect(0, 0, w, h, "#fff4d6", 1.0, r=6), p.text(w / 2, h * 0.3, "MARCH", 14, fill="#c8372d", ink=0.0), p.text(w / 2, h * 0.66, "28", 34, fill="#222", ink=0.0)),
             name="calendar", anim=True, visible=lambda t: a_mar <= t < a_dak - 0.2)
    hero.hold(a_check2, a_dal + 0.2, M.held_letter("FIZZ"))
    hero.walk(a_check2, a_dal, [(2.4, -1.5), (3.2, -1.5)]).arms(a_dal, "reach")
    S.fx.emit("sparkle", a_dal, a_dal + 0.8, (3.9, 1.5, -0.6), size=0.18, rise=0.5, spread=0.5, count=8, color="#ffd23a")
    # den: the reply
    hero.place(a_jawab, (170.0, 0.8)).turn(a_jawab, "left").face(a_jawab, "confused").arms(a_jawab, "hold").hold(a_jawab, a_hansi, M.held_letter("JUST A JOKE"))
    hero.face(a_mazaak, "shocked")
    # street: laughter
    hero.place(a_hansi, (2.4, -1.5)).turn(a_hansi, "right").face(a_hansi, "determined").arms(a_hansi, "cross")
    f1.place(a_hansi, (5.0, -1.5)).face(a_hansi, "laugh").arms(a_hansi, "clap").hop(a_hansi + 0.4, 0.15)
    f2.place(a_hansi, (-0.5, -1.6)).face(a_hansi, "laugh").arms(a_hansi, "facepalm").hop(a_hansi + 0.7, 0.15)
    # court outside
    hero.place(a_muk, (-60.0, -0.2)).turn(a_muk, "right").face(a_muk, "determined").arms(a_muk, "hold").hold(a_muk, a_ruko, obj.held_book("CASE", "#2b4fa8"))
    hero.walk(a_muk + 0.2, a_ruko, [(-60.0, -0.2), (-60.0, -1.6)])
    # courtroom
    hero.place(a_ruko, (167.3, -28.9)).turn(a_ruko, "right").face(a_ruko, "confused").arms(a_ruko, "idle")
    judge.face(a_ruko, "neutral").arms(a_ruko, "point")
    S.fx.add("question", a_ruko + 0.1, a_ruko + 1.2, (167.3, 2.1, -28.9), size=0.8)
    judge.talk(a_asal, a_bulava + 1.0).arms(a_kanoon, "hold")
    # shop
    clerk.face(a_dukaan, "happy").arms(a_dukaan, "hold")
    S.fx.add("question", a_nahi, a_nahi + 1.2, (17.2, 2.6, -8.0), size=0.8)
    # verdict
    judge.face(a_1999, "neutral").arms(a_haq, "armsUp").face(a_haq, "smug").arms(a_haq + 0.5, "hips")
    hero.place(a_1999, (167.3, -28.9)).turn(a_1999, "right").face(a_1999, "worried").face(a_haq, "sad")
    S.fx.emit("sparkle", a_haq + 0.05, a_haq + 0.7, (170.0, 1.9, -32.2), size=0.2, rise=0.4, spread=0.5, count=8, color="#fff0c0")
    # office
    boss.face(a_kya, "smug").arms(a_kya, "hips")
    boss.arms(a_wahi, "reach").face(a_wahi, "wink")
    S.fx.add("idea", a_kya + 0.2, a_kya + 1.2, (170.0, 2.3, 27.6), size=0.6)

    # HUD chips
    S.hud.chip(a_das, a_das + 2.4, "1 POINT = 10 CENTS", pos=(0.5, 0.2), color="#7dff9a")
    S.hud.chip(a_saat, a_saat + 2.2, "ONLY $700,000", pos=(0.5, 0.2), color="#7dff9a")
    S.hud.chip(a_asal, a_bulava + 1.2, "AD = INVITATION", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_bulava + 0.6, a_dukaan - 0.2, "NOT A DEAL", pos=(0.5, 0.3), color="#ff6b5a")
    S.hud.chip(a_1999, a_1999 + 2.4, "1999", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_crore, END, "700,000,000 POINTS", pos=(0.5, 0.2), color="#ffd23a")

    # ambient motion
    obj.dust(S, 0, END, (3, 1.6, -1.0), spread=6.0)
    obj.dust(S, a_fighter, a_screen, (112, 1.4, 1.0), spread=6.0)
    obj.dust(S, a_screen, a_muk, (170, 1.4, 0.0), spread=3.0)
    obj.dust(S, a_ruko, a_dukaan, (170, 1.6, -30.0), spread=3.5, color="#ffe9b0")
    obj.dust(S, a_kya, END, (170, 1.6, 30.0), spread=3.5)

    # ---------------------------------------------------------------- camera
    he = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(hero.eyes(t))
    cam = [
        {"t": 0.0, **aim((3.0, 1.4, -2.0), 11.0, yaw=-22, height=3.2, fov=50), "light": L["gold"]},
        go(max(0.9, a_adami - 0.4), aim(he(a_adami), 4.2, yaw=12, fov=42), 80, path=[[7.5, 3.4, 5.5], [4.4, 2.1, 2.8]], lens={"focus": "hero", "px": 8}),
        go(a_check, aim((2.4, 1.0, -1.5), 3.6, yaw=8, fov=42), 26),
        go(a_check + 0.9, aim((3.4, 1.0, -1.4), 7.0, yaw=-8, height=0.4, fov=48), 36),
        dissolve(a_fighter, aim((112.0, 1.6, 0.4), 15.0, yaw=-12, height=0.8, fov=46), tframes=8, light=L_day),
        truck(a_asli - 0.9, (109.0, 1.6, 0.4), (115.0, 1.6, 0.4), 13.0, 40),
        go(a_asli, aim((112.0, 1.5, 0.4), 11.5, yaw=-18, height=0.5, fov=44), 26),
        go(a_kyon + 0.3, aim((113.8, 1.0, 2.6), 6.4, yaw=14, fov=44), 34, lens={"focus": "teen", "px": 6}),
        go(a_utarta, aim((114.8, 0.9, 3.0), 6.6, yaw=-20, fov=46), 36),
        dissolve(a_screen, aim((169.0, 1.2, 0.2), 6.4, yaw=-8, height=0.3, fov=46), tframes=7, light=L["inside"]),
        go(a_sattar, aim((169.0, 1.25, -1.8), 4.0, yaw=0, fov=40), 24, lens={"focus": [169.0, 1.25, -1.8], "px": 4}),
        truck(a_topi - 0.35, (168.0, 1.0, -0.2), (170.2, 1.0, -0.2), 2.7, 30),
        truck(a_jacket - 0.2, (169.4, 1.0, -0.2), (171.6, 1.0, -0.2), 2.7, 24),
        go(a_cycle - 0.1, aim((171.4, 0.9, -0.2), 2.6, yaw=-8, fov=40), 20),
        go(a_milta + 0.1, aim((170.0, 1.3, 0.2), 7.2, yaw=14, height=0.6, fov=48), 40),
        dissolve(a_hisab, aim(he(a_hisab + 0.6), 4.6, yaw=-26, fov=42), tframes=7, light=L["inside"]),
        go(a_das - 0.2, aim((172.4, 0.95, -0.4), 3.2, yaw=14, height=0.4, fov=40), 26),
        go(a_saat + 0.2, aim(he(a_saat + 0.5), 4.4, yaw=-12, fov=42), 28, roll=0.03, lens={"focus": "hero", "px": 7}),
        dissolve(a_kai, aim((112.0, 1.6, 0.4), 9.5, yaw=10, height=0.6, fov=48), tframes=7, light=L_day),
        go(a_kai + 1.1, aim((112.0, 2.4, 0.4), 12.0, yaw=24, height=3.2, fov=50), 60),
        dissolve(a_juta, aim((2.4, 1.3, -1.5), 6.8, yaw=-8, height=0.3, fov=46), tframes=7, light=L["gold"]),
        go(a_mar, aim((3.0, 1.3, -0.8), 4.6, yaw=-12, fov=42), 26),
        go(a_check2 + 0.2, aim(he(a_check2 + 0.6), 5.0, yaw=16, fov=44), 28),
        pov(a_dak, [3.4, 1.55, 0.9], [3.9, 1.35, -0.6], fov=52, glide=30),
        go(a_dal + 0.2, aim((3.6, 1.1, -0.9), 3.6, yaw=-14, fov=40), 18),
        dissolve(a_jawab, aim((170.0, 1.4, 0.8), 6.4, yaw=10, height=0.2, fov=46), tframes=7, light=L["inside"]),
        go(a_mazaak, aim(he(a_mazaak + 0.3), 4.0, yaw=-6, fov=40), 26, roll=-0.03, lens={"focus": "hero", "px": 7}),
        dissolve(a_hansi, aim((2.4, 1.4, -1.5), 7.2, yaw=-6, height=0.3, fov=46), tframes=7, light=L["gold"]),
        go(a_hansi + 1.0, aim((2.4, 1.4, -1.5), 5.8, yaw=26, height=0.2, fov=44), 40),
        go(a_hansa, aim(he(a_hansa + 0.4), 3.4, yaw=8, fov=40), 24, lens={"focus": "hero", "px": 8}),
        whip(a_muk, aim((-60.0, 3.2, -3.0), 17.0, yaw=0, height=1.0, fov=48), tframes=8, light=L["gold"]),
        go(a_muk + 0.9, aim((-60.0, 1.6, -3.0), 8.4, yaw=-8, height=-0.4, fov=46), 40),
        rise(a_ruko - 0.6, (-60.0, 3.5, -3.0), 7.5, 4, 0.8, 3.0, 28),
        {**flash(a_ruko, aim((170.0, 1.8, -31.0), 10.0, yaw=0, height=0.3, fov=46)), "light": L_ct},
        go(a_ruko + 0.9, aim((170.0, 1.7, -32.8), 6.0, yaw=0, fov=42), 34),
        go(a_asal, aim((174.9, 1.1, -31.0), 4.6, yaw=-20, fov=40), 34),
        go(a_kanoon + 0.6, aim((170.0, 1.35, -32.75), 4.6, yaw=6, fov=40), 26, lens={"focus": "judge", "px": 7}),
        dissolve(a_dukaan, aim((11.4, 1.3, -1.1), 4.2, yaw=-10, fov=40), tframes=7, light=L["gold"]),
        go(a_sale + 0.2, aim((11.4, 1.3, -1.1), 3.2, yaw=-14, fov=36), 20),
        go(a_counter - 0.4, aim((17.2, 1.4, -8.0), 5.2, yaw=0, fov=44), 56, path=[[13.0, 1.8, 0.6], [15.5, 1.7, -4.0]], lens={"focus": "clerk", "px": 6}),
        go(a_catalog, aim((17.2, 1.35, -8.05), 1.7, yaw=0, fov=36), 24),
        go(a_nahi + 0.5, aim((17.2, 1.35, -8.05), 1.4, yaw=-10, fov=34), 30),
        dissolve(a_1999 - 0.1, aim((170.0, 1.8, -32.0), 6.6, yaw=-8, fov=42), tframes=7, light=L_ct),
        go(a_judge, aim((170.0, 1.35, -32.75), 4.4, yaw=-6, fov=40), 36),
        cut(a_haq, aim((170.0, 1.5, -32.3), 3.4, yaw=0, fov=36), move="locked"),
        go(a_haq + 0.8, aim((167.3, 1.5, -28.9), 3.4, yaw=-10, fov=40), 28, lens={"focus": "hero", "px": 7}),
        dissolve(a_kya, aim((170.0, 1.7, 28.4), 6.8, yaw=0, height=0.2, fov=44), tframes=7, light=L_of),
        go(a_wahi, aim((173.0, 1.2, 27.3), 6.2, yaw=-16, fov=42), 30),
        go(a_dobara, aim((173.0, 1.3, 27.3), 4.8, yaw=-6, fov=40), 28),
        go(a_bas, aim((173.0, 1.3, 27.3), 4.2, yaw=0, fov=38), 20),
        go(a_crore + 0.6, aim((173.0, 1.3, 27.3), 5.6, yaw=-4, fov=40), 60),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    return {"camera": cam, "kicks": [shake(a_dal + 0.1, 0.05), shake(a_haq, 0.09)]}
