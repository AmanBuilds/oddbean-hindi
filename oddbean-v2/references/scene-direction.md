# Scene direction: from script to a flowing picture

The script decides everything. The camera path and the places follow its sentences. Never use a fixed timeline.
Read style-bible.md, flow-camera.md and world-building.md before planning.

## 1. Flow plan first (SHORT/flow.md, before story.py)
A table, one row per beat, with times from words.json:
`t | the words | what we see (size, place) | light | camera verb and end framing | how we get in (glide / dissolve / whip / cut) | characters, poses, faces | effects and sound cue`.
Pick the mode: ONE TAKE (0 to 2 hard cuts in the whole video) or HYBRID (continuous for about 40 %, then hard cuts for the action). Every sentence is illustrated literally; props and animals carry the jokes. Frame 0 is the hook image.
Check the table: scene changes per 10 s 1.4 to 4.5; soft share at least 60 %; no verb twice in a row; at least one POV and one top-down or cutaway; a signature effect.

## 2. The set
One connected world with places 12 to 25 m apart, each with its own palette and light (world-building.md). Build everything the story touches as real objects. Diagrams are panels inside the world.

## 3. Characters and animals
3 to 6 characters, each new for this short (`make_look`), one or two identity features, a costume that names the role. Act every line: a new expression or pose every 2 to 3 s, reactions 0 to 3 frames before the word. Walk speed 1.1 to 1.5 m/s. Nobody passes through a wall, door or prop and nobody appears without a camera move, dissolve or cut. Animals in the same flat inked style.

## 4. Camera
flow-camera.md. The camera is always moving; hard cuts are for impacts and the action half of a hybrid.

## 5. Staging for the narrow frame
9:16 is narrow: at 3 m and fov 38 the frame is only about 1.2 m wide. Frame ONE character per shot (`aim(point, dist=3.4-4.2)`); two side by side need dist 5.5 m or more. Signs and diagrams: dist 4.5 to 6 (or fov 45) and a glide that ends with the whole sign visible. Characters or text cut by the frame edge are the most common fault: look at every still.

## 6. Timing
`S.at("Word", after)` gives times from words.json. Land actions 0 to 3 frames before the word. The last shot holds to the end of the last word (+0.25 s). Read every `[rc]` line from `render.py check`.
