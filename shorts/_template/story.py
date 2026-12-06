"""story_template.py: the v2 look as a runnable starting point.  Copy to SHORT/story.py and replace the marked parts.

What it already does (the recipe the user approved):
  * a CONNECTED world: street + shop room that opens to the street, a second place far away on the x axis, light per place
  * golden day / blue night / warm interior lights with bloom and contrast (obj.lights_pack)
  * every shop front has a sign board, billboard on posts, lamps, trees, cars out of the camera line
  * characters with explicit hat and props in their hands, expressions and arms per beat
  * wide-angle, low-angle, roll, lens blur on close-ups, orbit/rise/truck, dissolves between places
  * ambient motion (dust, steam) in every place
REPLACE: names, objects, boards, the BEATS list (use the real word times from words.json instead of fractions).
"""
from rc.api import *
import math

SEED = 7
LIGHT = "gold"


def build(S):
    W, R = S.W, S.rand
    END = S.end

    # ---------------------------------------------------------------- palettes and lights (one family per place)
    pal_st = make_palette(R.fork(1), family="orange", accent="teal")
    pal_in = make_palette(R.fork(2), family="teal", accent="amber")
    L = obj.lights_pack(S, pal_st, pal_in)

    obj.world_base(W)

    # ---------------------------------------------------------------- PLACE 1: street with a shop that opens onto it
    obj.street(W, pal_st, -26, 40, lamps=(-12.5, -4.8, 4.8, 12.0, 19.0), trees=((-15, -2.8), (26, -2.6)),
               cars=((17.5, 4.9, "#d9473a"), (-11.5, 4.9, "#3b6fd2")))
    st0 = build_set(W, palette=pal_st, rooms=[{
        "id": "shop", "x": 0, "z": -7.0, "w": 8, "d": 5, "h": 3.2,
        "floor": {"kind": "tiles", "color": "#eadfc4", "check": "#f4ead2"},
        "wall": {"kind": "plaster", "color": "#f2c25f"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "n", "kind": "window", "at": 6.0, "w": 1.4, "h": 1.1, "sill": 1.2}]}])
    dress(W, st0.rooms["shop"], "shop", pal=pal_st, set=st0, keep_clear=[(1.2, -7.6, 2.2), (1.4, -6.0, 1.3)], centre=True)
    prop.counter(W, pal_st, x=1.2, z=-8.0, w=3.0)
    obj.fascia(W, 0, -4.55, 8.4, "YOUR SHOP", sub="THE THING")            # REPLACE the text
    obj.shop_row(W, (-8.8, 8.8, 15.4), ("PIZZA", "DINER", "GAS"), ("#d9825f", "#7fb59a", "#e9c46a"))
    lights.practical(W, kind="pendant", x=-2.6, y=2.9, z=-6.0, color="#ffd27a", light=True)

    # the story object as a real thing: a counter board and a roadside billboard (REPLACE the values and wording)
    obj.number_board(W, (-1.0, 1.3, -9.4), (1.6, 0.8), "PRICE", lambda t: "$2.00" if t < END * 0.2 else ("$2.30", "#ffd23a"))
    obj.billboard(W, 7.0, -0.5, lambda p, w, h, t: (p.rect(0, 0, w, h, "#3a2f5a", 1.0, r=6), p.text(w / 2, h / 2, "THE BIG THING", 22, fill="#ff9a3c", ink=0.0)))
    obj.ticket_card(W, (2.4, 1.0, -7.9), (0.7, 1.0), title="THING", price="$2")
    obj.labeled_box(W, 14.0, -3.9, 0.9, 0.9, 0.9, "BOXES", color="#b08a5a")

    # ---------------------------------------------------------------- PLACE 2: another room far along x (30 m+ apart)
    st1 = build_set(W, palette=pal_in, rooms=[{
        "id": "hall", "x": 100, "z": 0, "w": 10, "d": 7, "h": 4.2,
        "floor": {"kind": "tiles", "color": "#d6c59c", "check": "#c9b588"},
        "wall": {"kind": "plaster", "color": "#8fc7bd"}, "ceiling": True, "open": ["s"],
        "openings": [{"side": "w", "kind": "window", "at": 3.4, "w": 1.4, "h": 1.5, "sill": 1.2}]}])
    dress(W, st1.rooms["hall"], "classroom", pal=pal_in, set=st1, keep_clear=[(100, -2.4, 3.8), (100, 0.6, 3.8)], centre=True)
    kit.card(W, (100, 0.5, -3.3), (2.4, 2.6), lambda p, w, h: (p.rect(0, 0, w, h, "#7a4e2b", 1.0, r=6), p.rect(7, 7, w - 14, h - 14, "#24523f", 0.5, r=3), p.text(w / 2, 30, "DIAGRAM", 18, fill="#f3f0dc", ink=0.0)), name="board")

    # ---------------------------------------------------------------- cast: 3 to 6, explicit hats, props in hands
    hero = obj.person(S, R, "hero", (2.6, -3.3), "#3b6fd2", 11, hairStyle="short", hair="#3a2a20", glasses="round", outfit="tee")
    clerk = obj.person(S, R, "clerk", (1.2, -8.95), "#ffffff", 12, hat="cap", hatColor="#26a69a", outfit="apron")
    mate = obj.person(S, R, "mate", (4.0, 1.2), "#f2a33a", 13, hairStyle="bun", fem=True, outfit="coat")
    clerk.face(0, "happy").arms(0, "hold").hold(0, END * 0.1, obj.held_card("THING", "$2"))
    hero.face(0, "thinking").arms(END * 0.3, "point").face(END * 0.3, "happy")
    mate.face(0, "determined").arms(END * 0.6, "hold").hold(END * 0.6, END * 0.8, obj.held_bag("STUFF"))

    # ---------------------------------------------------------------- ambient motion in every place
    obj.dust(S, 0, END, (0, 1.6, -7.0), spread=3.5)
    obj.steam(S, 0, END, (-3.0, 0.1, 3.0))
    obj.sparkle(S, END * 0.5, END * 0.56, (1.0, 1.8, -8.0))

    # ---------------------------------------------------------------- camera: a new view about every 2.5 to 3.5 s
    P = lambda f: END * f
    cam = [
        {"t": 0.0, **aim((0.0, 1.8, -6.5), 13.0, height=2.6, fov=55), "light": L["gold"]},
        go(0.7, aim((1.0, 1.4, -8.0), 4.0, yaw=0, height=0.2, fov=46), 78, path=[[7.0, 2.8, 4.0], [3.0, 1.9, 0.5]], lens={"focus": "clerk", "px": 6}),
        go(P(0.12), aim(clerk.eyes(P(0.14)), 3.4, yaw=14, fov=42), 34, roll=0.03, lens={"focus": "clerk", "px": 8}),
        dissolve(P(0.2), aim((100, 1.9, -3.3), 6.2, height=-0.5, fov=46), tframes=7, light=L["inside"]),
        rise(P(0.26), (100, 2.4, -3.3), 5.8, -12, 0.2, 1.1, 70),
        truck(P(0.34), (98.6, 1.9, -3.3), (101.4, 1.9, -3.3), 6.0, 48),
        dissolve(P(0.45), aim((7.0, 2.1, -0.5), 8.2, yaw=-14, fov=46), tframes=7, light=L["gold"]),
        go(P(0.52), aim(hero.eyes(P(0.54)), 3.6, fov=40), 30, roll=-0.04, lens={"focus": "hero", "px": 8}),
        whip(P(0.62), aerial((7.0, 0, -1.0), 15, tilt=14), tframes=8, move="locked"),
        dissolve(P(0.72), aim((7.0, 2.1, -0.5), 9.5, height=0.0, fov=46), tframes=8, light=L["night"]),
        go(P(0.8), aim((7.0, 2.1, -0.5), 9.0, height=-0.3), 50),
        orbit(P(0.86), (7.0, 2.1, -0.5), 9.0, 0, -60, 90, height=2.4),
        go(P(0.95), aim((7.0, 2.1, -0.5), 11.0, yaw=0, height=1.4, fov=48), 80),
    ]
    return {"camera": cam, "kicks": [shake(P(0.5), 0.05)]}
