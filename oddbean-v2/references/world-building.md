# World building: one connected set per short

The references live in believable places. Build the set the camera travels through, not a stage per scene.

## Layout
- Put the main places of the story in ONE world along a line or a loop, 12 to 25 m apart, so the camera can glide from one to the next (through a door, along a road, up a stair). Far or time-shifted places (night, a flashback, a diagram) are separate spots reached by a dissolve. Each spot has its own `S.light(...)` (own palette and light).
- Every place needs a floor that reaches the horizon of the view (`kit.ground` size 90 is enough), a skyline (hills, buildings, mountains or walls) and 15 to 40 objects in view. No empty floor, no empty backdrop.
- Interiors: `build_set(...)` with connected rooms, `dress(...)`, then the hero props by hand. Put a window with `lights.shaft` and `lights.patch`, `lights.practical` lamps. Exteriors: `kit.house` rows, `kit.fence`, `kit.street_lamp`, `prop.*` street furniture, `kit.tree/bush/rock`, `kit.hills/mountains/clouds`, `kit.water`.

## What to build (not paint as a flat card)
Vehicles (car, tow truck, ship, train, coaster cart), machines, furniture, buildings, signs, props people use, terrain. Use several `kit.box` parts with `front=` paint for labels, lights and windows. Wheels, light bars, masts, rails, chimneys, ladders are separate parts.
Use a painted card only for: a person or animal, a small hand prop (a key, a coin, a phone), an effect, and diagrams that are flat in the reference (a chalkboard, a cross-section, a floor plan, a counter board, a map). A diagram goes INSIDE the world: a `kit.panel` on a wall, a billboard, a board on stilts, or a floor marking.

## Reference scenes and how to build them
- Neon alley (night, wet): narrow `kit.ground` slabs, tall `kit.house` facades with `sign` and `lights.practical(kind="neon")`, a glow on the floor (`lights.patch`), vending machine and bicycles as props, a violet and magenta palette, a warm lit window as the accent.
- Hall with a vanishing-point row (pachinko, library, factory): one long `build_set` room (w 6, d 24) with `dress` repeated along the walls, ceiling `lights.practical(kind="ceiling")` every 3 m, red carpet `kit.panel(axis="h")`, and the camera dolly down the aisle.
- Desert or prairie road: `kit.ground(kind="dirt")`, long `kit.path`, telegraph poles (thin `kit.box` + cross arm), a big tree (`kit.tree`, s=3), distant `kit.mountains`, clouds, a neon or painted sign on posts.
- Ship deck: `kit.ground(kind="planks")`, hull and rail from `kit.box`, masts and a striped sail as `kit.panel`, rope coils, barrels, a wheel; sea = `kit.water` large with a slow animated panel for waves.
- Cutaway or cross-section: a tall `kit.panel` (axis v) painted with strata and the buried object, placed in the middle of the 3D scene.
- Dollhouse view: `build_set` rooms with `open: ["s"]` and an `aerial` camera tilted 6 to 10 degrees.
- Cockpit POV: dashboard and wheel as `kit.box` parts in front of the camera (`foreground=True`), windshield frame, rain or dust fx, headlights as `lights.shaft`.

## Light and colour
- Per place: one dominant hue family + one accent; cool against warm; night is blue-violet with warm practicals.
- `S.light("night", "night", pal, ...)`, `golden`, `storm`, `interior`, `cosy`, `day`. Use stronger contrast than the older shorts; target mean luma 90 to 140.
- Signs and windows glow. At most 4 `light=True` practicals in the whole video (engine limit); the rest are visual only.
- Keep the saturation high (44 to 64 % HSV on average) and the shadows tinted by the scene colour.

## Characters in the world
3 to 6 characters, each with a costume that names the role. They live in the set: they walk through doors, sit on props, hold props with `.hold(...)`. Faces must be seen: caption band at 70 % from the top, so keep faces above 58 % or let the engine move the caption.

## Density checklist (look at every still)
- 15 to 40 objects, with at least 3 depths (foreground prop, subject, far background).
- A readable sign or label in most places, small print on hero props.
- One moving element in every shot (steam, snow, dust, cloth, a flag, a wave, a spinning wheel).
- No flat floor, no grey wall, no empty sky.
