"""The Man Who Bought Every Lottery Ticket (Hindi). Stefan Mandel, Virginia lottery 1992.
Places: Melbourne print warehouse (0), ticket pile (60), jackpot board (120), lotto shop (180), exam sheet (240), TV draw (300).
All timings are word anchors (indices into words.json)."""
from rc.api import *
import importlib.util
import math

SEED = 71


def _load(S):
    import sys
    sys.path.insert(0, str(S.dir))
    sp = importlib.util.spec_from_file_location("so_lotto", str(S.dir / "objects.py"))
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

    a_hr, a_chhap = A(11), A(14)
    a_kyon, a_kyonki, a_jeet = A(17, L1), A(18), A(20)
    a_naam, a_steph, a_arth = A(27), A(30), A(34)
    a_roma, a_aus = A(36, L1), A(39)
    a_amer, a_virg, a_chh, a_chau = A(43, L1), A(45), A(48), A(53)
    a_jod, a_karib, a_tikt, a_yani, a_kharch = A(56), A(59), A(62), A(66), A(68)
    a_jack, a_do = A(73, L1), A(77)
    a_log, a_itne = A(84, L1), A(86)
    a_uske, a_teen = A(91, L1), A(94)
    a_to, a_tees, a_bara = A(97), A(99), A(103)
    a_virg2, a_ghar, a_dukan = A(108, L1), A(113), A(114)
    a_ruko, a_darasal, a_inaam, a_har, a_jack2 = A(121, L1), A(123), A(125), A(134), A(139)
    a_jaise, a_chaar, a_chaaro, a_jawab = A(143, L1), A(144), A(149), A(153)
    a_feb, a_tv, a_num, a_jeetne = A(158, L1), A(163), A(165), A(167)
    a_baad, a_niyam = A(174, L1), A(179)
    a_log2, a_usne, a_khareed = A(182, L1), A(189), A(192)

    pal = make_palette(R.fork(1), family="blue", accent="orange")
    L_day = S.light("day", "day", pal, sky=("#3a7fdb", "#f0e4c4"), haze="#dfe6ee", haze_k=0.0032, exposure=0.98,
                    sun=dict(dir=(-0.35, 0.5, 0.45), color="#fff1d6", k=0.5), amb=dict(color="#e6ecf4", k=0.75),
                    grade=dict(warm=0.08, cool=0.05, contrast=0.22), bloom=0.7)
    L_dusk = S.light("dusk", "golden", pal, sky=("#5f78b8", "#f2c79a"), haze="#e6c3a4", haze_k=0.005,
                     grade=dict(warm=0.14, cool=0.08, contrast=0.22), bloom=0.9)
    kit.ground(W, kind="slabs", color="#b9b8a6", size=900, centre=(150, 0))
    kit.hills(W, color="#9fb0a0", dist=230, n=5, height=9.0, seed=9)
    kit.clouds(W, n=7, seed=14, height=(26, 50), dist=(95, 190))

    M.print_warehouse(W, 0.0, 0.0)
    M.ticket_pile(W, 60.0, 0.0)
    M.jackpot_board(W, 120.0, 0.0, t0=a_jack)
    M.lotto_shop(W, 180.0, 0.0)
    M.answer_sheet(W, 240.0, 0.0, t0=a_chaar + 0.3)
    M.ball_machine(W, 300.0, 0.0, t0=a_tv - 0.3)

    m = obj.person(S, R, "mandel", (-1.2, 1.3), "#4a6a8a", 31, hairStyle="side", glasses="round", mustache="#3a2a1a", outfit="shirt")
    d1 = obj.person(S, R, "d1", (178.8, 3.2), "#8a5a3a", 32, hairStyle="short", outfit="coat")
    d2 = obj.person(S, R, "d2", (181.2, 3.2), "#6a8a5a", 33, hairStyle="curly", outfit="shirt", mustache="#2a2018")
    d1.hide(0); d2.hide(0)

    # hook: Mandel at the printers
    m.face(0, "determined").arms(0, "hold").hold(0.1, a_kyon, M.held_ticket())
    m.arms(a_kyon, "point").face(a_kyonki, "smug")
    # P2: name and trade
    m.place(a_naam - 0.1, (58.4, 1.6)).face(a_naam, "happy").arms(a_naam, "hips").face(a_arth, "thinking").arms(a_arth, "think")
    m.place(a_roma - 0.1, (-1.2, 1.3)).face(a_roma, "neutral").arms(a_roma, "idle")
    m.place(a_amer - 0.1, (58.4, 1.6)).face(a_amer, "determined").arms(a_amer, "point")
    m.arms(a_jod, "idle").face(a_kharch, "thinking")
    # P3 jackpot
    m.place(a_jack - 0.1, (122.8, 1.8)).face(a_jack, "happy").arms(a_jack, "point").face(a_do, "grin").arms(a_do, "armsUp")
    S.fx.add("exclaim", a_do, a_do + 1.0, (122.8, 2.6, 1.8), size=0.6)
    # P4 doubters laugh
    m.place(a_log - 0.1, (181.8, 1.7)).face(a_log, "determined").arms(a_log, "cross")
    d1.show(a_log - 0.2).face(a_log, "grin").arms(a_log, "shrug").face(a_itne, "happy")
    d2.show(a_log - 0.2).face(a_log, "happy").arms(a_log, "point").face(a_itne, "grin")
    d1.hide(a_uske - 0.2); d2.hide(a_uske - 0.2)
    # P1 three days and machines
    m.place(a_uske - 0.1, (-1.2, 1.3)).face(a_uske, "determined").arms(a_uske, "hips").face(a_teen, "worried").arms(a_teen, "idle")
    m.face(a_to, "grin").arms(a_to, "armsUp").arms(a_bara + 0.8, "hips").face(a_bara + 0.8, "smug")
    S.fx.emit("dust", a_to, a_to + 3.0, (1.0, 1.2, 2.6), size=0.2, rise=0.2, spread=1.2, count=10)
    # P4 take printed tickets to the shop
    m.place(a_virg2 - 0.1, (181.4, 1.4)).face(a_virg2, "happy").arms(a_virg2, "hold").hold(a_virg2, a_ruko, M.held_ticket())
    m.face(a_dukan, "smug")
    # pivot
    m.place(a_ruko - 0.1, (58.4, 1.6)).face(a_ruko, "surprised").arms(a_ruko, "shrug")
    m.place(a_darasal - 0.1, (122.8, 1.8)).face(a_darasal, "smug").arms(a_darasal, "point").arms(a_har, "hips").face(a_jack2, "grin")
    # P5 exam sheet (d1 explains)
    d1.place(a_jaise - 0.2, (242.3, 1.2)); d1.show(a_jaise + 0.05)
    d1.face(a_jaise, "happy").arms(a_jaise, "point").face(a_jawab, "grin").arms(a_jawab, "armsUp")
    d1.hide(a_feb - 0.2)
    # P6 TV draw
    m.place(a_feb - 0.1, (298.6, 2.8)).face(a_feb, "worried").arms(a_feb, "cross")
    m.face(a_jeetne, "happy").arms(a_jeetne, "hold").hold(a_jeetne, a_baad, M.held_ticket())
    m.arms(a_jeetne + 1.6, "armsUp").face(a_jeetne + 1.6, "grin")
    obj.sparkle(S, a_jeetne + 1.0, a_jeetne + 3.0, (298.6, 3.0, 2.8), spread=0.7, count=12, color="#ffe9a0")
    # P4 rules change
    m.place(a_baad - 0.1, (181.8, 1.7)).face(a_baad, "neutral").arms(a_baad, "idle")
    d1.place(a_baad - 0.1, (178.8, 3.2)); d1.show(a_baad - 0.1).face(a_baad, "thinking").arms(a_baad, "cross")
    d1.hide(a_log2 - 0.2)
    # finale at the ticket pile
    m.place(a_log2 - 0.1, (60.2, 1.4)).face(a_log2, "smug").arms(a_log2, "hips").face(a_usne, "grin").arms(a_usne, "armsUp")
    obj.sparkle(S, a_khareed - 0.2, END, (60.4, 2.6, 1.6), spread=1.0, count=14, color="#ffe9a0")

    obj.dust(S, 0, a_roma, (0.0, 1.0, 2.0), spread=8.0, count=10, color="#f4f1e0")
    obj.dust(S, a_uske, a_virg2, (0.0, 1.0, 2.0), spread=8.0, count=12, color="#f4f1e0")

    S.hud.chip(a_kharch, a_kharch + 2.6, "COST ~ $7M", pos=(0.5, 0.2), color="#7dd3ff")
    S.hud.chip(a_jack, a_jack + 3.0, "PRIZE ~ $27M", pos=(0.5, 0.2), color="#ffd23a")
    S.hud.chip(a_teen, a_teen + 2.0, "3 DAYS", pos=(0.5, 0.2), color="#ff6b5a")
    S.hud.chip(a_feb, a_feb + 2.6, "FEB 1992", pos=(0.5, 0.2), color="#7dff9a")


    # Mandel leaves the frame in close-ups that do not show him (keeps heads out of the frame edge)
    m.hide(a_chhap - 0.5)
    m.place(a_kyon, (58.4, 1.6)); m.show(a_kyon + 0.1)
    m.hide(a_jod - 0.3)
    m.show(a_jack - 0.2)
    m.hide(a_itne - 0.4)
    m.show(a_uske - 0.15)
    m.hide(a_bara - 0.3)
    m.show(a_virg2)
    m.hide(a_tv - 0.3)
    m.show(a_jeetne - 0.2)
    m.hide(a_niyam - 0.3); d1.hide(a_niyam - 0.3)
    m.show(a_log2 - 0.1)

    meye = lambda t: (lambda e: [e[0], e[1] - 0.4, e[2]])(m.eyes(t))
    cam = [
        {"t": 0.0, **aim((0.0, 1.4, 1.0), 17.0, yaw=-18, height=2.8, fov=46), "light": L_day},
        go(a_hr - 0.3, aim((-0.5, 1.2, 3.0), 9.0, yaw=-14, height=1.0, fov=44), 40),
        go(a_chhap - 0.5, aim((0.5, 1.1, 2.6), 6.5, yaw=8, height=1.0, fov=38), 40),
        dissolve(a_kyon - 0.1, aim((61.2, 1.0, 0.3), 9.0, yaw=-16, height=1.0, fov=44), tframes=7, light=L_day),
        go(a_naam - 0.3, aim(meye(a_naam + 0.4), 7.0, yaw=8, height=0.6, fov=44), 30, lens={"focus": "mandel", "px": 7}),
        go(a_arth - 0.3, aim((59.2, 1.2, 1.4), 9.5, yaw=-8, height=0.9, fov=44), 40),
        dissolve(a_roma - 0.1, aim((0.0, 1.4, 1.0), 14.0, yaw=10, height=2.0, fov=46), tframes=7, light=L_day),
        dissolve(a_amer - 0.1, aim((62.8, 1.1, 0.4), 6.5, yaw=-10, height=0.9, fov=40), tframes=7, light=L_day),
        go(a_chh - 0.2, aim((62.8, 1.4, 0.4), 4.2, yaw=6, fov=34), 36),
        go(a_chau - 0.2, aim((62.8, 1.0, 0.4), 5.6, yaw=-8, fov=36), 36),
        go(a_jod - 0.3, aim((60.6, 0.8, 0.6), 8.0, yaw=-14, height=0.7, fov=42), 40),
        go(a_tikt - 0.3, aim((60.4, 0.9, 0.6), 5.4, yaw=10, fov=38), 40),
        go(a_yani - 0.3, aim((60.6, 1.0, 1.0), 7.5, yaw=-6, height=0.9, fov=42), 36),
        dissolve(a_jack - 0.3, aim((120.0, 2.1, 0.0), 13.0, yaw=-10, height=1.4, fov=44), tframes=7, light=L_day),
        go(a_do - 0.3, aim((120.0, 2.0, 0.0), 10.5, yaw=6, height=1.3, fov=42), 40),
        dissolve(a_log - 0.2, aim((180.0, 1.3, 1.5), 11.0, yaw=-14, height=1.0, fov=46), tframes=7, light=L_day),
        go(a_itne - 0.4, aim((180.0, 1.3, 3.0), 7.5, yaw=10, height=0.8, fov=42), 36),
        dissolve(a_uske - 0.2, aim((0.5, 1.2, 2.0), 10.0, yaw=-14, height=1.4, fov=44), tframes=7, light=L_day),
        go(a_teen - 0.3, aim(meye(a_teen + 0.4), 4.6, yaw=8, fov=38), 30, lens={"focus": "mandel", "px": 7}),
        go(a_tees - 0.3, aim((0.5, 1.0, 2.4), 9.5, yaw=10, height=1.2, fov=44), 40),
        go(a_bara - 0.2, aim((1.0, 1.0, 2.6), 4.5, yaw=-8, fov=36), 36),
        dissolve(a_virg2 - 0.1, aim((181.0, 1.3, 1.2), 11.0, yaw=-12, height=1.1, fov=46), tframes=7, light=L_day),
        go(a_ghar - 0.2, aim(meye(a_ghar + 0.4), 6.0, yaw=-8, fov=40), 36),
        cut(a_ruko - 0.05, aim((62.8, 1.1, 0.4), 4.6, yaw=0, fov=34)),
        dissolve(a_darasal - 0.1, aim((120.0, 2.1, 0.0), 12.0, yaw=-12, height=1.3, fov=44), tframes=7, light=L_day),
        go(a_har - 0.3, aim((120.4, 2.0, 0.0), 10.0, yaw=8, height=1.2, fov=42), 36),
        go(a_jack2 - 0.2, aim((120.0, 2.0, 0.0), 9.0, yaw=-6, height=1.2, fov=40), 36),
        dissolve(a_jaise - 0.1, aim((240.0, 1.7, 0.0), 8.5, yaw=-10, height=1.2, fov=44), tframes=7, light=L_day),
        go(a_chaaro - 0.3, aim((240.2, 1.5, 0.0), 5.0, yaw=8, fov=36), 36),
        go(a_jawab - 0.2, aim((240.0, 1.7, 0.0), 6.2, yaw=-6, fov=38), 36),
        dissolve(a_feb - 0.1, aim((300.0, 1.7, -0.3), 12.0, yaw=-14, height=1.6, fov=46), tframes=7, light=L_day),
        go(a_tv - 0.3, aim((300.0, 2.0, -0.8), 8.0, yaw=-6, height=1.3, fov=42), 36),
        go(a_num - 0.2, aim((300.0, 2.1, -0.9), 6.0, yaw=6, height=1.2, fov=38), 36),
        go(a_jeetne - 0.3, aim(meye(a_jeetne + 0.3), 4.6, yaw=10, fov=38), 30),
        dissolve(a_baad - 0.1, aim((180.0, 1.4, 0.5), 12.0, yaw=14, height=1.4, fov=46), tframes=7, light=L_day),
        go(a_niyam - 0.3, aim((180.0, 2.4, -0.5), 7.0, yaw=-6, height=1.0, fov=40), 36),
        dissolve(a_log2 - 0.1, aim((60.8, 1.1, 0.8), 11.0, yaw=-14, height=1.4, fov=46), tframes=8, light=L_dusk),
        go(a_usne - 0.3, aim(meye(a_usne + 0.3), 8.0, yaw=-10, height=0.6, fov=44), 30),
        go(a_khareed - 0.3, aim((61.0, 1.4, 0.8), 9.0, yaw=6, height=1.8, fov=44), 36),
        go(END - 0.4, aim((60.0, 1.6, 1.0), 22.0, yaw=-8, height=4.6, fov=50), 50),
    ]
    cam = sorted(cam, key=lambda k: k["t"])
    return {"camera": cam, "kicks": [shake(a_jeetne, 0.04)]}
