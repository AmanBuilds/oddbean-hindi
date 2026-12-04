# Engine API for story.py

`SHORT/story.py` is the only file you write per short (plus `audio/sound.json` and `SHORT/flow.md`). Plain Python. The renderer (`scripts/render.py`) loads it, builds the world and draws every frame with Pillow + OpenCV. Units are metres, y is up, the ground is y = 0, an object faces +z unless rotated (`ry` in degrees).

```python
from rc.api import *          # kit, lights, prop, make_look, make_palette, mat, build_set, dress, aim, aerial, LIGHTS ...

SEED = 12                     # any integer
LIGHT = "day"                 # default light; a key without "light" keeps the previous one

def build(S):                 # S.at("word"), S.end, S.W (world), S.cast, S.fx, S.rand, S.light(...), S.aim, S.aerial
    at = S.at                 # at("bridge") = start time (s) of the first word "bridge"; at("it", 12) = first "it" after 12 s
    ... build the world, cast, timeline ...
    return {"camera": [ {...}, ... ], "kicks": [ {"t": 12.3, "amp": 0.06} ]}
```
Times (`at`, `S.end`) come from words.json. `S.word_end("word")` gives the end of a word.

## Palettes, lights
- `pal = make_palette(S.rand.fork(1), family="teal", accent="orange")` -> `pal.wall wall2 wallDark floor floor2 ceiling trim wood metal prop prop2 prop3 propLight fabric paper dark accent accentDark fill grass leaf`, `pal.cloth(i)`. Families: teal blue indigo violet pink red orange amber olive green mint.
- Light presets: day golden night storm interior cosy. Per place: `S.light("lab", "interior", pal, sun_dir=(-0.6, 0.55, 0.25))` returns the name; use it as `"light": "lab"` in a camera key.
- Visible light: `lights.practical(W, kind="pendant|ceiling|panel|desk|wall|neon|candle|lantern|bulb", x=, y=, z=, color="#ffd27a", light=True)` (at most 4 with `light=True`), `lights.shaft(W, start=(x,y,z), dir=(dx,dy,dz), w=0.8, length=3.5)`, `lights.patch(W, window=set.windows[0])`, `lights.screen(W, x=, y=, z=, w=, h=, paint=lambda p, w_cm, h_cm: ...)`.

## World kit (`kit.*`, all take W first)
- Ground and nature: `ground(W, kind="grass|dirt|stone|slabs|planks", color=)`, `path(W, (x,z), (x,z), width=, kind=)`, `water(W, x=, z=, w=, d=)`, `hills(W, color=, dist=)`, `mountains`, `clouds`, `tree(W, x=, z=, s=, kind="round|pine")`, `bush`, `rock`, `cactus`.
- Buildings: `house(W, x=, z=, ry=, w=, d=, h=, wall="plaster|brick|stone|planks", wallColor=, roof="tiles|planks", roofColor=, windows=[...], door=..., sign="TEXT", ...)`, `fence(W, (x,z), (x,z))`, `street_lamp`, `well`, `stall`, `flag(W, x=, z=, paint=fn)` (paint the correct flag yourself), `sign_board(W, "TEXT", x=, z=, ry=, font="western|slab|ancient|medieval|modern|bold|pirate|japan|typewriter|round")`.
- Custom things: `kit.box(W, x, y, z, w, h, d, color=, kind="wood", ry=, front=paint)` (solid box; `front=paint(p, w_cm, h_cm)` draws labels on the front), `kit.card(W, pos, (w_m, h_m), paint, anim=False)` (camera-facing inked card for a small prop; `anim=True` calls `paint(p, w_cm, h_cm, t)` every frame: wheels, clocks, counters), `kit.panel(W, centre, (w_m, h_m), paint, ry=, axis="v|h", on=wall_quad)` (fixed painted plane: sign, poster, map, floor marking).
- Paint functions draw with a `Pen` `p` in centimetres: `p.rect(x,y,w,h,fill,ink=1,r=0)`, `p.circle`, `p.ellipse`, `p.shape(points, fill)`, `p.line(points, width, color)`, `p.text(x,y,"TXT",size,font,fill,ink=)`, `p.grad(...)`, `p.radial(...)`. Helpers `bez`, `qbez`, `ell`, `rrect`, `star`, `capsule`. One ink width everywhere.
- Materials: `mat(kind, color, w_m, h_m)` with kind plaster brick planks tiles slabs stone grass dirt water roof wood metal flat (`check="#hex"` for checker tiles).
- Every `W.add`ed solid registers a collider; the camera and walk checks use it. A deliberate foreground prop: `W.add(obj, foreground=True)`.

