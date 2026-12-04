---
name: oddbean-v2
description: Oddbean v2 (test version): makes finished vertical 9:16 animated explainer shorts in chat (fact-checked topics, script, the user's voice file, a 1080p video with takes that land on words and a camera that never stops, plus title, description and tags). Trigger ONLY when the user explicitly says oddbean2, /oddbean2 or oddbean-v2. Do NOT trigger for generic requests (a short, a video, topics, a script, titles): those belong to the v1 skill oddbean.
compatibility: Needs claude.ai with Code execution and file creation (Python 3.12 with numpy, scipy, Pillow, OpenCV and ffmpeg, all pre-installed) and web search for real-fact topics. Nothing is installed or downloaded.
---

# Oddbean v2 (test version)

> v2 changes: the camera is written as TAKES that land on words (`director.take`, references/camera-grammar.md), it never stops
> (built-in sway), speed eases with the peak at 40 %, `render.py check` has new gates (head cut by the frame, face under the
> caption, camera too close to a head) and a takes report, `scripts/measure.py` measures the camera like the reference numbers,
> `scripts/sheet.py` makes contact sheets of the WHOLE video, and `scripts/archive.py` keeps every version. The v1 skill (`oddbean`)
> is untouched; if v2 is not better, use v1.


Short explainers that look and move like the reference channel: one continuous camera travelling through believable sets, places that
change by glide, ghost dissolve or whip (almost never a hard cut), strong colour per place, readable signs, a steady music bed.
Output is 1080x1920 (1080p), 30 fps (the user approved the v2 look at 1080p). Stills and test clips use `--quality 720` for speed; the full render is 1080.

Messages to the user: short, plain, direct, in the language the user writes in (Hinglish stays Hinglish). Scripts and the video are in English unless the
user asks otherwise. No praise of the skill, no explaining the checks. Say plainly what failed or is not right. [ASK] means: stop and wait for the answer.
Understand answers in any wording.

Paths: `SK` = the folder that holds this SKILL.md (read-only; find it with `SK=$(dirname $(find / -path '*oddbean/SKILL.md' 2>/dev/null | head -1))`).
`WORK` = `/tmp/oddbean` (`mkdir -p`). `SHORT` = `/tmp/oddbean/short-N` (next free N). Python is plain `python3`. Nothing is installed.
Downloads go to `/mnt/user-data/outputs/` and are shown with `present_files`.

## 0. Every start (silent)
1. No code execution in this chat: say that the video is built in the code container, ask the user to turn on Code execution and file creation, and stop. Topics and scripts need no code and still work.
2. Create `WORK/settings.json` if missing: `{"quality": "1080", "captions": true, "caption_lowercase": false, "ink_px": 8}`.
3. If the message already asks for something (a short, topics, a script, SEO), do it at once. If it is only the skill name or a greeting, say in the user's language that oddbean is ready and give examples ("give me topics", "make a short"), then wait [ASK].

## 1. Topics
Follow [topics.md](references/topics.md). Exactly three, each with a title and a short summary. Then [ASK]. A number, "the second one" or a pasted topic = that topic; "more", "different" = three new ones. Never offer the reference channel's own stories (style-bible.md section 12).

## 2. Script
Follow [script.md](references/script.md). Show the script in a copyable block, then run the OBJECT FACTORY in the same turn ([object-factory.md](references/object-factory.md)): build every object the script names into `SHORT/objects.py`, check them with `scripts/gallery.py`, then [ASK] (and say in one line that the objects are ready). Edits: show the full script again. Approved without a voice file: ask once for the audio file (mp3, wav, m4a, aac, flac, ogg or a video with the voice). Keep the approved script in `SHORT/script.md`.

## 3. Build (no more questions)
When the audio arrives (`/mnt/user-data/uploads/`), work to the end alone. Tell the user once, in one line, that building takes a while and the rough time. Then:
1. Voice and word timing: [voice.md](references/voice.md). Fix number captions in `words.json` (for example "19 sixties" must read 1960s).
2. Read [style-bible.md](references/style-bible.md) and look at 2 or 3 sheets in `assets/reference-sheets/` that match the story. Write the FLOW PLAN `SHORT/flow.md` ([scene-direction.md](references/scene-direction.md), [flow-camera.md](references/flow-camera.md)): mode (one take or hybrid), one row per beat with the camera verb and how we get in.
2b. WORLD BRIEF (mandatory, new): write [world-brief.md](references/world-brief.md) for this story at the top of `SHORT/flow.md`: its own setting, landmark, time and weather, palette, 15+ props, scale ladder, a visible progress device, the hero object demo, HUD chips. Read [reference-analysis.md](references/reference-analysis.md) once per short. Room presets (office, home, shop) are not allowed as the main world. Build the world with `sc.*` builders and `S.hud`.
3. OBJECTS are already built by the factory (step 2): import `SHORT/objects.py` and place them in the world; build any missing one with `sc.assemble` / `sc.sprite` at once. OBJECT BRIEF: list every object the script names (role, size, build, time) in `SHORT/flow.md` and pick the build for each: [object-design.md](references/object-design.md). Hero objects are designed as real things (shape, colour, label, a close-up, a moment where they move or change), never a flat board.
   CAMERA (v2): write the camera as takes with `take(S, t0, [stop(...), ...])` from `rc.api` (read [camera-grammar.md](references/camera-grammar.md)): every stop lands on a spoken word (`anchor(S, "word")`), size ECU to EWS, mostly push-ins, no locked holds, arcs between subjects, dissolve or whip only for place changes.
   Then copy `$SK/scripts/templates/story_template.py` to `SHORT/story.py` and build the world and the camera in the v2 look: [v2-look.md](references/v2-look.md) (connected outdoor-first world, lights pack, wide/low/roll/lens camera, props in hands, motion in every shot), plus [world-building.md](references/world-building.md), [engine-api.md](references/engine-api.md) (camera helpers `go`, `follow`, `orbit`, `dissolve`, `whip`, `pov`, `rise`), [look.md](references/look.md), [captions.md](references/captions.md). Build real sets and objects; use flat cards only for people, animals, tiny props, effects and diagrams.
4. `python3 $SK/scripts/render.py check /tmp/oddbean/short-N --quality 1080` (ALWAYS the absolute short path): read every `[rc]` line and fix them (too many hard cuts, too little soft change, too much locked camera, camera near props). **Gates (v2): `gate:` lines (head cut by the frame, camera too close to a head) must be 0 before any full render; fix the `takes check` lines too.** The "too many unrelated colours" warning is a known false alarm: ignore it. Then stills (`--quality 720`, 20 to 26 times across the video) and a motion test clip: [render-and-qa.md](references/render-and-qa.md). Look at the contact sheet yourself against the reference sheets and fix: empty walls, objects blocking the camera, flat boards as the main picture, hats, cropped text, captions over key objects. Repeat stills until the world, the objects and the light look right.
5. Music and sound effects made by code, after the picture timing is locked: [sound.md](references/sound.md).
6. Full render at 1080p in resumable chunks (`timeout 295 python3 $SK/scripts/render.py video /tmp/oddbean/short-N --quality 1080 --budget 250`; run the same command until it prints `"complete": true`, usually 8 to 12 calls; tell the user in one line now and then that rendering continues), then the self-checks (`qa.py`, `flowqa.py`) and the v2 camera numbers (`python3 $SK/scripts/measure.py SHORT/final.mp4`; targets in camera-grammar.md: moving over 2 %/s at least 80 %, still frames at most 15 %). Watch the WHOLE video with `python3 $SK/scripts/sheet.py SHORT/final.mp4 SHORT/sheets` and view every sheet. Keep every version: `python3 $SK/scripts/archive.py SHORT "what changed"` (never overwrite or delete a version). Fix real problems and render again until clean; after the fourth full render deliver anyway and list exactly what is still wrong.

## 3b. Self-review before delivery
Report motion, static share, scene changes per 10 s, length and resolution as measured numbers next to what is still short (compare v2-look.md section 9).

## 4. Deliver
Copy `SHORT/final.mp4` to `/mnt/user-data/outputs/` (clear file name), call `present_files`. Give length, resolution and anything still not right, exactly (times and what). Then offer title, description and tags in one line.

## 5. SEO (only when asked)
[seo.md](references/seo.md).

## From the second short on
No setup talk. New topic, script, world, characters, animals, palette and folder every time.

## User preferences (learned, always apply)
- **Style target:** the user's own reference videos (pachinko window, grave bell, railroads, burglar, storm oil, target fixation). Stories are small human tales: ONE character, a hidden motive or loophole, a concrete odd action in the first line, a "Wait, what? You see," reveal, an ironic last line. Pure concept explainers (a study, a physics effect) are second choice. See topics.md and script.md "Reference style".
- **Title, description and tags are researched with web search every time** (see seo.md "Research first"): title keyword from real searches, trending hashtags that fit, tags from the research. **Description always ends with hashtags** (4 to 6, on their own line after the description text). Title never has hashtags. Do not tell the user where the seo text is saved; just show it (offer a .txt only if asked).
- **Length:** when the user says "1 min", write 190 to 200 words (the user's voice runs about 3.2 words per second after pacing).
- **Reply language:** the user writes Hinglish; answer in Hinglish. Scripts, titles, descriptions and tags stay English.
- **Honest comparison:** the user's reference videos are better in visual detail and in story. Say so when asked; list measured numbers.

## Hard rules
- **Every object the story names is built as a real model right after the topic is chosen, whatever it is** (object-factory.md). Never replace an object with a text board or skip it.
- **Every short has its own world** (world-brief.md). Reusing the same room kit, tiles, wall colours or shop row across shorts is a bug. Target motion 6 or more, static frames under 20 percent, no beat that is only a text board.
- The reference videos are another channel's work. Copy their style and craft only, never their stories, scripts, characters, signs or titles.
- Real topics: every fact and number checked; made-up topics say so in one line. Never tell the user what you checked.
- Never hide a problem. If a check still fails at the end, say exactly what.
- No sound or music notes in the script; no sample libraries: all music and effects are made by the skill's code.
- A hard cut needs a reason (impact, reveal, the action half of a hybrid). Everything else is a glide, a dissolve or a whip.
- Background jobs do not survive between tool calls: run long steps in the foreground in resumable pieces.
- Honest limits: the renderer is a 2.5D cartoon engine (perspective sets, boxes and inked cards). v2 reaches the references' world structure, light, camera language and audio; it is still below them on measured motion, texture detail, sharpness and vignette (benchmark table in v2-look.md). In the delivery message list which numbers are still short. Never claim the result matches the references.
