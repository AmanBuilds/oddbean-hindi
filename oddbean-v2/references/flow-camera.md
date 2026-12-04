# Flow camera: how an oddbean short moves

The reference shorts are one continuous camera move with soft transitions. A short that is built from locked shots joined by hard cuts is
wrong even if every picture is nice. Plan the CAMERA first, then the sets along its path.

## Rules (all from the measurements in style-bible.md)
1. Scene changes (cuts + glides + dissolves + whips): 1.4 to 4.5 per 10 s. At least 60 % of them soft. Hard cuts at most 2.5 per 10 s, and in a one-take short 0 to 2 in the whole video.
2. A shot of 1 s or more is never still: glide, orbit, crane, dolly, follow, or at least the slow push. `move: "locked"` only for quick clusters under 1 s and for deliberate holds under 4 s (comic beats, a sign that must not be cropped). At most 35 % of the runtime on locked cameras.
3. Choose the mode from the story: ONE TAKE (explainers, mysteries, schemes: 0 to 2 hard cuts) or HYBRID (a chase, crash, fight or panic: continuous for the first 40 %, then hard cuts of 0.8 to 3 s for the action).
4. Frame 0 is the hook image and the first key is at t = 0. Open on a high wide (`aerial` or a crane) and come down into the story.
5. Every beat gets a camera verb, chosen from the script (table below). Never repeat the same verb twice in a row.
6. Reactions and dialogue: slow push on one face (dist 3.2 to 4.2, `lens` blur on the background).
7. Impacts: a hard cut or a quick glide plus `kicks`, never a slow move.

## Verbs (helpers in `rc.cine`, imported by `from rc.api import *`)
| script moment | verb | code |
|---|---|---|
| opening, scale, the whole scheme | crane down | `{"t": 0, **aerial(P, 24)}`, then `go(1.0, aim(hero_eyes, 4), 90, path=[...])` |
| walk or run to the next place | follow | `*follow(hero, t0, t1, dist=3.6, yaw=-15)` |
| next room or next street | glide through the opening | `go(t, aim(P2, 4.5), 45, path=[door_xyz])` |
| far place, time jump | ghost dissolve | `dissolve(t, aim(P2, 5), tframes=7, light="night")` |
| big jump, shock, speed | whip | `whip(t, aim(P3, 4), tframes=8)` (at most about 6 per short, always with a whoosh) |
| a hero object, a reveal | orbit (under 120 degrees) | `orbit_start(C, r, a0)` then `orbit(t, C, r, a0, a1, 100, height=1.6)` |
| a vehicle, a peephole, a telescope | POV | `pov(t, pos, look, fov=62, glide=40)` |
| a diagram, a floor plan, a map | top-down or cutaway | `aerial(P, 12, tilt=4)` over a painted `kit.panel(axis="h")` |
| impact, crash, slam | hard cut + shake | `cut(t, aim(P, 4), move="locked")` and `"kicks": [shake(t, 0.07)]` |
| tension, doubt, a joke | slow push | the default push, or `move="push"` |
| the twist that widens the picture | pull back | `move="pull"` or `go(t, aerial(P, 20), 70)` |

## Glide facts (engine)
- A key with `glide=n` starts at its `t` and the camera arrives n frames later; the next key takes over (n = 30 is one second). 45 to 110 frames for travelling, 12 to 25 for a quick shift.
- `path=[[x,y,z], ...]` are waypoints for the camera position (a smooth spline). Keep every waypoint outside walls and props; `render.py check` warns when the camera is inside one.
- `ease`: "smooth" (default), "linear", others in `core.EASE`. `roll`: a few hundredths of a radian for a tilt during a storm or a crash.
- `dissolve`: the new shot starts under a fading copy of the old one (6 to 8 frames). The key that dissolves should also give the new shot its own slow move (default push) so it never looks static.
- Characters and animals are camera-facing cards. Orbits larger than about 120 degrees look like a turntable; use glides, dollies and cranes around people.
- A character must be inside the frame for the whole glide that follows it; use `follow()`.

## Shot size mix
About a third of the runtime has no character as the subject (a hero prop, an aerial, an empty environment). About a fifth is close-ups and prop macros, a third wides and aerials, the rest mediums.

## Flow plan (write it before story.py: SHORT/flow.md)
One line per beat, with times from words.json: the words | what we see | place and light | camera verb and its end framing | how we get in (glide / dissolve / whip / cut) | sound cue. Then check:
- total scene changes per 10 s between 1.4 and 4.5, soft share at least 60 %,
- no two identical verbs in a row, one POV and one top-down or cutaway per short,
- the places form a connected set where possible (so a glide can travel between them) and the far ones are joined by dissolves.


## Motion rules from the reference analysis (apply to every short)
- Mean frame-to-frame motion 6 or more (references: 5.3 to 14.6), static frames under 20 percent. Check with qa.py and flowqa.py; if under target, add faster glides, follow shots and fly-throughs before rendering again.
- Every beat has a moving camera. No hold longer than 1.5 s without a move; the automatic slow drift is only a floor.
- Cut or change picture every 1.5 to 2.5 s: wide landscape, character, macro insert, back to wide. Use hard cuts for reveals, whips and `S.hud.blur` for speed.
- Follow shots: put the camera beside the moving subject (train, car, runner) and move it at the subject's speed.
- Never park on a text board. Numbers go in `S.hud.chip` chips, evidence is shown as a demo or cutaway.
- Add speed cues: motion blur (`S.hud.blur`), vignette, sparks, steam, dust, flying debris.