## Sets, props, dressing
- `st = build_set(W, palette=pal, rooms=[{"id": "lab", "x": 0, "z": 0, "w": 6, "d": 5, "h": 3.2, "floor": {"kind": "tiles", "color": pal.floor, "check": pal.floor2}, "wall": {"kind": "plaster", "color": pal.wall}, "ceiling": True, "open": ["s"], "openings": [{"side": "n", "kind": "window", "at": 1.2, "w": 1.4, "h": 1.2, "sill": 1.0}, {"side": "e", "kind": "doorway"}]}])`. Sides: n back (-z), s front (+z, open toward the camera), e +x, w -x. Kinds: window, door, doorway/arch. Rooms that touch share a wall. Returns `st.rooms[id]`, `st.windows`, `st.doors`.
- `dress(W, st.rooms["lab"], "lab", pal=pal, set=st, keep_clear=[(x, z, r)], centre=True)`. Themes: office home kitchen shop lab classroom workshop hall cell tavern.
- `prop.<name>(W, pal, x=, z=, y=, ry=, ...)`: table desk round_table chair stool bench sofa armchair bed bookshelf shelf cabinet filing_cabinet locker counter fridge stove sink vending_machine water_cooler monitor printer lab_bench flask whiteboard poster frame clock notice_board calendar vent radiator pipe curtain rug plant floor_lamp lamp mug bottle jar box_small crate crate_stack barrel sacks book_pile phone bin coat_rack extinguisher ladder workbench tool_board wall_shelf hydrant mailbox cone car bunting cell_bars street_lamp.

## Cast
```python
ada = S.cast.add("ada", make_look(S.rand.fork(1), "adult", fem=True, outfit="coat", top="#3b6fd2"), pos=(x, z), h=1.7)
ada.walk(t0, t1, [(x, z), ...])  # feet stay planted; keep speed 1.1-1.5 m/s
   .face(t, "surprised")         # neutral happy grin laugh surprised shocked worried sad angry smug confused thinking sleepy determined wink tongue dizzy
   .arms(t, "point")             # idle wave point armsUp shrug hips hold think cross reach clap facepalm
   .turn(t, "left")              # or "right"
   .hop(t, 0.25).talk(t0, t1).hide(t).show(t).place(t, (x, z))
   .hold(t0, t1, lambda pen, hand, hands: ...)   # draw a prop in the hand (design units, card 640 x 1024)
ada.eyes(t)                      # the point between the eyes (framing target)
```
- `make_look(rand, role, **options)`: role adult | child | elder. Options: skin hair hairStyle (short spiky bob long bun curly side ponytail bald) hat (none cap tophat bowler beret hardhat straw helmet chef scarf uniform bonnet crown turban pirate cowboy) hatColor hatBand outfit (tee shirt coat suit dress apron overalls uniform robe stripes vest sash lab armor) top accent pants shoes glasses ("round"|"square") mustache beard eyepatch belt pocket bowtie tie blush build (0.85-1.2) fem.
- Animals: `dog = S.cast.animal("dog", "dog", pos=(x, z), h=0.6, color="#c98a4a")`; same `walk/face/turn/hop/hide/show`, plus `.act(t0, t1, "wag|peck|flap|sit|eat|swim")`. Species: dog cat rat pig cow sheep horse bird chicken fish. Faces: neutral happy surprised angry sleepy.
- Timing is built in: a new face settles in 4 frames, an arm pose blends over 9 frames, one step is about 13 frames, standing characters breathe. Land actions 0-3 frames BEFORE the word (`at("crash") - 2/30`).

## Effects
- Stickers: `S.fx.add(kind, t0, t1, (x, y, z), size=0.6, color=)`: burst stars sweat question exclaim notes dust heart anger zzz idea money.
- Signature effects: `S.fx.emit(kind, t0, t1, (x, y, z), size=, rise=, spread=, count=, color=)`: steam smoke dust flames splash sparkle ring crowd.

## Camera keys (`return {"camera": [...]}`)
`{"t": 0, "pos": [x,y,z], "look": [x,y,z], "fov": 38, "roll": 0, "glide": 0, "move": "push|pull|locked", "push": 0, "ease": "smooth", "path": [[x,y,z], ...], "transition": "whip|flash|dissolve", "tframes": 8, "aerial": False, "light": "day|golden|night|storm|interior|<your preset>", "lens": {"focus": "ada" or [x,y,z], "px": 8}}`
- Every key is a new shot (hard cut at t) unless `glide: n` (the camera travels there over n frames). `**S.aim(point_or_eyes, dist=3, yaw=0, height=0)` and `**aerial(point, height=14)` build `pos/look/fov`.
- A shot of at least one second that is not an aerial gets a slow push-in; `move: "pull"` widens; `move: "locked"` holds. `kicks` = impact shake.
- `render.py check` prints `[rc] plan check` and `[rc] check` lines (hard cuts per 10 s, camera inside props, walking through props, characters appearing without a cut, mirrored signs, camera outside the room). Fix them before rendering.

