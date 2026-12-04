# v2 look: the approved house style (Cash WinFall v2, 1080p)

The user approved this look and wants EVERY new topic built this way. It replaces the older "one room per place, boards on a wall" approach.
Start from `scripts/templates/story_template.py` (runnable), then replace names, objects, boards and beats.

## 1. The world: connected, outdoors first
- One long world on the x axis. Places are real: a street with shops, a campus or yard, a harbour, a track, a lab hall, a kitchen. Think "where would this happen" and build that place outdoors if it can be outdoors.
- Main place around x = 0; second place 60 m away; third 100 m away. Inside a place everything is connected (street, sidewalk, shop front that opens onto the street, houses next to it).
- A room that opens to the street (`open: ["s"]`) is the dollhouse view the references use. Put a sign board over every front (`obj.fascia`), never a bare wall.
- 15 to 40 objects per place: lamps, trees, bushes, benches, cars (parked OUT of the camera lines), crates, hydrants, mailbox, flags, steam.
- Sky and hills are always visible in outdoor shots (`obj.world_base`). Ground colour differs from road and sidewalk.
- Interiors: dense (`dress(...)` plus 4 hand-placed hero objects), keep_clear zones where the camera and the characters need space.

## 2. Light and colour
- `L = obj.lights_pack(S, pal, interior_pal)` gives three lights: `gold` (warm golden day), `night` (blue night, bloom 1.6, contrast 0.22), `inside` (warm interior). Switch light on the dissolve key: `dissolve(t, aim(...), light=L["night"])`.
- One palette family per place; the hero object and the accent colour are the only strong colours. The checker's "too many unrelated colours" warning is a false alarm (the references score higher than we do): ignore it.
- Practical lights (lamps, neon, windows with `glow=True`) bloom at night. At most 4 `light=True` practicals per video.

## 3. Camera (every shot has a reason and an angle)
- Wide-angle for establishing and dramatic shots: `fov=46..55`. Close-ups `fov=40..42`.
- Low angle for big objects and boards: `height=-0.3..-0.6`. High angle for crowds and the end pull-back: `height=1.4..2.6`.
- Roll (dutch tilt) on tension or surprise beats: `roll=0.03..0.05`, alternate the sign.
- Lens blur on character close-ups: `lens={"focus": "name", "px": 6..8}`.
- Verbs to rotate through: `go` (glide with `path=[...]` for a swoop), `truck`, `rise`, `orbit`, `follow`, `pov`, `whip`, `dissolve`. Never the same verb twice in a row.
- A new view about every 2.5 to 3.5 s (3 to 4.4 scene changes per 10 s). No locked shot longer than 4 s.
- Distances: board or billboard wide `dist = board width x 2.4`; character close-up 3.4 to 4.2; two characters 5 to 6.
- Do not park camera paths next to props: the check warns "within 0.5 m of a prop"; move the prop or the camera.

## 4. Characters and acting
- 3 to 6 characters, each with an explicit `hat=` (default `"none"`: a random pick can add a tall hat), `hairStyle=` for the style (`hair=` is a COLOUR), a strong top colour, different silhouettes.
- A character is big in the frame (dist 3.4 to 4.2) in most shots. Props in the hand with `hold(t0, t1, painter)` (`obj.held_card`, `held_bag`, `held_book`).
- Per beat: `face(t, expression)` and `arms(t, pose)`. Reaction shots on the surprise beats. Walk with `walk(t0, t1, [pts])` at 1.1 to 1.7 m/s; teleports only on a dissolve or whip.

## 5. Motion in every shot
Something moves in every place all the time: `obj.dust` (interiors and lawns), `obj.steam` (street grates, chimneys), coins and sparkles on payoffs, characters walking, boards counting. Animated numbers come from word timing.

## 6. Boards and diagrams
Allowed only as objects that exist in the place and are flat in the reference: counter price board, roadside billboard, chalkboard, scoreboard, screen. They count, flash, pop. They are never the main picture for more than 3 s.

## 7. Script and length
Target 190 to 240 words (about 55 to 75 s). More than 260 words makes the video run past 80 s, the references are 45 to 65 s. Write the hero object and the place into the script early, so the world can be built around them.

## 8. Resolution
Default 1080x1920 for this skill (the user approved 1080p). 720p only for stills and test clips (`--quality 720`).

## 9. Benchmarks (references vs the first version vs v2)
| | references | first version | v2 |
|---|---|---|---|
| camera motion (flowqa) | 4.3 to 10.9 | 3.8 | 4.2 |
| static share | 8 to 34% | 63% | 55% |
| scene changes per 10 s | 1.6 to 4.0 | 1.2 | 1.4 |
| sharpness (Laplacian) | 2500 to 3500 | 1700 | 1580 |
| vignette (centre/edge) | 1.2 to 2.0 | 0.97 | 0.95 |
| edge density | 8 to 12% | 5.9% | 5.4% |
Aim to beat v2 on motion, static share and scene changes with more camera movement, animated objects and walking characters. Detail, sharpness and vignette are still below the references: add textured surfaces (brick, planks, tiles), more small props and darker edges in the light grade; say honestly in the delivery which numbers are still short.

## 10. Pitfalls found while building v2
- `hair="short"` is wrong: the style is `hairStyle`, `hair` is a colour hex.
- Without `hat="none"` a character can get a tall teal hat.
- Cars, signs and posts between the camera and the subject become big flat slabs: keep them out of the line of the shot.
- A big board in front of a lawn shot blocks the characters: put sign boards to the side.
- A frame at 9:16 shows about `0.4 x distance` metres of width at fov 38: a 3.6 m board needs distance 9.
- Captions sit at 70 percent of the height: keep numbers and key objects out of that band.
- Run render.py with an ABSOLUTE short path (`/tmp/oddbean/short-N`) and `--quality 1080`; the settings file is read from the parent folder.
- 1080p renders 3 to 7 chunks per call: run the same command (`--budget 250`, `timeout 295`) until it prints `"complete": true`. Expect 8 to 12 calls.
