# Render and the self-check (oddbean)

Everything runs in the chat's container (1 CPU core, about 3.9 GB RAM). Nothing is installed. Work folder `/tmp/oddbean`, one folder per short:
`/tmp/oddbean/short-N` with `facts.md`, `script.md`, `voice/`, `words.json`, `flow.md`, `story.py`, `audio/`, `qa/`, `final.mp4`.
`/tmp/oddbean/settings.json`: `{"quality": "720", "captions": true, "caption_lowercase": false, "ink_px": 8}`. 720p is the default and stays 720p.
The skill folder is read-only; scripts never write there.

IMPORTANT: background jobs are killed when a tool call ends, and one call may be stopped after a few minutes. Every long step runs in the foreground in resumable pieces.

## Look and flow check before the full render
1. `python3 $SK/scripts/render.py check SHORT` builds the world and prints every `[rc]` line. Fix real problems (camera inside a prop, walking through a prop, too many hard cuts, too little soft change, too much locked camera, characters appearing without a cut).
2. `python3 $SK/scripts/render.py stills SHORT --at <times> --quality 720` writes stills and `contact.jpg`. One still at every shot start, the middle of long glides and the end of each glide. LOOK at them against look.md and `assets/reference-sheets/`. Traps: characters cut by the frame edge, captions over a face, camera inside a wall or prop, empty floor or wall, scene too dark or too pale, more than one strong hue, unreadable signs, a flat card standing on a floor where the reference has a built prop.
3. Test the motion before you render everything: `python3 $SK/scripts/render.py video SHORT --draft --frames 0-300` and `python3 $SK/scripts/flowqa.py` on the clip (join the chunks by hand if the engine cannot: see below). Mean motion must be above 3.5.

## Full render (resumable)
`python3 $SK/scripts/render.py video SHORT --budget 230`; run the SAME command again until `complete` is true. It writes `SHORT/final.mp4` (30 fps, H.264, AAC). Busy sets are slower; `render.py stills` prints `s_per_frame` and `estimate_video_min`: tell the user the honest estimate once. At 720p about 0.2 to 0.3 s per frame (an 80 s short is 8 to 25 minutes).
`--frames A-B` test clips do not join automatically on some versions: concatenate `render/720-test/chunk_*.mp4` with ffmpeg concat and add the audio cut to the same length.

## Self-check (two tools)
1. `python3 $SK/scripts/qa.py SHORT/final.mp4 SHORT/qa/roundN --mix SHORT/audio/mix.wav --stems SHORT/audio/stems --words SHORT/words.json --times <shot starts>`: size, fps, black/white/frozen/pop frames, caption position and outline, brightness and saturation, hue spread, soft-focus share, loudness and true peak, voice over music, effects level, A/V sync, pauses. The quick-cut cluster rule is switched off in oddbean. Brightness and saturation limits are advisory: the reference range is wider than the old limits.
2. `python3 $SK/scripts/flowqa.py SHORT/final.mp4 SHORT/qa/flow.json`: hard cuts, soft changes, scene changes per 10 s, motion mean, static/moving/fast shares. Reference ranges: hard cuts 0 to 2.2 per 10 s, scene changes 1.6 to 4.0, mean motion 4 to 10, static 10 to 36 %, fast 14 to 43 %.
Read `ok` and `problems`, then look at contact.jpg yourself.

## Rounds
Fix real problems and render again; stop when clean. There is no fixed cap, but stop after the fourth full render and deliver with an exact list of what is still not right (frame times and what). A changed picture time means making the sound again.

## Reading flowqa honestly
`flowqa.py` finds hard cuts as isolated spikes and soft changes as colour changes over 0.33 s without a spike. A whip can be counted as a hard cut, and a dissolve between two similar-looking places may not be seen at all. The `render.py check` plan numbers (cuts, glides, dissolves, whips) are the truth about what you planned; flowqa confirms the motion level and that the picture is not a series of still shots.


## Added after v2
- Always pass the ABSOLUTE short folder (`/tmp/oddbean/short-N`) and `--quality`. A relative path used to hide `WORK/settings.json` and silently rendered the wrong quality; render.py now resolves the path, but keep absolute paths.
- Stills use `--quality 720` (fast); the final render is 1080. Chunks live in `SHORT/render/<quality>/`; delete the folder of a quality you do not want.
- If the join fails, concatenate by hand with absolute paths: `ls /abs/chunk_*.mp4 | sed "s/^/file '/;s/$/'/" > list.txt; ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4`.
- flowqa reads quick dissolves and whips as hard cuts: compare with the plan check (`0 hard cuts`) before worrying.
- The qa.py "too many unrelated colours" check is a false alarm for this style (the references have a higher hue spread than ours).
- A 1080p full render of 90 s takes about 8 to 12 tool calls of 295 s; a 60 s video takes about 6 to 8.