## Camera helpers for the flow style (`rc.cine`, already imported by `from rc.api import *`)
```python
go(t, aim_dict, frames, path=None, ease="smooth", roll=0.0, **extra)    # glide to a framing (starts at t, arrives frames later)
cut(t, aim_dict, move="push")                                           # hard cut (rare)
dissolve(t, aim_dict, tframes=7)                                        # ghost crossfade to a far place
whip(t, aim_dict, tframes=8, direction=1)  /  flash(t, aim_dict)        # whip pan / flash wipe
orbit_start(centre, radius, a0)  +  orbit(t, centre, radius, a0, a1, frames, height=1.6)   # arc around a point
rise(t, point, dist, yaw, h_from, h_to, frames)                          # crane up or down
truck(t, p_from, p_to, dist, frames)                                    # slide sideways
follow(actor, t0, t1, dist=3.6, yaw=0, step=0.6)                        # list of glide keys that track a walking character
pov(t, pos, look, fov=62, glide=0)                                      # first person / vehicle view
shake(t, amp)                                                           # an entry for "kicks"
```
All of them take `**extra` (`light=`, `lens={...}`, `roll=`, `fov=` ...). `follow()` returns a list: use `*follow(...)` inside the camera list.
`render.py check` prints the oddbean plan numbers: hard cuts, glides, dissolves, whips, scene changes per 10 s, soft share, locked share.


## New: scenery builders and HUD (see world-brief.md)
`sc.rails(W, x0, x1, z)`, `sc.locomotive(W, x, z, body, speed)` (+ `sc.railcar`), `sc.tunnel_portal(W, x, z)`, `sc.ship(W, x, z)`,
`sc.biplane_card(W, x, y, z)`, `sc.crowd_stand(W, x, z, w, rows, per_row, cheer_from, cheer_to)`, `sc.windmill`, `sc.barn`, `sc.silo`,
`sc.plowed_field(W, x, z, w, d)`, `sc.hole(W, x, z)`, `sc.cannon`, `sc.furnace`, `sc.gas_station`, `sc.suspension_bridge(W, x0, x1, z)`,
`sc.water_tower`, `sc.snow_world(W)`, `sc.wheel_card`. Trains and ships run along +x.
HUD (screen space, drawn under the captions): `S.hud.chip(t0, t1, "1 TON", pos=(0.5, 0.16), color="#ffd23a", icon="$")`,
`S.hud.strip(t0, t1, "HILL", values, marker=lambda t: 0..1)`, `S.hud.blur(t0, t1, amount)`, `S.hud.vignette(t0, t1, amount)`.
Keep chips between y 0.05 and 0.6 so they stay clear of the caption band.

Object factory: `sc.assemble(W, parts, x, z, ry, scale)`, `sc.sprite(W, ops, pos, size, anim)`, `sc.OBJECT_LIBRARY`, more builders
(`sc.lighthouse`, `balloon`, `oil_derrick`, `rocket`, `rowboat`, `wagon`, `tent`, `castle_tower`, `anvil_forge`, `mine_entrance`,
`telescope`, `treasure_chest`, `telegraph_pole`, `parachute`, `ferris_wheel`) and `scripts/gallery.py SHORT` (see object-factory.md).


## v2: takes, anchors, gates, tools
`take(S, t0, [stop(look, size, land, az, el, fov, scale, move, arc, roll, why, dur, light, ease)], first="cut"|"dissolve"|"whip")`
returns camera keys; each later stop is a glide that ends exactly on `land` (clamped to 0.8 to 2.6 s, ease `peak40`).
`anchor(S, "word", after=0.0, lead=0.05)` = the time to land on a word. `SIZE_DIST` = ECU 1.9, CU 2.8, MCU 3.8, MS 5.2, FS 7.5, WS 13, EWS 26 m
for a 1.7 m subject at fov 42 (use `scale=` for objects). Every shot has the built-in `breath` sway (turn down per key with `"breath": 0.5`).
Scripts: `measure.py VIDEO` (camera numbers), `sheet.py VIDEO OUT` (whole-video contact sheets), `archive.py SHORT "note"` (versions).
