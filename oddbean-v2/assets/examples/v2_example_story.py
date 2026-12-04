"""EXAMPLE ONLY (approved v2 look, Cash WinFall). Study the structure; never reuse its story, signs or characters for another topic."""
from rc.api import *
import math

SEED = 77
LIGHT = "gold"

def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)

def money(n):
    return "${:,}".format(int(n))

def jp_class(t):
    if t < 17.2:
        return 500000
    if t < 31.4:
        return 500000 + 1500000 * ease((t - 17.2) / 14.2)
    if t < 41.8:
        return 2000000
    return 0


def build(S):
    W, R = S.W, S.rand
    pal_st = make_palette(R.fork(1), family="orange", accent="teal")
    pal_cam = make_palette(R.fork(2), family="green", accent="amber")
    pal_hall = make_palette(R.fork(3), family="teal", accent="amber")
    L_gold = S.light("gold", "golden", pal_st, grade=dict(warm=0.16, cool=0.08, contrast=0.2), bloom=1.1)
    L_night = S.light("night2", "night", pal_st, grade=dict(warm=0.05, cool=0.16, contrast=0.22), bloom=1.6)
    L_hall = S.light("hall", "interior", pal_hall, grade=dict(warm=0.1, cool=0.08, contrast=0.2), bloom=1.1)

    kit.ground(W, kind="grass", color="#79ad62", size=300, centre=(50, 0))
    kit.hills(W, color="#7a9f6a", dist=75, height=11)
    kit.clouds(W, n=9)

    # ======================================================== MAIN STREET (x -14..24)
    kit.path(W, (-26, 3.0), (60, 3.0), width=5.6, kind="slabs", color="#565a6a")
    kit.path(W, (-26, -2.1), (30, -2.1), width=4.2, kind="slabs", color="#cfc4b0")
    st0 = build_set(W, palette=pal_st, rooms=[{
        "id": "store", "x": 0, "z": -7.0, "w": 8, "d": 5, "h": 3.2,
        "floor": {"kind": "tiles", "color": "#eadfc4", "check": "#f4ead2"},
        "wall": {"kind": "plaster", "color": "#f2c25f"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "n", "kind": "window", "at": 6.0, "w": 1.4, "h": 1.1, "sill": 1.2}]}])
    dress(W, st0.rooms["store"], "shop", pal=pal_st, set=st0, keep_clear=[(1.2, -7.6, 2.2), (1.4, -6.0, 1.3), (-1.6, -8.9, 1.0)], centre=True)
    prop.counter(W, pal_st, x=1.2, z=-8.0, w=3.0)
    prop.vending_machine(W, pal_st, x=-3.3, z=-8.7)
    prop.poster(W, pal_st, x=-3.95, y=1.7, z=-6.5, ry=90, title="LOTTO")
    prop.crate_stack(W, pal_st, x=3.3, z=-5.6)
    lights.practical(W, kind="pendant", x=-2.6, y=2.9, z=-6.0, color="#ffd27a", light=True)
    lights.practical(W, kind="ceiling", x=2.4, y=3.1, z=-6.2, color="#fff0c0")

    def fascia(p, w, h):
        p.rect(0, 0, w, h, "#c8372d", 1.0, r=6)
        p.rect(5, 5, w - 10, h - 10, "#7d1d17", 0.4, r=4)
        p.text(w * 0.3, h / 2, "LUCKY CORNER", 20, fill="#fff3c8", ink=0.0)
        p.text(w * 0.76, h / 2, "CASH WINFALL", 15, fill="#ffd23a", ink=0.0)
    kit.box(W, 0, 3.0, -4.55, 8.4, 0.95, 0.3, color="#c8372d", kind="flat", front=fascia)
    lights.practical(W, kind="neon", x=0, y=3.2, z=-4.2, color="#ffd23a")

    shops = [(-8.8, "PIZZA", "#d9825f"), (8.8, "DINER", "#7fb59a"), (15.4, "GAS & GO", "#e9c46a"), (22.0, "TICKETS", "#e07a5f")]
    for x, nm, col in shops:
        kit.house(W, x=x, z=-6.5, w=6.0, d=4.0, h=4.4, wall="brick", wallColor=col, sign=nm, glow=True)
    for x in (-12.5, -4.8, 4.8, 12.0, 19.0):
        kit.street_lamp(W, x=x, z=-0.3)
    prop.hydrant(W, pal_st, x=-6.0, z=0.4)
    prop.mailbox(W, pal_st, x=11.0, z=0.6)
    prop.car(W, pal_st, x=17.5, z=4.9, color="#d9473a")
    prop.car(W, pal_st, x=-11.5, z=4.9, color="#3b6fd2")
    prop.bench(W, pal_st, x=-1.5, z=-3.4)
    prop.bin(W, pal_st, x=3.6, z=-3.3)
    kit.tree(W, x=-15, z=-2.8, s=1.5)
    kit.tree(W, x=26, z=-2.6, s=1.6)
    kit.bush(W, x=10.8, z=-4.0)
    kit.bush(W, x=-6.2, z=-4.0)
    prop.crate_stack(W, pal_st, x=14.0, z=-3.9, n=3, s=0.5)
    # billboard on posts
    for x in (5.3, 8.7):
        kit.box(W, x, 0, -0.5, 0.18, 3.0, 0.18, color="#4a3a2c", kind="wood")

    def paint_bb(p, w, h, t):
        p.rect(0, 0, w, h, "#3a2f5a", 1.0, r=6)
        p.rect(8, 8, w - 16, h - 16, "#171232", 0.6, r=4)
        p.text(w / 2, 28, "CASH WINFALL", 15, fill="#ff9a3c", ink=0.0)
        if t < 54.3:
            p.text(w / 2, 100, "THE BIG PRIZE", 18, fill="#bfe3ff", ink=0.0)
        elif t < 69.0:
            amt = 1640000 + 340000 * ease((t - 54.4) / 1.9)
            p.text(w / 2, 60, "JACKPOT", 11, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 108, money(amt), 30, fill="#7dff9a", ink=0.8)
        elif t < 74.0:
            amt = 1200000 + 800000 * ease((t - 69.0) / 3.7)
            p.text(w / 2, 60, "JACKPOT", 11, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 108, money(amt), 30, fill="#7dff9a", ink=0.8)
        elif t < 77.2:
            fl = 0.5 + 0.5 * math.sin(t * 14)
            p.rect(16, 56, w - 32, 90, "#d9322a" if fl > 0.5 else "#ff6a3d", 1.0, r=6)
            p.text(w / 2, 101, "ROLL DOWN!", 26, fill="#ffffff", ink=0.8)
        elif t < 81.3:
            amt = 3500000 * ease((t - 77.6) / 3.2)
            p.text(w / 2, 60, "TEAM EARNED", 11, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 108, money(amt), 30, fill="#7dff9a", ink=0.8)
        elif t < 83.4:
            p.text(w / 2, 60, "JACKPOTS WON", 12, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 108, "0", 44, fill="#ff6a5a", ink=0.9)
        elif t < 86.0:
            p.text(w / 2, 60, "JANUARY 2012", 14, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 108, "LAST DRAW", 24, fill="#ffd23a", ink=0.8)
        elif t < 89.7:
            p.rect(16, 56, w - 32, 90, "#555a6a", 1.0, r=6)
            p.text(w / 2, 101, "GAME ENDED", 26, fill="#ffffff", ink=0.8)
        else:
            for wk in range(5):
                p.rect(24 + wk * 30, 70, 26, 70, "#ffd23a" if wk == 3 else "#e8e8f4", 0.8, r=3)
            p.text(w / 2, 168, "THE RIGHT WEEK", 13, fill="#ffd23a", ink=0.0)
    kit.card(W, (7.0, 1.35, -0.5), (3.6, 2.1), paint_bb, anim=True, name="billboard", glow=0.25)
    lights.practical(W, kind="neon", x=7.0, y=3.6, z=-0.4, color="#ff9a3c")

    def paint_pricebd(p, w, h, t):
        p.rect(0, 0, w, h, "#2b3a67", 1.0, r=5)
        p.rect(5, 5, w - 10, h - 10, "#1b2547", 0.6, r=4)
        if t < 4.9:
            p.text(w / 2, 17, "TICKET PRICE", 9, fill="#bfe3ff", ink=0.0)
            p.text(w / 2, 52, "$2.00", 34, fill="#ffffff", ink=0.9)
        else:
            k = 1 + 0.16 * math.exp(-max(0, t - 4.9) * 6)
            p.text(w / 2, 17, "WORTH THIS WEEK", 9, fill="#ffd23a", ink=0.0)
            p.text(w / 2, 52, "$2.30", 34 * k, fill="#ffd23a", ink=0.9)
    kit.card(W, (-1.0, 1.3, -9.4), (1.6, 0.8), paint_pricebd, anim=True, name="pricebd")
    kit.card(W, (0.6, 1.0, -7.9), (0.45, 0.3), lambda p, w, h: (p.rect(0, 0, w, h, "#4caf50", 1.0, r=4), p.text(w / 2, h / 2, "$1,000", 11, fill="#ffffff", ink=0.6)), name="cashA", visible=lambda t: 57.4 <= t < 59.5)
    kit.card(W, (0.6, 1.0, -7.9), (0.7, 0.55), lambda p, w, h: (p.rect(0, 0, w, h, "#4caf50", 1.0, r=4), p.rect(5, h - 18, w - 10, 12, "#2e7d32", 0.5), p.text(w / 2, h / 2 - 4, "$3,000", 17, fill="#ffffff", ink=0.8)), name="cashB", visible=lambda t: t >= 59.5)
    kit.card(W, (0.0, 1.4, -4.4), (1.0, 0.6), lambda p, w, h, t: (p.rect(0, 0, w, h, "#e8e8f0", 1.0, r=4), p.text(w / 2, h / 2, "GAME ENDED", 13, fill="#c8372d", ink=0.6)), anim=True, name="closed", visible=lambda t: t >= 85.6)

    # ======================================================== CAMPUS (x 60)
    kit.path(W, (60, -9), (60, 5), width=3.0, kind="slabs", color="#d8cdb8")
    kit.path(W, (48, 1.8), (74, 1.8), width=2.2, kind="slabs", color="#d8cdb8")
    kit.house(W, x=60, z=-12, w=16, d=6, h=7.5, wall="stone", wallColor="#dccfb4", roof="tiles", sign="MIT", glow=True)
    for x in (54.8, 57.6, 62.4, 65.2):
        kit.box(W, x, 0, -8.6, 0.55, 5.2, 0.55, color="#efe6d2", kind="stone")
    kit.box(W, 60, 0, -8.0, 12.0, 0.35, 1.6, color="#cfc3a8", kind="stone")
    for x, z, s in ((50, -4, 1.6), (70, -4, 1.7), (52.5, 3.5, 1.3), (68.5, 3.0, 1.4), (63.5, -1.0, 1.2)):
        kit.tree(W, x=x, z=z, s=s)
    for x in (57.5, 62.5):
        kit.bush(W, x=x, z=-6.5)
    prop.bench(W, pal_cam, x=58.0, z=-0.2)
    prop.bench(W, pal_cam, x=62.6, z=1.0, ry=20)
    kit.street_lamp(W, x=56.2, z=2.6)
    kit.street_lamp(W, x=64.2, z=2.6)
    kit.flag(W, x=66, z=-6, h=6.0, paint=lambda p, w, h: (p.rect(0, 0, w, h, "#a31f34", 1.0), p.text(w / 2, h / 2, "MIT", 18, fill="#ffffff", ink=0.4)))
    kit.sign_board(W, "MASSACHUSETTS  2005", x=53.0, y=0.8, z=2.2, w=3.0, h=0.6, font="slab")

    # ======================================================== LECTURE HALL (x 100)
    st2 = build_set(W, palette=pal_hall, rooms=[{
        "id": "hall", "x": 100, "z": 0, "w": 10, "d": 7, "h": 4.2,
        "floor": {"kind": "tiles", "color": "#d6c59c", "check": "#c9b588"},
        "wall": {"kind": "plaster", "color": "#8fc7bd"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "w", "kind": "window", "at": 3.4, "w": 1.4, "h": 1.5, "sill": 1.2}, {"side": "e", "kind": "window", "at": 3.4, "w": 1.4, "h": 1.5, "sill": 1.2}]}])
    dress(W, st2.rooms["hall"], "classroom", pal=pal_hall, set=st2, keep_clear=[(100, -2.4, 3.8), (100, 0.6, 3.8)], centre=True)
    lights.practical(W, kind="ceiling", x=97.5, y=4.0, z=-0.5, color="#fff6d8")
    lights.practical(W, kind="ceiling", x=102.5, y=4.0, z=-0.5, color="#fff6d8")
    lights.shaft(W, start=(95.2, 3.0, -1.5), dir=(0.7, -0.6, 0.3), w=1.0, length=5.0)

    def paint_left(p, w, h, t):
        p.rect(0, 0, w, h, "#7a4e2b", 1.0, r=6)
        p.rect(7, 7, w - 14, h - 14, "#24523f", 0.5, r=3)
        p.text(w / 2, 24, "CASH WINFALL", 17, fill="#f3f0dc", ink=0.0)
        p.text(w / 2, 46, "PICK 6 OF 46", 13, fill="#ffd23a", ink=0.0)
        picks = [5, 12, 19, 27, 33, 41]
        for n in range(1, 47):
            c, r_ = (n - 1) % 8, (n - 1) // 8
            x, y = 22 + c * 19.5, 74 + r_ * 24
            p.text(x, y, str(n), 8.5, fill="#f3f0dc", ink=0.0)
            if n in picks and t >= 19.7 + 0.3 * picks.index(n):
                p.circle(x, y, 9.5, None, 0.9, color="#ffd23a")
    kit.card(W, (97.2, 0.5, -3.3), (1.8, 2.6), paint_left, anim=True, name="boardL")

    def paint_right(p, w, h, t):
        p.rect(0, 0, w, h, "#7a4e2b", 1.0, r=6)
        p.rect(7, 7, w - 14, h - 14, "#24523f", 0.5, r=3)
        p.text(w / 2, 22, "JACKPOT", 13, fill="#f3f0dc", ink=0.0)
        p.rect(24, 34, w - 48, 52, "#ffd23a", 1.0, r=6)
        p.text(w / 2, 62, money(jp_class(t)) if t < 41.8 else "$0", 22, fill="#2a1a08", ink=0.0)
        if 24.8 <= t < 39.2:
            p.text(w / 2, 232, "ODDS  1 IN 9,000,000", 11, fill="#f3f0dc", ink=0.0)
        if 39.2 <= t < 41.8:
            p.rect(20, 94, w - 40, 30, "#d9322a", 1.0, r=4)
            p.text(w / 2, 109, "NO WINNER", 15, fill="#ffffff", ink=0.0)
        xs = [46, 100, 154]
        big = ease((t - 46.8) / 1.0) * (1 - ease((t - 52.5) / 1.5))
        for nm, xc in zip(["MATCH 5", "MATCH 4", "MATCH 3"], xs):
            s = 1 + 0.55 * big
            bw, bh = 44 * s, 54 * s
            p.rect(xc - bw / 2, 160 - bh / 2, bw, bh, "#6fb7e8", 1.0, r=5)
            p.text(xc, 160 - bh / 2 + 12, nm, 8.5, fill="#0b2a44", ink=0.0)
            if t >= 47.2:
                p.text(xc, 163, "x4-10" if t < 52 else "BIGGER", 11, fill="#0b2a44", ink=0.0)
        if 41.8 <= t < 46.6:
            for i in range(12):
                u = ease((t - 41.8 - 0.1 * i) / 1.8)
                if 0 < u < 1:
                    p.circle(100 + (xs[i % 3] - 100) * u, 90 + 40 * u, 6, "#ffd23a", 0.8)
        if t >= 41.8:
            p.text(w / 2, 258, "ROLLS DOWN", 12, fill="#ffd23a", ink=0.0)
    kit.card(W, (102.2, 0.5, -3.3), (2.0, 2.8), paint_right, anim=True, name="boardR")

    def paint_t2(p, w, h, t):
        p.rect(0, 0, w, h, "#ffcf3a", 1.0, r=8)
        p.text(w / 2, 28, "1 TICKET", 14, fill="#7a2a10", ink=0.0)
        p.text(w / 2, 70, "$2", 30, fill="#e0552f", ink=0.6)
        if t >= 51.7:
            k = 1 + 0.15 * math.exp(-(t - 51.7) * 5)
            p.text(w / 2, 125, "$2.30+", 24 * k, fill="#1b7a3a", ink=0.7)
            p.text(w / 2, 152, "PRIZE MONEY", 10, fill="#7a2a10", ink=0.0)
    kit.card(W, (100.0, 0.0, 0.6), (0.9, 1.3), paint_t2, anim=True, name="bigticket2")

    # ======================================================== CAST
    student = S.cast.add("student", make_look(R.fork(11), "adult", hairStyle="short", hair="#3a2a20", hat="none", glasses="round", outfit="tee", top="#3b6fd2"), pos=(58.8, 0.8), h=1.7)
    fa = S.cast.add("fa", make_look(R.fork(12), "adult", hat="cap", hatColor="#d9473a", outfit="shirt", top="#e8a33a"), pos=(56.3, 0.6), h=1.75)
    fb = S.cast.add("fb", make_look(R.fork(13), "adult", hairStyle="spiky", hat="none", outfit="vest", top="#6a4c93", fem=False), pos=(61.5, 0.9), h=1.7)
    clerk = S.cast.add("clerk", make_look(R.fork(14), "adult", hat="cap", hatColor="#26a69a", outfit="apron", top="#ffffff"), pos=(1.2, -8.95), h=1.7)
    ta = S.cast.add("ta", make_look(R.fork(15), "adult", hat="straw", outfit="tee", top="#e05a5a"), pos=(4.0, 1.2), h=1.75)
    tb = S.cast.add("tb", make_look(R.fork(16), "adult", hairStyle="bun", hat="none", fem=True, outfit="coat", top="#f2a33a"), pos=(12.0, 1.0), h=1.65)

    ticket = lambda pen, hand, hands: (pen.rect(hand[0] - 40, hand[1] - 120, 80, 110, "#ffcf3a", 1.0, r=7), pen.text(hand[0], hand[1] - 92, "WINFALL", 11, fill="#c8372d", ink=0.0), pen.circle(hand[0], hand[1] - 55, 20, "#ffffff", 1.0), pen.text(hand[0], hand[1] - 55, "$2", 20, fill="#e0552f", ink=0.5))
    slip = lambda pen, hand, hands: (pen.rect(hand[0] - 30, hand[1] - 90, 60, 84, "#ffd84a", 1.0, r=5), [pen.circle(hand[0] - 20 + (k % 5) * 10, hand[1] - 70 + (k // 5) * 12, 3.2, "#ffffff", 0.5) for k in range(20)])
    book = lambda pen, hand, hands: (pen.rect(hand[0] - 32, hand[1] - 92, 64, 88, "#2e8b57", 1.0, r=5), pen.text(hand[0], hand[1] - 70, "RULES", 12, fill="#ffffff", ink=0.4), [pen.rect(hand[0] - 22, hand[1] - 54 + k * 12, 44, 4, "#e8f5e9", 0.3) for k in range(4)])
    bag = lambda pen, hand, hands: (pen.rect(hand[0] - 34, hand[1] - 70, 68, 70, "#8a6a42", 1.0, r=6), pen.text(hand[0], hand[1] - 38, "TICKETS", 10, fill="#ffffff", ink=0.4))

    clerk.face(0, "happy").arms(0, "hold").hold(0.0, 8.4, ticket).face(57.2, "neutral").face(59.4, "surprised").arms(59.4, "armsUp")
    clerk.arms(8.4, "idle")
    student.face(0, "thinking")
    student.arms(8.6, "hold").hold(8.6, 17.0, slip).face(10.5, "thinking").face(14.4, "determined").face(15.3, "smug")
    student.place(17.0, (99.5, -1.3)).arms(17.0, "point").face(17.0, "happy").arms(21.4, "point").face(25.2, "thinking")
    student.place(31.9, (58.8, 0.8)).arms(31.9, "hold").hold(31.9, 36.5, book).face(31.9, "worried").face(34.7, "surprised")
    student.place(36.5, (99.5, -1.3)).arms(36.5, "point").face(36.5, "determined").face(46.8, "surprised").arms(46.8, "armsUp")
    student.place(49.4, (98.7, 0.7)).arms(49.4, "point").face(49.4, "happy")
    student.place(54.2, (2.6, -3.3)).arms(54.2, "cross").face(54.2, "determined").face(55.6, "smug")
    student.walk(54.9, 57.2, [(2.9, -5.0), (1.6, -6.9)])
    student.face(57.2, "smug").arms(57.2, "idle").face(59.5, "surprised").arms(59.5, "armsUp")
    student.place(61.8, (2.2, -1.5)).face(61.8, "happy").arms(61.8, "point")
    student.place(66.9, (7.0, 1.9)).face(66.9, "smug").arms(66.9, "hips").arms(73.0, "armsUp").face(73.0, "laugh").arms(77.4, "clap").face(77.4, "happy").face(81.4, "smug").arms(81.4, "shrug").arms(86.5, "idle").face(86.5, "wink")
    fa.place(31.9, (56.3, 0.6)).face(32.4, "laugh").arms(32.4, "clap").face(33.3, "smug")
    fb.place(31.9, (61.5, 0.9)).face(32.6, "laugh").arms(32.6, "clap").face(34.4, "smug")
    ta.walk(62.4, 66.5, [(8.7, -3.7)]).arms(62.0, "hold").hold(62.0, 67.0, bag).face(62.0, "determined")
    ta.place(66.9, (9.6, 1.4)).face(66.9, "smug").arms(66.9, "hold").hold(66.9, 74.0, bag).face(73.0, "laugh").arms(73.0, "armsUp").arms(77.4, "clap")
    tb.face(0, "determined").arms(66.9, "hold").hold(66.9, 74.0, bag).face(73.0, "laugh").arms(73.0, "armsUp").arms(77.4, "clap")
    tb.place(66.9, (4.7, 1.4))

    # ---- effects: something moves in every place
    S.fx.emit("sparkle", 4.9, 6.2, (-1.0, 1.9, -9.0), size=0.15, rise=0.4, spread=0.6, count=6, color="#ffd23a")
    S.fx.emit("dust", 0.0, 8.5, (0, 1.6, -7.0), size=0.12, rise=0.2, spread=3.5, count=14, color="#fff0c0")
    S.fx.emit("dust", 8.5, 17.0, (60, 1.6, 0), size=0.12, rise=0.25, spread=5, count=14, color="#fff0c0")
    S.fx.emit("dust", 17.0, 32.0, (100, 2.0, 0), size=0.12, rise=0.15, spread=4, count=16, color="#fff6d8")
    S.fx.emit("dust", 32.0, 36.6, (60, 1.6, 0), size=0.12, rise=0.25, spread=5, count=14, color="#fff0c0")
    S.fx.emit("dust", 36.6, 54.2, (100, 2.0, 0), size=0.12, rise=0.15, spread=4, count=16, color="#fff6d8")
    S.fx.emit("steam", 54.0, 90.5, (-3.0, 0.1, 3.0), size=0.6, rise=1.4, spread=0.35, count=12, color="#e8eef8")
    S.fx.emit("steam", 0.0, 8.5, (8.8, 4.6, -6.5), size=0.5, rise=1.2, spread=0.3, count=10, color="#f0f0f0")
    S.fx.emit("sparkle", 47.2, 49.0, (102.2, 1.6, -3.2), size=0.25, rise=0.5, spread=1.0, count=16, color="#ffd23a")
    S.fx.emit("sparkle", 51.7, 53.5, (100.0, 1.3, 0.6), size=0.25, rise=0.6, spread=0.5, count=10, color="#7dff9a")
    S.fx.emit("sparkle", 59.5, 61.0, (0.6, 1.5, -7.9), size=0.15, rise=0.5, spread=0.5, count=6, color="#7dff9a")
    S.fx.emit("sparkle", 74.0, 77.2, (7.0, 3.4, 0.0), size=0.2, rise=-1.2, spread=2.4, count=30, color="#ffd23a")
    S.fx.add("money", 74.2, 76.0, (5.6, 2.2, 0.6), size=0.6)
    S.fx.add("money", 74.6, 76.4, (8.4, 2.0, 0.7), size=0.6)
    S.fx.add("money", 59.6, 60.8, (0.7, 1.6, -7.8), size=0.5)
    S.fx.add("exclaim", 34.7, 35.7, (58.8, 2.3, 0.8), size=0.4)
    S.fx.add("idea", 36.4, 37.6, (99.5, 2.3, -1.3), size=0.4)
    S.fx.add("question", 60.7, 61.9, (1.6, 2.2, -6.9), size=0.4)
    S.fx.emit("steam", 67.0, 90.5, (-2.0, 0.1, 3.4), size=0.6, rise=1.4, spread=0.35, count=12, color="#e8eef8")

    # ======================================================== CAMERA
    sp = lambda m, t: m.eyes(t)
    BB = (7.0, 2.1, -0.5)
    cam = [
        {"t": 0.0, **aim((0.0, 1.8, -6.5), 13.0, height=2.6, fov=55), "light": L_gold},
        go(0.7, aim((1.0, 1.4, -8.0), 4.0, yaw=0, height=0.2, fov=46), 78, path=[[7.0, 2.8, 4.0], [3.0, 1.9, 0.5]], lens={"focus": "clerk", "px": 6}),
        go(3.4, aim((-1.0, 1.7, -9.3), 4.0, yaw=0, fov=54), 40),
        go(5.3, aim(sp(clerk, 6.2), 3.4, yaw=14, fov=42), 34, roll=0.03, lens={"focus": "clerk", "px": 8}),
        dissolve(8.5, aim((60, 4.2, -9.5), 13.0, yaw=0, height=0.0, fov=50), tframes=8, light=L_gold),
        go(9.8, aim(sp(student, 10.9), 3.8, yaw=-14, height=0.0, fov=40), 64, lens={"focus": "student", "px": 8}),
        go(13.6, aim((59.1, 1.15, 0.8), 2.4, yaw=12), 36, lens={"focus": [59.1, 1.15, 0.8], "px": 8}),
        go(15.2, aim(sp(student, 16.0), 3.4, yaw=-10, fov=40), 34, roll=-0.03),
        dissolve(17.0, aim((97.2, 1.7, -3.3), 5.8, yaw=8, height=-0.5, fov=46), tframes=7, light=L_hall),
        go(19.0, aim((97.2, 1.7, -3.3), 5.0, yaw=8, height=-0.3), 45),
        truck(21.5, (97.6, 1.9, -3.3), (102.0, 1.9, -3.3), 6.2, 48),
        go(25.0, aim((102.2, 2.1, -3.3), 5.4, height=-0.2), 40),
        rise(28.6, (102.2, 2.4, -3.3), 5.8, -12, 0.2, 1.1, 70),
        dissolve(32.0, aim((59.0, 1.1, 0.7), 6.2, yaw=18, height=-0.3, fov=46), tframes=7, light=L_gold),
        go(33.1, aim(sp(fa, 33.3), 3.6, yaw=12, fov=40), 36, lens={"focus": "fa", "px": 8}),
        go(34.5, aim(sp(student, 35.0), 2.7, yaw=-8, fov=40), 30, roll=0.05, lens={"focus": "student", "px": 8}),
        dissolve(36.6, aim((102.2, 1.9, -3.3), 6.2, height=-0.6, fov=48), tframes=7, light=L_hall),
        go(41.4, aim((102.2, 2.3, -3.3), 5.6), 66),
        go(43.9, aim((101.7, 1.7, -3.3), 3.6), 40),
        go(45.1, aim((102.7, 1.7, -3.3), 3.6), 36),
        go(46.4, aim((102.2, 2.0, -3.3), 6.4, height=-0.4, fov=46), 50, roll=0.03),
        whip(49.4, aim((100.0, 1.0, 0.6), 4.6, height=-0.5, fov=46), tframes=8),
        go(51.4, aim((100.2, 1.1, 0.6), 3.8), 45),
        dissolve(54.3, aim(BB, 8.2, yaw=-14, height=0.0, fov=46), tframes=7, light=L_gold),
        go(56.2, aim((1.2, 1.4, -7.4), 4.8, yaw=6, fov=44), 40, path=[[3.0, 2.0, 0.0]]),
        go(58.9, aim((1.1, 1.5, -7.6), 4.4, yaw=-6), 30),
        go(60.4, aim(sp(student, 60.9), 3.6, fov=40), 26, roll=-0.04, lens={"focus": "student", "px": 8}),
        whip(61.7, aerial((7.0, 0, -1.0), 15, tilt=14), tframes=8, move="locked"),
        go(62.6, aim(ta.eyes(63.0), 4.4, yaw=-14, height=0.1, fov=42), 40, path=[[3.0, 3.5, 5.5]]),
        *follow(ta, 63.8, 66.8, dist=4.2, yaw=-18, step=1.0),
        dissolve(67.2, aim(BB, 9.5, height=0.0, fov=46), tframes=8, light=L_night),
        go(69.5, aim(tb.eyes(70.0), 4.6, yaw=-20, fov=42), 46, lens={"focus": "tb", "px": 8}),
        go(71.6, aim(BB, 9.0, height=-0.3), 50),
        go(73.5, orbit_start(BB, 9.0, 0, height=2.4), 12),
        orbit(74.0, BB, 9.0, 0, -60, 100, height=2.4),
        dissolve(77.3, aim((6.0, 1.6, 0.8), 5.6, yaw=-10, fov=42), tframes=7),
        go(81.3, aim(BB, 8.5, height=-0.2), 46),
        dissolve(83.3, aim((1.0, 1.9, -4.4), 8.6, yaw=14, fov=44), tframes=7),
        go(86.4, aim(BB, 11.0, yaw=0, height=1.4, fov=48), 100),
    ]
    kicks = [shake(47.7, 0.05), shake(74.0, 0.07), shake(59.6, 0.04)]
    return {"camera": cam, "kicks": kicks}
