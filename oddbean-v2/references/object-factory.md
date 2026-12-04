# Object factory: every object of the story is built at once, whatever it is

Rule (user decision): when the user picks a topic, EVERY object the story names must be built as a real model right away,
without asking and without waiting for the voice. No object is ever replaced by a text board, a label or "we will skip it".

## When
Right after the script is written (same turn as showing the script, before asking for the voice), run the factory. By the
time the audio arrives all objects are built, checked and saved in `SHORT/objects.py`. If the user edits the script and new
objects appear, build those immediately in the next turn.

## Steps
1. **List the objects.** Read the script and write every concrete thing that appears (hero objects, vehicles, buildings,
   tools, animals, crowds, signs, scenery) in `SHORT/flow.md` under "Object brief": name, size in metres, how it moves or
   changes, and the build.
2. **Pick the build for each** (in this order):
   a. exists in the library: `sc.OBJECT_LIBRARY` (locomotive, ship, biplane, crowd, windmill, barn, silo, field, cannon, furnace,
      gas station, bridge, water tower, lighthouse, balloon, derrick, rocket, rowboat, wagon, tent, castle tower, forge, mine,
      telescope, chest, telegraph, parachute, ferris wheel, rails, tunnel);
   b. a known prop: `prop.*` (crate, barrel, car, cone, bunting, desk...), `kit.*` (house, tree, fence, flag, well, stall, sign_board);
   c. NOT in any of them: write a new builder in `SHORT/objects.py` with `sc.assemble(W, parts, x, z, ry, scale)` (boxes in local
      metres, rotated as a group) for solid things, and `sc.sprite(W, ops, pos, size, anim)` for flat inked pictures or moving
      parts (blades, wheels, flames, water), or a `kit.card` painter for anything painted. Combine them: boxes for the body, cards
      for wheels, flames, faces and screens. Give moving parts `anim=True` and time-driven painters.
   d. if the thing really is useful in other stories, also add it to `scenery.py` and to `OBJECT_LIBRARY`.
3. **Write `SHORT/objects.py`:** `OBJECTS = {"name": fn(W, x, z)}`, one function per object. The real `story.py` imports it:
   ```python
   import importlib.util
   spec = importlib.util.spec_from_file_location("so", "/tmp/oddbean/short-N/objects.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
   M.OBJECTS["locomotive"](W, 10.0, 0.0)
   ```
4. **Gallery check:** `python3 $SK/scripts/gallery.py /tmp/oddbean/short-N --quality 720`, then view `SHORT/gallery/qa/stills/contact.jpg`.
   Every object must read as the thing it is (silhouette, colour, detail, scale). Fix flat, tiny, cropped or confusing ones and
   run the gallery again. Do at most 3 rounds; then keep the best version and note what is weak.
5. **Detail pass:** every hero object gets 3 close-up details (a label, a mechanism, a damaged or worn part), and a cutaway or macro
   card if the script explains how it works (glowing cross-section, closeup of the part).
6. Tell the user in one line that the objects are ready (list the names). Do not show the gallery unless asked.

## Quality bar
- A hero object is bigger than a prop, has at least 6 parts or a detailed painted sprite, and shows its function.
- Colours come from the story palette; text on objects uses the story's own words.
- Sizes are real: a locomotive 6 m, a ship 16 m, a person 1.7 m. Put a person next to the object in one gallery shot if unsure.
- Animals and people use the cast engine; vehicles and buildings use boxes and cards.
