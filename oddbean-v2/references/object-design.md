# Object design: how to build any object the script names

Every topic brings new objects (a ticket, a bridge, a ship, a vending machine, a clock, a bell, a rail). The reference videos show real objects doing things;
cartoon boards that explain are the exception. This page turns any object into the right build.

## 1. Object brief (write it into SHORT/flow.md before story.py)
List every object the script names or needs, one line each: `object | role in the story | size in metres | build | where it appears (time)`.
Role = hero object (the idea of the story), set object (makes the place believable), prop in hand, effect.
Hero objects get: a real shape, a clear colour that stands out from the place, a label if the real one has one, a close-up shot, and a moment where it MOVES or CHANGES.
Never leave a hero object as a flat rectangle on a wall.

## 2. Pick the build (first match wins)
| The object is... | Build | Helper |
|---|---|---|
| in the library (table, counter, bench, car, lamp, tree, house, flag...) | use it, then recolour with the palette | `prop.*`, `kit.*` (catalog below) |
| a shop front, sign, banner | box with painted front + neon | `obj.fascia`, `kit.sign_board`, `kit.house(sign=)` |
| a roadside board / counter / score / price | animated card on posts | `obj.billboard`, `obj.number_board` |
| small flat thing on a surface (ticket, cash, note, card) | card standing on the surface | `obj.ticket_card`, `obj.money_card`, `obj.label_card` |
| something a character carries | held painter | `char.hold(t0, t1, obj.held_card / held_bag / held_book)` |
| crates, packages, blocks, stacks | boxes with a painted label | `obj.labeled_box`, `prop.crate_stack` |
| a machine, vehicle, boat, bridge, tower | compose 3 to 8 `kit.box` parts (body, top, wheels or legs, details) with one painted front each; add a practical light or an fx | `kit.box`, `lights.practical` |
| a process that cannot be seen (money flowing, heat, signal) | diagram on a board that exists IN the world (chalkboard, screen, wall chart), animated | `kit.card(anim=True)` with `ease()` timings |
| smoke, coins, sparks, dust, steam, impact | effect | `obj.dust`, `obj.steam`, `obj.sparkle`, `S.fx.add / emit` |

## 3. Design rules
- Scale is real: person 1.7 m, door 2.0 m, counter 1.0 m, car 4.5 m long, table 0.75 m, billboard 3.6 x 2.1 m. A prop too small is invisible; a hero object may be 20 to 40 percent larger than real.
- One strong colour per object, never the colour of the wall behind it. Dark outline stays (the engine inks it).
- Text on objects is short (1 to 3 words), 60 percent or more of the object height, and readable at 1080x1920 without the caption on top of it.
- A number that changes is an animated card, driven by the word timing (`ease((t - t0) / seconds)`), with a pop (scale 1.15 decaying) at the moment it matters.
- Put the hero object where the camera passes twice: once wide (it sits in the place), once close (it is the shot).
- Characters touch objects: hold, point, hand over, look at it (face + arms per beat). An object nobody reacts to is decoration.
- Place hero objects away from the camera line of wide shots: a car or sign between camera and subject becomes a red slab.
- Show what happens, do not label it: the loophole is people buying tickets in a shop, not a table of numbers.

## 4. Catalog (generated from the code)
kit: box, painted_tex, card, panel, sign_font, ground, path, water, hills, mountains, clouds, tree, bush, rock, cactus, house, fence, street_lamp, well, stall, flag, sign_board
props: table, desk, round_table, chair, stool, bench, sofa, armchair, bed, bookshelf, shelf, cabinet, filing_cabinet, locker, counter, fridge, stove, sink, vending_machine, water_cooler, monitor, printer, lab_bench, flask, whiteboard, poster, frame, clock, notice_board, calendar, vent, radiator, pipe, curtain, rug, plant, floor_lamp, lamp, mug, bottle, jar, box_small, crate, crate_stack, barrel, sacks, book_pile, phone, bin, coat_rack, extinguisher, ladder, workbench, tool_board, wall_shelf, hydrant, mailbox, cone, car, bunting, cell_bars, street_lamp
obj (objects.py): ease, money, label_card, ticket_card, money_card, number_board, labeled_box, fascia, billboard, world_base, street, shop_row, lights_pack, person, held_card, held_bag, held_book, dust, steam, sparkle
Effects: `S.fx.add(kind, t0, t1, pos, size=)` and `S.fx.emit(kind, t0, t1, pos, size=, rise=, spread=, count=, color=)`; kinds seen working: sparkle, dust, steam, money, exclaim, idea, question, sweat.

## 5. When the library has no such object
Compose it. Example (a lighthouse): tall `kit.box` tower (white, 1.6 x 12 x 1.6) with two red band boxes painted on the front, a lantern room box on top with `lights.practical(kind="lantern", ...)`, a base box, a `kit.card` beam (blend="add") that rotates with `anim=True`. Example (a bridge): two tall tower boxes, a long deck box, `prop.pipe` for cables between points. Test every new object with a still from the hero angle before moving on.


## Lessons from builds (apply every time)
- **Never draw a human with dark skin as an animal or monster.** A "man in a gorilla suit" is built as a painted non-human gorilla figure (grey face, dark fur, zipper), never as a person character with a dark skin colour.
- **Props stand on land or on the deck**, never in water or in the middle of a road. Check where the river or road plane is before placing boards and cards (a river along z covers x between the banks).
- **Card width vs distance:** at fov 44 in 9:16 the frame is only about 0.45 x the distance wide. A card or board W metres wide needs a camera distance of at least 2.3 x W, otherwise it is cropped.
- **Trees, lamps and signs near a hero prop** hide it in drifted shots: keep them 4 m away from where the camera aims.
- **Rat/animal sprites:** the engine's animals have fixed tails. For a tailless rat use an inked sprite card (ellipse body, head, ears, legs hopping).
- **Drift:** a locked camera reads as static. Add a slow 11 degree orbit and 6 percent push in every hold longer than 1.9 s (see the post-process loop in the short-3 story.py pattern). Scene-change count then reads 5 per 10 s; that is accepted.
- **Rendering:** use `--budget 240` and `timeout 295`. If a call times out mid chunk, delete the last chunk (compare frame counts per chunk) and run again; otherwise the video is short.
